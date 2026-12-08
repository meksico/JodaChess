import { Chess, type Square } from 'chess.js';
import type {
  CurriculumExerciseAttempt,
  CurriculumExerciseItem,
  CurriculumSessionCreateRequest,
  CurriculumSessionType,
  Lang,
  ModuleSpec,
  WoodpeckerBatchCreateRequest,
  WoodpeckerBatchResponse,
  WoodpeckerCycleRecord,
  WoodpeckerCyclesListResponse,
  WoodpeckerPuzzleAttempt,
  WoodpeckerPuzzleExerciseSpec,
  WoodpeckerWindowSpec,
} from '../shared/types';
import { isWoodpeckerExercise } from '../shared/types';
import type { WoodpeckerCycleNumber } from '../shared/routes';
import type { ArrowHint, SquareCoord } from './chessTypes';
import { computePuzzleStars, type PuzzlePlayedMove } from './puzzleRunner';
import { validateAndApplyMove } from './tacticalFacts';

/** Mirrors backend/src/jodachess/domain/woodpecker_engine.py constants (REQ-WP-001/003). */
export const WOODPECKER_TOTAL_CYCLES = 7;
export const WOODPECKER_DEFAULT_DECK_SIZE = 700;
export const WOODPECKER_BATCH_CHECKPOINT_SIZE = 25;
export const WOODPECKER_BLIND_GUESS_MS_THRESHOLD = 1500;
export const WOODPECKER_BLIND_GUESS_STREAK_ALERT = 3;
export const WOODPECKER_BLIND_GUESS_PENALTY_PTS = 10;
export const WOODPECKER_BOTTLENECK_TOP_PCT = 0.15;
export const WOODPECKER_MAX_BOTTLENECK_IDS = 150;
export const WOODPECKER_OUTLIER_MS_THRESHOLD = 15_000;
export const WOODPECKER_SINGLE_DAY_MIN_ACCURACY_PCT = 85;

export const WOODPECKER_WINDOW_SPECS: readonly WoodpeckerWindowSpec[] = [
  { cycleNumber: 1, targetWindowHours: 672, targetAccuracyPct: 75, windowCompressionFactor: 1 },
  { cycleNumber: 2, targetWindowHours: 336, targetAccuracyPct: 80, windowCompressionFactor: 2 },
  { cycleNumber: 3, targetWindowHours: 168, targetAccuracyPct: 80, windowCompressionFactor: 4 },
  { cycleNumber: 4, targetWindowHours: 84, targetAccuracyPct: 80, windowCompressionFactor: 8 },
  { cycleNumber: 5, targetWindowHours: 48, targetAccuracyPct: 83, windowCompressionFactor: 14 },
  { cycleNumber: 6, targetWindowHours: 24, targetAccuracyPct: 85, windowCompressionFactor: 28 },
  { cycleNumber: 7, targetWindowHours: 6, targetAccuracyPct: 85, windowCompressionFactor: 112 },
] as const;

export const WOODPECKER_BOTTLENECK_MODULE_IDS: ReadonlySet<string> = new Set([
  'wp_5_2_2',
  'wp_5_3_3',
]);

export const WOODPECKER_TRANSFER_PUZZLE_MODULE_IDS: ReadonlySet<string> = new Set([
  'wp_5_4_1',
  'wp_5_4_3',
  'wp_5_4_5',
  'wp_5_4_6',
]);

export const WOODPECKER_CLOCK_ECONOMY_MODULE_ID = 'wp_5_4_2';
export const WOODPECKER_CONVERSION_SPARRING_MODULE_ID = 'wp_5_4_4';
export const WOODPECKER_RAPID_AUDIT_MODULE_ID = 'wp_5_4_5';
export const WOODPECKER_TRANSFER_BOSS_MODULE_ID = 'wp_5_4_6';
export const WOODPECKER_RAPID_AUDIT_TARGET_GAMES = 8;

export const WOODPECKER_SPRINT_EXEMPT_MODULE_IDS: ReadonlySet<string> = new Set([
  'wp_5_3_2',
  'wp_5_3_4',
  'wp_5_3_6',
]);

export const WOODPECKER_CYCLE_BY_MODULE_ID: Readonly<Record<string, WoodpeckerCycleNumber>> = {
  wp_5_1_3: 1,
  wp_5_1_4: 1,
  wp_5_1_5: 1,
  wp_5_2_1: 2,
  wp_5_2_3: 3,
  wp_5_2_4: 4,
  wp_5_3_1: 5,
  wp_5_3_2: 6,
  wp_5_3_4: 7,
  wp_5_3_6: 6,
};

export const WOODPECKER_MODULE_BY_CYCLE: Readonly<Record<WoodpeckerCycleNumber, string>> = {
  1: 'wp_5_1_3',
  2: 'wp_5_2_1',
  3: 'wp_5_2_3',
  4: 'wp_5_2_4',
  5: 'wp_5_3_1',
  6: 'wp_5_3_2',
  7: 'wp_5_3_4',
};

export interface WoodpeckerCycle1BatchShortcut {
  batch: 'A' | 'B' | 'C';
  moduleId: string;
  code: string;
  rangeLabel: string;
}

export const WOODPECKER_CYCLE1_BATCHES: readonly WoodpeckerCycle1BatchShortcut[] = [
  { batch: 'A', moduleId: 'wp_5_1_3', code: 'WP-5.1.3', rangeLabel: '1–200' },
  { batch: 'B', moduleId: 'wp_5_1_4', code: 'WP-5.1.4', rangeLabel: '201–450' },
  { batch: 'C', moduleId: 'wp_5_1_5', code: 'WP-5.1.5', rangeLabel: '451–700' },
] as const;

export type BottleneckQueueMode = 'slowest_and_missed' | 'outliers_over_15s';

export interface BottleneckEntryPreview {
  exerciseId: string;
  timeSpentMs: number;
  missed: boolean;
  isOutlierOver15s: boolean;
}

export interface BottleneckQueueAssembly {
  mode: BottleneckQueueMode;
  exercises: WoodpeckerPuzzleExerciseSpec[];
  priorTimingsById: Record<string, number>;
  missedCount: number;
  slowCount: number;
  outlierCount: number;
  fromLiveTelemetry: boolean;
}

export interface BottleneckDashboardPreview {
  slowestAndMissedCount: number;
  outliersOver15sCount: number;
  sourceCycleNumber: number | null;
  topSlowestAndMissed: BottleneckEntryPreview[];
  topOutliersOver15s: BottleneckEntryPreview[];
}

export type WoodpeckerItemStatus = 'active' | 'solved' | 'failed';
export type WoodpeckerRunStatus = 'running' | 'completed';

export interface WoodpeckerItemState {
  exercise: WoodpeckerPuzzleExerciseSpec;
  currentFen: string;
  plyIndex: number;
  status: WoodpeckerItemStatus;
  wrongMovesCount: number;
  firstTry: boolean;
  blindGuessFlagged: boolean;
  timeSpentMs: number;
  lastMove: PuzzlePlayedMove | null;
  lastOpponentReply: PuzzlePlayedMove | null;
  lastWrongMoveSan: string | null;
  moveHistory: string[];
  solutionRevealed: boolean;
  flaggedForVault: boolean;
  timedOut: boolean;
  priorTimeMs: number | null;
}

export interface WoodpeckerRunState {
  moduleId: string;
  cycleNumber: WoodpeckerCycleNumber | null;
  bottleneckMode: BottleneckQueueMode | null;
  sessionType: CurriculumSessionType;
  deckSize: number;
  batchSize: number;
  resumedCompletedCount: number;
  resumedCorrectCount: number;
  resumedActiveElapsedSec: number;
  resumedCheckpointsCount: number;
  cycle1BaselineAvgSec: number | null;
  items: WoodpeckerItemState[];
  currentIndex: number;
  pendingBatchAttempts: WoodpeckerPuzzleAttempt[];
  pendingBatchElapsedMs: number;
  checkpointsSaved: number;
  consecutiveBlindGuesses: number;
  totalBlindGuesses: number;
  blindGuessPenaltyPts: number;
  blindGuessAlertActive: boolean;
  lastBlindGuessMs: number | null;
  runStatus: WoodpeckerRunStatus;
  moduleTimedOut: boolean;
  totalElapsedSec: number;
}

export type WoodpeckerMoveOutcomeKind =
  | 'illegal'
  | 'correct_step'
  | 'solved'
  | 'wrong_failed';

export interface WoodpeckerMoveOutcome {
  kind: WoodpeckerMoveOutcomeKind;
  state: WoodpeckerRunState;
  playerMoveSan: string | null;
  opponentReplySan: string | null;
  isCapture: boolean;
  blindGuessTriggered: boolean;
  blindGuessStreakAlert: boolean;
  shouldCheckpointBatch: boolean;
}

export interface WoodpeckerRunSummary {
  score100: number;
  stars: number;
  accuracyPct: number;
  solvedCount: number;
  totalCount: number;
  avgSolveTimeSec: number;
  speedCompressionRatio: number | null;
  totalBlindGuesses: number;
  blindGuessPenaltyPts: number;
  sessionType: CurriculumSessionType;
  sprintExempt: boolean;
  passedGate: boolean;
  attempts: CurriculumExerciseAttempt[];
}

export function getCycleNumberForModule(moduleId: string): WoodpeckerCycleNumber | null {
  return WOODPECKER_CYCLE_BY_MODULE_ID[moduleId] ?? null;
}

export function getModuleIdForCycle(cycleNumber: WoodpeckerCycleNumber): string {
  return WOODPECKER_MODULE_BY_CYCLE[cycleNumber];
}

export function getBottleneckModeForModule(moduleId: string): BottleneckQueueMode | null {
  if (moduleId === 'wp_5_2_2') {
    return 'slowest_and_missed';
  }
  if (moduleId === 'wp_5_3_3') {
    return 'outliers_over_15s';
  }
  return null;
}

export function isWoodpeckerCycle6Or7(
  moduleId: string,
  cycleNumber: WoodpeckerCycleNumber | null,
): boolean {
  return (
    cycleNumber === 6 ||
    cycleNumber === 7 ||
    WOODPECKER_SPRINT_EXEMPT_MODULE_IDS.has(moduleId)
  );
}

export function resolveWoodpeckerSessionType(
  module: Pick<ModuleSpec, 'moduleId' | 'exitGate'>,
  cycleNumber: WoodpeckerCycleNumber | null,
): CurriculumSessionType {
  if (isWoodpeckerCycle6Or7(module.moduleId, cycleNumber)) {
    return 'woodpecker_sprint';
  }
  return 'standard';
}

export function requiresWoodpeckerArena(
  module: Pick<ModuleSpec, 'moduleId' | 'phaseId' | 'primaryMode'>,
  exercises: readonly CurriculumExerciseItem[],
): boolean {
  if (module.phaseId !== 'phase_5' || exercises.length === 0) {
    return false;
  }
  return exercises.every(isWoodpeckerExercise);
}

export function getWindowSpec(cycleNumber: WoodpeckerCycleNumber): WoodpeckerWindowSpec {
  return (
    WOODPECKER_WINDOW_SPECS.find((spec) => spec.cycleNumber === cycleNumber) ??
    WOODPECKER_WINDOW_SPECS[0]
  );
}

export function computeSpeedCompressionRatio(
  cycleNumber: number | null,
  avgSolveTimeSec: number,
  cycle1BaselineAvgSec: number | null,
): number | null {
  if (avgSolveTimeSec <= 0) {
    return null;
  }
  if (cycleNumber === 1) {
    return 1.0;
  }
  if (cycle1BaselineAvgSec === null || cycle1BaselineAvgSec <= 0) {
    return null;
  }
  return Math.round((cycle1BaselineAvgSec / avgSolveTimeSec) * 100) / 100;
}

export function formatWindowDuration(hours: number, lang: Lang): string {
  if (hours >= 72) {
    const days = hours / 24;
    const formatted = Number.isInteger(days) ? String(days) : days.toFixed(1);
    return lang === 'uk' ? `${formatted} дн` : `${formatted}d`;
  }
  return lang === 'uk' ? `${hours} год` : `${hours}h`;
}

export function formatCountdownSec(totalSeconds: number, lang: Lang): string {
  const clamped = Math.max(0, Math.floor(totalSeconds));
  if (clamped >= 86400) {
    const days = Math.floor(clamped / 86400);
    const hours = Math.floor((clamped % 86400) / 3600);
    return lang === 'uk' ? `${days}д ${hours}г` : `${days}d ${hours}h`;
  }
  const hours = Math.floor(clamped / 3600);
  const mins = Math.floor((clamped % 3600) / 60);
  const secs = clamped % 60;
  if (hours > 0) {
    return `${String(hours).padStart(2, '0')}:${String(mins).padStart(2, '0')}:${String(secs).padStart(2, '0')}`;
  }
  return `${String(mins).padStart(2, '0')}:${String(secs).padStart(2, '0')}`;
}

export function formatSolveTimeSec(ms: number): string {
  const clamped = Math.max(0, ms);
  return `${(clamped / 1000).toFixed(1)}s`;
}

export function extractBottleneckDashboardPreview(
  cycles: readonly WoodpeckerCycleRecord[],
  maxPreview = 8,
): BottleneckDashboardPreview {
  const sorted = [...cycles].sort((a, b) => b.cycleNumber - a.cycleNumber);
  const source = sorted.find(
    (item) =>
      Object.keys(item.exerciseTimingsMs).length > 0 ||
      item.missedExerciseIds.length > 0 ||
      item.bottleneckIds.length > 0,
  );

  if (!source) {
    return {
      slowestAndMissedCount: 0,
      outliersOver15sCount: 0,
      sourceCycleNumber: null,
      topSlowestAndMissed: [],
      topOutliersOver15s: [],
    };
  }

  const timings = source.exerciseTimingsMs;
  const missedSet = new Set(source.missedExerciseIds);
  const timedEntries = Object.entries(timings);
  const slowCount =
    timedEntries.length > 0
      ? Math.ceil(timedEntries.length * WOODPECKER_BOTTLENECK_TOP_PCT)
      : 0;
  const slowestSorted = [...timedEntries]
    .sort((a, b) => b[1] - a[1] || a[0].localeCompare(b[0]))
    .slice(0, slowCount);

  const mergedIds: string[] = [];
  const seen = new Set<string>();
  const orderedMissed = [...missedSet].sort(
    (a, b) => (timings[b] ?? 0) - (timings[a] ?? 0) || a.localeCompare(b),
  );
  for (const id of orderedMissed) {
    if (!seen.has(id) && mergedIds.length < WOODPECKER_MAX_BOTTLENECK_IDS) {
      seen.add(id);
      mergedIds.push(id);
    }
  }
  for (const [id] of slowestSorted) {
    if (!seen.has(id) && mergedIds.length < WOODPECKER_MAX_BOTTLENECK_IDS) {
      seen.add(id);
      mergedIds.push(id);
    }
  }
  if (mergedIds.length === 0 && source.bottleneckIds.length > 0) {
    for (const id of source.bottleneckIds.slice(0, WOODPECKER_MAX_BOTTLENECK_IDS)) {
      if (!seen.has(id)) {
        seen.add(id);
        mergedIds.push(id);
      }
    }
  }

  const slowestAndMissedEntries: BottleneckEntryPreview[] = mergedIds.map((id) => {
    const ms = timings[id] ?? 0;
    return {
      exerciseId: id,
      timeSpentMs: ms,
      missed: missedSet.has(id),
      isOutlierOver15s: ms > WOODPECKER_OUTLIER_MS_THRESHOLD,
    };
  });

  const outlierEntries: BottleneckEntryPreview[] = timedEntries
    .filter(([, ms]) => ms > WOODPECKER_OUTLIER_MS_THRESHOLD)
    .sort((a, b) => b[1] - a[1] || a[0].localeCompare(b[0]))
    .slice(0, WOODPECKER_MAX_BOTTLENECK_IDS)
    .map(([id, ms]) => ({
      exerciseId: id,
      timeSpentMs: ms,
      missed: missedSet.has(id),
      isOutlierOver15s: true,
    }));

  return {
    slowestAndMissedCount: slowestAndMissedEntries.length,
    outliersOver15sCount: outlierEntries.length,
    sourceCycleNumber: source.cycleNumber,
    topSlowestAndMissed: slowestAndMissedEntries.slice(0, maxPreview),
    topOutliersOver15s: outlierEntries.slice(0, maxPreview),
  };
}

/**
 * Dynamically assemble Bottleneck Queue for WP-5.2.2 (slowest 15% + missed)
 * and WP-5.3.3 (>15s outliers) from the player's recorded Woodpecker cycles (#72).
 */
export function assembleBottleneckQueue(
  catalogExercises: readonly WoodpeckerPuzzleExerciseSpec[],
  cycles: readonly WoodpeckerCycleRecord[],
  mode: BottleneckQueueMode,
  targetCount?: number,
): BottleneckQueueAssembly {
  const limit = Math.max(
    1,
    Math.min(
      WOODPECKER_MAX_BOTTLENECK_IDS,
      targetCount ?? catalogExercises.length,
    ),
  );
  const byId = new Map<string, WoodpeckerPuzzleExerciseSpec>();
  for (const ex of catalogExercises) {
    byId.set(ex.exerciseId, ex);
  }

  const sortedCycles = [...cycles].sort((a, b) => b.cycleNumber - a.cycleNumber);
  const source = sortedCycles.find(
    (item) =>
      Object.keys(item.exerciseTimingsMs).length > 0 ||
      item.missedExerciseIds.length > 0 ||
      item.bottleneckIds.length > 0,
  );

  if (!source) {
    return {
      mode,
      exercises: catalogExercises.slice(0, limit),
      priorTimingsById: {},
      missedCount: 0,
      slowCount: 0,
      outlierCount: 0,
      fromLiveTelemetry: false,
    };
  }

  const timings = source.exerciseTimingsMs;
  const missedSet = new Set(source.missedExerciseIds);
  const selected: WoodpeckerPuzzleExerciseSpec[] = [];
  const seen = new Set<string>();
  const priorTimingsById: Record<string, number> = {};
  let missedCount = 0;
  let slowCount = 0;
  let outlierCount = 0;

  if (mode === 'outliers_over_15s') {
    const outlierIds = Object.entries(timings)
      .filter(([, ms]) => ms > WOODPECKER_OUTLIER_MS_THRESHOLD)
      .sort((a, b) => b[1] - a[1] || a[0].localeCompare(b[0]))
      .map(([id]) => id);

    for (const id of outlierIds) {
      if (selected.length >= limit) {
        break;
      }
      const ex = byId.get(id);
      if (ex && !seen.has(id)) {
        seen.add(id);
        selected.push(ex);
        priorTimingsById[id] = timings[id];
        outlierCount += 1;
        if (missedSet.has(id)) {
          missedCount += 1;
        }
      }
    }

    // Secondary priority for WP-5.3.3: unresolved misses if outlier set < limit
    const orderedMissed = [...missedSet].sort(
      (a, b) => (timings[b] ?? 0) - (timings[a] ?? 0) || a.localeCompare(b),
    );
    for (const id of orderedMissed) {
      if (selected.length >= limit) {
        break;
      }
      const ex = byId.get(id);
      if (ex && !seen.has(id)) {
        seen.add(id);
        selected.push(ex);
        if (timings[id] !== undefined) {
          priorTimingsById[id] = timings[id];
        }
        missedCount += 1;
      }
    }
  } else {
    // WP-5.2.2: Missed items + slowest 15% from cycle timings (or persisted bottleneckIds)
    const orderedMissed = [...missedSet].sort(
      (a, b) => (timings[b] ?? 0) - (timings[a] ?? 0) || a.localeCompare(b),
    );
    for (const id of orderedMissed) {
      if (selected.length >= limit) {
        break;
      }
      const ex = byId.get(id);
      if (ex && !seen.has(id)) {
        seen.add(id);
        selected.push(ex);
        if (timings[id] !== undefined) {
          priorTimingsById[id] = timings[id];
        }
        missedCount += 1;
      }
    }

    const timedEntries = Object.entries(timings);
    const topSlowCount =
      timedEntries.length > 0
        ? Math.ceil(timedEntries.length * WOODPECKER_BOTTLENECK_TOP_PCT)
        : 0;
    const slowestIds = timedEntries
      .sort((a, b) => b[1] - a[1] || a[0].localeCompare(b[0]))
      .slice(0, topSlowCount)
      .map(([id]) => id);

    for (const id of slowestIds) {
      if (selected.length >= limit) {
        break;
      }
      const ex = byId.get(id);
      if (ex && !seen.has(id)) {
        seen.add(id);
        selected.push(ex);
        priorTimingsById[id] = timings[id];
        slowCount += 1;
        if (timings[id] > WOODPECKER_OUTLIER_MS_THRESHOLD) {
          outlierCount += 1;
        }
      }
    }

    for (const id of source.bottleneckIds) {
      if (selected.length >= limit) {
        break;
      }
      const ex = byId.get(id);
      if (ex && !seen.has(id)) {
        seen.add(id);
        selected.push(ex);
        if (timings[id] !== undefined) {
          priorTimingsById[id] = timings[id];
        }
        slowCount += 1;
      }
    }
  }

  const fromLiveTelemetry = selected.length > 0;
  if (!fromLiveTelemetry) {
    return {
      mode,
      exercises: catalogExercises.slice(0, limit),
      priorTimingsById: {},
      missedCount: 0,
      slowCount: 0,
      outlierCount: 0,
      fromLiveTelemetry: false,
    };
  }

  return {
    mode,
    exercises: selected,
    priorTimingsById,
    missedCount,
    slowCount,
    outlierCount,
    fromLiveTelemetry: true,
  };
}

export interface CreateWoodpeckerRunOptions {
  module: ModuleSpec;
  exercises: readonly WoodpeckerPuzzleExerciseSpec[];
  cycleNumber?: WoodpeckerCycleNumber | null;
  existingCycle?: WoodpeckerCycleRecord | null;
  cycle1BaselineAvgSec?: number | null;
  batchSize?: number;
  bottleneckMode?: BottleneckQueueMode | null;
  priorTimingsById?: Readonly<Record<string, number>>;
}

function createWoodpeckerItemState(
  exercise: WoodpeckerPuzzleExerciseSpec,
  priorTimeMs: number | null,
): WoodpeckerItemState {
  return {
    exercise,
    currentFen: exercise.fen,
    plyIndex: 0,
    status: 'active',
    wrongMovesCount: 0,
    firstTry: true,
    blindGuessFlagged: false,
    timeSpentMs: 0,
    lastMove: null,
    lastOpponentReply: null,
    lastWrongMoveSan: null,
    moveHistory: [],
    solutionRevealed: false,
    flaggedForVault: false,
    timedOut: false,
    priorTimeMs,
  };
}

export function createWoodpeckerRun(options: CreateWoodpeckerRunOptions): WoodpeckerRunState {
  const {
    module,
    exercises,
    cycleNumber = getCycleNumberForModule(module.moduleId),
    existingCycle = null,
    cycle1BaselineAvgSec = null,
    batchSize = WOODPECKER_BATCH_CHECKPOINT_SIZE,
    bottleneckMode = getBottleneckModeForModule(module.moduleId),
    priorTimingsById = {},
  } = options;

  const canResume =
    cycleNumber !== null &&
    existingCycle !== null &&
    existingCycle.cycleNumber === cycleNumber &&
    existingCycle.status === 'in_progress';

  const completedIds = canResume
    ? new Set(Object.keys(existingCycle.exerciseTimingsMs))
    : new Set<string>();

  const remainingExercises = canResume
    ? exercises.filter((ex) => !completedIds.has(ex.exerciseId))
    : [...exercises];

  const resolvedExercises =
    remainingExercises.length > 0 ? remainingExercises : [...exercises];

  const items = resolvedExercises.map((ex) =>
    createWoodpeckerItemState(ex, priorTimingsById[ex.exerciseId] ?? null),
  );

  const deckSize = canResume
    ? existingCycle.deckSize
    : Math.max(1, Math.min(WOODPECKER_DEFAULT_DECK_SIZE, exercises.length));

  return {
    moduleId: module.moduleId,
    cycleNumber,
    bottleneckMode,
    sessionType: resolveWoodpeckerSessionType(module, cycleNumber),
    deckSize,
    batchSize: Math.max(1, Math.min(100, batchSize)),
    resumedCompletedCount: canResume ? existingCycle.completedCount : 0,
    resumedCorrectCount: canResume ? existingCycle.correctCount : 0,
    resumedActiveElapsedSec: canResume ? existingCycle.activeElapsedSec : 0,
    resumedCheckpointsCount: canResume ? existingCycle.batchCheckpointsCount : 0,
    cycle1BaselineAvgSec,
    items,
    currentIndex: 0,
    pendingBatchAttempts: [],
    pendingBatchElapsedMs: 0,
    checkpointsSaved: canResume ? existingCycle.batchCheckpointsCount : 0,
    consecutiveBlindGuesses: 0,
    totalBlindGuesses: canResume ? existingCycle.blindGuessCount : 0,
    blindGuessPenaltyPts: 0,
    blindGuessAlertActive: false,
    lastBlindGuessMs: null,
    runStatus: items.length > 0 ? 'running' : 'completed',
    moduleTimedOut: false,
    totalElapsedSec: 0,
  };
}

export function getActiveWoodpeckerItem(state: WoodpeckerRunState): WoodpeckerItemState | null {
  return state.items[state.currentIndex] ?? null;
}

export function buildWoodpeckerSolutionArrow(item: WoodpeckerItemState): ArrowHint | null {
  if (!item.solutionRevealed) {
    return null;
  }
  const expectedUci = item.exercise.solutionTree.uciMoves[item.plyIndex];
  if (!expectedUci || expectedUci.length < 4) {
    return null;
  }
  return {
    from: expectedUci.slice(0, 2),
    to: expectedUci.slice(2, 4),
    color: 'amber',
  };
}

function resolveWoodpeckerMoveUci(
  fen: string,
  from: SquareCoord,
  to: SquareCoord,
  expectedUci: string | undefined,
  altMoves: readonly string[],
  explicitPromotion?: 'q' | 'r' | 'b' | 'n',
): string | null {
  try {
    const chess = new Chess(fen);
    const matching = chess
      .moves({ square: from as Square, verbose: true })
      .filter((mv) => mv.to === to);
    if (matching.length === 0) {
      return null;
    }
    const promoMoves = matching.filter((mv) => Boolean(mv.promotion));
    if (promoMoves.length === 0) {
      return `${from}${to}`.toLowerCase();
    }
    if (explicitPromotion) {
      const explicitUci = `${from}${to}${explicitPromotion}`.toLowerCase();
      return promoMoves.some((mv) => mv.promotion === explicitPromotion) ? explicitUci : null;
    }
    const base = `${from}${to}`.toLowerCase();
    const expectedNorm = expectedUci?.toLowerCase() ?? '';
    if (expectedNorm.length === 5 && expectedNorm.startsWith(base)) {
      const targetPromo = expectedNorm[4];
      if (promoMoves.some((mv) => mv.promotion === targetPromo)) {
        return expectedNorm;
      }
    }
    for (const alt of altMoves) {
      const altNorm = alt.toLowerCase();
      if (altNorm.length === 5 && altNorm.startsWith(base)) {
        const targetPromo = altNorm[4];
        if (promoMoves.some((mv) => mv.promotion === targetPromo)) {
          return altNorm;
        }
      }
    }
    return `${base}q`;
  } catch {
    return null;
  }
}

function toWoodpeckerAttempt(item: WoodpeckerItemState): WoodpeckerPuzzleAttempt {
  return {
    exerciseId: item.exercise.exerciseId,
    deckIndex: item.exercise.deckIndex ?? null,
    solved: item.status === 'solved',
    firstTry: item.status === 'solved' && item.firstTry && item.wrongMovesCount === 0,
    timeSpentMs: Math.max(50, Math.round(item.timeSpentMs)),
    wrongMovesCount: item.wrongMovesCount,
    blindGuessFlagged: item.blindGuessFlagged,
  };
}

function updateItem(
  state: WoodpeckerRunState,
  index: number,
  nextItem: WoodpeckerItemState,
): WoodpeckerItemState[] {
  return state.items.map((item, idx) => (idx === index ? nextItem : item));
}

export function submitWoodpeckerMove(
  state: WoodpeckerRunState,
  from: SquareCoord,
  to: SquareCoord,
  itemElapsedMs: number,
  promotion?: 'q' | 'r' | 'b' | 'n',
): WoodpeckerMoveOutcome {
  const active = getActiveWoodpeckerItem(state);
  if (!active || state.runStatus !== 'running' || active.status !== 'active') {
    return {
      kind: 'illegal',
      state,
      playerMoveSan: null,
      opponentReplySan: null,
      isCapture: false,
      blindGuessTriggered: false,
      blindGuessStreakAlert: false,
      shouldCheckpointBatch: false,
    };
  }

  const uciLine = active.exercise.solutionTree.uciMoves.map((mv) => mv.trim().toLowerCase());
  const altFirstMoves = active.exercise.solutionTree.altWinningMoves.map((mv) =>
    mv.trim().toLowerCase(),
  );
  const expectedUci = uciLine[active.plyIndex];

  const candidateUci = resolveWoodpeckerMoveUci(
    active.currentFen,
    from,
    to,
    expectedUci,
    active.plyIndex === 0 ? altFirstMoves : [],
    promotion,
  );
  if (!candidateUci) {
    return {
      kind: 'illegal',
      state,
      playerMoveSan: null,
      opponentReplySan: null,
      isCapture: false,
      blindGuessTriggered: false,
      blindGuessStreakAlert: false,
      shouldCheckpointBatch: false,
    };
  }

  const applied = validateAndApplyMove(active.currentFen, candidateUci);
  if (!applied) {
    return {
      kind: 'illegal',
      state,
      playerMoveSan: null,
      opponentReplySan: null,
      isCapture: false,
      blindGuessTriggered: false,
      blindGuessStreakAlert: false,
      shouldCheckpointBatch: false,
    };
  }

  const normalized = applied.moveUci.toLowerCase();
  const isCapture = applied.captured !== null;
  const elapsedMs = Math.max(50, Math.round(itemElapsedMs));
  const matchedPrimary = expectedUci !== undefined && normalized === expectedUci;
  const matchedAlt =
    !matchedPrimary && active.plyIndex === 0 && altFirstMoves.includes(normalized);

  if (!matchedPrimary && !matchedAlt) {
    const isBlindGuess = elapsedMs < WOODPECKER_BLIND_GUESS_MS_THRESHOLD;
    const nextConsecutiveBlind = isBlindGuess ? state.consecutiveBlindGuesses + 1 : 0;
    const nextTotalBlind = state.totalBlindGuesses + (isBlindGuess ? 1 : 0);
    const nextPenaltyPts =
      state.blindGuessPenaltyPts + (isBlindGuess ? WOODPECKER_BLIND_GUESS_PENALTY_PTS : 0);
    const streakAlert = nextConsecutiveBlind >= WOODPECKER_BLIND_GUESS_STREAK_ALERT;

    const failedItem: WoodpeckerItemState = {
      ...active,
      status: 'failed',
      wrongMovesCount: active.wrongMovesCount + 1,
      firstTry: false,
      blindGuessFlagged: active.blindGuessFlagged || isBlindGuess,
      timeSpentMs: elapsedMs,
      lastWrongMoveSan: applied.moveSan,
      solutionRevealed: true,
    };

    const nextPending = [...state.pendingBatchAttempts, toWoodpeckerAttempt(failedItem)];
    const nextState: WoodpeckerRunState = {
      ...state,
      items: updateItem(state, state.currentIndex, failedItem),
      pendingBatchAttempts: nextPending,
      pendingBatchElapsedMs: state.pendingBatchElapsedMs + elapsedMs,
      consecutiveBlindGuesses: nextConsecutiveBlind,
      totalBlindGuesses: nextTotalBlind,
      blindGuessPenaltyPts: nextPenaltyPts,
      blindGuessAlertActive: isBlindGuess,
      lastBlindGuessMs: isBlindGuess ? elapsedMs : state.lastBlindGuessMs,
    };

    return {
      kind: 'wrong_failed',
      state: nextState,
      playerMoveSan: applied.moveSan,
      opponentReplySan: null,
      isCapture,
      blindGuessTriggered: isBlindGuess,
      blindGuessStreakAlert: streakAlert,
      shouldCheckpointBatch:
        state.cycleNumber !== null && nextPending.length >= state.batchSize,
    };
  }

  const playedMove: PuzzlePlayedMove = {
    from: applied.from,
    to: applied.to,
    san: applied.moveSan,
    uci: normalized,
  };
  const nextHistory = [...active.moveHistory, applied.moveSan];

  if (matchedAlt || active.plyIndex + 1 >= uciLine.length) {
    const solvedItem: WoodpeckerItemState = {
      ...active,
      currentFen: applied.afterFen,
      plyIndex: matchedAlt ? uciLine.length : active.plyIndex + 1,
      status: 'solved',
      timeSpentMs: elapsedMs,
      lastMove: playedMove,
      lastOpponentReply: null,
      lastWrongMoveSan: null,
      moveHistory: nextHistory,
    };
    const nextPending = [...state.pendingBatchAttempts, toWoodpeckerAttempt(solvedItem)];
    const nextState: WoodpeckerRunState = {
      ...state,
      items: updateItem(state, state.currentIndex, solvedItem),
      pendingBatchAttempts: nextPending,
      pendingBatchElapsedMs: state.pendingBatchElapsedMs + elapsedMs,
      consecutiveBlindGuesses: 0,
      blindGuessAlertActive: false,
    };

    return {
      kind: 'solved',
      state: nextState,
      playerMoveSan: applied.moveSan,
      opponentReplySan: null,
      isCapture,
      blindGuessTriggered: false,
      blindGuessStreakAlert: false,
      shouldCheckpointBatch:
        state.cycleNumber !== null && nextPending.length >= state.batchSize,
    };
  }

  const replyUci = uciLine[active.plyIndex + 1];
  const appliedReply = replyUci ? validateAndApplyMove(applied.afterFen, replyUci) : null;
  if (!appliedReply) {
    const solvedItem: WoodpeckerItemState = {
      ...active,
      currentFen: applied.afterFen,
      plyIndex: uciLine.length,
      status: 'solved',
      timeSpentMs: elapsedMs,
      lastMove: playedMove,
      lastOpponentReply: null,
      lastWrongMoveSan: null,
      moveHistory: nextHistory,
    };
    const nextPending = [...state.pendingBatchAttempts, toWoodpeckerAttempt(solvedItem)];
    const nextState: WoodpeckerRunState = {
      ...state,
      items: updateItem(state, state.currentIndex, solvedItem),
      pendingBatchAttempts: nextPending,
      pendingBatchElapsedMs: state.pendingBatchElapsedMs + elapsedMs,
      consecutiveBlindGuesses: 0,
      blindGuessAlertActive: false,
    };
    return {
      kind: 'solved',
      state: nextState,
      playerMoveSan: applied.moveSan,
      opponentReplySan: null,
      isCapture,
      blindGuessTriggered: false,
      blindGuessStreakAlert: false,
      shouldCheckpointBatch:
        state.cycleNumber !== null && nextPending.length >= state.batchSize,
    };
  }

  const replyMove: PuzzlePlayedMove = {
    from: appliedReply.from,
    to: appliedReply.to,
    san: appliedReply.moveSan,
    uci: appliedReply.moveUci.toLowerCase(),
  };
  const nextPlyIndex = active.plyIndex + 2;
  const lineFinished = nextPlyIndex >= uciLine.length;

  const updatedItem: WoodpeckerItemState = {
    ...active,
    currentFen: appliedReply.afterFen,
    plyIndex: nextPlyIndex,
    status: lineFinished ? 'solved' : 'active',
    timeSpentMs: lineFinished ? elapsedMs : active.timeSpentMs,
    lastMove: replyMove,
    lastOpponentReply: replyMove,
    lastWrongMoveSan: null,
    moveHistory: [...nextHistory, appliedReply.moveSan],
  };

  const nextPending = lineFinished
    ? [...state.pendingBatchAttempts, toWoodpeckerAttempt(updatedItem)]
    : state.pendingBatchAttempts;

  const nextState: WoodpeckerRunState = {
    ...state,
    items: updateItem(state, state.currentIndex, updatedItem),
    pendingBatchAttempts: nextPending,
    pendingBatchElapsedMs: lineFinished
      ? state.pendingBatchElapsedMs + elapsedMs
      : state.pendingBatchElapsedMs,
    consecutiveBlindGuesses: lineFinished ? 0 : state.consecutiveBlindGuesses,
    blindGuessAlertActive: false,
  };

  return {
    kind: lineFinished ? 'solved' : 'correct_step',
    state: nextState,
    playerMoveSan: applied.moveSan,
    opponentReplySan: appliedReply.moveSan,
    isCapture,
    blindGuessTriggered: false,
    blindGuessStreakAlert: false,
    shouldCheckpointBatch:
      lineFinished && state.cycleNumber !== null && nextPending.length >= state.batchSize,
  };
}

export function skipWoodpeckerItem(
  state: WoodpeckerRunState,
  itemElapsedMs: number,
): { state: WoodpeckerRunState; shouldCheckpointBatch: boolean } {
  const active = getActiveWoodpeckerItem(state);
  if (!active || state.runStatus !== 'running' || active.status !== 'active') {
    return { state, shouldCheckpointBatch: false };
  }
  const elapsedMs = Math.max(100, Math.round(itemElapsedMs));
  const failedItem: WoodpeckerItemState = {
    ...active,
    status: 'failed',
    wrongMovesCount: Math.max(1, active.wrongMovesCount),
    firstTry: false,
    timeSpentMs: elapsedMs,
    solutionRevealed: true,
  };
  const nextPending = [...state.pendingBatchAttempts, toWoodpeckerAttempt(failedItem)];
  const nextState: WoodpeckerRunState = {
    ...state,
    items: updateItem(state, state.currentIndex, failedItem),
    pendingBatchAttempts: nextPending,
    pendingBatchElapsedMs: state.pendingBatchElapsedMs + elapsedMs,
    consecutiveBlindGuesses: 0,
    blindGuessAlertActive: false,
  };
  return {
    state: nextState,
    shouldCheckpointBatch:
      state.cycleNumber !== null && nextPending.length >= state.batchSize,
  };
}

export function toggleWoodpeckerVaultFlag(
  state: WoodpeckerRunState,
  index?: number,
): WoodpeckerRunState {
  const targetIdx = index ?? state.currentIndex;
  const target = state.items[targetIdx];
  if (!target) {
    return state;
  }
  const updated: WoodpeckerItemState = {
    ...target,
    flaggedForVault: !target.flaggedForVault,
  };
  return {
    ...state,
    items: updateItem(state, targetIdx, updated),
  };
}

export function applyWoodpeckerModuleTimeout(
  state: WoodpeckerRunState,
  activeItemElapsedMs: number,
  totalElapsedSec: number,
): WoodpeckerRunState {
  if (state.runStatus === 'completed') {
    return state;
  }
  const updatedItems = state.items.map((item, idx) => {
    if (item.status !== 'active') {
      return item;
    }
    return {
      ...item,
      status: 'failed' as const,
      firstTry: false,
      timedOut: true,
      solutionRevealed: true,
      timeSpentMs:
        idx === state.currentIndex ? Math.max(100, Math.round(activeItemElapsedMs)) : 100,
    };
  });
  return {
    ...state,
    items: updatedItems,
    runStatus: 'completed',
    moduleTimedOut: true,
    totalElapsedSec: Math.max(1, Math.round(totalElapsedSec)),
  };
}

export function advanceWoodpeckerItem(
  state: WoodpeckerRunState,
  totalElapsedSec = state.totalElapsedSec,
): WoodpeckerRunState {
  if (state.runStatus === 'completed') {
    return state;
  }
  const nextIndex = state.currentIndex + 1;
  if (nextIndex >= state.items.length) {
    return {
      ...state,
      runStatus: 'completed',
      totalElapsedSec: Math.max(0, Math.round(totalElapsedSec)),
    };
  }
  return {
    ...state,
    currentIndex: nextIndex,
    totalElapsedSec: Math.max(0, Math.round(totalElapsedSec)),
  };
}

export function buildWoodpeckerBatchPayload(
  state: WoodpeckerRunState,
  batchId: string,
  resetCycle = false,
): WoodpeckerBatchCreateRequest | null {
  if (state.pendingBatchAttempts.length === 0) {
    return null;
  }
  const attempts = state.pendingBatchAttempts.slice(0, 100);
  const activeElapsedSec = Math.max(
    1,
    Math.round(state.pendingBatchElapsedMs / 1000),
  );
  return {
    batchId,
    deckSize: Math.max(
      1,
      Math.min(
        WOODPECKER_DEFAULT_DECK_SIZE,
        Math.max(state.deckSize, state.resumedCompletedCount + attempts.length),
      ),
    ),
    attempts,
    activeElapsedSec,
    resetCycle,
  };
}

export function applyCheckpointedBatch(
  state: WoodpeckerRunState,
  flushedCount: number,
  response?: WoodpeckerBatchResponse,
): WoodpeckerRunState {
  const remaining = state.pendingBatchAttempts.slice(flushedCount);
  const remainingMs = remaining.reduce((sum, item) => sum + item.timeSpentMs, 0);
  return {
    ...state,
    pendingBatchAttempts: remaining,
    pendingBatchElapsedMs: remainingMs,
    checkpointsSaved: response
      ? response.cycle.batchCheckpointsCount
      : state.checkpointsSaved + 1,
  };
}

export function summarizeWoodpeckerRun(
  state: WoodpeckerRunState,
  module: ModuleSpec,
  durationSec: number,
): WoodpeckerRunSummary {
  const finishedItems = state.items.filter((item) => item.status !== 'active');
  const totalCount = finishedItems.length > 0 ? finishedItems.length : state.items.length;
  const solvedCount = state.items.filter((item) => item.status === 'solved').length;
  const accuracyPct =
    totalCount > 0 ? Math.round((1000 * solvedCount) / totalCount) / 10 : 0;

  const totalSolveMs = state.items.reduce((sum, item) => sum + item.timeSpentMs, 0);
  const avgSolveTimeSec =
    totalCount > 0 && totalSolveMs > 0
      ? Math.round((totalSolveMs / totalCount / 1000) * 100) / 100
      : durationSec > 0 && totalCount > 0
        ? Math.round((durationSec / totalCount) * 100) / 100
        : 0;

  const speedCompressionRatio = computeSpeedCompressionRatio(
    state.cycleNumber,
    avgSolveTimeSec,
    state.cycle1BaselineAvgSec,
  );

  // Raw accuracy minus anti-guessing penalty points (bounded 0..100)
  const rawScore = Math.round(accuracyPct) - state.blindGuessPenaltyPts;
  const score100 = Math.max(0, Math.min(100, rawScore));
  const stars = computePuzzleStars(score100, module.exitGate.starRubric);

  const gate = module.exitGate;
  const minAcc =
    gate.minAccuracyPct ??
    (gate.ruleType === 'woodpecker_sprint' ? WOODPECKER_SINGLE_DAY_MIN_ACCURACY_PCT : 75);
  const minScore = gate.minScore100 ?? gate.starRubric.oneStarMin;

  let passedGate = true;
  if (
    state.moduleTimedOut ||
    (gate.timeLimitSec !== null && gate.timeLimitSec !== undefined && durationSec > gate.timeLimitSec)
  ) {
    passedGate = false;
  } else if (gate.ruleType === 'woodpecker_sprint' || gate.ruleType === 'diagnostic_accuracy') {
    passedGate = accuracyPct >= minAcc;
  } else {
    passedGate = score100 >= minScore && accuracyPct >= minAcc;
  }

  const attempts: CurriculumExerciseAttempt[] = state.items.map((item) => ({
    exerciseId: item.exercise.exerciseId,
    solved: item.status === 'solved' && !item.timedOut,
    mistakesCount: item.wrongMovesCount,
    hintsUsed: 0,
    solveTimeMs: Math.max(100, Math.round(item.timeSpentMs || 100)),
    timedOut: item.timedOut,
    blundered: item.status !== 'solved' || item.blindGuessFlagged,
    flaggedForVault: item.flaggedForVault || item.blindGuessFlagged,
  }));

  return {
    score100,
    stars,
    accuracyPct,
    solvedCount,
    totalCount,
    avgSolveTimeSec,
    speedCompressionRatio,
    totalBlindGuesses: state.totalBlindGuesses,
    blindGuessPenaltyPts: state.blindGuessPenaltyPts,
    sessionType: state.sessionType,
    sprintExempt: state.sessionType === 'woodpecker_sprint',
    passedGate,
    attempts,
  };
}

export function buildWoodpeckerSessionPayload(
  state: WoodpeckerRunState,
  module: ModuleSpec,
  sessionId: string,
  durationSec: number,
): CurriculumSessionCreateRequest {
  const summary = summarizeWoodpeckerRun(state, module, durationSec);
  return {
    sessionId,
    moduleId: module.moduleId,
    durationSec: Math.max(1, Math.round(durationSec)),
    hintsUsed: 0,
    completedLesson: true,
    sessionType: summary.sessionType,
    attempts: summary.attempts,
  };
}

/** Deterministic offline fallback helpers mirroring backend woodpecker_engine.py. */
export function buildOfflineWoodpeckerList(
  cyclesMap: ReadonlyMap<number, WoodpeckerCycleRecord>,
  nowMs = Date.now(),
): WoodpeckerCyclesListResponse {
  const cycle1 = cyclesMap.get(1) ?? null;
  const cycle1Avg =
    cycle1 && cycle1.completedCount > 0 && cycle1.avgSolveTimeSec > 0
      ? cycle1.avgSolveTimeSec
      : null;

  const projected: WoodpeckerCycleRecord[] = Array.from(cyclesMap.values())
    .map((cycle) => {
      const deadlineMs =
        Date.parse(cycle.startedAt) + cycle.targetWindowHours * 3600 * 1000;
      const remainingSec =
        cycle.status === 'completed'
          ? 0
          : Math.max(0, Math.floor((deadlineMs - nowMs) / 1000));
      const status =
        cycle.status === 'in_progress' && remainingSec === 0 ? 'expired' : cycle.status;
      return {
        ...cycle,
        status,
        windowDeadlineAt: new Date(deadlineMs).toISOString(),
        windowRemainingSec: status === 'expired' ? 0 : remainingSec,
        speedCompressionRatio: computeSpeedCompressionRatio(
          cycle.cycleNumber,
          cycle.avgSolveTimeSec,
          cycle1Avg,
        ),
      };
    })
    .sort((a, b) => b.cycleNumber - a.cycleNumber);

  const activeCycle = projected.find((item) => item.status === 'in_progress')?.cycleNumber ?? null;
  const latestCompleted =
    projected.find((item) => item.status === 'completed')?.cycleNumber ?? null;
  const recommendedNext =
    activeCycle ??
    (latestCompleted !== null ? Math.min(WOODPECKER_TOTAL_CYCLES, latestCompleted + 1) : 1);

  const bottleneckSource = projected.find((item) => item.bottleneckIds.length > 0);
  const ratios = projected
    .map((item) => item.speedCompressionRatio)
    .filter((val): val is number => val !== null && val !== undefined);
  const bestRatio = ratios.length > 0 ? Math.max(...ratios) : null;

  const singleDayVerified = projected.some(
    (item) =>
      (item.cycleNumber === 6 || item.cycleNumber === 7) &&
      item.status === 'completed' &&
      item.accuracyPct >= WOODPECKER_SINGLE_DAY_MIN_ACCURACY_PCT,
  );

  return {
    cycles: projected,
    activeCycleNumber: activeCycle,
    latestCompletedCycleNumber: latestCompleted,
    recommendedNextCycleNumber: recommendedNext,
    totalCycles: WOODPECKER_TOTAL_CYCLES,
    targetWindows: [...WOODPECKER_WINDOW_SPECS],
    bottleneckQueueIds: bottleneckSource ? [...bottleneckSource.bottleneckIds] : [],
    cycle1BaselineAvgSec: cycle1Avg,
    bestSpeedCompressionRatio: bestRatio,
    singleDaySprintVerified: singleDayVerified,
  };
}

export function applyOfflineWoodpeckerBatch(
  cyclesMap: Map<number, WoodpeckerCycleRecord>,
  cycleNumber: number,
  payload: WoodpeckerBatchCreateRequest,
  nowIso = new Date().toISOString(),
): WoodpeckerBatchResponse {
  const clampedCycle = Math.max(1, Math.min(7, cycleNumber)) as WoodpeckerCycleNumber;
  const spec = getWindowSpec(clampedCycle);
  const existing = cyclesMap.get(clampedCycle) ?? null;
  const cycle1 = clampedCycle > 1 ? (cyclesMap.get(1) ?? null) : null;
  const cycle1Avg =
    cycle1 && cycle1.completedCount > 0 && cycle1.avgSolveTimeSec > 0
      ? cycle1.avgSolveTimeSec
      : null;

  if (
    existing &&
    !payload.resetCycle &&
    (existing.lastBatchId === payload.batchId ||
      existing.processedBatchIds.includes(payload.batchId))
  ) {
    const batchCorrect = payload.attempts.filter((a) => a.solved && a.firstTry).length;
    return {
      cycle: existing,
      batchId: payload.batchId,
      idempotentReplay: true,
      acceptedAttemptsCount: 0,
      duplicateExercisesSkipped: payload.attempts.length,
      batchCorrectCount: batchCorrect,
      batchAccuracyPct:
        payload.attempts.length > 0
          ? Math.round((1000 * batchCorrect) / payload.attempts.length) / 10
          : 0,
      blindGuessDetectedInBatch: payload.attempts.filter((a) => a.blindGuessFlagged).length,
      blindGuessWarning: false,
      cycleCompletedNow: false,
      cycleExpiredNow: false,
      windowCompressionFactor: spec.windowCompressionFactor,
      accuracyDeltaVsCycle1:
        cycle1 ? Math.round((existing.accuracyPct - cycle1.accuracyPct) * 10) / 10 : null,
      recordedAt: existing.updatedAt,
    };
  }

  const baseTimings: Record<string, number> =
    existing && !payload.resetCycle ? { ...existing.exerciseTimingsMs } : {};
  const missedSet = new Set<string>(
    existing && !payload.resetCycle ? existing.missedExerciseIds : [],
  );
  const processedBatchIds =
    existing && !payload.resetCycle ? [...existing.processedBatchIds] : [];
  const startedAt = existing && !payload.resetCycle ? existing.startedAt : nowIso;
  const deckSize = existing && !payload.resetCycle ? existing.deckSize : payload.deckSize;

  let completedCount = existing && !payload.resetCycle ? existing.completedCount : 0;
  let correctCount = existing && !payload.resetCycle ? existing.correctCount : 0;
  let blindGuessCount = existing && !payload.resetCycle ? existing.blindGuessCount : 0;
  let activeElapsedSec = existing && !payload.resetCycle ? existing.activeElapsedSec : 0;
  const batchCheckpointsCount =
    (existing && !payload.resetCycle ? existing.batchCheckpointsCount : 0) + 1;

  let accepted = 0;
  let duplicatesSkipped = 0;
  let batchCorrect = 0;
  let batchBlind = 0;
  let blindStreak = 0;
  let maxBlindStreak = 0;
  let batchMs = 0;

  for (const attempt of payload.attempts) {
    if (baseTimings[attempt.exerciseId] !== undefined) {
      duplicatesSkipped += 1;
      continue;
    }
    accepted += 1;
    baseTimings[attempt.exerciseId] = attempt.timeSpentMs;
    batchMs += attempt.timeSpentMs;
    const firstTryOk = attempt.solved && attempt.firstTry;
    if (firstTryOk) {
      batchCorrect += 1;
    } else {
      missedSet.add(attempt.exerciseId);
    }
    const isBlind =
      attempt.blindGuessFlagged ||
      ((!firstTryOk || attempt.wrongMovesCount > 0) &&
        attempt.timeSpentMs < WOODPECKER_BLIND_GUESS_MS_THRESHOLD);
    if (isBlind) {
      batchBlind += 1;
      blindStreak += 1;
      if (blindStreak > maxBlindStreak) {
        maxBlindStreak = blindStreak;
      }
    } else {
      blindStreak = 0;
    }
  }

  completedCount += accepted;
  correctCount += batchCorrect;
  blindGuessCount += batchBlind;
  activeElapsedSec += payload.activeElapsedSec ?? Math.round(batchMs / 1000);
  if (!processedBatchIds.includes(payload.batchId)) {
    processedBatchIds.push(payload.batchId);
  }

  const accuracyPct =
    completedCount > 0 ? Math.round((1000 * correctCount) / completedCount) / 10 : 0;
  const avgSolveTimeSec =
    completedCount > 0 && activeElapsedSec > 0
      ? Math.round((activeElapsedSec / completedCount) * 100) / 100
      : 0;
  const speedRatio = computeSpeedCompressionRatio(clampedCycle, avgSolveTimeSec, cycle1Avg);

  const timedEntries = Object.entries(baseTimings);
  const slowCount = Math.ceil(timedEntries.length * WOODPECKER_BOTTLENECK_TOP_PCT);
  const slowestIds = timedEntries
    .sort((a, b) => b[1] - a[1] || a[0].localeCompare(b[0]))
    .slice(0, slowCount)
    .map(([id]) => id);
  const bottleneckIds = Array.from(
    new Set([...Array.from(missedSet), ...slowestIds]),
  ).slice(0, WOODPECKER_MAX_BOTTLENECK_IDS);

  const deadlineMs = Date.parse(startedAt) + spec.targetWindowHours * 3600 * 1000;
  const remainingSec = Math.max(0, Math.floor((deadlineMs - Date.parse(nowIso)) / 1000));
  const completedNow = completedCount >= deckSize;

  const updatedCycle: WoodpeckerCycleRecord = {
    id: `dev-local-player__c${clampedCycle}`,
    uid: 'dev-local-player',
    cycleNumber: clampedCycle,
    status: completedNow ? 'completed' : 'in_progress',
    deckSize,
    completedCount,
    correctCount,
    accuracyPct,
    targetWindowHours: spec.targetWindowHours,
    activeElapsedSec,
    batchCheckpointsCount,
    bottleneckIds,
    startedAt,
    completedAt: completedNow ? nowIso : null,
    updatedAt: nowIso,
    lastBatchId: payload.batchId,
    processedBatchIds,
    missedExerciseIds: Array.from(missedSet).sort(),
    exerciseTimingsMs: baseTimings,
    blindGuessCount,
    avgSolveTimeSec,
    speedCompressionRatio: speedRatio,
    windowDeadlineAt: new Date(deadlineMs).toISOString(),
    windowRemainingSec: completedNow ? 0 : remainingSec,
  };

  cyclesMap.set(clampedCycle, updatedCycle);

  return {
    cycle: updatedCycle,
    batchId: payload.batchId,
    idempotentReplay: false,
    acceptedAttemptsCount: accepted,
    duplicateExercisesSkipped: duplicatesSkipped,
    batchCorrectCount: batchCorrect,
    batchAccuracyPct:
      accepted > 0 ? Math.round((1000 * batchCorrect) / accepted) / 10 : 0,
    blindGuessDetectedInBatch: batchBlind,
    blindGuessWarning: maxBlindStreak >= WOODPECKER_BLIND_GUESS_STREAK_ALERT,
    cycleCompletedNow: completedNow,
    cycleExpiredNow: false,
    windowCompressionFactor: spec.windowCompressionFactor,
    accuracyDeltaVsCycle1:
      cycle1 ? Math.round((accuracyPct - cycle1.accuracyPct) * 10) / 10 : null,
    recordedAt: nowIso,
  };
}
