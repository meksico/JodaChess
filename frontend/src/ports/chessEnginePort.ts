import type { EngineAnalysisRequest, EngineAnalysisResult } from '../domain/chessTypes';

export interface WorkerMessageEventLike {
  data: unknown;
}

export interface WorkerErrorEventLike {
  message?: string;
}

export interface WorkerLike {
  postMessage(message: string): void;
  terminate(): void;
  addEventListener(
    type: 'message',
    listener: (event: WorkerMessageEventLike) => void,
  ): void;
  addEventListener(
    type: 'error',
    listener: (event: WorkerErrorEventLike) => void,
  ): void;
  removeEventListener(
    type: 'message',
    listener: (event: WorkerMessageEventLike) => void,
  ): void;
  removeEventListener(
    type: 'error',
    listener: (event: WorkerErrorEventLike) => void,
  ): void;
}

export interface ChessEnginePort {
  init(): Promise<void>;
  analyze(request: EngineAnalysisRequest): Promise<EngineAnalysisResult>;
  stop(): void;
  terminate(): void;
  isReady(): boolean;
}
