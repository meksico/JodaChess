import { Chess, type Square } from 'chess.js';
import type {
  CurriculumExerciseAttempt,
  Lang,
  ModuleSpec,
  PuzzleExerciseSpec,
  StarRubric,
} from '../shared/types';
import type { ArrowHint, SquareCoord } from './chessTypes';
import { validateAndApplyMove } from './tacticalFacts';

/** Mirrors backend/src/jodachess/domain/progression_gate.py thresholds (REQ-CURR-003). */
export const DEFAULT_SLOW_SOLVE_MS = 45_000;
export const SLOW_TIME_LIMIT_RATIO = 0.85;
export const GUIDED_MAX_HINTS_PER_PUZZLE = 1;
export const MISTAKE_VAULT_GRADUATION_STREAK = 2;
export const DIAGNOSTIC_DEFAULT_MIN_ACCURACY_PCT = 80;
export const DIAGNOSTIC_DEFAULT_TIME_LIMIT_SEC = 900;

export type PuzzleItemStatus = 'active' | 'solved' | 'failed' | 'timed_out';
export type PuzzleSessionStatus = 'running' | 'completed';

export interface PuzzlePlayedMove {
  from: SquareCoord;
  to: SquareCoord;
  san: string;
  uci: string;
}

export interface PuzzleItemState {
  exercise: PuzzleExerciseSpec;
  currentFen: string;
  plyIndex: number;
  status: PuzzleItemStatus;
  mistakesCount: number;
  hintsUsed: number;
  hintRevealed: boolean;
  solutionRevealed: boolean;
  flaggedForVault: boolean;
  blundered: boolean;
  timedOut: boolean;
  solveTimeMs: number;
  lastMove: PuzzlePlayedMove | null;
  lastOpponentReply: PuzzlePlayedMove | null;
  lastWrongMoveSan: string | null;
  moveHistory: string[];
  matchedAltMove: boolean;
}

export interface PuzzleSessionState {
  moduleId: string;
  isDiagnosticMix: boolean;
  hintsAllowedPerPuzzle: number;
  moduleTimeLimitSec: number | null;
  items: PuzzleItemState[];
  currentIndex: number;
  sessionStatus: PuzzleSessionStatus;
  moduleTimedOut: boolean;
  totalElapsedSec: number;
}

export type PuzzleMoveOutcomeKind =
  | 'illegal'
  | 'correct_step'
  | 'solved'
  | 'wrong_retry'
  | 'wrong_failed';

export interface PuzzleMoveOutcome {
  kind: PuzzleMoveOutcomeKind;
  state: PuzzleSessionState;
  playerMoveSan: string | null;
  opponentReplySan: string | null;
  isCapture: boolean;
}

export type LocalGateReasonKey =
  | 'passed'
  | 'hints_exceeded'
  | 'time_exceeded'
  | 'accuracy_below_min'
  | 'score_below_min';

export interface PuzzleSessionSummary {
  score100: number;
  stars: number;
  accuracyPct: number;
  firstTryAccuracyPct: number;
  solvedCount: number;
  firstTryCount: number;
  totalCount: number;
  totalHintsUsed: number;
  totalMistakes: number;
  avgSolveTimeMs: number;
  vaultFlaggedIds: string[];
  remedialModuleIds: string[];
  passedGate: boolean;
  gateReset: boolean;
  gateReasonKey: LocalGateReasonKey;
  gateDetailValue?: number;
  gateRequiredValue?: number;
  attempts: CurriculumExerciseAttempt[];
}

const THEME_TAG_LABELS: Readonly<Record<string, { en: string; uk: string }>> = {
  advantage: { en: 'Winning Advantage', uk: 'Виграшна перевага' },
  attraction: { en: 'Attraction / Decoy', uk: 'Заманювання' },
  backRankMate: { en: 'Back-Rank Mate', uk: 'Мат по останній горизонталі' },
  capturingDefender: { en: 'Remove the Defender', uk: 'Усунення захисника' },
  clearance: { en: 'Clearance', uk: 'Звільнення лінії/поля' },
  defense: { en: 'Active Defense', uk: 'Активний захист' },
  defensiveMove: { en: 'Defensive Move', uk: 'Захисний хід' },
  deflection: { en: 'Deflection', uk: 'Відволікання' },
  discoveredAttack: { en: 'Discovered Attack', uk: 'Відкритий напад' },
  doubleCheck: { en: 'Double Check', uk: 'Подвійний шах' },
  fork: { en: 'Double Attack / Fork', uk: 'Подвійний удар / Вилка' },
  hangingPiece: { en: 'Hanging Piece', uk: 'Незахищена фігура' },
  interference: { en: 'Interference', uk: 'Перекриття' },
  intermezzo: { en: 'In-Between Move', uk: 'Проміжний хід' },
  mateIn1: { en: 'Mate in 1', uk: 'Мат в 1 хід' },
  mateIn2: { en: 'Mate in 2', uk: 'Мат у 2 ходи' },
  pin: { en: 'Pin', uk: 'Зв’язка' },
  promotion: { en: 'Pawn Promotion', uk: 'Проведення пішака' },
  skewer: { en: 'Skewer', uk: 'Лінійний удар' },
  step1Mix: { en: 'Step 1 Mix', uk: 'Мікс Кроку 1' },
  step2Mix: { en: 'Step 2 Mix', uk: 'Мікс Кроку 2' },
  step3aMix: { en: 'Step 3A Mix', uk: 'Мікс Кроку 3A' },
  step3bGate: { en: 'Phase 2 Gate Mix', uk: 'Фінальний мікс Етапу 2' },
  trappedPiece: { en: 'Trapped Piece', uk: 'Пастка для фігури' },
  ruleOfSquare: { en: 'Rule of the Square', uk: 'Правило квадрата' },
  passedPawn: { en: 'Passed Pawn', uk: 'Прохідний пішак' },
  outsidePasser: { en: 'Outside Passer', uk: 'Віддалений прохідний' },
  stalemate: { en: 'Stalemate Trick', uk: 'Патова ідея' },
  opposition: { en: 'Opposition', uk: 'Опозиція' },
  defensiveOpposition: { en: 'Defensive Opposition', uk: 'Захисна опозиція' },
  keySquares: { en: 'Key Squares', uk: 'Ключові поля' },
  kingAndPawnWin: { en: 'K+P Win', uk: 'Виграш у К+П' },
  kingAndPawnDraw: { en: 'K+P Draw Hold', uk: 'Нічия у К+П' },
  rookPawn: { en: 'Rook Pawn', uk: 'Крайній пішак' },
  tarraschRule: { en: "Tarrasch's Rule", uk: 'Правило Тарраша' },
  lucena: { en: 'Lucena Bridge', uk: 'Місток Лусени' },
  philidor: { en: 'Philidor Defense', uk: 'Позиція Філідора' },
  wrongColoredBishop: { en: 'Wrong-Colored Bishop', uk: 'Слон «не того» кольору' },
  simplification: { en: 'Simplification', uk: 'Спрощення' },
  kingCentralization: { en: 'King Centralization', uk: 'Централізація короля' },
  pawnMajority: { en: 'Pawn Majority', uk: 'Пішакова більшість' },
  bishopVsKnight: { en: 'Bishop vs Knight', uk: 'Слон проти коня' },
  rookActivity: { en: 'Rook Activity', uk: 'Активність тури' },
};

export function formatThemeTag(tag: string, lang: Lang): string {
  const mapped = THEME_TAG_LABELS[tag];
  if (mapped) {
    return mapped[lang];
  }
  const spaced = tag
    .replace(/([a-z])([A-Z])/g, '$1 $2')
    .replace(/[_-]+/g, ' ')
    .trim();
  if (!spaced) {
    return tag;
  }
  return spaced.charAt(0).toUpperCase() + spaced.slice(1);
}

export function isDiagnosticPuzzleMode(
  module: Pick<ModuleSpec, 'isDiagnosticMix' | 'primaryMode'>,
): boolean {
  return module.isDiagnosticMix || module.primaryMode === 'PUZZLE_DIAGNOSTIC';
}

export function createPuzzleItemState(exercise: PuzzleExerciseSpec): PuzzleItemState {
  return {
    exercise,
    currentFen: exercise.fen,
    plyIndex: 0,
    status: 'active',
    mistakesCount: 0,
    hintsUsed: 0,
    hintRevealed: false,
    solutionRevealed: false,
    flaggedForVault: false,
    blundered: false,
    timedOut: false,
    solveTimeMs: 0,
    lastMove: null,
    lastOpponentReply: null,
    lastWrongMoveSan: null,
    moveHistory: [],
    matchedAltMove: false,
  };
}

export function createPuzzleSession(
  module: ModuleSpec,
  exercises: readonly PuzzleExerciseSpec[],
): PuzzleSessionState {
  const diagnostic = isDiagnosticPuzzleMode(module);
  const hintsAllowedPerPuzzle =
    diagnostic || !module.hintsEnabled
      ? 0
      : Math.min(
          GUIDED_MAX_HINTS_PER_PUZZLE,
          module.exitGate.maxHintsAllowed ?? GUIDED_MAX_HINTS_PER_PUZZLE,
        );
  const items = exercises.map((ex) => createPuzzleItemState(ex));

  return {
    moduleId: module.moduleId,
    isDiagnosticMix: diagnostic,
    hintsAllowedPerPuzzle,
    moduleTimeLimitSec: module.exitGate.timeLimitSec ?? null,
    items,
    currentIndex: 0,
    sessionStatus: items.length > 0 ? 'running' : 'completed',
    moduleTimedOut: false,
    totalElapsedSec: 0,
  };
}

export function getActivePuzzleItem(state: PuzzleSessionState): PuzzleItemState | null {
  return state.items[state.currentIndex] ?? null;
}

export function getPuzzleLegalTargets(fen: string, fromSquare: SquareCoord): SquareCoord[] {
  try {
    const chess = new Chess(fen);
    const moves = chess.moves({ square: fromSquare as Square, verbose: true });
    const uniqueTargets = new Set<SquareCoord>();
    for (const mv of moves) {
      uniqueTargets.add(mv.to);
    }
    return Array.from(uniqueTargets);
  } catch {
    return [];
  }
}

export function isPuzzleHintAvailable(state: PuzzleSessionState): boolean {
  if (state.isDiagnosticMix || state.hintsAllowedPerPuzzle <= 0) {
    return false;
  }
  const active = getActivePuzzleItem(state);
  if (!active || active.status !== 'active') {
    return false;
  }
  return active.hintsUsed < state.hintsAllowedPerPuzzle;
}

export function isSlowPuzzleSolve(
  solveTimeMs: number,
  timedOut: boolean,
  timeLimitSec?: number | null,
): boolean {
  if (timedOut) {
    return true;
  }
  if (timeLimitSec !== null && timeLimitSec !== undefined && timeLimitSec > 0) {
    const thresholdMs = Math.floor(timeLimitSec * 1000 * SLOW_TIME_LIMIT_RATIO);
    return solveTimeMs >= thresholdMs;
  }
  return solveTimeMs >= DEFAULT_SLOW_SOLVE_MS;
}

export function willFlagForMistakeVault(item: PuzzleItemState): boolean {
  const missed =
    item.status !== 'solved' ||
    item.mistakesCount > 0 ||
    item.blundered ||
    item.timedOut;
  const slow = isSlowPuzzleSolve(item.solveTimeMs, item.timedOut, item.exercise.timeLimitSec);
  return missed || slow || item.flaggedForVault;
}

export function buildPuzzleHintArrow(item: PuzzleItemState): ArrowHint | null {
  if (!item.hintRevealed && !item.solutionRevealed) {
    return null;
  }
  const expectedUci = item.exercise.solutionTree.uciMoves[item.plyIndex];
  if (!expectedUci || expectedUci.length < 4) {
    return null;
  }
  return {
    from: expectedUci.slice(0, 2),
    to: expectedUci.slice(2, 4),
    color: item.solutionRevealed ? 'amber' : 'green',
  };
}

function resolveMoveUci(
  fen: string,
  from: SquareCoord,
  to: SquareCoord,
  expectedUci: string | undefined,
  altMoves: readonly string[],
  explicitPromotion?: 'q' | 'r' | 'b' | 'n',
): string | null {
  try {
    const chess = new Chess(fen);
    const matchingMoves = chess
      .moves({ square: from as Square, verbose: true })
      .filter((mv) => mv.to === to);
    if (matchingMoves.length === 0) {
      return null;
    }

    const promoMoves = matchingMoves.filter((mv) => Boolean(mv.promotion));
    if (promoMoves.length === 0) {
      return `${from}${to}`.toLowerCase();
    }

    if (explicitPromotion) {
      const explicitUci = `${from}${to}${explicitPromotion}`.toLowerCase();
      return promoMoves.some((mv) => mv.promotion === explicitPromotion) ? explicitUci : null;
    }

    // Check if the expected solution or an alt move specifies a specific promotion piece
    const candidateBase = `${from}${to}`.toLowerCase();
    const expectedNorm = expectedUci?.toLowerCase() ?? '';
    if (expectedNorm.length === 5 && expectedNorm.startsWith(candidateBase)) {
      const targetPromo = expectedNorm[4];
      if (promoMoves.some((mv) => mv.promotion === targetPromo)) {
        return expectedNorm;
      }
    }
    for (const alt of altMoves) {
      const altNorm = alt.toLowerCase();
      if (altNorm.length === 5 && altNorm.startsWith(candidateBase)) {
        const targetPromo = altNorm[4];
        if (promoMoves.some((mv) => mv.promotion === targetPromo)) {
          return altNorm;
        }
      }
    }

    // Default to queen promotion when tapping pawn -> promotion square
    return `${candidateBase}q`;
  } catch {
    return null;
  }
}

function updateItemAt(
  state: PuzzleSessionState,
  index: number,
  nextItem: PuzzleItemState,
): PuzzleSessionState {
  const nextItems = state.items.map((item, idx) => (idx === index ? nextItem : item));
  return {
    ...state,
    items: nextItems,
  };
}

export function submitPuzzleMove(
  state: PuzzleSessionState,
  from: SquareCoord,
  to: SquareCoord,
  solveTimeMs: number,
  promotion?: 'q' | 'r' | 'b' | 'n',
): PuzzleMoveOutcome {
  const item = getActivePuzzleItem(state);
  if (!item || state.sessionStatus !== 'running' || item.status !== 'active') {
    return {
      kind: 'illegal',
      state,
      playerMoveSan: null,
      opponentReplySan: null,
      isCapture: false,
    };
  }

  const uciLine = item.exercise.solutionTree.uciMoves.map((m) => m.trim().toLowerCase());
  const altFirstMoves = item.exercise.solutionTree.altWinningMoves.map((m) =>
    m.trim().toLowerCase(),
  );
  const expectedUci = uciLine[item.plyIndex];

  const candidateUci = resolveMoveUci(
    item.currentFen,
    from,
    to,
    expectedUci,
    item.plyIndex === 0 ? altFirstMoves : [],
    promotion,
  );
  if (!candidateUci) {
    return {
      kind: 'illegal',
      state,
      playerMoveSan: null,
      opponentReplySan: null,
      isCapture: false,
    };
  }

  const appliedPlayer = validateAndApplyMove(item.currentFen, candidateUci);
  if (!appliedPlayer) {
    return {
      kind: 'illegal',
      state,
      playerMoveSan: null,
      opponentReplySan: null,
      isCapture: false,
    };
  }

  const normalizedMove = appliedPlayer.moveUci.toLowerCase();
  const isCapture = appliedPlayer.captured !== null;
  const clampedSolveMs = Math.max(100, Math.round(solveTimeMs));

  const matchedPrimary = expectedUci !== undefined && normalizedMove === expectedUci;
  const matchedAlt =
    !matchedPrimary && item.plyIndex === 0 && altFirstMoves.includes(normalizedMove);

  if (!matchedPrimary && !matchedAlt) {
    const nextMistakes = item.mistakesCount + 1;
    if (state.isDiagnosticMix) {
      // Unlabeled Mix Diagnostic enforces strict 1-try accuracy (REQ-CURR-002 / progression_gate.py)
      const failedItem: PuzzleItemState = {
        ...item,
        status: 'failed',
        mistakesCount: nextMistakes,
        blundered: true,
        solutionRevealed: true,
        solveTimeMs: clampedSolveMs,
        lastWrongMoveSan: appliedPlayer.moveSan,
      };
      return {
        kind: 'wrong_failed',
        state: updateItemAt(state, state.currentIndex, failedItem),
        playerMoveSan: appliedPlayer.moveSan,
        opponentReplySan: null,
        isCapture,
      };
    }

    const retryItem: PuzzleItemState = {
      ...item,
      mistakesCount: nextMistakes,
      blundered: item.blundered || nextMistakes >= 2,
      lastWrongMoveSan: appliedPlayer.moveSan,
    };
    return {
      kind: 'wrong_retry',
      state: updateItemAt(state, state.currentIndex, retryItem),
      playerMoveSan: appliedPlayer.moveSan,
      opponentReplySan: null,
      isCapture,
    };
  }

  const playedPlayerMove: PuzzlePlayedMove = {
    from: appliedPlayer.from,
    to: appliedPlayer.to,
    san: appliedPlayer.moveSan,
    uci: normalizedMove,
  };
  const nextHistory = [...item.moveHistory, appliedPlayer.moveSan];

  // Alt winning first move or final ply solves the puzzle immediately
  if (matchedAlt || item.plyIndex + 1 >= uciLine.length) {
    const solvedItem: PuzzleItemState = {
      ...item,
      currentFen: appliedPlayer.afterFen,
      plyIndex: matchedAlt ? uciLine.length : item.plyIndex + 1,
      status: 'solved',
      solveTimeMs: clampedSolveMs,
      lastMove: playedPlayerMove,
      lastOpponentReply: null,
      lastWrongMoveSan: null,
      moveHistory: nextHistory,
      matchedAltMove: matchedAlt,
    };
    return {
      kind: 'solved',
      state: updateItemAt(state, state.currentIndex, solvedItem),
      playerMoveSan: appliedPlayer.moveSan,
      opponentReplySan: null,
      isCapture,
    };
  }

  // Multi-ply tree: auto-play forced opponent reply at plyIndex + 1
  const opponentUci = uciLine[item.plyIndex + 1];
  const appliedReply = opponentUci
    ? validateAndApplyMove(appliedPlayer.afterFen, opponentUci)
    : null;

  if (!appliedReply) {
    const solvedItem: PuzzleItemState = {
      ...item,
      currentFen: appliedPlayer.afterFen,
      plyIndex: uciLine.length,
      status: 'solved',
      solveTimeMs: clampedSolveMs,
      lastMove: playedPlayerMove,
      lastOpponentReply: null,
      lastWrongMoveSan: null,
      moveHistory: nextHistory,
    };
    return {
      kind: 'solved',
      state: updateItemAt(state, state.currentIndex, solvedItem),
      playerMoveSan: appliedPlayer.moveSan,
      opponentReplySan: null,
      isCapture,
    };
  }

  const replyMove: PuzzlePlayedMove = {
    from: appliedReply.from,
    to: appliedReply.to,
    san: appliedReply.moveSan,
    uci: appliedReply.moveUci.toLowerCase(),
  };
  const historyWithReply = [...nextHistory, appliedReply.moveSan];
  const nextPlyIndex = item.plyIndex + 2;
  const lineFinished = nextPlyIndex >= uciLine.length;

  const updatedItem: PuzzleItemState = {
    ...item,
    currentFen: appliedReply.afterFen,
    plyIndex: nextPlyIndex,
    status: lineFinished ? 'solved' : 'active',
    solveTimeMs: lineFinished ? clampedSolveMs : item.solveTimeMs,
    lastMove: replyMove,
    lastOpponentReply: replyMove,
    lastWrongMoveSan: null,
    moveHistory: historyWithReply,
  };

  return {
    kind: lineFinished ? 'solved' : 'correct_step',
    state: updateItemAt(state, state.currentIndex, updatedItem),
    playerMoveSan: appliedPlayer.moveSan,
    opponentReplySan: appliedReply.moveSan,
    isCapture,
  };
}

export function requestPuzzleHint(state: PuzzleSessionState): {
  state: PuzzleSessionState;
  arrow: ArrowHint | null;
  applied: boolean;
} {
  if (!isPuzzleHintAvailable(state)) {
    return { state, arrow: null, applied: false };
  }
  const active = getActivePuzzleItem(state);
  if (!active) {
    return { state, arrow: null, applied: false };
  }

  const updatedItem: PuzzleItemState = {
    ...active,
    hintsUsed: active.hintsUsed + 1,
    hintRevealed: true,
  };
  return {
    state: updateItemAt(state, state.currentIndex, updatedItem),
    arrow: buildPuzzleHintArrow(updatedItem),
    applied: true,
  };
}

export function revealSolutionAndSkipPuzzle(
  state: PuzzleSessionState,
  solveTimeMs: number,
): PuzzleSessionState {
  const active = getActivePuzzleItem(state);
  if (!active || active.status !== 'active' || state.sessionStatus !== 'running') {
    return state;
  }
  const updatedItem: PuzzleItemState = {
    ...active,
    status: 'failed',
    mistakesCount: Math.max(1, active.mistakesCount),
    blundered: true,
    solutionRevealed: true,
    solveTimeMs: Math.max(100, Math.round(solveTimeMs)),
  };
  return updateItemAt(state, state.currentIndex, updatedItem);
}

export function toggleVaultFlag(state: PuzzleSessionState, index?: number): PuzzleSessionState {
  const targetIdx = index ?? state.currentIndex;
  const target = state.items[targetIdx];
  if (!target) {
    return state;
  }
  const updatedItem: PuzzleItemState = {
    ...target,
    flaggedForVault: !target.flaggedForVault,
  };
  return updateItemAt(state, targetIdx, updatedItem);
}

export function applyPuzzleItemTimeout(
  state: PuzzleSessionState,
  solveTimeMs: number,
): PuzzleSessionState {
  const active = getActivePuzzleItem(state);
  if (!active || active.status !== 'active' || state.sessionStatus !== 'running') {
    return state;
  }
  const updatedItem: PuzzleItemState = {
    ...active,
    status: 'timed_out',
    timedOut: true,
    solutionRevealed: true,
    solveTimeMs: Math.max(100, Math.round(solveTimeMs)),
  };
  return updateItemAt(state, state.currentIndex, updatedItem);
}

export function applyModuleTimeout(
  state: PuzzleSessionState,
  currentItemSolveTimeMs: number,
  totalElapsedSec: number,
): PuzzleSessionState {
  if (state.sessionStatus === 'completed') {
    return state;
  }
  const nextItems = state.items.map((item, idx) => {
    if (item.status !== 'active') {
      return item;
    }
    return {
      ...item,
      status: 'timed_out' as const,
      timedOut: true,
      solutionRevealed: idx === state.currentIndex,
      solveTimeMs:
        idx === state.currentIndex ? Math.max(100, Math.round(currentItemSolveTimeMs)) : 0,
    };
  });
  return {
    ...state,
    items: nextItems,
    sessionStatus: 'completed',
    moduleTimedOut: true,
    totalElapsedSec: Math.max(0, Math.round(totalElapsedSec)),
  };
}

export function advanceToNextPuzzle(
  state: PuzzleSessionState,
  totalElapsedSec = state.totalElapsedSec,
): PuzzleSessionState {
  if (state.sessionStatus === 'completed') {
    return state;
  }
  const nextIndex = state.currentIndex + 1;
  if (nextIndex >= state.items.length) {
    return {
      ...state,
      sessionStatus: 'completed',
      totalElapsedSec: Math.max(0, Math.round(totalElapsedSec)),
    };
  }
  return {
    ...state,
    currentIndex: nextIndex,
    totalElapsedSec: Math.max(0, Math.round(totalElapsedSec)),
  };
}

export function computePuzzleItemScore(item: PuzzleItemState): number {
  if (item.status !== 'solved' || item.timedOut) {
    return 0;
  }
  let raw = 100;
  raw -= 15 * item.mistakesCount;
  raw -= 10 * item.hintsUsed;
  if (item.blundered) {
    raw -= 10;
  }
  return Math.max(35, Math.min(100, raw));
}

export function computePuzzleStars(score100: number, rubric: StarRubric): number {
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

export function buildPuzzleAttemptPayload(item: PuzzleItemState): CurriculumExerciseAttempt {
  return {
    exerciseId: item.exercise.exerciseId,
    solved: item.status === 'solved' && !item.timedOut,
    mistakesCount: item.mistakesCount,
    hintsUsed: item.hintsUsed,
    solveTimeMs: Math.max(100, Math.round(item.solveTimeMs)),
    timedOut: item.timedOut,
    blundered: item.blundered,
    flaggedForVault: item.flaggedForVault,
  };
}

export function summarizePuzzleSession(
  state: PuzzleSessionState,
  module: ModuleSpec,
  durationSec: number,
): PuzzleSessionSummary {
  const totalCount = state.items.length;
  const solvedCount = state.items.filter(
    (item) => item.status === 'solved' && !item.timedOut,
  ).length;
  const firstTryCount = state.items.filter(
    (item) => item.status === 'solved' && !item.timedOut && item.mistakesCount === 0,
  ).length;

  const accuracyPct =
    totalCount > 0 ? Math.round((10000 * solvedCount) / totalCount) / 100 : 0;
  const firstTryAccuracyPct =
    totalCount > 0 ? Math.round((10000 * firstTryCount) / totalCount) / 100 : 0;

  const totalHintsUsed = state.items.reduce((sum, item) => sum + item.hintsUsed, 0);
  const totalMistakes = state.items.reduce((sum, item) => sum + item.mistakesCount, 0);
  const totalSolveMs = state.items.reduce((sum, item) => sum + item.solveTimeMs, 0);
  const avgSolveTimeMs = totalCount > 0 ? Math.round(totalSolveMs / totalCount) : 0;

  const itemScores = state.items.map((item) => computePuzzleItemScore(item));
  const score100 =
    totalCount > 0
      ? Math.max(
          0,
          Math.min(100, Math.round(itemScores.reduce((acc, s) => acc + s, 0) / totalCount)),
        )
      : 0;
  const stars = computePuzzleStars(score100, module.exitGate.starRubric);

  const vaultFlaggedIds = state.items
    .filter((item) => willFlagForMistakeVault(item))
    .map((item) => item.exercise.exerciseId);

  const remedialModuleIds: string[] = [];
  const seenRemedial = new Set<string>();
  for (const item of state.items) {
    if (item.status === 'solved' && !item.timedOut && item.mistakesCount === 0) {
      continue;
    }
    const rem = item.exercise.solutionTree.remedialModuleId;
    if (rem && !seenRemedial.has(rem)) {
      seenRemedial.add(rem);
      remedialModuleIds.push(rem);
    }
  }

  const gate = module.exitGate;
  const maxHints =
    gate.maxHintsAllowed ?? (module.isDiagnosticMix ? 0 : null);

  let passedGate = true;
  let gateReasonKey: LocalGateReasonKey = 'passed';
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
    (state.moduleTimedOut || durationSec > gate.timeLimitSec)
  ) {
    passedGate = false;
    gateReasonKey = 'time_exceeded';
    gateDetailValue = durationSec;
    gateRequiredValue = gate.timeLimitSec;
  } else if (gate.ruleType === 'diagnostic_accuracy') {
    const minAcc = gate.minAccuracyPct ?? DIAGNOSTIC_DEFAULT_MIN_ACCURACY_PCT;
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
    firstTryAccuracyPct,
    solvedCount,
    firstTryCount,
    totalCount,
    totalHintsUsed,
    totalMistakes,
    avgSolveTimeMs,
    vaultFlaggedIds,
    remedialModuleIds,
    passedGate,
    gateReset: !passedGate,
    gateReasonKey,
    gateDetailValue,
    gateRequiredValue,
    attempts: state.items.map(buildPuzzleAttemptPayload),
  };
}
