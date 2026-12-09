import { Chess, type Square } from 'chess.js';
import type {
  CurriculumExerciseAttempt,
  CurriculumExerciseItem,
  CurriculumSessionCreateRequest,
  ExamExerciseSpec,
  ExamSessionAnswer,
  ExamSessionResponse,
  ExamSessionStatus,
  ExamSessionUpsertRequest,
  Lang,
  ModuleSpec,
  ModuleWithProgress,
  StarRubric,
  UserExamSession,
  UserModuleProgress,
  YusupovColorTier,
} from '../shared/types';
import { isExamExercise } from '../shared/types';
import type { ArrowHint, SquareCoord } from './chessTypes';

/** Mirrors backend/src/jodachess/domain/progression_gate.py Phase 6 constants (REQ-YUS-001/003). */
export const YUSUPOV_EXAM_MAX_POINTS = 24;
export const YUSUPOV_DEFAULT_PASS_POINTS = 17;
export const YUSUPOV_DEFAULT_PARTIAL_MIN_POINTS = 13;
export const YUSUPOV_DEFAULT_COOLDOWN_DAYS = 21;
export const YUSUPOV_GRAND_GRAD_MODULE_ID = 'yu_6_3_18';
export const YUSUPOV_GRAND_GRAD_PASS_POINTS = 18;
export const YUSUPOV_GRAND_GRAD_PARTIAL_MIN_POINTS = 14;
export const YUSUPOV_GRAND_GRAD_COOLDOWN_DAYS = 30;
export const YUSUPOV_ANNOTATED_GAMES_REQUIRED = 10;
export const YUSUPOV_DEFAULT_TIME_LIMIT_SEC = 3600;
export const YUSUPOV_TOTAL_PHASE6_MODULES = 54;
export const YUSUPOV_MODULES_PER_BOOK = 6;
export const YUSUPOV_MODULES_PER_TIER = 18;
export const YUSUPOV_GRADUATION_BADGE_ID = 'ACH-PH-08';

export type ExamItemStatus = 'unanswered' | 'in_progress' | 'answered';
export type ExamRunStatus = 'running' | 'submitted';
export type ExamOutcomeBand = 'passed' | 'passed_pending_rapid' | 'cooldown' | 'reset';

export interface YusupovExamConfig {
  isGrandGraduation: boolean;
  isSynthesisExam: boolean;
  totalLimitSec: number;
  passPoints: number;
  partialMinPoints: number;
  cooldownDays: number;
  resetBlockModuleIds: string[];
  itemCount: number;
  itemMaxPoints: 1 | 2;
}

export interface YusupovBookInfo {
  colorTier: YusupovColorTier;
  tierIndex: number; // 1 = Orange, 2 = Blue, 3 = Green
  bookNumber: number; // 1..9
  chapterIndexInBook: number; // 1..6
  isSynthesisExam: boolean; // 6th module of every book
  isGrandGraduation: boolean; // YU-6.3.18
}

export interface ExamPlayedMove {
  from: SquareCoord;
  to: SquareCoord;
  san: string;
  uci: string;
}

export interface ExamItemState {
  exercise: ExamExerciseSpec;
  currentFen: string;
  submittedUciMoves: string[];
  status: ExamItemStatus;
  timeSpentSec: number;
  submittedAt: string;
  lastMove: ExamPlayedMove | null;
}

export interface ExamRunState {
  moduleId: string;
  items: ExamItemState[];
  currentIndex: number;
  totalLimitSec: number;
  remainingSec: number;
  runStatus: ExamRunStatus;
  timedOut: boolean;
  resumedFromServer: boolean;
  lastSavedAt: string | null;
}

export interface ExamMoveOutcome {
  kind: 'illegal' | 'continue_line' | 'answered';
  state: ExamRunState;
  playerMoveSan: string | null;
  opponentReplySan: string | null;
  isCapture: boolean;
}

export interface ExamBreakdownItem {
  slot: number;
  exerciseId: string;
  ratingBand: number;
  pointsEarned: number;
  maxPoints: 1 | 2;
  submittedUciMoves: string[];
  solutionUciMoves: string[];
  matchedPartialNote: { en: string; uk: string } | null;
  remedialModuleId: string | null;
  timeSpentSec: number;
  answered: boolean;
}

export interface ExamLocalSummary {
  pointsEarned: number;
  pointsMax: number;
  score100: number;
  stars: number;
  accuracyPct: number;
  answeredCount: number;
  totalCount: number;
  fullCreditCount: number;
  partialCreditCount: number;
  zeroCreditCount: number;
  outcomeBand: ExamOutcomeBand;
  passedGate: boolean;
  passPoints: number;
  partialMinPoints: number;
  cooldownDays: number;
  isGrandGraduation: boolean;
  annotatedRapidGamesCount: number;
  annotatedRapidGamesRequired: number;
  resetBlockModuleIds: string[];
  remedialModuleIds: string[];
  breakdown: ExamBreakdownItem[];
}

export interface YusupovColorTierGroup {
  colorTier: YusupovColorTier;
  tierCode: '6.1' | '6.2' | '6.3';
  bookRange: readonly [number, number];
  eloBand: readonly [number, number];
  items: ModuleWithProgress[];
  masteredCount: number;
  cooldownCount: number;
  earnedStars: number;
  maxStars: number;
  books: Array<{
    bookNumber: number;
    items: ModuleWithProgress[];
    masteredCount: number;
    synthesisModule: ModuleWithProgress | null;
  }>;
}

export function requiresLessonExamArena(
  module: ModuleSpec,
  exercises: readonly CurriculumExerciseItem[],
): boolean {
  if (module.phaseId !== 'phase_6') {
    return false;
  }
  if (module.primaryMode !== 'LESSON_EXAM' && module.exitGate.ruleType !== 'exam_points') {
    return false;
  }
  return exercises.some(isExamExercise);
}

export function getYusupovExamConfig(
  module: ModuleSpec,
  exercisesCount?: number,
): YusupovExamConfig {
  const isGrandGraduation = module.moduleId === YUSUPOV_GRAND_GRAD_MODULE_ID;
  const itemCount = exercisesCount && exercisesCount > 0 ? exercisesCount : module.sessionDrawCount;
  const isSynthesisExam = itemCount >= YUSUPOV_EXAM_MAX_POINTS;
  const itemMaxPoints: 1 | 2 = isSynthesisExam ? 1 : 2;
  const totalLimitSec = module.exitGate.timeLimitSec ?? YUSUPOV_DEFAULT_TIME_LIMIT_SEC;
  const passPoints =
    module.exitGate.minExamPoints ??
    (isGrandGraduation ? YUSUPOV_GRAND_GRAD_PASS_POINTS : YUSUPOV_DEFAULT_PASS_POINTS);
  const partialMinPoints =
    module.exitGate.partialMinExamPoints ??
    (isGrandGraduation
      ? YUSUPOV_GRAND_GRAD_PARTIAL_MIN_POINTS
      : YUSUPOV_DEFAULT_PARTIAL_MIN_POINTS);
  const cooldownDays =
    module.exitGate.cooldownDaysOnPartial ??
    (isGrandGraduation ? YUSUPOV_GRAND_GRAD_COOLDOWN_DAYS : YUSUPOV_DEFAULT_COOLDOWN_DAYS);
  const resetBlockModuleIds =
    module.exitGate.resetBlockModuleIds && module.exitGate.resetBlockModuleIds.length > 0
      ? [...module.exitGate.resetBlockModuleIds]
      : [module.moduleId];

  return {
    isGrandGraduation,
    isSynthesisExam,
    totalLimitSec,
    passPoints,
    partialMinPoints,
    cooldownDays,
    resetBlockModuleIds,
    itemCount,
    itemMaxPoints,
  };
}

export function getYusupovBookInfo(module: ModuleSpec): YusupovBookInfo {
  const colorTier: YusupovColorTier =
    module.subTier === 'Orange' || module.subTier === 'Blue' || module.subTier === 'Green'
      ? module.subTier
      : module.tierCode === '6.2'
        ? 'Blue'
        : module.tierCode === '6.3'
          ? 'Green'
          : 'Orange';
  const tierIndex = colorTier === 'Orange' ? 1 : colorTier === 'Blue' ? 2 : 3;

  // Parse YU-6.<tier>.<idx> (1..18 within each color tier)
  const match = /^yu_6_(\d+)_(\d+)$/i.exec(module.moduleId);
  const indexInTier = match ? Math.max(1, Number.parseInt(match[2], 10)) : Math.max(1, module.order);
  const bookInTier = Math.floor((indexInTier - 1) / YUSUPOV_MODULES_PER_BOOK); // 0..2
  const bookNumber = Math.min(9, Math.max(1, (tierIndex - 1) * 3 + bookInTier + 1));
  const chapterIndexInBook = ((indexInTier - 1) % YUSUPOV_MODULES_PER_BOOK) + 1;
  const isSynthesisExam = chapterIndexInBook === YUSUPOV_MODULES_PER_BOOK;
  const isGrandGraduation = module.moduleId === YUSUPOV_GRAND_GRAD_MODULE_ID;

  return {
    colorTier,
    tierIndex,
    bookNumber,
    chapterIndexInBook,
    isSynthesisExam,
    isGrandGraduation,
  };
}

export function groupPhase6ByColorTier(
  modules: readonly ModuleWithProgress[],
): YusupovColorTierGroup[] {
  const specs: ReadonlyArray<{
    colorTier: YusupovColorTier;
    tierCode: '6.1' | '6.2' | '6.3';
    bookRange: readonly [number, number];
    eloBand: readonly [number, number];
  }> = [
    { colorTier: 'Orange', tierCode: '6.1', bookRange: [1, 3], eloBand: [1500, 1700] },
    { colorTier: 'Blue', tierCode: '6.2', bookRange: [4, 6], eloBand: [1800, 1950] },
    { colorTier: 'Green', tierCode: '6.3', bookRange: [7, 9], eloBand: [2000, 2200] },
  ];

  return specs
    .map((spec) => {
      const items = modules.filter((entry) => {
        const info = getYusupovBookInfo(entry.module);
        return info.colorTier === spec.colorTier;
      });
      const booksMap = new Map<number, ModuleWithProgress[]>();
      for (const entry of items) {
        const { bookNumber } = getYusupovBookInfo(entry.module);
        const list = booksMap.get(bookNumber);
        if (list) {
          list.push(entry);
        } else {
          booksMap.set(bookNumber, [entry]);
        }
      }
      const books = Array.from(booksMap.entries())
        .sort(([a], [b]) => a - b)
        .map(([bookNumber, bookItems]) => ({
          bookNumber,
          items: bookItems,
          masteredCount: bookItems.filter((item) => item.progress.status === 'mastered').length,
          synthesisModule:
            bookItems.find((item) => getYusupovBookInfo(item.module).isSynthesisExam) ?? null,
        }));

      return {
        colorTier: spec.colorTier,
        tierCode: spec.tierCode,
        bookRange: spec.bookRange,
        eloBand: spec.eloBand,
        items,
        masteredCount: items.filter((item) => item.progress.status === 'mastered').length,
        cooldownCount: items.filter((item) => item.progress.status === 'cooldown').length,
        earnedStars: items.reduce((sum, item) => sum + item.progress.stars, 0),
        maxStars: items.length * 3,
        books,
      };
    })
    .filter((group) => group.items.length > 0);
}

export function formatExamClock(totalSeconds: number): string {
  const clamped = Math.max(0, Math.floor(totalSeconds));
  const hours = Math.floor(clamped / 3600);
  const mins = Math.floor((clamped % 3600) / 60);
  const secs = clamped % 60;
  return `${String(hours).padStart(2, '0')}:${String(mins).padStart(2, '0')}:${String(secs).padStart(2, '0')}`;
}

export function formatCooldownCountdown(remainingSec: number, lang: Lang): string {
  const clamped = Math.max(0, Math.floor(remainingSec));
  const days = Math.floor(clamped / 86400);
  const hours = Math.floor((clamped % 86400) / 3600);
  const mins = Math.floor((clamped % 3600) / 60);
  if (lang === 'uk') {
    if (days > 0) {
      return `${days}д ${hours}г ${mins}хв`;
    }
    if (hours > 0) {
      return `${hours}г ${mins}хв`;
    }
    return `${Math.max(1, mins)}хв`;
  }
  if (days > 0) {
    return `${days}d ${hours}h ${mins}m`;
  }
  if (hours > 0) {
    return `${hours}h ${mins}m`;
  }
  return `${Math.max(1, mins)}m`;
}

export function computeCooldownRemainingSecFromIso(
  cooldownUntil: string | null | undefined,
  nowMs = Date.now(),
): number {
  if (!cooldownUntil) {
    return 0;
  }
  const targetMs = Date.parse(cooldownUntil);
  if (!Number.isFinite(targetMs)) {
    return 0;
  }
  const diffSec = Math.ceil((targetMs - nowMs) / 1000);
  return diffSec > 0 ? diffSec : 0;
}

export function formatModuleCodeFromId(moduleId: string): string {
  const yuMatch = /^yu_(\d+)_(\d+)_(\d+)$/i.exec(moduleId);
  if (yuMatch) {
    return `YU-${yuMatch[1]}.${yuMatch[2]}.${yuMatch[3]}`;
  }
  return moduleId.toUpperCase().replace(/_/g, '-');
}

function normalizeUci(uci: string): string {
  return uci.trim().toLowerCase();
}

function replayUciLineOnFen(
  initialFen: string,
  uciMoves: readonly string[],
): { fen: string; lastMove: ExamPlayedMove | null; valid: boolean } {
  const chess = new Chess();
  try {
    chess.load(initialFen);
  } catch {
    return { fen: initialFen, lastMove: null, valid: false };
  }
  let lastMove: ExamPlayedMove | null = null;
  for (const raw of uciMoves) {
    const norm = normalizeUci(raw);
    if (norm.length < 4) {
      return { fen: chess.fen(), lastMove, valid: false };
    }
    const from = norm.slice(0, 2) as Square;
    const to = norm.slice(2, 4) as Square;
    const promotion = norm.length > 4 ? (norm[4] as 'q' | 'r' | 'b' | 'n') : undefined;
    try {
      const moved = chess.move({ from, to, promotion: promotion ?? 'q' });
      if (!moved) {
        return { fen: chess.fen(), lastMove, valid: false };
      }
      lastMove = {
        from: moved.from as SquareCoord,
        to: moved.to as SquareCoord,
        san: moved.san,
        uci: `${moved.from}${moved.to}${moved.promotion ?? ''}`,
      };
    } catch {
      return { fen: chess.fen(), lastMove, valid: false };
    }
  }
  return { fen: chess.fen(), lastMove, valid: true };
}

function movesEqual(a: readonly string[], b: readonly string[]): boolean {
  if (a.length !== b.length) {
    return false;
  }
  for (let i = 0; i < a.length; i += 1) {
    if (normalizeUci(a[i]) !== normalizeUci(b[i])) {
      return false;
    }
  }
  return true;
}

function isPrefixOf(prefix: readonly string[], full: readonly string[]): boolean {
  if (prefix.length > full.length) {
    return false;
  }
  for (let i = 0; i < prefix.length; i += 1) {
    if (normalizeUci(prefix[i]) !== normalizeUci(full[i])) {
      return false;
    }
  }
  return true;
}

/**
 * Mirrors backend `_score_exam_attempt_points` in progression_gate.py (#76).
 * Returns exact (pointsEarned, matchedPartialNote).
 */
export function evaluateExamItemPoints(
  exercise: ExamExerciseSpec,
  submittedUciMoves: readonly string[],
  timedOut = false,
): { pointsEarned: number; matchedPartialNote: { en: string; uk: string } | null } {
  const itemMax = exercise.maxPoints;
  if (timedOut || submittedUciMoves.length === 0) {
    return { pointsEarned: 0, matchedPartialNote: null };
  }
  const normalized = submittedUciMoves.map(normalizeUci);
  const mainLine = exercise.solutionTree.uciMoves.map(normalizeUci);
  const altMoves = exercise.solutionTree.altWinningMoves.map(normalizeUci);

  if (
    movesEqual(normalized, mainLine) ||
    (normalized.length === 1 && altMoves.includes(normalized[0]))
  ) {
    return { pointsEarned: itemMax, matchedPartialNote: null };
  }

  let bestPartial = 0;
  let bestNote: { en: string; uk: string } | null = null;
  for (const line of exercise.partialCreditLines) {
    const candidate = line.uciMoves.map(normalizeUci);
    if (movesEqual(normalized, candidate)) {
      const capped = Math.min(itemMax - 1, line.awardedPoints);
      if (capped > bestPartial) {
        bestPartial = capped;
        bestNote = line.note;
      }
    }
  }

  return { pointsEarned: bestPartial, matchedPartialNote: bestNote };
}

export function createExamRunState(params: {
  module: ModuleSpec;
  exercises: readonly ExamExerciseSpec[];
  savedSession?: UserExamSession | null;
}): ExamRunState {
  const { module, exercises, savedSession = null } = params;
  const config = getYusupovExamConfig(module, exercises.length);
  const sortedExercises = [...exercises].sort((a, b) => a.examSlot - b.examSlot);
  const answersMap = savedSession?.answersByExerciseId ?? {};

  const items: ExamItemState[] = sortedExercises.map((exercise) => {
    const savedAnswer = answersMap[exercise.exerciseId];
    if (savedAnswer && savedAnswer.uciMoves.length > 0) {
      const replayed = replayUciLineOnFen(exercise.fen, savedAnswer.uciMoves);
      const stillNeedsMove =
        replayed.valid &&
        isPrefixOf(savedAnswer.uciMoves, exercise.solutionTree.uciMoves) &&
        savedAnswer.uciMoves.length < exercise.solutionTree.uciMoves.length;
      return {
        exercise,
        currentFen: replayed.valid ? replayed.fen : exercise.fen,
        submittedUciMoves: savedAnswer.uciMoves.map(normalizeUci),
        status: stillNeedsMove ? 'in_progress' : 'answered',
        timeSpentSec: Math.max(0, savedAnswer.timeSpentSec),
        submittedAt: savedAnswer.submittedAt || '',
        lastMove: replayed.lastMove,
      };
    }
    return {
      exercise,
      currentFen: exercise.fen,
      submittedUciMoves: [],
      status: 'unanswered',
      timeSpentSec: 0,
      submittedAt: '',
      lastMove: null,
    };
  });

  const firstUnansweredIdx = items.findIndex((item) => item.status !== 'answered');
  const initialIndex = firstUnansweredIdx >= 0 ? firstUnansweredIdx : 0;
  const totalLimitSec = savedSession?.totalLimitSec ?? config.totalLimitSec;
  const remainingSec =
    savedSession && savedSession.status === 'in_progress'
      ? Math.max(0, Math.min(totalLimitSec, savedSession.remainingSec))
      : totalLimitSec;

  return {
    moduleId: module.moduleId,
    items,
    currentIndex: Math.min(initialIndex, Math.max(0, items.length - 1)),
    totalLimitSec,
    remainingSec,
    runStatus: 'running',
    timedOut: false,
    resumedFromServer: Boolean(savedSession && savedSession.status === 'in_progress'),
    lastSavedAt: savedSession?.updatedAt ?? null,
  };
}

export function selectExamQuestion(state: ExamRunState, index: number): ExamRunState {
  if (index < 0 || index >= state.items.length) {
    return state;
  }
  return {
    ...state,
    currentIndex: index,
  };
}

export function clearExamQuestionAnswer(state: ExamRunState, index = state.currentIndex): ExamRunState {
  if (state.runStatus !== 'running' || index < 0 || index >= state.items.length) {
    return state;
  }
  const target = state.items[index];
  if (!target) {
    return state;
  }
  const updatedItem: ExamItemState = {
    ...target,
    currentFen: target.exercise.fen,
    submittedUciMoves: [],
    status: 'unanswered',
    submittedAt: '',
    lastMove: null,
  };
  const nextItems = state.items.map((item, idx) => (idx === index ? updatedItem : item));
  return {
    ...state,
    items: nextItems,
  };
}

function applyChessMove(
  fen: string,
  from: SquareCoord,
  to: SquareCoord,
  promotion?: 'q' | 'r' | 'b' | 'n',
): { fen: string; san: string; uci: string } | null {
  try {
    const chess = new Chess(fen);
    const matching = chess
      .moves({ square: from as Square, verbose: true })
      .filter((mv) => mv.to === to);
    if (matching.length === 0) {
      return null;
    }
    const isPromotion = matching.some((mv) => Boolean(mv.promotion));
    const moved = chess.move({
      from: from as Square,
      to: to as Square,
      ...(isPromotion ? { promotion: promotion ?? 'q' } : {}),
    });
    if (!moved) {
      return null;
    }
    return {
      fen: chess.fen(),
      san: moved.san,
      uci: `${moved.from}${moved.to}${moved.promotion ?? ''}`.toLowerCase(),
    };
  } catch {
    return null;
  }
}

export function submitExamMove(
  state: ExamRunState,
  from: SquareCoord,
  to: SquareCoord,
  elapsedSecOnQuestion: number,
  nowIso = new Date().toISOString(),
): ExamMoveOutcome {
  if (state.runStatus !== 'running') {
    return {
      kind: 'illegal',
      state,
      playerMoveSan: null,
      opponentReplySan: null,
      isCapture: false,
    };
  }
  const item = state.items[state.currentIndex];
  if (!item || item.status === 'answered') {
    return {
      kind: 'illegal',
      state,
      playerMoveSan: null,
      opponentReplySan: null,
      isCapture: false,
    };
  }

  // Pick exact promotion piece if the solution line specifies an underpromotion
  const mainLine = item.exercise.solutionTree.uciMoves.map(normalizeUci);
  const nextPlyIdx = item.submittedUciMoves.length;
  const expectedAtPly = mainLine[nextPlyIdx];
  let preferredPromotion: 'q' | 'r' | 'b' | 'n' | undefined;
  if (
    expectedAtPly &&
    expectedAtPly.length === 5 &&
    expectedAtPly.startsWith(`${from}${to}`)
  ) {
    preferredPromotion = expectedAtPly[4] as 'q' | 'r' | 'b' | 'n';
  }

  const moveResult = applyChessMove(item.currentFen, from, to, preferredPromotion);
  if (!moveResult) {
    return {
      kind: 'illegal',
      state,
      playerMoveSan: null,
      opponentReplySan: null,
      isCapture: false,
    };
  }

  const isCapture = moveResult.san.includes('x');
  const playedMoves = [...item.submittedUciMoves, normalizeUci(moveResult.uci)];
  let nextFen = moveResult.fen;
  let lastMove: ExamPlayedMove = {
    from,
    to,
    san: moveResult.san,
    uci: normalizeUci(moveResult.uci),
  };
  let opponentReplySan: string | null = null;
  let status: ExamItemStatus = 'answered';

  // Check whether playedMoves continues the multi-ply solution line or a multi-ply partial-credit line
  const continuesMain = isPrefixOf(playedMoves, mainLine) && playedMoves.length < mainLine.length;
  const continuingPartial = !continuesMain
    ? item.exercise.partialCreditLines.find((line) => {
        const normLine = line.uciMoves.map(normalizeUci);
        return isPrefixOf(playedMoves, normLine) && playedMoves.length < normLine.length;
      })
    : undefined;

  const continuationLine = continuesMain
    ? mainLine
    : continuingPartial
      ? continuingPartial.uciMoves.map(normalizeUci)
      : null;

  if (continuationLine && playedMoves.length < continuationLine.length) {
    const replyUci = continuationLine[playedMoves.length];
    const replyFrom = replyUci.slice(0, 2) as SquareCoord;
    const replyTo = replyUci.slice(2, 4) as SquareCoord;
    const replyPromo =
      replyUci.length > 4 ? (replyUci[4] as 'q' | 'r' | 'b' | 'n') : undefined;
    const replyResult = applyChessMove(nextFen, replyFrom, replyTo, replyPromo);
    if (replyResult) {
      playedMoves.push(normalizeUci(replyResult.uci));
      nextFen = replyResult.fen;
      opponentReplySan = replyResult.san;
      lastMove = {
        from: replyFrom,
        to: replyTo,
        san: replyResult.san,
        uci: normalizeUci(replyResult.uci),
      };
      if (playedMoves.length < continuationLine.length) {
        status = 'in_progress';
      }
    }
  }

  const updatedItem: ExamItemState = {
    ...item,
    currentFen: nextFen,
    submittedUciMoves: playedMoves,
    status,
    timeSpentSec: Math.max(0, item.timeSpentSec + Math.max(0, Math.round(elapsedSecOnQuestion))),
    submittedAt: status === 'answered' ? nowIso : item.submittedAt,
    lastMove,
  };

  const nextItems = state.items.map((entry, idx) =>
    idx === state.currentIndex ? updatedItem : entry,
  );

  return {
    kind: status === 'in_progress' ? 'continue_line' : 'answered',
    state: {
      ...state,
      items: nextItems,
    },
    playerMoveSan: moveResult.san,
    opponentReplySan,
    isCapture,
  };
}

export function buildExamSessionUpsertPayload(
  state: ExamRunState,
  remainingSec: number,
  status: ExamSessionStatus = 'in_progress',
  resetSession = false,
): ExamSessionUpsertRequest {
  const answersByExerciseId: Record<string, ExamSessionAnswer> = {};
  for (const item of state.items) {
    if (item.submittedUciMoves.length === 0) {
      continue;
    }
    const { pointsEarned } = evaluateExamItemPoints(item.exercise, item.submittedUciMoves, false);
    answersByExerciseId[item.exercise.exerciseId] = {
      uciMoves: [...item.submittedUciMoves],
      partialPoints: Math.max(0, Math.min(item.exercise.maxPoints, pointsEarned)),
      timeSpentSec: Math.max(0, Math.min(10800, Math.round(item.timeSpentSec))),
      submittedAt: item.submittedAt,
    };
  }
  return {
    remainingSec: Math.max(0, Math.min(state.totalLimitSec, Math.round(remainingSec))),
    answersByExerciseId,
    status,
    resetSession,
  };
}

export function buildExamCurriculumSessionPayload(
  state: ExamRunState,
  sessionId: string,
  durationSec: number,
): CurriculumSessionCreateRequest {
  const attempts: CurriculumExerciseAttempt[] = state.items.map((item) => {
    const answered = item.submittedUciMoves.length > 0;
    const { pointsEarned } = evaluateExamItemPoints(
      item.exercise,
      item.submittedUciMoves,
      !answered && state.timedOut,
    );
    const fullCredit = pointsEarned >= item.exercise.maxPoints;
    const mistakesCount = fullCredit ? 0 : 1;

    return {
      exerciseId: item.exercise.exerciseId,
      solved: fullCredit,
      mistakesCount,
      hintsUsed: 0,
      solveTimeMs: Math.max(0, Math.round(item.timeSpentSec * 1000)),
      timedOut: !answered && state.timedOut,
      blundered: answered && pointsEarned === 0,
      flaggedForVault: pointsEarned < item.exercise.maxPoints,
      pointsEarned,
      maxPoints: item.exercise.maxPoints,
      submittedUciMoves: answered ? [...item.submittedUciMoves] : [],
    };
  });

  return {
    sessionId,
    moduleId: state.moduleId,
    attempts,
    durationSec: Math.max(1, Math.min(state.totalLimitSec, Math.round(durationSec))),
    hintsUsed: 0,
    completedLesson: true,
    sessionType: 'standard',
  };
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

export function computeLocalExamSummary(
  state: ExamRunState,
  module: ModuleSpec,
  annotatedRapidGamesCount = 0,
): ExamLocalSummary {
  const config = getYusupovExamConfig(module, state.items.length);
  const breakdown: ExamBreakdownItem[] = [];
  const remedialSet = new Set<string>();
  const remedialModuleIds: string[] = [];

  let earnedSum = 0;
  let fullCreditCount = 0;
  let partialCreditCount = 0;
  let zeroCreditCount = 0;
  let answeredCount = 0;

  for (const item of state.items) {
    const answered = item.submittedUciMoves.length > 0;
    if (answered) {
      answeredCount += 1;
    }
    const { pointsEarned, matchedPartialNote } = evaluateExamItemPoints(
      item.exercise,
      item.submittedUciMoves,
      !answered && state.timedOut,
    );
    earnedSum += pointsEarned;
    if (pointsEarned >= item.exercise.maxPoints) {
      fullCreditCount += 1;
    } else if (pointsEarned > 0) {
      partialCreditCount += 1;
    } else {
      zeroCreditCount += 1;
    }

    const remId = item.exercise.solutionTree.remedialModuleId ?? null;
    if (pointsEarned < item.exercise.maxPoints && remId && !remedialSet.has(remId)) {
      remedialSet.add(remId);
      remedialModuleIds.push(remId);
    }

    breakdown.push({
      slot: item.exercise.examSlot,
      exerciseId: item.exercise.exerciseId,
      ratingBand: item.exercise.ratingBand,
      pointsEarned,
      maxPoints: item.exercise.maxPoints,
      submittedUciMoves: [...item.submittedUciMoves],
      solutionUciMoves: [...item.exercise.solutionTree.uciMoves],
      matchedPartialNote,
      remedialModuleId: remId,
      timeSpentSec: item.timeSpentSec,
      answered,
    });
  }

  const pointsMax = YUSUPOV_EXAM_MAX_POINTS;
  const pointsEarned = Math.max(0, Math.min(pointsMax, earnedSum));
  const score100 = Math.max(0, Math.min(100, Math.round((100 * pointsEarned) / pointsMax)));
  const accuracyPct = Math.round((10000 * pointsEarned) / pointsMax) / 100;
  const stars = computeStarsFromRubric(score100, module.exitGate.starRubric);

  let outcomeBand: ExamOutcomeBand;
  let passedGate = false;
  if (pointsEarned >= config.passPoints) {
    if (
      config.isGrandGraduation &&
      annotatedRapidGamesCount < YUSUPOV_ANNOTATED_GAMES_REQUIRED
    ) {
      outcomeBand = 'passed_pending_rapid';
      passedGate = false;
    } else {
      outcomeBand = 'passed';
      passedGate = true;
    }
  } else if (pointsEarned >= config.partialMinPoints) {
    outcomeBand = 'cooldown';
    passedGate = false;
  } else {
    outcomeBand = 'reset';
    passedGate = false;
  }

  return {
    pointsEarned,
    pointsMax,
    score100,
    stars,
    accuracyPct,
    answeredCount,
    totalCount: state.items.length,
    fullCreditCount,
    partialCreditCount,
    zeroCreditCount,
    outcomeBand,
    passedGate,
    passPoints: config.passPoints,
    partialMinPoints: config.partialMinPoints,
    cooldownDays: config.cooldownDays,
    isGrandGraduation: config.isGrandGraduation,
    annotatedRapidGamesCount,
    annotatedRapidGamesRequired: YUSUPOV_ANNOTATED_GAMES_REQUIRED,
    resetBlockModuleIds: config.resetBlockModuleIds,
    remedialModuleIds,
    breakdown,
  };
}

export function buildExamSolutionArrow(exercise: ExamExerciseSpec): ArrowHint | null {
  const firstMove = exercise.solutionTree.uciMoves[0];
  if (!firstMove || firstMove.length < 4) {
    return null;
  }
  return {
    from: firstMove.slice(0, 2),
    to: firstMove.slice(2, 4),
    color: 'green',
  };
}

export function collectModuleRemedialLinks(
  exercises: readonly ExamExerciseSpec[],
  module: ModuleSpec,
  extraIds: readonly string[] = [],
): string[] {
  const seen = new Set<string>();
  const result: string[] = [];
  const pushIfValid = (id: string | null | undefined) => {
    if (!id || id === module.moduleId || seen.has(id)) {
      return;
    }
    seen.add(id);
    result.push(id);
  };

  for (const id of extraIds) {
    pushIfValid(id);
  }
  for (const ex of exercises) {
    pushIfValid(ex.solutionTree.remedialModuleId);
  }
  for (const id of module.exitGate.resetBlockModuleIds ?? []) {
    pushIfValid(id);
  }
  return result;
}

export function buildOfflineExamSessionResponse(
  moduleId: string,
  localSessions: Map<string, UserExamSession>,
  progress?: UserModuleProgress | null,
  totalLimitSec = YUSUPOV_DEFAULT_TIME_LIMIT_SEC,
): ExamSessionResponse {
  const existing = localSessions.get(moduleId) ?? null;
  const cooldownRemainingSec =
    progress?.status === 'cooldown'
      ? computeCooldownRemainingSecFromIso(progress.cooldownUntil)
      : 0;
  const cooldownActive = cooldownRemainingSec > 0;
  return {
    moduleId,
    phaseId: 'phase_6',
    exists: existing !== null,
    totalLimitSec: existing?.totalLimitSec ?? totalLimitSec,
    cooldownActive,
    cooldownUntil: cooldownActive ? (progress?.cooldownUntil ?? null) : null,
    cooldownRemainingSec,
    resetBlockModuleIds: [moduleId],
    session: existing,
  };
}

export function upsertOfflineExamSession(
  moduleId: string,
  payload: ExamSessionUpsertRequest,
  localSessions: Map<string, UserExamSession>,
  totalLimitSec = YUSUPOV_DEFAULT_TIME_LIMIT_SEC,
): ExamSessionResponse {
  const nowIso = new Date().toISOString();
  const prev = localSessions.get(moduleId) ?? null;
  const resolvedLimit = Math.max(payload.remainingSec, prev?.totalLimitSec ?? totalLimitSec);
  const startedAt =
    prev && !payload.resetSession && prev.status === 'in_progress' ? prev.startedAt : nowIso;
  const saved: UserExamSession = {
    id: `dev-local-player__${moduleId}`,
    uid: 'dev-local-player',
    moduleId,
    phaseId: 'phase_6',
    status: payload.status ?? 'in_progress',
    totalLimitSec: resolvedLimit,
    remainingSec: payload.remainingSec,
    answersByExerciseId: { ...payload.answersByExerciseId },
    startedAt,
    updatedAt: nowIso,
  };
  localSessions.set(moduleId, saved);
  return {
    moduleId,
    phaseId: 'phase_6',
    exists: true,
    totalLimitSec: resolvedLimit,
    cooldownActive: false,
    cooldownUntil: null,
    cooldownRemainingSec: 0,
    resetBlockModuleIds: [moduleId],
    session: saved,
  };
}
