import { describe, expect, it, vi } from 'vitest';
import { StockfishWorkerEngine } from './stockfishWorker';
import type {
  WorkerErrorEventLike,
  WorkerLike,
  WorkerMessageEventLike,
} from '../ports/chessEnginePort';

class FakeUciWorker implements WorkerLike {
  readonly sentCommands: string[] = [];
  terminated = false;

  private readonly messageListeners = new Set<
    (event: WorkerMessageEventLike) => void
  >();
  private readonly errorListeners = new Set<
    (event: WorkerErrorEventLike) => void
  >();

  constructor(
    private readonly onCommand: (cmd: string, worker: FakeUciWorker) => void,
  ) {}

  postMessage(message: string): void {
    this.sentCommands.push(message);
    this.onCommand(message, this);
  }

  terminate(): void {
    this.terminated = true;
  }

  addEventListener(
    type: 'message' | 'error',
    listener:
      | ((event: WorkerMessageEventLike) => void)
      | ((event: WorkerErrorEventLike) => void),
  ): void {
    if (type === 'message') {
      this.messageListeners.add(
        listener as (event: WorkerMessageEventLike) => void,
      );
    } else {
      this.errorListeners.add(listener as (event: WorkerErrorEventLike) => void);
    }
  }

  removeEventListener(
    type: 'message' | 'error',
    listener:
      | ((event: WorkerMessageEventLike) => void)
      | ((event: WorkerErrorEventLike) => void),
  ): void {
    if (type === 'message') {
      this.messageListeners.delete(
        listener as (event: WorkerMessageEventLike) => void,
      );
    } else {
      this.errorListeners.delete(
        listener as (event: WorkerErrorEventLike) => void,
      );
    }
  }

  emitLine(line: string): void {
    for (const listener of [...this.messageListeners]) {
      listener({ data: line });
    }
  }

  emitError(message: string): void {
    for (const listener of [...this.errorListeners]) {
      listener({ message });
    }
  }
}

describe('StockfishWorkerEngine', () => {
  it('completes UCI handshake, sets MultiPV/Skill Level, and parses highest-depth lines', async () => {
    let fakeWorker: FakeUciWorker | null = null;
    const engine = new StockfishWorkerEngine({
      workerUrl: '/engine/mock.js',
      workerFactory: () => {
        fakeWorker = new FakeUciWorker((cmd, w) => {
          if (cmd === 'uci') {
            queueMicrotask(() => w.emitLine('uciok'));
          } else if (cmd === 'isready') {
            queueMicrotask(() => w.emitLine('readyok'));
          } else if (cmd.startsWith('go depth')) {
            queueMicrotask(() => {
              w.emitLine('info depth 4 multipv 1 score cp 480 pv c4e5 g8f8');
              w.emitLine('info depth 6 multipv 2 score cp 12 pv g1f1 g8f8');
              w.emitLine('info depth 6 multipv 1 score cp 505 pv c4e5 g8f8 e5d3');
              w.emitLine('bestmove c4e5 ponder g8f8');
            });
          }
        });
        return fakeWorker;
      },
    });

    const result = await engine.analyze({
      fen: '6k1/5ppp/8/4r3/2N5/8/5PPP/6K1 w - - 0 1',
      depth: 6,
      multiPv: 2,
      skillLevel: 3,
    });

    expect(engine.isReady()).toBe(true);
    expect(result.bestMove).toBe('c4e5');
    expect(result.ponderMove).toBe('g8f8');
    expect(result.depth).toBe(6);
    expect(result.lines).toHaveLength(2);
    expect(result.lines[0].multipv).toBe(1);
    expect(result.lines[0].scoreCp).toBe(505);
    expect(result.lines[1].multipv).toBe(2);
    expect(fakeWorker!.sentCommands).toContain('setoption name MultiPV value 2');
    expect(fakeWorker!.sentCommands).toContain('setoption name Skill Level value 3');

    engine.terminate();
    expect(fakeWorker!.terminated).toBe(true);
    expect(engine.isReady()).toBe(false);
  });

  it('short-circuits terminal positions without spawning a worker', async () => {
    const factory = vi.fn();
    const engine = new StockfishWorkerEngine({ workerFactory: factory });

    const checkmateFen = '4R1k1/5ppp/8/8/8/8/5PPP/6K1 b - - 1 1';
    const result = await engine.analyze({
      fen: checkmateFen,
      depth: 6,
      multiPv: 2,
    });

    expect(factory).not.toHaveBeenCalled();
    expect(result.bestMove).toBeNull();
    expect(result.lines).toEqual([]);
    expect(result.depth).toBe(0);
  });

  it('serializes concurrent analyze calls without interleaving UCI searches', async () => {
    const goOrder: string[] = [];
    let currentFen = '';

    const engine = new StockfishWorkerEngine({
      workerFactory: () =>
        new FakeUciWorker((cmd, w) => {
          if (cmd === 'uci') {
            queueMicrotask(() => w.emitLine('uciok'));
          } else if (cmd === 'isready') {
            queueMicrotask(() => w.emitLine('readyok'));
          } else if (cmd.startsWith('position fen ')) {
            currentFen = cmd.slice('position fen '.length);
          } else if (cmd.startsWith('go depth')) {
            goOrder.push(currentFen);
            const isEtude1 = currentFen.includes('4r3');
            setTimeout(() => {
              if (isEtude1) {
                w.emitLine('info depth 4 multipv 1 score cp 500 pv c4e5');
                w.emitLine('bestmove c4e5');
              } else {
                w.emitLine('info depth 4 multipv 1 score mate 1 pv e1e8');
                w.emitLine('bestmove e1e8');
              }
            }, 15);
          }
        }),
    });

    const fen1 = '6k1/5ppp/8/4r3/2N5/8/5PPP/6K1 w - - 0 1';
    const fen2 = '6k1/r4ppp/8/8/8/8/5PPP/4R1K1 w - - 0 1';

    const [res1, res2] = await Promise.all([
      engine.analyze({ fen: fen1, depth: 4 }),
      engine.analyze({ fen: fen2, depth: 4 }),
    ]);

    expect(goOrder).toEqual([fen1, fen2]);
    expect(res1.bestMove).toBe('c4e5');
    expect(res2.bestMove).toBe('e1e8');
    engine.terminate();
  });

  it('supports stop() and rejects worker errors cleanly', async () => {
    let fakeWorker: FakeUciWorker | null = null;
    const engine = new StockfishWorkerEngine({
      workerFactory: () => {
        fakeWorker = new FakeUciWorker((cmd, w) => {
          if (cmd === 'uci') {
            queueMicrotask(() => w.emitLine('uciok'));
          } else if (cmd === 'isready') {
            queueMicrotask(() => w.emitLine('readyok'));
          }
        });
        return fakeWorker;
      },
    });

    const promise = engine.analyze({
      fen: '6k1/5ppp/8/4r3/2N5/8/5PPP/6K1 w - - 0 1',
      depth: 6,
    });

    await vi.waitFor(() => {
      expect(fakeWorker?.sentCommands).toContain('go depth 6');
    });

    engine.stop();
    await expect(promise).rejects.toThrow(/stopped/i);
    expect(fakeWorker!.sentCommands).toContain('stop');

    const errPromise = engine.analyze({
      fen: '6k1/5ppp/8/4r3/2N5/8/5PPP/6K1 w - - 0 1',
      depth: 6,
    });
    await vi.waitFor(() => {
      expect(fakeWorker!.sentCommands.filter((c) => c === 'go depth 6')).toHaveLength(2);
    });
    fakeWorker!.emitError('WASM memory error');
    await expect(errPromise).rejects.toThrow(/WASM memory error/);
    expect(engine.isReady()).toBe(false);
    engine.terminate();
  });

  it('resolves partial PV lines on timeout instead of hanging', async () => {
    let fakeWorker: FakeUciWorker | null = null;
    const engine = new StockfishWorkerEngine({
      defaultTimeoutMs: 40,
      workerFactory: () => {
        fakeWorker = new FakeUciWorker((cmd, w) => {
          if (cmd === 'uci') {
            queueMicrotask(() => w.emitLine('uciok'));
          } else if (cmd === 'isready') {
            queueMicrotask(() => w.emitLine('readyok'));
          } else if (cmd.startsWith('go depth')) {
            w.emitLine('info depth 3 multipv 1 score cp 200 pv e2e4');
          }
        });
        return fakeWorker;
      },
    });

    const result = await engine.analyze({
      fen: 'rnbqkbnr/pppppppp/8/8/8/8/PPPPPPPP/RNBQKBNR w KQkq - 0 1',
      depth: 12,
      timeoutMs: 40,
    });

    expect(result.bestMove).toBe('e2e4');
    expect(fakeWorker!.sentCommands).toContain('stop');
    engine.terminate();
  });
});
