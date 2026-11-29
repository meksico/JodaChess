import { Chess } from 'chess.js';
import type {
  EngineAnalysisRequest,
  EngineAnalysisResult,
  EnginePvLine,
  PieceColor,
} from '../domain/chessTypes';
import { parseUciBestMoveLine, parseUciInfoLine } from '../domain/uciParser';
import type {
  ChessEnginePort,
  WorkerErrorEventLike,
  WorkerLike,
  WorkerMessageEventLike,
} from '../ports/chessEnginePort';
import { STOCKFISH_WORKER_URL } from './engineAsset';

export interface StockfishWorkerOptions {
  workerUrl?: string;
  workerFactory?: (url: string) => WorkerLike;
  defaultTimeoutMs?: number;
}

const DEFAULT_TIMEOUT_MS = 10000;

function defaultWorkerFactory(url: string): WorkerLike {
  if (typeof Worker === 'undefined') {
    throw new Error('Web Worker API is unavailable in this environment');
  }
  return new Worker(url);
}

function clampInt(value: number, min: number, max: number): number {
  return Math.max(min, Math.min(max, Math.round(value)));
}

export class StockfishWorkerEngine implements ChessEnginePort {
  private readonly workerUrl: string;
  private readonly workerFactory: (url: string) => WorkerLike;
  private readonly defaultTimeoutMs: number;

  private worker: WorkerLike | null = null;
  private ready = false;
  private terminated = false;
  private initPromise: Promise<void> | null = null;
  private queue: Promise<void> = Promise.resolve();
  private activeCancel: ((reason: Error) => void) | null = null;
  private lastMultiPv: number | null = null;
  private lastSkillLevel: number | null = null;

  private readonly lineListeners = new Set<(line: string) => void>();
  private readonly errorListeners = new Set<(err: Error) => void>();

  private readonly handleWorkerMessage = (event: WorkerMessageEventLike) => {
    const raw = typeof event.data === 'string' ? event.data : String(event.data ?? '');
    for (const line of raw.split(/\r?\n/)) {
      const trimmed = line.trim();
      if (!trimmed) {
        continue;
      }
      for (const listener of [...this.lineListeners]) {
        listener(trimmed);
      }
    }
  };

  private readonly handleWorkerError = (event: WorkerErrorEventLike) => {
    const err = new Error(event.message || 'Stockfish worker encountered an error');
    this.ready = false;
    for (const listener of [...this.errorListeners]) {
      listener(err);
    }
  };

  constructor(options: StockfishWorkerOptions = {}) {
    this.workerUrl = options.workerUrl ?? STOCKFISH_WORKER_URL;
    this.workerFactory = options.workerFactory ?? defaultWorkerFactory;
    this.defaultTimeoutMs = options.defaultTimeoutMs ?? DEFAULT_TIMEOUT_MS;
  }

  isReady(): boolean {
    return this.ready && !this.terminated && this.worker !== null;
  }

  async init(): Promise<void> {
    if (this.terminated) {
      throw new Error('StockfishWorkerEngine has been terminated');
    }
    if (this.isReady()) {
      return;
    }
    if (this.initPromise) {
      return this.initPromise;
    }

    this.initPromise = (async () => {
      try {
        const worker = this.workerFactory(this.workerUrl);
        this.worker = worker;
        worker.addEventListener('message', this.handleWorkerMessage);
        worker.addEventListener('error', this.handleWorkerError);

        await this.waitForToken('uci', 'uciok', this.defaultTimeoutMs);
        await this.waitForToken('isready', 'readyok', this.defaultTimeoutMs);
        this.ready = true;
      } catch (err) {
        this.cleanupWorker();
        throw err;
      } finally {
        this.initPromise = null;
      }
    })();

    return this.initPromise;
  }

  async analyze(request: EngineAnalysisRequest): Promise<EngineAnalysisResult> {
    if (this.terminated) {
      throw new Error('StockfishWorkerEngine has been terminated');
    }

    const chess = new Chess(request.fen);
    if (chess.moves().length === 0) {
      return {
        fen: chess.fen(),
        depth: 0,
        bestMove: null,
        ponderMove: null,
        lines: [],
        elapsedMs: 0,
      };
    }

    const runTask = this.queue.then(() =>
      this.executeAnalysis(chess.fen(), chess.turn() as PieceColor, request),
    );
    this.queue = runTask.then(
      () => undefined,
      () => undefined,
    );
    return runTask;
  }

  stop(): void {
    if (this.worker && !this.terminated) {
      this.worker.postMessage('stop');
    }
    if (this.activeCancel) {
      this.activeCancel(new Error('Stockfish search stopped'));
    }
  }

  terminate(): void {
    this.terminated = true;
    this.ready = false;
    if (this.activeCancel) {
      this.activeCancel(new Error('StockfishWorkerEngine terminated'));
    }
    this.cleanupWorker();
  }

  private cleanupWorker(): void {
    if (this.worker) {
      this.worker.removeEventListener('message', this.handleWorkerMessage);
      this.worker.removeEventListener('error', this.handleWorkerError);
      this.worker.terminate();
      this.worker = null;
    }
    this.lastMultiPv = null;
    this.lastSkillLevel = null;
    this.lineListeners.clear();
    this.errorListeners.clear();
  }

  private sendCommand(command: string): void {
    if (!this.worker || this.terminated) {
      throw new Error('Stockfish worker is not running');
    }
    this.worker.postMessage(command);
  }

  private waitForToken(
    command: string,
    expectedToken: string,
    timeoutMs: number,
  ): Promise<void> {
    return new Promise((resolve, reject) => {
      if (!this.worker || this.terminated) {
        reject(new Error('Stockfish worker is not running'));
        return;
      }

      let settled = false;
      const timer = setTimeout(() => {
        if (!settled) {
          settled = true;
          this.lineListeners.delete(onLine);
          this.errorListeners.delete(onError);
          reject(new Error(`Stockfish timed out waiting for "${expectedToken}"`));
        }
      }, timeoutMs);

      const cleanup = () => {
        clearTimeout(timer);
        this.lineListeners.delete(onLine);
        this.errorListeners.delete(onError);
      };

      const onLine = (line: string) => {
        if (!settled && (line === expectedToken || line.startsWith(`${expectedToken} `))) {
          settled = true;
          cleanup();
          resolve();
        }
      };

      const onError = (err: Error) => {
        if (!settled) {
          settled = true;
          cleanup();
          reject(err);
        }
      };

      this.lineListeners.add(onLine);
      this.errorListeners.add(onError);
      this.sendCommand(command);
    });
  }

  private async executeAnalysis(
    fen: string,
    sideToMove: PieceColor,
    request: EngineAnalysisRequest,
  ): Promise<EngineAnalysisResult> {
    await this.init();
    const timeoutMs = request.timeoutMs ?? this.defaultTimeoutMs;
    const depth = clampInt(request.depth, 1, 24);
    const multiPv = clampInt(request.multiPv ?? 1, 1, 10);
    const skillLevel =
      request.skillLevel !== undefined ? clampInt(request.skillLevel, 0, 20) : undefined;

    if (this.lastMultiPv !== multiPv) {
      this.sendCommand(`setoption name MultiPV value ${multiPv}`);
      this.lastMultiPv = multiPv;
    }

    if (skillLevel !== undefined && this.lastSkillLevel !== skillLevel) {
      this.sendCommand(`setoption name Skill Level value ${skillLevel}`);
      this.lastSkillLevel = skillLevel;
    }

    await this.waitForToken('isready', 'readyok', timeoutMs);

    const startedAt = Date.now();
    this.sendCommand(`position fen ${fen}`);

    return new Promise<EngineAnalysisResult>((resolve, reject) => {
      const pvByMultipv = new Map<number, EnginePvLine>();
      let maxDepthSeen = 0;
      let settled = false;

      const cleanup = () => {
        clearTimeout(timer);
        this.lineListeners.delete(onLine);
        this.errorListeners.delete(onError);
        if (this.activeCancel === cancelSearch) {
          this.activeCancel = null;
        }
      };

      const buildSortedLines = (): EnginePvLine[] =>
        [...pvByMultipv.values()]
          .sort((a, b) => a.multipv - b.multipv)
          .slice(0, multiPv);

      const finishWithBestMove = (
        bestMove: string | null,
        ponderMove: string | null,
      ) => {
        if (settled) {
          return;
        }
        settled = true;
        cleanup();
        const lines = buildSortedLines();
        resolve({
          fen,
          depth: maxDepthSeen,
          bestMove: bestMove ?? lines[0]?.bestMove ?? null,
          ponderMove,
          lines,
          elapsedMs: Date.now() - startedAt,
        });
      };

      const cancelSearch = (reason: Error) => {
        if (settled) {
          return;
        }
        settled = true;
        cleanup();
        reject(reason);
      };

      const timer = setTimeout(() => {
        if (!settled) {
          if (this.worker && !this.terminated) {
            this.worker.postMessage('stop');
          }
          const lines = buildSortedLines();
          if (lines.length > 0) {
            finishWithBestMove(lines[0].bestMove, null);
          } else {
            cancelSearch(
              new Error(`Stockfish analysis timed out after ${timeoutMs}ms`),
            );
          }
        }
      }, timeoutMs);

      const onLine = (line: string) => {
        if (settled) {
          return;
        }
        const parsedInfo = parseUciInfoLine(line, sideToMove);
        if (parsedInfo) {
          maxDepthSeen = Math.max(maxDepthSeen, parsedInfo.depth);
          const existing = pvByMultipv.get(parsedInfo.multipv);
          if (!existing || parsedInfo.depth >= existing.depth) {
            pvByMultipv.set(parsedInfo.multipv, parsedInfo);
          }
          return;
        }

        const parsedBest = parseUciBestMoveLine(line);
        if (parsedBest) {
          finishWithBestMove(parsedBest.bestMove, parsedBest.ponderMove);
        }
      };

      const onError = (err: Error) => {
        cancelSearch(err);
      };

      this.activeCancel = cancelSearch;
      this.lineListeners.add(onLine);
      this.errorListeners.add(onError);
      this.sendCommand(`go depth ${depth}`);
    });
  }
}

export function createStockfishEngine(
  options?: StockfishWorkerOptions,
): ChessEnginePort {
  return new StockfishWorkerEngine(options);
}
