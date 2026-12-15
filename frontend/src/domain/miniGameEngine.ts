import { Chess, type Square } from 'chess.js';
import { FILES, RANKS } from './boardGeometry';
import type {
  ArrowHint,
  PieceColor,
  PieceType,
  PositionTacticalSummary,
  SquareControlInfo,
  SquareCoord,
  TradeOutcome,
} from './chessTypes';
import {
  adjudicateEndgamePosition,
  isWithinDrawEvalBand,
  normalizePositionKey,
  type HoldDrawSubReason,
} from './endgameJudge';
import { parseLessonFen, type LessonPiece } from './lessonBoard';
import { analyzePosition } from './tacticalFacts';
import type {
  SandboxConfig,
  SandboxExerciseSpec,
  VariantEngineType,
} from '../shared/types';

export const ZERO_HANG_GAUNTLET_MOVES = 30;
export const VALUABLE_HANG_MIN_VALUE = 3;

const PIECE_VALUES: Record<PieceType, number> = {
  p: 1,
  n: 3,
  b: 3,
  r: 5,
  q: 9,
  k: 0,
};

const ENGINE_VALUES_CP: Record<PieceType, number> = {
  p: 100,
  n: 320,
  b: 330,
  r: 500,
  q: 900,
  k: 20000,
};

const FILE_INDEX: Record<string, number> = {
  a: 0,
  b: 1,
  c: 2,
  d: 3,
  e: 4,
  f: 5,
  g: 6,
  h: 7,
};

const KNIGHT_DELTAS: ReadonlyArray<readonly [number, number]> = [
  [1, 2],
  [2, 1],
  [2, -1],
  [1, -2],
  [-1, -2],
  [-2, -1],
  [-2, 1],
  [-1, 2],
];

const ORTHO_DIRS: ReadonlyArray<readonly [number, number]> = [
  [1, 0],
  [-1, 0],
  [0, 1],
  [0, -1],
];

const DIAG_DIRS: ReadonlyArray<readonly [number, number]> = [
  [1, 1],
  [1, -1],
  [-1, 1],
  [-1, -1],
];

export interface MiniGameBoardBounds {
  activeFiles: readonly string[];
  activeRanks: readonly number[];
  maskedSquares: ReadonlySet<SquareCoord>;
  activeSquares: readonly SquareCoord[];
  minRank: number;
  maxRank: number;
}

export interface MiniGameMove {
  from: SquareCoord;
  to: SquareCoord;
  uci: string;
  san: string;
  piece: PieceType;
  color: PieceColor;
  captured: PieceType | null;
  promotion?: 'q' | 'r' | 'b' | 'n';
}

export type MiniGameOutcomeStatus = 'playing' | 'won' | 'lost' | 'draw';

export type MiniGameOutcomeReason =
  | 'in_progress'
  | 'checkmate'
  | 'promotion'
  | 'collect_gems'
  | 'eliminate_all'
  | 'zero_hang_clear'
  | 'stalemate'
  | 'blocked_stalemate'
  | 'draw'
  | 'opponent_promotion'
  | 'player_eliminated'
  | 'player_checkmated'
  | 'mine_hit'
  | 'max_moves_exceeded'
  | 'time_expired'
  | 'hold_draw_stalemate'
  | 'hold_draw_repetition'
  | 'hold_draw_fifty_move'
  | 'hold_draw_insufficient_material'
  | 'hold_draw_survived';

export interface MiniGameOutcome {
  status: MiniGameOutcomeStatus;
  reason: MiniGameOutcomeReason;
  holdDrawSubReason?: HoldDrawSubReason | null;
}

export interface MiniGameState {
  exerciseId: string;
  moduleId: string;
  phaseId: SandboxExerciseSpec['phaseId'];
  config: SandboxConfig;
  playerColor: PieceColor;
  bounds: MiniGameBoardBounds;
  fen: string;
  pieces: Record<SquareCoord, LessonPiece | null>;
  turn: PieceColor;
  remainingGems: SquareCoord[];
  collectedGems: SquareCoord[];
  mineSquares: SquareCoord[];
  scriptIndex: number;
  playerMoves: number;
  mistakesCount: number;
  hintsUsed: number;
  blundered: boolean;
  lastMoveBlunder: boolean;
  hangingPlayerSquares: SquareCoord[];
  hangingOpponentSquares: SquareCoord[];
  lastMove: { from: SquareCoord; to: SquareCoord; san: string; uci: string } | null;
  moveHistory: string[];
  positionHistory: string[];
  latestPlayerEvalCp: number | null;
  withinDrawBand: boolean;
  initialEnemyNonKingCount: number;
  outcome: MiniGameOutcome;
}

export interface BotMoveDecision {
  move: MiniGameMove;
  nextScriptIndex: number;
}

function squareToXY(sq: SquareCoord): { file: number; rank: number } | null {
  if (sq.length !== 2) {
    return null;
  }
  const file = FILE_INDEX[sq[0].toLowerCase()];
  const rank = Number.parseInt(sq[1], 10);
  if (file === undefined || !Number.isInteger(rank) || rank < 1 || rank > 8) {
    return null;
  }
  return { file, rank };
}

function xyToSquare(file: number, rank: number): SquareCoord | null {
  if (file < 0 || file > 7 || rank < 1 || rank > 8) {
    return null;
  }
  return `${FILES[file]}${rank}`;
}

export function isStandardFideVariant(engineType: VariantEngineType): boolean {
  return engineType === 'standard_8x8';
}

export function resolveBoardBounds(config: SandboxConfig): MiniGameBoardBounds {
  const maskedFileSet = new Set<string>();
  const maskedExplicitSquares = new Set<SquareCoord>();

  for (const item of config.boardMask) {
    const clean = item.trim().toLowerCase();
    if (clean.length === 1 && FILE_INDEX[clean] !== undefined) {
      maskedFileSet.add(clean);
    } else if (clean.length === 2) {
      maskedExplicitSquares.add(clean);
    }
  }

  let activeFiles = FILES.filter((f) => !maskedFileSet.has(f));
  if (activeFiles.length > config.boardDimensions.files) {
    activeFiles = activeFiles.slice(0, config.boardDimensions.files);
  }
  if (activeFiles.length === 0) {
    activeFiles = [...FILES];
  }

  const maxRank = Math.max(4, Math.min(8, config.boardDimensions.ranks));
  const minRank = 1;
  const activeRanks = RANKS.filter((r) => r >= minRank && r <= maxRank);

  const activeFileSet = new Set<string>(activeFiles);
  const activeRankSet = new Set<number>(activeRanks);
  const maskedSquares = new Set<SquareCoord>();
  const activeSquares: SquareCoord[] = [];

  for (const rank of RANKS) {
    for (const file of FILES) {
      const sq = `${file}${rank}`;
      if (
        !activeFileSet.has(file) ||
        !activeRankSet.has(rank) ||
        maskedExplicitSquares.has(sq)
      ) {
        maskedSquares.add(sq);
      } else {
        activeSquares.push(sq);
      }
    }
  }

  return {
    activeFiles,
    activeRanks,
    maskedSquares,
    activeSquares,
    minRank,
    maxRank,
  };
}

function serializePiecesToFen(
  pieces: Record<SquareCoord, LessonPiece | null>,
  turn: PieceColor,
  fullMoveNumber: number,
): string {
  const rankRows: string[] = [];
  for (const rank of RANKS) {
    let row = '';
    let empty = 0;
    for (const file of FILES) {
      const piece = pieces[`${file}${rank}`];
      if (!piece) {
        empty += 1;
      } else {
        if (empty > 0) {
          row += String(empty);
          empty = 0;
        }
        row += piece.color === 'w' ? piece.type.toUpperCase() : piece.type;
      }
    }
    if (empty > 0) {
      row += String(empty);
    }
    rankRows.push(row);
  }
  return `${rankRows.join('/')} ${turn} - - 0 ${Math.max(1, fullMoveNumber)}`;
}

function hasKingsMode(engineType: VariantEngineType): boolean {
  return (
    engineType === 'standard_8x8' ||
    engineType === 'micro_6x6' ||
    engineType === 'half_board_4x8'
  );
}

function allowPawnDoubleStep(engineType: VariantEngineType): boolean {
  return engineType !== 'micro_6x6';
}

function getPromotionRank(color: PieceColor, bounds: MiniGameBoardBounds): number {
  return color === 'w' ? bounds.maxRank : bounds.minRank;
}

function getPawnStartRank(color: PieceColor, bounds: MiniGameBoardBounds): number {
  return color === 'w' ? bounds.minRank + 1 : bounds.maxRank - 1;
}

function isSquareActive(
  sq: SquareCoord | null,
  bounds: MiniGameBoardBounds,
): sq is SquareCoord {
  return sq !== null && !bounds.maskedSquares.has(sq);
}

function getAttackersOfSquare(
  pieces: Record<SquareCoord, LessonPiece | null>,
  targetSq: SquareCoord,
  byColor: PieceColor,
  bounds: MiniGameBoardBounds,
  mineSet: ReadonlySet<SquareCoord>,
): SquareCoord[] {
  const target = squareToXY(targetSq);
  if (!target || bounds.maskedSquares.has(targetSq)) {
    return [];
  }
  const attackers: SquareCoord[] = [];

  // Pawn attacks: a pawn of `byColor` attacks target from opposite rank direction
  const pawnFromRank = byColor === 'w' ? target.rank - 1 : target.rank + 1;
  for (const df of [-1, 1]) {
    const sq = xyToSquare(target.file + df, pawnFromRank);
    if (isSquareActive(sq, bounds)) {
      const occ = pieces[sq];
      if (occ && occ.color === byColor && occ.type === 'p') {
        attackers.push(sq);
      }
    }
  }

  // Knight attacks
  for (const [df, dr] of KNIGHT_DELTAS) {
    const sq = xyToSquare(target.file + df, target.rank + dr);
    if (isSquareActive(sq, bounds)) {
      const occ = pieces[sq];
      if (occ && occ.color === byColor && occ.type === 'n') {
        attackers.push(sq);
      }
    }
  }

  // King attacks
  for (let df = -1; df <= 1; df += 1) {
    for (let dr = -1; dr <= 1; dr += 1) {
      if (df === 0 && dr === 0) {
        continue;
      }
      const sq = xyToSquare(target.file + df, target.rank + dr);
      if (isSquareActive(sq, bounds)) {
        const occ = pieces[sq];
        if (occ && occ.color === byColor && occ.type === 'k') {
          attackers.push(sq);
        }
      }
    }
  }

  // Orthogonal rays (R, Q)
  for (const [df, dr] of ORTHO_DIRS) {
    let f = target.file + df;
    let r = target.rank + dr;
    while (f >= 0 && f <= 7 && r >= bounds.minRank && r <= bounds.maxRank) {
      const sq = xyToSquare(f, r);
      if (!isSquareActive(sq, bounds) || mineSet.has(sq)) {
        break;
      }
      const occ = pieces[sq];
      if (occ) {
        if (occ.color === byColor && (occ.type === 'r' || occ.type === 'q')) {
          attackers.push(sq);
        }
        break;
      }
      f += df;
      r += dr;
    }
  }

  // Diagonal rays (B, Q)
  for (const [df, dr] of DIAG_DIRS) {
    let f = target.file + df;
    let r = target.rank + dr;
    while (f >= 0 && f <= 7 && r >= bounds.minRank && r <= bounds.maxRank) {
      const sq = xyToSquare(f, r);
      if (!isSquareActive(sq, bounds) || mineSet.has(sq)) {
        break;
      }
      const occ = pieces[sq];
      if (occ) {
        if (occ.color === byColor && (occ.type === 'b' || occ.type === 'q')) {
          attackers.push(sq);
        }
        break;
      }
      f += df;
      r += dr;
    }
  }

  return attackers;
}

function findKingSquare(
  pieces: Record<SquareCoord, LessonPiece | null>,
  color: PieceColor,
  bounds: MiniGameBoardBounds,
): SquareCoord | null {
  for (const sq of bounds.activeSquares) {
    const p = pieces[sq];
    if (p && p.color === color && p.type === 'k') {
      return sq;
    }
  }
  return null;
}

function isKingInCheck(
  pieces: Record<SquareCoord, LessonPiece | null>,
  color: PieceColor,
  bounds: MiniGameBoardBounds,
  mineSet: ReadonlySet<SquareCoord>,
): boolean {
  const kingSq = findKingSquare(pieces, color, bounds);
  if (!kingSq) {
    return false;
  }
  const enemy: PieceColor = color === 'w' ? 'b' : 'w';
  return getAttackersOfSquare(pieces, kingSq, enemy, bounds, mineSet).length > 0;
}

function formatVariantSan(
  piece: PieceType,
  from: SquareCoord,
  to: SquareCoord,
  captured: PieceType | null,
  promotion?: 'q' | 'r' | 'b' | 'n',
): string {
  const prefix = piece === 'p' ? (captured ? from[0] : '') : piece.toUpperCase();
  const cap = captured ? 'x' : '';
  const promo = promotion ? `=${promotion.toUpperCase()}` : '';
  return `${prefix}${cap}${to}${promo}`;
}

function generateVariantPseudoMoves(
  pieces: Record<SquareCoord, LessonPiece | null>,
  side: PieceColor,
  engineType: VariantEngineType,
  bounds: MiniGameBoardBounds,
  mineSet: ReadonlySet<SquareCoord>,
  fromFilter?: SquareCoord,
): MiniGameMove[] {
  const moves: MiniGameMove[] = [];
  const enemy: PieceColor = side === 'w' ? 'b' : 'w';
  const squaresToScan = fromFilter ? [fromFilter] : bounds.activeSquares;
  const promoRank = getPromotionRank(side, bounds);
  const startRank = getPawnStartRank(side, bounds);
  const canDoubleStep = allowPawnDoubleStep(engineType);

  for (const from of squaresToScan) {
    if (bounds.maskedSquares.has(from)) {
      continue;
    }
    const piece = pieces[from];
    if (!piece || piece.color !== side) {
      continue;
    }
    const xy = squareToXY(from);
    if (!xy) {
      continue;
    }

    const pushMove = (
      to: SquareCoord,
      captured: PieceType | null,
      promotion?: 'q' | 'r' | 'b' | 'n',
    ) => {
      moves.push({
        from,
        to,
        uci: `${from}${to}${promotion ?? ''}`,
        san: formatVariantSan(piece.type, from, to, captured, promotion),
        piece: piece.type,
        color: side,
        captured,
        ...(promotion ? { promotion } : {}),
      });
    };

    if (piece.type === 'p') {
      const dir = side === 'w' ? 1 : -1;
      const oneRank = xy.rank + dir;
      const oneSq = xyToSquare(xy.file, oneRank);
      if (isSquareActive(oneSq, bounds) && !mineSet.has(oneSq) && !pieces[oneSq]) {
        const promo = oneRank === promoRank ? 'q' : undefined;
        pushMove(oneSq, null, promo);

        if (canDoubleStep && xy.rank === startRank) {
          const twoRank = xy.rank + dir * 2;
          const twoSq = xyToSquare(xy.file, twoRank);
          if (isSquareActive(twoSq, bounds) && !mineSet.has(twoSq) && !pieces[twoSq]) {
            pushMove(twoSq, null);
          }
        }
      }

      for (const df of [-1, 1]) {
        const capSq = xyToSquare(xy.file + df, oneRank);
        if (isSquareActive(capSq, bounds) && !mineSet.has(capSq)) {
          const target = pieces[capSq];
          if (target && target.color === enemy) {
            const promo = oneRank === promoRank ? 'q' : undefined;
            pushMove(capSq, target.type, promo);
          }
        }
      }
      continue;
    }

    if (piece.type === 'n') {
      for (const [df, dr] of KNIGHT_DELTAS) {
        const to = xyToSquare(xy.file + df, xy.rank + dr);
        if (isSquareActive(to, bounds) && !mineSet.has(to)) {
          const occ = pieces[to];
          if (!occ || occ.color === enemy) {
            pushMove(to, occ ? occ.type : null);
          }
        }
      }
      continue;
    }

    if (piece.type === 'k') {
      for (let df = -1; df <= 1; df += 1) {
        for (let dr = -1; dr <= 1; dr += 1) {
          if (df === 0 && dr === 0) {
            continue;
          }
          const to = xyToSquare(xy.file + df, xy.rank + dr);
          if (isSquareActive(to, bounds) && !mineSet.has(to)) {
            const occ = pieces[to];
            if (!occ || occ.color === enemy) {
              pushMove(to, occ ? occ.type : null);
            }
          }
        }
      }
      continue;
    }

    const dirs: Array<readonly [number, number]> = [];
    if (piece.type === 'r' || piece.type === 'q') {
      dirs.push(...ORTHO_DIRS);
    }
    if (piece.type === 'b' || piece.type === 'q') {
      dirs.push(...DIAG_DIRS);
    }

    for (const [df, dr] of dirs) {
      let f = xy.file + df;
      let r = xy.rank + dr;
      while (f >= 0 && f <= 7 && r >= bounds.minRank && r <= bounds.maxRank) {
        const to = xyToSquare(f, r);
        if (!isSquareActive(to, bounds) || mineSet.has(to)) {
          break;
        }
        const occ = pieces[to];
        if (!occ) {
          pushMove(to, null);
        } else {
          if (occ.color === enemy) {
            pushMove(to, occ.type);
          }
          break;
        }
        f += df;
        r += dr;
      }
    }
  }

  return moves;
}

function applyVariantMoveToPieces(
  pieces: Record<SquareCoord, LessonPiece | null>,
  move: MiniGameMove,
): Record<SquareCoord, LessonPiece | null> {
  const next = { ...pieces };
  next[move.from] = null;
  next[move.to] = {
    color: move.color,
    type: move.promotion ?? move.piece,
  };
  return next;
}

function generateVariantLegalMoves(
  pieces: Record<SquareCoord, LessonPiece | null>,
  side: PieceColor,
  engineType: VariantEngineType,
  bounds: MiniGameBoardBounds,
  mineSet: ReadonlySet<SquareCoord>,
  fromFilter?: SquareCoord,
): MiniGameMove[] {
  const pseudo = generateVariantPseudoMoves(
    pieces,
    side,
    engineType,
    bounds,
    mineSet,
    fromFilter,
  );
  if (!hasKingsMode(engineType)) {
    return pseudo;
  }
  return pseudo.filter((move) => {
    const nextPieces = applyVariantMoveToPieces(pieces, move);
    return !isKingInCheck(nextPieces, side, bounds, mineSet);
  });
}

function computeHangingAndControl(
  pieces: Record<SquareCoord, LessonPiece | null>,
  bounds: MiniGameBoardBounds,
  mineSet: ReadonlySet<SquareCoord>,
  playerColor: PieceColor,
): {
  attackerDefenderMap: Record<SquareCoord, SquareControlInfo>;
  hangingPlayerSquares: SquareCoord[];
  hangingOpponentSquares: SquareCoord[];
  whiteMaterial: number;
  blackMaterial: number;
} {
  const attackerDefenderMap: Record<SquareCoord, SquareControlInfo> = {};
  const hangingPlayerSquares: SquareCoord[] = [];
  const hangingOpponentSquares: SquareCoord[] = [];
  let whiteMaterial = 0;
  let blackMaterial = 0;

  for (const rank of RANKS) {
    for (const file of FILES) {
      const sq = `${file}${rank}`;
      const occ = bounds.maskedSquares.has(sq) ? null : pieces[sq] ?? null;
      const val = occ ? PIECE_VALUES[occ.type] : 0;
      if (occ) {
        if (occ.color === 'w') {
          whiteMaterial += val;
        } else {
          blackMaterial += val;
        }
      }

      const whiteAttackers = bounds.maskedSquares.has(sq)
        ? []
        : getAttackersOfSquare(pieces, sq, 'w', bounds, mineSet);
      const blackAttackers = bounds.maskedSquares.has(sq)
        ? []
        : getAttackersOfSquare(pieces, sq, 'b', bounds, mineSet);

      let attackers = whiteAttackers.length;
      let defenders = blackAttackers.length;
      let attackerSquares = whiteAttackers;
      let defenderSquares = blackAttackers;

      if (occ?.color === 'w') {
        attackers = blackAttackers.length;
        defenders = whiteAttackers.length;
        attackerSquares = blackAttackers;
        defenderSquares = whiteAttackers;
      }

      const isHanging = Boolean(occ && occ.type !== 'k' && attackers > 0 && defenders === 0);
      let tradeOutcome: TradeOutcome = 'safe';
      let netTradeValue = 0;

      if (occ && occ.type !== 'k' && attackers > 0) {
        if (defenders === 0) {
          tradeOutcome = 'free_capture';
          netTradeValue = val;
        } else {
          const minAttackerVal = Math.min(
            ...attackerSquares.map((aSq) => {
              const ap = pieces[aSq];
              return ap ? (ap.type === 'k' ? 10 : PIECE_VALUES[ap.type]) : 10;
            }),
          );
          netTradeValue = val - minAttackerVal;
          if (netTradeValue > 0) {
            tradeOutcome = 'winning_capture';
          } else if (netTradeValue === 0) {
            tradeOutcome = 'even_trade';
          } else {
            tradeOutcome = 'losing_capture';
          }
        }
      }

      if (isHanging && occ) {
        if (occ.color === playerColor) {
          hangingPlayerSquares.push(sq);
        } else {
          hangingOpponentSquares.push(sq);
        }
      }

      attackerDefenderMap[sq] = {
        square: sq,
        occupant: occ ? { color: occ.color, type: occ.type, value: val } : null,
        whiteAttackers,
        blackAttackers,
        attackers,
        defenders,
        attackerSquares,
        defenderSquares,
        isHanging,
        isEnPrise: isHanging,
        netTradeValue,
        tradeOutcome,
      };
    }
  }

  return {
    attackerDefenderMap,
    hangingPlayerSquares,
    hangingOpponentSquares,
    whiteMaterial,
    blackMaterial,
  };
}

function countNonKingPieces(
  pieces: Record<SquareCoord, LessonPiece | null>,
  color: PieceColor,
  bounds: MiniGameBoardBounds,
): number {
  let count = 0;
  for (const sq of bounds.activeSquares) {
    const p = pieces[sq];
    if (p && p.color === color && p.type !== 'k') {
      count += 1;
    }
  }
  return count;
}

export function createMiniGameState(exercise: SandboxExerciseSpec): MiniGameState {
  const { sandboxConfig: config, playerColor } = exercise;
  const bounds = resolveBoardBounds(config);
  const parsed = parseLessonFen(exercise.fen);
  const mineSet = new Set<SquareCoord>(config.mineSquares);
  const opponentColor: PieceColor = playerColor === 'w' ? 'b' : 'w';
  const initialEnemyNonKingCount = countNonKingPieces(parsed.pieces, opponentColor, bounds);

  let hangingPlayerSquares: SquareCoord[] = [];
  let hangingOpponentSquares: SquareCoord[] = [];

  if (isStandardFideVariant(config.engineType)) {
    const summary = analyzePosition(exercise.fen);
    for (const sq of summary.hangingSquares) {
      const color = summary.attackerDefenderMap[sq]?.occupant?.color;
      if (color === playerColor) {
        hangingPlayerSquares.push(sq);
      } else if (color) {
        hangingOpponentSquares.push(sq);
      }
    }
  } else {
    const ctrl = computeHangingAndControl(parsed.pieces, bounds, mineSet, playerColor);
    hangingPlayerSquares = ctrl.hangingPlayerSquares;
    hangingOpponentSquares = ctrl.hangingOpponentSquares;
  }

  return {
    exerciseId: exercise.exerciseId,
    moduleId: exercise.moduleId,
    phaseId: exercise.phaseId,
    config,
    playerColor,
    bounds,
    fen: exercise.fen,
    pieces: parsed.pieces,
    turn: parsed.turn,
    remainingGems: [...config.gemSquares],
    collectedGems: [],
    mineSquares: [...config.mineSquares],
    scriptIndex: 0,
    playerMoves: 0,
    mistakesCount: 0,
    hintsUsed: 0,
    blundered: false,
    lastMoveBlunder: false,
    hangingPlayerSquares,
    hangingOpponentSquares,
    lastMove: null,
    moveHistory: [],
    positionHistory: [normalizePositionKey(exercise.fen)],
    latestPlayerEvalCp: null,
    withinDrawBand: false,
    initialEnemyNonKingCount,
    outcome: { status: 'playing', reason: 'in_progress', holdDrawSubReason: null },
  };
}

export function getMiniGameLegalMoves(
  state: MiniGameState,
  fromSquare?: SquareCoord,
): MiniGameMove[] {
  if (state.outcome.status !== 'playing') {
    return [];
  }

  if (isStandardFideVariant(state.config.engineType)) {
    const chess = new Chess(state.fen);
    const rawMoves = fromSquare
      ? chess.moves({ square: fromSquare as Square, verbose: true })
      : chess.moves({ verbose: true });
    return rawMoves.map((mv) => ({
      from: mv.from,
      to: mv.to,
      uci: `${mv.from}${mv.to}${mv.promotion ?? ''}`,
      san: mv.san,
      piece: mv.piece as PieceType,
      color: mv.color as PieceColor,
      captured: (mv.captured as PieceType | undefined) ?? null,
      ...(mv.promotion ? { promotion: mv.promotion as 'q' | 'r' | 'b' | 'n' } : {}),
    }));
  }

  const mineSet = new Set<SquareCoord>(state.mineSquares);
  return generateVariantLegalMoves(
    state.pieces,
    state.turn,
    state.config.engineType,
    state.bounds,
    mineSet,
    fromSquare,
  );
}

export function getMiniGameLegalTargets(
  state: MiniGameState,
  fromSquare: SquareCoord,
): SquareCoord[] {
  const unique = new Set<SquareCoord>();
  for (const move of getMiniGameLegalMoves(state, fromSquare)) {
    unique.add(move.to);
  }
  return Array.from(unique);
}

export interface MiniGameMoveEvalOptions {
  playerEvalCp?: number | null;
}

export function applyMiniGameMove(
  state: MiniGameState,
  from: SquareCoord,
  to: SquareCoord,
  promotion: 'q' | 'r' | 'b' | 'n' = 'q',
  evalOptions?: MiniGameMoveEvalOptions,
): MiniGameState | null {
  if (state.outcome.status !== 'playing') {
    return null;
  }

  const legalMoves = getMiniGameLegalMoves(state, from);
  const matching = legalMoves.filter((mv) => mv.to === to);
  if (matching.length === 0) {
    return null;
  }
  const chosenMove =
    matching.find((mv) => mv.promotion === promotion) ?? matching[0];

  const moverColor = state.turn;
  const isPlayerMove = moverColor === state.playerColor;
  const opponentColor: PieceColor = state.playerColor === 'w' ? 'b' : 'w';
  const nextPlayerMoves = state.playerMoves + (isPlayerMove ? 1 : 0);
  const mineSet = new Set<SquareCoord>(state.mineSquares);

  let nextFen = state.fen;
  let nextPieces = state.pieces;
  let nextTurn: PieceColor =
    state.config.engineType === 'rook_gem_maze'
      ? state.playerColor
      : moverColor === 'w'
        ? 'b'
        : 'w';
  let isCheckmate = false;
  let isStalemate = false;
  let isDraw = false;
  let hangingPlayerSquares: SquareCoord[] = [];
  let hangingOpponentSquares: SquareCoord[] = [];
  let playerMaterialDiff = 0;

  if (isStandardFideVariant(state.config.engineType)) {
    const chess = new Chess(state.fen);
    const applied = chess.move({
      from: chosenMove.from as Square,
      to: chosenMove.to as Square,
      ...(chosenMove.promotion ? { promotion: chosenMove.promotion } : {}),
    });
    if (!applied) {
      return null;
    }
    nextFen = chess.fen();
    nextPieces = parseLessonFen(nextFen).pieces;
    nextTurn = chess.turn() as PieceColor;
    isCheckmate = chess.isCheckmate();
    isStalemate = chess.isStalemate();
    isDraw = chess.isDraw() && !isStalemate;

    const summary = analyzePosition(nextFen);
    playerMaterialDiff =
      state.playerColor === 'w' ? summary.materialBalance : -summary.materialBalance;
    for (const sq of summary.hangingSquares) {
      const occColor = summary.attackerDefenderMap[sq]?.occupant?.color;
      if (occColor === state.playerColor) {
        hangingPlayerSquares.push(sq);
      } else if (occColor) {
        hangingOpponentSquares.push(sq);
      }
    }
  } else {
    nextPieces = applyVariantMoveToPieces(state.pieces, chosenMove);
    nextFen = serializePiecesToFen(
      nextPieces,
      nextTurn,
      Math.max(1, nextPlayerMoves + 1),
    );
    const ctrl = computeHangingAndControl(
      nextPieces,
      state.bounds,
      mineSet,
      state.playerColor,
    );
    hangingPlayerSquares = ctrl.hangingPlayerSquares;
    hangingOpponentSquares = ctrl.hangingOpponentSquares;
    playerMaterialDiff =
      state.playerColor === 'w'
        ? ctrl.whiteMaterial - ctrl.blackMaterial
        : ctrl.blackMaterial - ctrl.whiteMaterial;

    if (hasKingsMode(state.config.engineType)) {
      const nextLegal = generateVariantLegalMoves(
        nextPieces,
        nextTurn,
        state.config.engineType,
        state.bounds,
        mineSet,
      );
      if (nextLegal.length === 0) {
        if (isKingInCheck(nextPieces, nextTurn, state.bounds, mineSet)) {
          isCheckmate = true;
        } else {
          isStalemate = true;
        }
      }
    }
  }

  // Gem collection
  let remainingGems = state.remainingGems;
  let collectedGems = state.collectedGems;
  if (state.config.engineType === 'rook_gem_maze' && remainingGems.includes(chosenMove.to)) {
    remainingGems = remainingGems.filter((sq) => sq !== chosenMove.to);
    collectedGems = [...collectedGems, chosenMove.to];
  }

  // Detect valuable 1-move hangs on player moves
  let mistakesCount = state.mistakesCount;
  let blundered = state.blundered;
  let lastMoveBlunder = false;

  if (isPlayerMove && !isCheckmate) {
    const newlyHungValuable = hangingPlayerSquares.filter((sq) => {
      const occ = nextPieces[sq];
      if (!occ || PIECE_VALUES[occ.type] < VALUABLE_HANG_MIN_VALUE) {
        return false;
      }
      return sq === chosenMove.to || !state.hangingPlayerSquares.includes(sq);
    });
    if (newlyHungValuable.length > 0) {
      lastMoveBlunder = true;
      blundered = true;
      mistakesCount += 1;
    }
  }

  const nextPositionHistory = [...state.positionHistory, normalizePositionKey(nextFen)];
  const nextPlayerEvalCp =
    evalOptions?.playerEvalCp !== undefined ? evalOptions.playerEvalCp : state.latestPlayerEvalCp;
  const drawBandCp = state.config.drawEvalBandCp ?? 50;
  let nextWithinDrawBand =
    nextPlayerEvalCp !== null ? isWithinDrawEvalBand(nextPlayerEvalCp, drawBandCp) : false;

  // Evaluate win / loss / draw outcome
  const winCond = state.config.winCondition;
  let outcome: MiniGameOutcome = { status: 'playing', reason: 'in_progress' };

  const enemyNonKingCount = countNonKingPieces(nextPieces, opponentColor, state.bounds);
  const playerNonKingCount = countNonKingPieces(nextPieces, state.playerColor, state.bounds);
  const promoRankForMover = getPromotionRank(moverColor, state.bounds);
  const moverPromoted =
    chosenMove.piece === 'p' &&
    (chosenMove.promotion !== undefined ||
      Number.parseInt(chosenMove.to[1], 10) === promoRankForMover);

  const useEndgameJudge =
    isStandardFideVariant(state.config.engineType) &&
    (winCond === 'hold_draw' || state.phaseId === 'phase_3');

  if (useEndgameJudge) {
    const judged = adjudicateEndgamePosition({
      fen: nextFen,
      playerColor: state.playerColor,
      winCondition: winCond,
      lastMoverColor: moverColor,
      lastMovePromoted: moverPromoted,
      playerMoves: nextPlayerMoves,
      positionHistory: nextPositionHistory,
      latestPlayerEvalCp: nextPlayerEvalCp,
      drawEvalBandCp: state.config.drawEvalBandCp,
      drawSurviveMoves: state.config.drawSurviveMoves,
      maxMovesLimit: state.config.maxMovesLimit,
    });
    outcome = {
      status: judged.status,
      reason: judged.reason,
      holdDrawSubReason: judged.holdDrawSubReason,
    };
    nextWithinDrawBand = judged.withinDrawBand;
  } else if (winCond === 'collect_gems') {
    if (remainingGems.length === 0) {
      outcome = { status: 'won', reason: 'collect_gems' };
    } else if (
      state.config.maxMovesLimit &&
      nextPlayerMoves >= state.config.maxMovesLimit
    ) {
      outcome = { status: 'lost', reason: 'max_moves_exceeded' };
    }
  } else if (isCheckmate) {
    outcome =
      moverColor === state.playerColor
        ? { status: 'won', reason: 'checkmate' }
        : { status: 'lost', reason: 'player_checkmated' };
  } else if (isStalemate) {
    outcome = { status: 'lost', reason: 'stalemate' };
  } else if (isDraw) {
    outcome = { status: 'draw', reason: 'draw' };
  } else if (winCond === 'promotion') {
    if (moverPromoted) {
      outcome = isPlayerMove
        ? { status: 'won', reason: 'promotion' }
        : { status: 'lost', reason: 'opponent_promotion' };
    } else if (state.initialEnemyNonKingCount > 0 && enemyNonKingCount === 0) {
      outcome = { status: 'won', reason: 'eliminate_all' };
    } else if (playerNonKingCount === 0) {
      outcome = { status: 'lost', reason: 'player_eliminated' };
    } else if (!hasKingsMode(state.config.engineType)) {
      const nextLegal = generateVariantLegalMoves(
        nextPieces,
        nextTurn,
        state.config.engineType,
        state.bounds,
        mineSet,
      );
      if (nextLegal.length === 0) {
        // #87: Both sides still have pawns and nobody promoted — blocked deadlock is a loss, not a win.
        outcome = { status: 'lost', reason: 'blocked_stalemate' };
      }
    }
  } else if (winCond === 'eliminate_all') {
    if (!isPlayerMove && moverPromoted) {
      outcome = { status: 'lost', reason: 'opponent_promotion' };
    } else if (enemyNonKingCount === 0) {
      outcome = { status: 'won', reason: 'eliminate_all' };
    } else if (playerNonKingCount === 0) {
      outcome = { status: 'lost', reason: 'player_eliminated' };
    } else if (!hasKingsMode(state.config.engineType)) {
      const nextLegal = generateVariantLegalMoves(
        nextPieces,
        nextTurn,
        state.config.engineType,
        state.bounds,
        mineSet,
      );
      if (nextLegal.length === 0) {
        if (nextTurn === opponentColor) {
          const playerLegal = generateVariantLegalMoves(
            nextPieces,
            state.playerColor,
            state.config.engineType,
            state.bounds,
            mineSet,
          );
          if (playerLegal.length > 0) {
            // #87: Prevent soft-lock when White blockades the last enemy pawn in eliminate_all drills.
            nextTurn = state.playerColor;
            nextFen = serializePiecesToFen(
              nextPieces,
              nextTurn,
              Math.max(1, nextPlayerMoves + 1),
            );
            nextPositionHistory[nextPositionHistory.length - 1] = normalizePositionKey(nextFen);
          } else {
            outcome = { status: 'lost', reason: 'blocked_stalemate' };
          }
        } else {
          outcome = { status: 'lost', reason: 'blocked_stalemate' };
        }
      }
    }
  } else if (winCond === 'zero_hang_win') {
    if (
      state.moduleId === 'mg_1_4_6' &&
      isPlayerMove &&
      nextPlayerMoves >= ZERO_HANG_GAUNTLET_MOVES &&
      mistakesCount === 0 &&
      playerMaterialDiff >= -1
    ) {
      outcome = { status: 'won', reason: 'zero_hang_clear' };
    }
  } else if (winCond === 'survive_moves') {
    const targetMoves = state.config.parMoves ?? 15;
    if (isPlayerMove && nextPlayerMoves >= targetMoves && mistakesCount === 0) {
      outcome = { status: 'won', reason: 'zero_hang_clear' };
    }
  }

  // Max move limit guardrail (if still playing after player's move)
  if (
    !useEndgameJudge &&
    outcome.status === 'playing' &&
    isPlayerMove &&
    state.config.maxMovesLimit &&
    nextPlayerMoves >= state.config.maxMovesLimit
  ) {
    outcome = { status: 'lost', reason: 'max_moves_exceeded' };
  }

  return {
    ...state,
    fen: nextFen,
    pieces: nextPieces,
    turn: nextTurn,
    remainingGems,
    collectedGems,
    playerMoves: nextPlayerMoves,
    mistakesCount,
    blundered,
    lastMoveBlunder,
    hangingPlayerSquares,
    hangingOpponentSquares,
    lastMove: {
      from: chosenMove.from,
      to: chosenMove.to,
      san: chosenMove.san,
      uci: chosenMove.uci,
    },
    moveHistory: [...state.moveHistory, chosenMove.san],
    positionHistory: nextPositionHistory,
    latestPlayerEvalCp: nextPlayerEvalCp,
    withinDrawBand: nextWithinDrawBand,
    outcome,
  };
}

export function applyEndgameEvalUpdate(
  state: MiniGameState,
  playerEvalCp: number,
): MiniGameState {
  if (state.outcome.status !== 'playing') {
    return state;
  }
  const drawBandCp = state.config.drawEvalBandCp ?? 50;
  const withinDrawBand = isWithinDrawEvalBand(playerEvalCp, drawBandCp);

  if (state.config.winCondition === 'hold_draw' && isStandardFideVariant(state.config.engineType)) {
    const judged = adjudicateEndgamePosition({
      fen: state.fen,
      playerColor: state.playerColor,
      winCondition: state.config.winCondition,
      lastMoverColor: state.turn === 'w' ? 'b' : 'w',
      lastMovePromoted: false,
      playerMoves: state.playerMoves,
      positionHistory: state.positionHistory,
      latestPlayerEvalCp: playerEvalCp,
      drawEvalBandCp: state.config.drawEvalBandCp,
      drawSurviveMoves: state.config.drawSurviveMoves,
      maxMovesLimit: state.config.maxMovesLimit,
    });
    return {
      ...state,
      latestPlayerEvalCp: playerEvalCp,
      withinDrawBand: judged.withinDrawBand,
      outcome: {
        status: judged.status,
        reason: judged.reason,
        holdDrawSubReason: judged.holdDrawSubReason,
      },
    };
  }

  return {
    ...state,
    latestPlayerEvalCp: playerEvalCp,
    withinDrawBand,
  };
}

export function applyTimeoutLoss(state: MiniGameState): MiniGameState {
  if (state.outcome.status !== 'playing') {
    return state;
  }
  return {
    ...state,
    outcome: { status: 'lost', reason: 'time_expired' },
  };
}

function evaluateVariantBoard(
  pieces: Record<SquareCoord, LessonPiece | null>,
  sideToMove: PieceColor,
  engineType: VariantEngineType,
  bounds: MiniGameBoardBounds,
): number {
  let whiteScore = 0;
  let blackScore = 0;

  for (const sq of bounds.activeSquares) {
    const p = pieces[sq];
    if (!p) {
      continue;
    }
    const xy = squareToXY(sq)!;
    let val = ENGINE_VALUES_CP[p.type];
    if (p.type === 'p') {
      const progress =
        p.color === 'w' ? xy.rank - bounds.minRank : bounds.maxRank - xy.rank;
      val += progress * 28;
      if (
        (p.color === 'w' && xy.rank === bounds.maxRank) ||
        (p.color === 'b' && xy.rank === bounds.minRank)
      ) {
        val += 800;
      }
    } else if (p.type === 'n' || p.type === 'b') {
      const centerFile = (bounds.activeFiles.length - 1) / 2;
      const fLocal = bounds.activeFiles.indexOf(sq[0]);
      const dist = Math.abs(fLocal - centerFile);
      val += Math.round((3 - dist) * 10);
    }

    if (engineType === 'queen_vs_pawns' || engineType === 'rooks_vs_pawns') {
      if (p.color === 'b' && p.type === 'p') {
        val += (bounds.maxRank - xy.rank) * 45;
      }
    }

    if (p.color === 'w') {
      whiteScore += val;
    } else {
      blackScore += val;
    }
  }

  const diff = whiteScore - blackScore;
  return sideToMove === 'w' ? diff : -diff;
}

function orderMoves(moves: readonly MiniGameMove[]): MiniGameMove[] {
  return [...moves].sort((a, b) => {
    const scoreA =
      (a.promotion ? 900 : 0) +
      (a.captured ? ENGINE_VALUES_CP[a.captured] * 10 - ENGINE_VALUES_CP[a.piece] : 0);
    const scoreB =
      (b.promotion ? 900 : 0) +
      (b.captured ? ENGINE_VALUES_CP[b.captured] * 10 - ENGINE_VALUES_CP[b.piece] : 0);
    return scoreB - scoreA;
  });
}

function negamaxSearch(
  pieces: Record<SquareCoord, LessonPiece | null>,
  side: PieceColor,
  depth: number,
  alpha: number,
  beta: number,
  engineType: VariantEngineType,
  bounds: MiniGameBoardBounds,
  mineSet: ReadonlySet<SquareCoord>,
): number {
  const legal = generateVariantLegalMoves(pieces, side, engineType, bounds, mineSet);
  if (legal.length === 0) {
    if (hasKingsMode(engineType) && isKingInCheck(pieces, side, bounds, mineSet)) {
      return -90000 - depth * 100;
    }
    if (!hasKingsMode(engineType)) {
      if (countNonKingPieces(pieces, side, bounds) === 0) {
        return -50000 - depth * 100;
      }
      // Blocked stalemate with pieces still on the board is not an elimination win (#87).
      return 0;
    }
    return 0;
  }

  if (depth <= 0) {
    return evaluateVariantBoard(pieces, side, engineType, bounds);
  }

  let best = -Infinity;
  const enemy: PieceColor = side === 'w' ? 'b' : 'w';
  const promoRank = getPromotionRank(side, bounds);

  for (const move of orderMoves(legal)) {
    const nextPieces = applyVariantMoveToPieces(pieces, move);
    let score: number;
    if (
      !hasKingsMode(engineType) &&
      move.piece === 'p' &&
      Number.parseInt(move.to[1], 10) === promoRank
    ) {
      score = 80000 + depth * 100;
    } else {
      score = -negamaxSearch(
        nextPieces,
        enemy,
        depth - 1,
        -beta,
        -alpha,
        engineType,
        bounds,
        mineSet,
      );
    }

    if (score > best) {
      best = score;
    }
    if (best > alpha) {
      alpha = best;
    }
    if (alpha >= beta) {
      break;
    }
  }

  return best;
}

export function pickVariantBotMove(
  state: MiniGameState,
  rng: () => number = Math.random,
): BotMoveDecision | null {
  if (state.outcome.status !== 'playing') {
    return null;
  }
  if (state.config.engineType === 'rook_gem_maze') {
    return null;
  }

  const legalMoves = getMiniGameLegalMoves(state);
  if (legalMoves.length === 0) {
    return null;
  }

  // Scripted advancing pawns (MG-1.1.4)
  if (state.config.engineType === 'advancing_pawns') {
    // Capture hanging White piece immediately if offered
    const captureMove = legalMoves.find((mv) => mv.captured !== null);
    if (captureMove) {
      return { move: captureMove, nextScriptIndex: state.scriptIndex };
    }

    // Play next valid scripted move in sequence
    for (let i = state.scriptIndex; i < state.config.scriptedOpponentMoves.length; i += 1) {
      const targetUci = state.config.scriptedOpponentMoves[i].toLowerCase();
      const found = legalMoves.find((mv) => mv.uci.toLowerCase() === targetUci);
      if (found) {
        return { move: found, nextScriptIndex: i + 1 };
      }
    }

    // Script exhausted: advance closest pawn to promotion, preferring safe advances
    const mineSet = new Set<SquareCoord>(state.mineSquares);
    const scored = legalMoves.map((mv) => {
      const toRank = Number.parseInt(mv.to[1], 10);
      const isPromotion = toRank === state.bounds.minRank;
      const nextPieces = applyVariantMoveToPieces(state.pieces, mv);
      const attackedByWhite =
        getAttackersOfSquare(nextPieces, mv.to, 'w', state.bounds, mineSet).length > 0;
      const score =
        (isPromotion ? 10000 : 0) +
        (8 - toRank) * 20 -
        (attackedByWhite ? 60 : 0);
      return { mv, score };
    });
    scored.sort((a, b) => b.score - a.score);
    return { move: scored[0].mv, nextScriptIndex: state.config.scriptedOpponentMoves.length };
  }

  // Minimax search for variant boards & standard fallback
  const depth = state.config.botLevel >= 3 ? 2 : 1;
  const mineSet = new Set<SquareCoord>(state.mineSquares);
  const enemy: PieceColor = state.turn === 'w' ? 'b' : 'w';
  const promoRank = getPromotionRank(state.turn, state.bounds);

  const scoredMoves = orderMoves(legalMoves).map((mv) => {
    const nextPieces = applyVariantMoveToPieces(state.pieces, mv);
    let score: number;
    if (
      !hasKingsMode(state.config.engineType) &&
      mv.piece === 'p' &&
      Number.parseInt(mv.to[1], 10) === promoRank
    ) {
      score = 90000;
    } else {
      score = -negamaxSearch(
        nextPieces,
        enemy,
        depth,
        -100000,
        100000,
        state.config.engineType,
        state.bounds,
        mineSet,
      );
    }
    return { mv, score };
  });

  scoredMoves.sort((a, b) => b.score - a.score);

  // Calibrated slight imperfection at Lv1–2 when multiple competitive moves exist
  if (state.config.botLevel <= 2 && scoredMoves.length > 1) {
    const bestScore = scoredMoves[0].score;
    const competitive = scoredMoves.filter((item) => item.score >= bestScore - 90);
    if (competitive.length > 1) {
      const roll = Math.max(0, Math.min(0.9999, rng()));
      const idx = roll < 0.65 ? 0 : Math.min(competitive.length - 1, 1);
      return { move: competitive[idx].mv, nextScriptIndex: state.scriptIndex };
    }
  }

  return { move: scoredMoves[0].mv, nextScriptIndex: state.scriptIndex };
}

function findShortestGemMazeMove(state: MiniGameState): MiniGameMove | null {
  if (state.remainingGems.length === 0) {
    return null;
  }
  const rookEntry = Object.entries(state.pieces).find(
    ([, p]) => p && p.color === state.playerColor,
  );
  if (!rookEntry) {
    return null;
  }
  const startSq = rookEntry[0];
  const mineSet = new Set<SquareCoord>(state.mineSquares);
  const gemIndex = new Map<SquareCoord, number>();
  state.remainingGems.forEach((sq, idx) => gemIndex.set(sq, idx));
  const fullMask = (1 << state.remainingGems.length) - 1;

  interface QueueNode {
    sq: SquareCoord;
    mask: number;
    firstStepTo: SquareCoord | null;
  }

  const queue: QueueNode[] = [{ sq: startSq, mask: 0, firstStepTo: null }];
  const visited = new Set<string>([`${startSq}|0`]);
  let head = 0;

  while (head < queue.length) {
    const curr = queue[head];
    head += 1;
    if (curr.mask === fullMask && curr.firstStepTo) {
      const legal = getMiniGameLegalMoves(state, startSq);
      return legal.find((mv) => mv.to === curr.firstStepTo) ?? null;
    }

    const xy = squareToXY(curr.sq);
    if (!xy) {
      continue;
    }
    for (const [df, dr] of ORTHO_DIRS) {
      let f = xy.file + df;
      let r = xy.rank + dr;
      while (f >= 0 && f <= 7 && r >= state.bounds.minRank && r <= state.bounds.maxRank) {
        const nextSq = xyToSquare(f, r);
        if (!isSquareActive(nextSq, state.bounds) || mineSet.has(nextSq)) {
          break;
        }
        const gIdx = gemIndex.get(nextSq);
        const nextMask = gIdx !== undefined ? curr.mask | (1 << gIdx) : curr.mask;
        const key = `${nextSq}|${nextMask}`;
        if (!visited.has(key)) {
          visited.add(key);
          queue.push({
            sq: nextSq,
            mask: nextMask,
            firstStepTo: curr.firstStepTo ?? nextSq,
          });
        }
        f += df;
        r += dr;
      }
    }
  }

  return getMiniGameLegalMoves(state, startSq)[0] ?? null;
}

export function computeMiniGameHint(state: MiniGameState): MiniGameMove | null {
  if (state.outcome.status !== 'playing' || state.turn !== state.playerColor) {
    return null;
  }
  if (state.config.engineType === 'rook_gem_maze') {
    return findShortestGemMazeMove(state);
  }
  const legal = getMiniGameLegalMoves(state);
  if (legal.length === 0) {
    return null;
  }
  const mineSet = new Set<SquareCoord>(state.mineSquares);
  const enemy: PieceColor = state.turn === 'w' ? 'b' : 'w';
  const promoRank = getPromotionRank(state.turn, state.bounds);

  const hasKings = hasKingsMode(state.config.engineType);
  const winCond = state.config.winCondition;

  const scored = orderMoves(legal).map((mv) => {
    const nextPieces = applyVariantMoveToPieces(state.pieces, mv);
    let score: number;
    if (!hasKings && mv.piece === 'p' && Number.parseInt(mv.to[1], 10) === promoRank) {
      score = 95000;
    } else if (
      !hasKings &&
      (winCond === 'eliminate_all' || (winCond === 'promotion' && state.initialEnemyNonKingCount > 0)) &&
      countNonKingPieces(nextPieces, enemy, state.bounds) === 0
    ) {
      score = 95000;
    } else if (
      !hasKings &&
      winCond === 'promotion' &&
      generateVariantLegalMoves(
        nextPieces,
        enemy,
        state.config.engineType,
        state.bounds,
        mineSet,
      ).length === 0
    ) {
      // #87: Avoid moves that lock all pawns into a blocked_stalemate loss.
      score = -95000;
    } else {
      score = -negamaxSearch(
        nextPieces,
        enemy,
        1,
        -100000,
        100000,
        state.config.engineType,
        state.bounds,
        mineSet,
      );
    }
    return { mv, score };
  });
  scored.sort((a, b) => b.score - a.score);
  return scored[0]?.mv ?? null;
}

export function buildMiniGameTacticalSummary(
  state: MiniGameState,
  hintArrows: readonly ArrowHint[] = [],
): PositionTacticalSummary {
  if (isStandardFideVariant(state.config.engineType)) {
    const base = analyzePosition(state.fen);
    if (hintArrows.length === 0) {
      return base;
    }
    return {
      ...base,
      arrows: [...hintArrows, ...base.arrows],
    };
  }

  const mineSet = new Set<SquareCoord>(state.mineSquares);
  const ctrl = computeHangingAndControl(
    state.pieces,
    state.bounds,
    mineSet,
    state.playerColor,
  );
  const inCheck =
    hasKingsMode(state.config.engineType) &&
    isKingInCheck(state.pieces, state.turn, state.bounds, mineSet);

  return {
    fen: state.fen,
    turn: state.turn,
    inCheck,
    isCheckmate:
      state.outcome.reason === 'checkmate' || state.outcome.reason === 'player_checkmated',
    isStalemate:
      state.outcome.reason === 'stalemate' || state.outcome.reason === 'blocked_stalemate',
    isDraw: state.outcome.status === 'draw',
    isGameOver: state.outcome.status !== 'playing',
    materialBalance: ctrl.whiteMaterial - ctrl.blackMaterial,
    whiteMaterial: ctrl.whiteMaterial,
    blackMaterial: ctrl.blackMaterial,
    capturedByWhite: [],
    capturedByBlack: [],
    hangingSquares: [...ctrl.hangingPlayerSquares, ...ctrl.hangingOpponentSquares],
    attackerDefenderMap: ctrl.attackerDefenderMap,
    bestMove: null,
    bestMoveSan: null,
    topLines: [],
    arrows: [...hintArrows],
  };
}

/**
 * Mirrors backend progression_gate._score_single_attempt so local preview matches server 1:1.
 */
export function computeLocalSandboxScore(state: MiniGameState): number {
  const timedOut = state.outcome.reason === 'time_expired';
  if (state.outcome.status !== 'won' || timedOut) {
    return 0;
  }
  let raw = 100;
  raw -= 15 * state.mistakesCount;
  raw -= 10 * state.hintsUsed;
  if (state.blundered) {
    raw -= 10;
  }
  const parMoves = state.config.parMoves;
  if (parMoves !== null && parMoves !== undefined && state.playerMoves > parMoves) {
    raw -= Math.min(25, 5 * (state.playerMoves - parMoves));
  }
  return Math.max(35, Math.min(100, raw));
}
