import { Chess } from 'chess.js';
import type {
  CurriculumExerciseAttempt,
  CurriculumExerciseItem,
  ModuleSpec,
  SandboxExerciseSpec,
  SandboxWinCondition,
  StarRubric,
} from '../shared/types';
import { isImbalanceExercise, isPuzzleExercise, isSandboxExercise } from '../shared/types';
import type { EnginePvLine, PieceColor } from './chessTypes';
import { MATE_SCORE_BASE, mateToCentipawns } from './uciParser';

/** Default draw-hold eval band (+/- 0.50 pawn = 50 cp) per REQ-ENDG-002. */
export const DEFAULT_DRAW_EVAL_BAND_CP = 50;
/** Default full player moves required to survive within the draw band (REQ-ENDG-002). */
export const DEFAULT_DRAW_SURVIVE_MOVES = 20;
/** Halfmove clock threshold for FIDE 50-move draw rule (100 plies = 50 full moves). */
export const FIFTY_MOVE_HALFMOVE_LIMIT = 100;
/** Default minimum accuracy percentage for diagnostic / hybrid endgame gates. */
export const HYBRID_DEFAULT_MIN_ACCURACY_PCT = 80;

export type EndgameOutcomeStatus = 'playing' | 'won' | 'lost' | 'draw';

export type EndgameOutcomeReason =
  | 'in_progress'
  | 'checkmate'
  | 'promotion'
  | 'stalemate'
  | 'draw'
  | 'opponent_promotion'
  | 'player_checkmated'
  | 'max_moves_exceeded'
  | 'hold_draw_stalemate'
  | 'hold_draw_repetition'
  | 'hold_draw_fifty_move'
  | 'hold_draw_insufficient_material'
  | 'hold_draw_survived';

export type HoldDrawSubReason =
  | 'stalemate'
  | 'threefold_repetition'
  | 'fifty_move_rule'
  | 'insufficient_material'
  | 'eval_band_survival'
  | 'checkmate_bonus';

export interface EndgameAdjudicationInput {
  fen: string;
  playerColor: PieceColor;
  winCondition: SandboxWinCondition;
  lastMoverColor: PieceColor;
  lastMovePromoted: boolean;
  playerMoves: number;
  positionHistory: readonly string[];
  latestPlayerEvalCp: number | null;
  drawEvalBandCp?: number | null;
  drawSurviveMoves?: number | null;
  maxMovesLimit?: number | null;
}

export interface EndgameAdjudicationResult {
  status: EndgameOutcomeStatus;
  reason: EndgameOutcomeReason;
  holdDrawSubReason: HoldDrawSubReason | null;
  withinDrawBand: boolean;
  evalBandCp: number;
  surviveMovesTarget: number;
  repetitionCount: number;
  halfmoveClock: number;
}

export interface RandomizeEndgameOptions {
  seed?: string | number;
  mirrorFiles?: boolean;
  fileShift?: number;
  invertColors?: boolean;
  allowFileMirror?: boolean;
  allowFileShift?: boolean;
  allowColorInversion?: boolean;
}

export interface RandomizedEndgameSetup {
  fen: string;
  playerColor: PieceColor;
  mirrored: boolean;
  fileShift: number;
  colorInverted: boolean;
  seed: string;
}

export type HybridGateReasonKey =
  | 'passed'
  | 'hints_exceeded'
  | 'time_exceeded'
  | 'accuracy_below_min'
  | 'score_below_min'
  | 'streak_incomplete';

export interface StreakProgressSnapshot {
  currentStreak: number;
  bestStreak: number;
  requiredStreak: number;
  streakBroken: boolean;
  reachedTarget: boolean;
}

export interface HybridSessionSummary {
  score100: number;
  stars: number;
  accuracyPct: number;
  solvedCount: number;
  totalCount: number;
  totalHintsUsed: number;
  totalMistakes: number;
  currentStreak: number;
  bestStreak: number;
  requiredStreak: number | null;
  passedGate: boolean;
  gateReasonKey: HybridGateReasonKey;
  gateDetailValue?: number;
  gateRequiredValue?: number;
}

const MATERIAL_CP: Record<string, number> = {
  p: 100,
  n: 320,
  b: 330,
  r: 500,
  q: 900,
  k: 0,
};

/**
 * Extracts the canonical 4-field FIDE repetition key (`placement turn castling ep`)
 * from any valid FEN string so 3-fold repetition is tracked across moves.
 */
export function normalizePositionKey(fen: string): string {
  const parts = fen.trim().split(/\s+/);
  if (parts.length < 4) {
    return fen.trim();
  }
  return `${parts[0]} ${parts[1]} ${parts[2]} ${parts[3]}`;
}

export function countPositionRepetitions(
  positionHistory: readonly string[],
  fen: string,
): number {
  const targetKey = normalizePositionKey(fen);
  let count = 0;
  for (const entry of positionHistory) {
    if (normalizePositionKey(entry) === targetKey) {
      count += 1;
    }
  }
  return count;
}

export function getHalfmoveClock(fen: string): number {
  const parts = fen.trim().split(/\s+/);
  if (parts.length < 5) {
    return 0;
  }
  const parsed = Number.parseInt(parts[4], 10);
  return Number.isFinite(parsed) && parsed >= 0 ? parsed : 0;
}

/**
 * Converts a Stockfish PV line evaluation into centipawns from `playerColor`'s perspective.
 * Positive values favor the player; negative values favor the opponent.
 */
export function extractPlayerEvalCp(
  line: EnginePvLine | null | undefined,
  playerColor: PieceColor,
): number | null {
  if (!line) {
    return null;
  }
  let whiteCp = line.whiteScoreCp;
  if (!Number.isFinite(whiteCp)) {
    if (line.mateIn !== null) {
      whiteCp = mateToCentipawns(line.mateIn);
    } else {
      return null;
    }
  }
  const clamped = Math.max(-MATE_SCORE_BASE, Math.min(MATE_SCORE_BASE, Math.round(whiteCp)));
  return playerColor === 'w' ? clamped : -clamped;
}

/**
 * Deterministic fallback material evaluation (centipawns from `playerColor`'s perspective)
 * used only when a Stockfish worker is unavailable (e.g. offline/unit fallback).
 */
export function estimateEndgameMaterialEvalCp(
  fen: string,
  playerColor: PieceColor,
): number {
  const placement = fen.trim().split(/\s+/)[0] ?? '';
  let whiteCp = 0;
  let blackCp = 0;
  for (const ch of placement) {
    const lower = ch.toLowerCase();
    const val = MATERIAL_CP[lower];
    if (!val) {
      continue;
    }
    if (ch === lower) {
      blackCp += val;
    } else {
      whiteCp += val;
    }
  }
  const diff = whiteCp - blackCp;
  return playerColor === 'w' ? diff : -diff;
}

export function isWithinDrawEvalBand(
  evalCp: number,
  bandCp: number = DEFAULT_DRAW_EVAL_BAND_CP,
): boolean {
  const cleanBand = Math.max(10, Math.round(bandCp));
  return Math.abs(evalCp) <= cleanBand;
}

export function formatEvalPawns(playerEvalCp: number | null): string {
  if (playerEvalCp === null || !Number.isFinite(playerEvalCp)) {
    return '—';
  }
  if (Math.abs(playerEvalCp) >= MATE_SCORE_BASE - 500) {
    return playerEvalCp > 0 ? '+M' : '-M';
  }
  const pawns = playerEvalCp / 100;
  if (Math.abs(pawns) < 0.05) {
    return '0.00';
  }
  return `${pawns > 0 ? '+' : ''}${pawns.toFixed(2)}`;
}

/**
 * Pure Phase 3 endgame adjudicator supporting win conversion (`promotion`, `checkmate`)
 * and theoretical draw holding (`hold_draw`) per REQ-ENDG-002.
 */
export function adjudicateEndgamePosition(
  input: EndgameAdjudicationInput,
): EndgameAdjudicationResult {
  const {
    fen,
    playerColor,
    winCondition,
    lastMoverColor,
    lastMovePromoted,
    playerMoves,
    positionHistory,
    latestPlayerEvalCp,
    maxMovesLimit,
  } = input;

  const evalBandCp = Math.max(10, Math.round(input.drawEvalBandCp ?? DEFAULT_DRAW_EVAL_BAND_CP));
  const surviveMovesTarget = Math.max(
    5,
    Math.round(input.drawSurviveMoves ?? DEFAULT_DRAW_SURVIVE_MOVES),
  );
  const repetitionCount = Math.max(1, countPositionRepetitions(positionHistory, fen));
  const halfmoveClock = getHalfmoveClock(fen);
  const withinDrawBand =
    latestPlayerEvalCp !== null ? isWithinDrawEvalBand(latestPlayerEvalCp, evalBandCp) : false;

  const baseMeta = {
    withinDrawBand,
    evalBandCp,
    surviveMovesTarget,
    repetitionCount,
    halfmoveClock,
  };

  let chess: Chess;
  try {
    chess = new Chess(fen);
  } catch {
    return {
      status: 'playing',
      reason: 'in_progress',
      holdDrawSubReason: null,
      ...baseMeta,
    };
  }

  if (chess.isCheckmate()) {
    if (lastMoverColor === playerColor) {
      return {
        status: 'won',
        reason: 'checkmate',
        holdDrawSubReason: winCondition === 'hold_draw' ? 'checkmate_bonus' : null,
        ...baseMeta,
      };
    }
    return {
      status: 'lost',
      reason: 'player_checkmated',
      holdDrawSubReason: null,
      ...baseMeta,
    };
  }

  if (winCondition === 'hold_draw') {
    if (chess.isStalemate()) {
      return {
        status: 'won',
        reason: 'hold_draw_stalemate',
        holdDrawSubReason: 'stalemate',
        ...baseMeta,
      };
    }
    if (repetitionCount >= 3 || chess.isThreefoldRepetition()) {
      return {
        status: 'won',
        reason: 'hold_draw_repetition',
        holdDrawSubReason: 'threefold_repetition',
        ...baseMeta,
      };
    }
    if (halfmoveClock >= FIFTY_MOVE_HALFMOVE_LIMIT || chess.isDrawByFiftyMoves()) {
      return {
        status: 'won',
        reason: 'hold_draw_fifty_move',
        holdDrawSubReason: 'fifty_move_rule',
        ...baseMeta,
      };
    }
    if (chess.isInsufficientMaterial()) {
      return {
        status: 'won',
        reason: 'hold_draw_insufficient_material',
        holdDrawSubReason: 'insufficient_material',
        ...baseMeta,
      };
    }
    if (
      playerMoves >= surviveMovesTarget &&
      latestPlayerEvalCp !== null &&
      latestPlayerEvalCp >= -evalBandCp
    ) {
      return {
        status: 'won',
        reason: 'hold_draw_survived',
        holdDrawSubReason: 'eval_band_survival',
        ...baseMeta,
      };
    }
    if (
      maxMovesLimit !== null &&
      maxMovesLimit !== undefined &&
      lastMoverColor === playerColor &&
      playerMoves >= maxMovesLimit
    ) {
      return {
        status: 'lost',
        reason: 'max_moves_exceeded',
        holdDrawSubReason: null,
        ...baseMeta,
      };
    }
    return {
      status: 'playing',
      reason: 'in_progress',
      holdDrawSubReason: null,
      ...baseMeta,
    };
  }

  // Win conversion modes (`promotion`, `checkmate`)
  if (chess.isStalemate()) {
    return {
      status: 'lost',
      reason: 'stalemate',
      holdDrawSubReason: null,
      ...baseMeta,
    };
  }
  if (
    repetitionCount >= 3 ||
    halfmoveClock >= FIFTY_MOVE_HALFMOVE_LIMIT ||
    chess.isInsufficientMaterial() ||
    chess.isDraw()
  ) {
    return {
      status: 'draw',
      reason: 'draw',
      holdDrawSubReason: null,
      ...baseMeta,
    };
  }

  if (winCondition === 'promotion' && lastMovePromoted) {
    return lastMoverColor === playerColor
      ? {
          status: 'won',
          reason: 'promotion',
          holdDrawSubReason: null,
          ...baseMeta,
        }
      : {
          status: 'lost',
          reason: 'opponent_promotion',
          holdDrawSubReason: null,
          ...baseMeta,
        };
  }

  if (
    maxMovesLimit !== null &&
    maxMovesLimit !== undefined &&
    lastMoverColor === playerColor &&
    playerMoves >= maxMovesLimit
  ) {
    return {
      status: 'lost',
      reason: 'max_moves_exceeded',
      holdDrawSubReason: null,
      ...baseMeta,
    };
  }

  return {
    status: 'playing',
    reason: 'in_progress',
    holdDrawSubReason: null,
    ...baseMeta,
  };
}

// ---------------------------------------------------------------------------
// Deterministic File & Side Randomization for Lucena / Philidor / K+P Drills
// ---------------------------------------------------------------------------

/** 32-bit FNV-1a string hash for deterministic setup randomization. */
export function hashSeedString(seed: string): number {
  let hash = 0x811c9dc5;
  for (let i = 0; i < seed.length; i += 1) {
    hash ^= seed.charCodeAt(i);
    hash = Math.imul(hash, 0x01000193);
  }
  return hash >>> 0;
}

/** Mulberry32 deterministic PRNG returning floats in [0, 1). */
export function createSeededRng(seed: string | number): () => number {
  let state =
    typeof seed === 'number'
      ? Math.trunc(seed) >>> 0
      : hashSeedString(seed);
  if (state === 0) {
    state = 0x9e3779b9;
  }
  return () => {
    state = (state + 0x6d2b79f5) >>> 0;
    let t = Math.imul(state ^ (state >>> 15), 1 | state);
    t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t;
    return ((t ^ (t >>> 14)) >>> 0) / 4294967296;
  };
}

function expandFenBoard(placement: string): (string | null)[][] {
  const rows = placement.split('/');
  const grid: (string | null)[][] = [];
  for (const row of rows) {
    const cells: (string | null)[] = [];
    for (const ch of row) {
      const digit = Number.parseInt(ch, 10);
      if (Number.isInteger(digit) && digit >= 1 && digit <= 8) {
        for (let k = 0; k < digit; k += 1) {
          cells.push(null);
        }
      } else {
        cells.push(ch);
      }
    }
    grid.push(cells);
  }
  return grid;
}

function compressFenBoard(grid: readonly (readonly (string | null)[])[]): string {
  return grid
    .map((row) => {
      let out = '';
      let empty = 0;
      for (const cell of row) {
        if (cell === null) {
          empty += 1;
        } else {
          if (empty > 0) {
            out += String(empty);
            empty = 0;
          }
          out += cell;
        }
      }
      if (empty > 0) {
        out += String(empty);
      }
      return out;
    })
    .join('/');
}

function swapPieceCase(ch: string): string {
  const lower = ch.toLowerCase();
  return ch === lower ? ch.toUpperCase() : lower;
}

/**
 * Mirrors all pieces horizontally across files (`a<->h`, `b<->g`, `c<->f`, `d<->e`).
 * Preserves turn, clocks, and exact theoretical chess evaluation.
 */
export function mirrorFenFiles(fen: string): string {
  const parts = fen.trim().split(/\s+/);
  if (parts.length < 4) {
    return fen;
  }
  const grid = expandFenBoard(parts[0]);
  if (grid.length !== 8 || grid.some((row) => row.length !== 8)) {
    return fen;
  }
  const mirroredGrid = grid.map((row) => [...row].reverse());
  let ep = parts[3];
  if (ep !== '-' && ep.length === 2) {
    const fileIdx = ep.charCodeAt(0) - 97;
    if (fileIdx >= 0 && fileIdx <= 7) {
      ep = `${String.fromCharCode(97 + (7 - fileIdx))}${ep[1]}`;
    }
  }
  const half = parts[4] ?? '0';
  const full = parts[5] ?? '1';
  return `${compressFenBoard(mirroredGrid)} ${parts[1]} - ${ep} ${half} ${full}`;
}

/**
 * Computes all horizontal file shifts (`delta` in `[-7..7]`) that keep every piece
 * on files `a..h` AND preserve pawn file class (non-rook pawns stay on `b..g`;
 * rook pawns stay on `a` or `h`) so theoretical win/draw status never changes.
 */
export function computeSafeFileShifts(fen: string): number[] {
  const parts = fen.trim().split(/\s+/);
  if (parts.length < 4) {
    return [0];
  }
  const grid = expandFenBoard(parts[0]);
  if (grid.length !== 8 || grid.some((row) => row.length !== 8)) {
    return [0];
  }

  let minFile = 7;
  let maxFile = 0;
  let hasPiece = false;
  const nonRookPawnFiles: number[] = [];
  const rookPawnFiles: number[] = [];

  for (let r = 0; r < 8; r += 1) {
    for (let f = 0; f < 8; f += 1) {
      const ch = grid[r][f];
      if (!ch) {
        continue;
      }
      hasPiece = true;
      if (f < minFile) {
        minFile = f;
      }
      if (f > maxFile) {
        maxFile = f;
      }
      if (ch === 'P' || ch === 'p') {
        if (f === 0 || f === 7) {
          rookPawnFiles.push(f);
        } else {
          nonRookPawnFiles.push(f);
        }
      }
    }
  }

  if (!hasPiece) {
    return [0];
  }

  const shifts: number[] = [];
  for (let delta = -minFile; delta <= 7 - maxFile; delta += 1) {
    let valid = true;
    for (const pf of nonRookPawnFiles) {
      const targetFile = pf + delta;
      if (targetFile <= 0 || targetFile >= 7) {
        valid = false;
        break;
      }
    }
    if (!valid) {
      continue;
    }
    for (const rpf of rookPawnFiles) {
      const targetFile = rpf + delta;
      if (targetFile !== 0 && targetFile !== 7) {
        valid = false;
        break;
      }
    }
    if (valid) {
      shifts.push(delta === 0 ? 0 : delta);
    }
  }

  return shifts.length > 0 ? shifts : [0];
}

/** Shifts all pieces (and en-passant square) horizontally by `delta` files. */
export function shiftFenFiles(fen: string, delta: number): string {
  if (delta === 0) {
    return fen;
  }
  const parts = fen.trim().split(/\s+/);
  if (parts.length < 4) {
    return fen;
  }
  const grid = expandFenBoard(parts[0]);
  if (grid.length !== 8 || grid.some((row) => row.length !== 8)) {
    return fen;
  }

  const shifted: (string | null)[][] = Array.from({ length: 8 }, () =>
    Array<string | null>(8).fill(null),
  );
  for (let r = 0; r < 8; r += 1) {
    for (let f = 0; f < 8; f += 1) {
      const ch = grid[r][f];
      if (!ch) {
        continue;
      }
      const nextFile = f + delta;
      if (nextFile < 0 || nextFile > 7) {
        return fen;
      }
      shifted[r][nextFile] = ch;
    }
  }

  let ep = parts[3];
  if (ep !== '-' && ep.length === 2) {
    const fileIdx = ep.charCodeAt(0) - 97 + delta;
    ep = fileIdx >= 0 && fileIdx <= 7 ? `${String.fromCharCode(97 + fileIdx)}${ep[1]}` : '-';
  }

  const half = parts[4] ?? '0';
  const full = parts[5] ?? '1';
  return `${compressFenBoard(shifted)} ${parts[1]} - ${ep} ${half} ${full}`;
}

/**
 * Inverts board ranks (1<->8), piece colors (White<->Black), and side to move.
 * Preserves exact endgame theory while drilling both White and Black perspectives.
 */
export function invertFenColors(fen: string): string {
  const parts = fen.trim().split(/\s+/);
  if (parts.length < 4) {
    return fen;
  }
  const grid = expandFenBoard(parts[0]);
  if (grid.length !== 8 || grid.some((row) => row.length !== 8)) {
    return fen;
  }
  const invertedGrid = [...grid]
    .reverse()
    .map((row) => row.map((cell) => (cell ? swapPieceCase(cell) : null)));
  const nextTurn: PieceColor = parts[1] === 'b' ? 'w' : 'b';
  let ep = parts[3];
  if (ep !== '-' && ep.length === 2) {
    const rankNum = Number.parseInt(ep[1], 10);
    if (rankNum >= 1 && rankNum <= 8) {
      ep = `${ep[0]}${9 - rankNum}`;
    }
  }
  const half = parts[4] ?? '0';
  const full = parts[5] ?? '1';
  return `${compressFenBoard(invertedGrid)} ${nextTurn} - ${ep} ${half} ${full}`;
}

function isLegalPlayableFen(fen: string): boolean {
  try {
    const chess = new Chess(fen);
    return !chess.isGameOver() && chess.moves().length > 0;
  } catch {
    return false;
  }
}

/**
 * Deterministically transforms a Lucena, Philidor, or K+P endgame setup across
 * mirrored files, safe file shifts, and White/Black side inversion.
 */
export function randomizeEndgameSetup(
  fen: string,
  playerColor: PieceColor,
  options: RandomizeEndgameOptions = {},
): RandomizedEndgameSetup {
  const seedStr = String(options.seed ?? `${fen}:${playerColor}`);
  const rng = createSeededRng(seedStr);

  const allowFileMirror = options.allowFileMirror ?? true;
  const allowFileShift = options.allowFileShift ?? true;
  const allowColorInversion = options.allowColorInversion ?? true;

  const shouldMirror =
    options.mirrorFiles !== undefined
      ? options.mirrorFiles
      : allowFileMirror && rng() >= 0.5;
  const shouldInvert =
    options.invertColors !== undefined
      ? options.invertColors
      : allowColorInversion && rng() >= 0.5;

  let workingFen = fen;
  let workingColor: PieceColor = playerColor;
  let mirrored = false;
  let fileShift = 0;
  let colorInverted = false;

  if (shouldMirror) {
    const candidate = mirrorFenFiles(workingFen);
    if (isLegalPlayableFen(candidate)) {
      workingFen = candidate;
      mirrored = true;
    }
  }

  const safeShifts = computeSafeFileShifts(workingFen);
  if (options.fileShift !== undefined) {
    if (safeShifts.includes(options.fileShift)) {
      const candidate = shiftFenFiles(workingFen, options.fileShift);
      if (isLegalPlayableFen(candidate)) {
        workingFen = candidate;
        fileShift = options.fileShift;
      }
    }
  } else if (allowFileShift && safeShifts.length > 1) {
    const pickedIdx = Math.min(safeShifts.length - 1, Math.floor(rng() * safeShifts.length));
    const chosenShift = safeShifts[pickedIdx] ?? 0;
    if (chosenShift !== 0) {
      const candidate = shiftFenFiles(workingFen, chosenShift);
      if (isLegalPlayableFen(candidate)) {
        workingFen = candidate;
        fileShift = chosenShift;
      }
    }
  }

  if (shouldInvert) {
    const candidate = invertFenColors(workingFen);
    if (isLegalPlayableFen(candidate)) {
      workingFen = candidate;
      workingColor = workingColor === 'w' ? 'b' : 'w';
      colorInverted = true;
    }
  }

  return {
    fen: workingFen,
    playerColor: workingColor,
    mirrored,
    fileShift,
    colorInverted,
    seed: seedStr,
  };
}

/**
 * Applies deterministic endgame file/side randomization when `sandboxConfig.randomizeOrientation`
 * is enabled; returns the original exercise unchanged otherwise.
 */
export function applyEndgameRandomizationToExercise<T extends SandboxExerciseSpec>(
  exercise: T,
  seed: string | number,
  options?: Omit<RandomizeEndgameOptions, 'seed'>,
): { exercise: T; setup: RandomizedEndgameSetup } {
  if (!exercise.sandboxConfig.randomizeOrientation) {
    return {
      exercise,
      setup: {
        fen: exercise.fen,
        playerColor: exercise.playerColor,
        mirrored: false,
        fileShift: 0,
        colorInverted: false,
        seed: String(seed),
      },
    };
  }

  const setup = randomizeEndgameSetup(exercise.fen, exercise.playerColor, {
    ...options,
    seed,
  });

  return {
    exercise: {
      ...exercise,
      fen: setup.fen,
      playerColor: setup.playerColor,
    },
    setup,
  };
}

// ---------------------------------------------------------------------------
// Hybrid Puzzle + Sparring Session Helpers
// ---------------------------------------------------------------------------

/** Returns true when a module's drawn exercises mix diagnostic/guided puzzles and sparring drills. */
export function isHybridModuleExercises(
  exercises: readonly CurriculumExerciseItem[],
): boolean {
  let hasPuzzle = false;
  let hasSandbox = false;
  for (const ex of exercises) {
    if (isPuzzleExercise(ex)) {
      hasPuzzle = true;
    } else if (isSandboxExercise(ex)) {
      hasSandbox = true;
    }
    if (hasPuzzle && hasSandbox) {
      return true;
    }
  }
  return false;
}

/**
 * Returns true when `LessonCardRunner` should mount the unified Hybrid / Multi-Drill
 * Endgame Runner (`learn-arena__endgame`): either mixed puzzle+sparring OR >1 sparring drills.
 */
export function requiresHybridEndgameRunner(
  exercises: readonly CurriculumExerciseItem[],
): boolean {
  if (exercises.length <= 1) {
    return false;
  }
  if (exercises.some(isImbalanceExercise)) {
    return false;
  }
  return exercises.some(isSandboxExercise);
}

/**
 * Returns true for strict zero-hint multi-round streak trials such as `EG-3.3.6`
 * (6 consecutive alternating Lucena wins + Philidor draws with instant reset-on-failure, #59).
 */
export function isStrictStreakTrialModule(module: ModuleSpec): boolean {
  return (
    module.exitGate.ruleType === 'consecutive_clears' &&
    (module.exitGate.consecutiveClears ?? 0) >= 2 &&
    (module.exitGate.maxHintsAllowed === 0 || !module.hintsEnabled)
  );
}

/**
 * Returns true for mixed diagnostic + live sparring boss gauntlets such as `EG-3.4.6`
 * (8 unlabeled diagnostic puzzles + 4 live sparring drills under a 15-minute clock, #59).
 */
export function isBossMixedModule(
  module: ModuleSpec,
  exercises: readonly CurriculumExerciseItem[],
): boolean {
  return module.exitGate.ruleType === 'diagnostic_accuracy' && isHybridModuleExercises(exercises);
}

/**
 * Computes consecutive clean-solve streak progress across ordered attempts,
 * resetting `currentStreak` to `0` on any failed or timed-out round.
 */
export function computeStreakProgress(
  attempts: readonly CurriculumExerciseAttempt[],
  requiredStreak: number,
  initialStreak = 0,
): StreakProgressSnapshot {
  const cleanTarget = Math.max(1, Math.round(requiredStreak));
  let current = Math.max(0, Math.round(initialStreak));
  let best = current;
  let streakBroken = false;

  for (const item of attempts) {
    if (item.solved && !item.timedOut) {
      current += 1;
      if (current > best) {
        best = current;
      }
    } else {
      streakBroken = true;
      current = 0;
    }
  }

  return {
    currentStreak: current,
    bestStreak: best,
    requiredStreak: cleanTarget,
    streakBroken,
    reachedTarget: current >= cleanTarget,
  };
}

function scoreHybridAttempt(attempt: CurriculumExerciseAttempt): number {
  if (!attempt.solved || attempt.timedOut) {
    return 0;
  }
  let raw = 100;
  raw -= 15 * attempt.mistakesCount;
  raw -= 10 * attempt.hintsUsed;
  if (attempt.blundered) {
    raw -= 10;
  }
  if (
    attempt.parMoves !== null &&
    attempt.parMoves !== undefined &&
    attempt.movesPlayed !== null &&
    attempt.movesPlayed !== undefined &&
    attempt.movesPlayed > attempt.parMoves
  ) {
    raw -= Math.min(25, 5 * (attempt.movesPlayed - attempt.parMoves));
  }
  return Math.max(35, Math.min(100, raw));
}

function computeStarsFromRubric(score100: number, rubric: StarRubric): number {
  if (score100 >= rubric.threeStarMin) {
    return 3;
  }
  if (score100 >= rubric.twoStarMin) {
    return 2;
  }
  if (score100 >= rubric.oneStarMin) {
    return 1;
  }
  return 0;
}

/**
 * Mirrors backend `progression_gate.py` scoring & exit-gate evaluation for hybrid
 * puzzle + sparring sessions submitted in one idempotent POST /api/curriculum/sessions call.
 */
export function summarizeHybridSession(
  attempts: readonly CurriculumExerciseAttempt[],
  module: ModuleSpec,
  durationSec: number,
  moduleTimedOut = false,
): HybridSessionSummary {
  const totalCount = attempts.length;
  const solvedCount = attempts.filter((item) => item.solved && !item.timedOut).length;
  const accuracyPct =
    totalCount > 0 ? Math.round((10000 * solvedCount) / totalCount) / 100 : 0;
  const totalHintsUsed = attempts.reduce((sum, item) => sum + item.hintsUsed, 0);
  const totalMistakes = attempts.reduce((sum, item) => sum + item.mistakesCount, 0);

  const score100 =
    totalCount > 0
      ? Math.max(
          0,
          Math.min(
            100,
            Math.round(
              attempts.reduce((sum, item) => sum + scoreHybridAttempt(item), 0) / totalCount,
            ),
          ),
        )
      : 0;
  const stars = computeStarsFromRubric(score100, module.exitGate.starRubric);

  const gate = module.exitGate;
  const maxHints = gate.maxHintsAllowed ?? (module.isDiagnosticMix ? 0 : null);
  const requiredStreak =
    gate.ruleType === 'consecutive_clears' ? (gate.consecutiveClears ?? 1) : null;
  const streakSnapshot =
    requiredStreak !== null
      ? computeStreakProgress(attempts, requiredStreak, 0)
      : { currentStreak: 0, bestStreak: 0, requiredStreak: 1, streakBroken: false, reachedTarget: false };

  let passedGate = true;
  let gateReasonKey: HybridGateReasonKey = 'passed';
  let gateDetailValue: number | undefined;
  let gateRequiredValue: number | undefined;

  if (maxHints !== null && totalHintsUsed > maxHints) {
    passedGate = false;
    gateReasonKey = 'hints_exceeded';
    gateDetailValue = totalHintsUsed;
    gateRequiredValue = maxHints;
  } else if (
    gate.timeLimitSec !== null &&
    gate.timeLimitSec !== undefined &&
    (moduleTimedOut || durationSec > gate.timeLimitSec)
  ) {
    passedGate = false;
    gateReasonKey = 'time_exceeded';
    gateDetailValue = durationSec;
    gateRequiredValue = gate.timeLimitSec;
  } else if (gate.ruleType === 'consecutive_clears' && requiredStreak !== null) {
    const minScore = gate.minScore100 ?? gate.starRubric.oneStarMin;
    if (!streakSnapshot.reachedTarget) {
      passedGate = false;
      gateReasonKey = 'streak_incomplete';
      gateDetailValue = streakSnapshot.currentStreak;
      gateRequiredValue = requiredStreak;
    } else if (score100 < minScore) {
      passedGate = false;
      gateReasonKey = 'score_below_min';
      gateDetailValue = score100;
      gateRequiredValue = minScore;
    }
  } else if (gate.ruleType === 'diagnostic_accuracy') {
    const minAcc = gate.minAccuracyPct ?? HYBRID_DEFAULT_MIN_ACCURACY_PCT;
    if (accuracyPct < minAcc) {
      passedGate = false;
      gateReasonKey = 'accuracy_below_min';
      gateDetailValue = accuracyPct;
      gateRequiredValue = minAcc;
    } else if (
      gate.minScore100 !== null &&
      gate.minScore100 !== undefined &&
      score100 < gate.minScore100
    ) {
      passedGate = false;
      gateReasonKey = 'score_below_min';
      gateDetailValue = score100;
      gateRequiredValue = gate.minScore100;
    }
  } else {
    const minScore = gate.minScore100 ?? gate.starRubric.oneStarMin;
    if (score100 < minScore) {
      passedGate = false;
      gateReasonKey = 'score_below_min';
      gateDetailValue = score100;
      gateRequiredValue = minScore;
    }
  }

  return {
    score100,
    stars,
    accuracyPct,
    solvedCount,
    totalCount,
    totalHintsUsed,
    totalMistakes,
    currentStreak: requiredStreak !== null ? streakSnapshot.currentStreak : 0,
    bestStreak: requiredStreak !== null ? streakSnapshot.bestStreak : 0,
    requiredStreak,
    passedGate,
    gateReasonKey,
    gateDetailValue,
    gateRequiredValue,
  };
}
