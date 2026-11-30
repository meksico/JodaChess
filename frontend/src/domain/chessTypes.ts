export type PieceColor = 'w' | 'b';
export type PieceType = 'p' | 'n' | 'b' | 'r' | 'q' | 'k';
export type SquareCoord = string;

export type ArrowColor = 'green' | 'amber' | 'red' | 'blue';

export interface ArrowHint {
  from: string;
  to: string;
  color: ArrowColor;
}

export interface AttackerDefenderInfo {
  square: string;
  attackers: number;
  defenders: number;
}

export type TradeOutcome =
  | 'safe'
  | 'free_capture'
  | 'winning_capture'
  | 'even_trade'
  | 'losing_capture';

export interface SquareOccupant {
  color: PieceColor;
  type: PieceType;
  value: number;
}

export interface SquareControlInfo {
  square: SquareCoord;
  occupant: SquareOccupant | null;
  whiteAttackers: SquareCoord[];
  blackAttackers: SquareCoord[];
  attackers: number;
  defenders: number;
  attackerSquares: SquareCoord[];
  defenderSquares: SquareCoord[];
  isHanging: boolean;
  isEnPrise: boolean;
  netTradeValue: number;
  tradeOutcome: TradeOutcome;
}

export type TacticalMotif =
  | 'back_rank_mate'
  | 'checkmate'
  | 'fork'
  | 'free_capture'
  | 'blunder'
  | 'missed_opportunity'
  | 'hanging_piece'
  | 'safe_capture'
  | 'quiet';

export interface EnginePvLine {
  multipv: number;
  depth: number;
  scoreCp: number;
  whiteScoreCp: number;
  mateIn: number | null;
  pv: string[];
  bestMove: string;
}

export interface EngineAnalysisRequest {
  fen: string;
  depth: number;
  multiPv?: number;
  skillLevel?: number;
  timeoutMs?: number;
}

export interface EngineAnalysisResult {
  fen: string;
  depth: number;
  bestMove: string | null;
  ponderMove: string | null;
  lines: EnginePvLine[];
  elapsedMs: number;
}

export interface PositionTacticalSummary {
  fen: string;
  turn: PieceColor;
  inCheck: boolean;
  isCheckmate: boolean;
  isStalemate: boolean;
  isDraw: boolean;
  isGameOver: boolean;
  materialBalance: number;
  whiteMaterial: number;
  blackMaterial: number;
  capturedByWhite: PieceType[];
  capturedByBlack: PieceType[];
  hangingSquares: SquareCoord[];
  attackerDefenderMap: Record<SquareCoord, SquareControlInfo>;
  bestMove: string | null;
  bestMoveSan: string | null;
  topLines: EnginePvLine[];
  arrows: ArrowHint[];
}

export interface MoveTacticalFacts {
  beforeFen: string;
  afterFen: string;
  moveUci: string;
  moveSan: string;
  moverColor: PieceColor;
  from: SquareCoord;
  to: SquareCoord;
  piece: PieceType;
  capturedPiece: PieceType | null;
  capturedValue: number;
  materialBalance: number;
  cpDelta: number;
  hangingSquares: SquareCoord[];
  attackerDefender: AttackerDefenderInfo;
  attackerDefenderDetail: SquareControlInfo;
  bestMove: string | null;
  bestMoveSan: string | null;
  bestMoveCpGap: number;
  allowsMateIn1: boolean;
  motif: TacticalMotif;
  forkTargets: SquareCoord[];
  hangingPieceMaxValue: number;
  arrows: ArrowHint[];
}

export interface BackendTacticalFactsPayload {
  materialBalance: number;
  cpDelta: number;
  hangingSquares: string[];
  attackerDefender: AttackerDefenderInfo | null;
  bestMove: string | null;
  arrows: ArrowHint[];
  motif: string | null;
  capturedValue: number;
  bestMoveSan: string | null;
  bestMoveCpGap: number;
  allowsMateIn1: boolean;
  forkTargets: string[];
  hangingPieceMaxValue: number;
}
