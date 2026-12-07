import { Chess } from 'chess.js';
import type {
  CanonicalImbalanceCategory,
  CurriculumExerciseAttempt,
  CurriculumExerciseItem,
  FavoredSide,
  ImbalanceCategory,
  ImbalanceExerciseSpec,
  ImbalancePlanOption,
  ModuleSpec,
  StarRubric,
} from '../shared/types';
import { isImbalanceExercise } from '../shared/types';
import type { ArrowHint, SquareCoord } from './chessTypes';

/** Canonical 7 Silman Imbalances used across Phase 4 IMBALANCE_TAGGER drills (REQ-IMB-002). */
export const CANONICAL_SEVEN_IMBALANCES: readonly CanonicalImbalanceCategory[] = [
  'superior_minor_piece',
  'pawn_structure',
  'space',
  'material',
  'control_of_key_files_squares',
  'lead_in_development',
  'initiative',
] as const;

/** Default per-item diagnostic clock in seconds (REQ-IMB-002). */
export const DEFAULT_IMBALANCE_TIME_LIMIT_SEC = 60;
/** Maximum number of primary imbalances a learner may tag per position. */
export const MAX_SELECTED_IMBALANCES = 2;
/** Maximum item score scale (mirrors backend CurriculumExerciseAttempt.maxPoints <= 100). */
export const IMBALANCE_MAX_POINTS = 100;
/** Points awarded for exact top-2 imbalance identification. */
export const IMBALANCE_MATCH_MAX_POINTS = 40;
/** Points awarded for identifying the favored side (White / Black / Equal). */
export const IMBALANCE_SIDE_MAX_POINTS = 20;
/** Points awarded for committing to the strongest strategic plan. */
export const IMBALANCE_PLAN_MAX_POINTS = 40;
/** Tactical safety penalty applied when a chosen plan/move walks into a concrete refutation. */
export const IMBALANCE_TACTICAL_PENALTY = 20;
/** Per-hint score deduction on non-diagnostic guided drills. */
export const IMBALANCE_HINT_PENALTY = 10;
/** Minimum item score (plus correct plan, non-timeout) to mark an item solved. */
export const IMBALANCE_ITEM_PASS_MIN_POINTS = 70;
/** Default minimum accuracy percentage for Phase 4 diagnostic gates. */
export const IMBALANCE_DEFAULT_MIN_ACCURACY_PCT = 80;

export interface ImbalanceSubmissionInput {
  selectedImbalances: readonly ImbalanceCategory[];
  selectedFavoredSide: FavoredSide | null;
  selectedOptionId: string | null;
  committedMoveUci?: string | null;
  hintsUsed?: number;
  timedOut?: boolean;
}

export interface ImbalanceEvaluationResult {
  pointsEarned: number;
  maxPoints: number;
  imbalancePoints: number;
  favoredSidePoints: number;
  planPoints: number;
  tacticalPenalty: number;
  hintPenalty: number;
  matchedImbalances: ImbalanceCategory[];
  wrongImbalances: ImbalanceCategory[];
  missedImbalances: ImbalanceCategory[];
  favoredSideCorrect: boolean;
  planCorrect: boolean;
  tacticalBlunder: boolean;
  refutationUci: string[];
  correctOption: ImbalancePlanOption;
  selectedOption: ImbalancePlanOption | null;
  solved: boolean;
  timedOut: boolean;
  mistakesCount: number;
  hintsUsed: number;
}

export type ImbalanceGateReasonKey =
  | 'passed'
  | 'hints_exceeded'
  | 'time_exceeded'
  | 'accuracy_below_min'
  | 'score_below_min';

export interface ImbalanceSessionSummary {
  score100: number;
  stars: number;
  accuracyPct: number;
  solvedCount: number;
  totalCount: number;
  totalHintsUsed: number;
  totalMistakes: number;
  blunderCount: number;
  passedGate: boolean;
  gateReasonKey: ImbalanceGateReasonKey;
  gateDetailValue?: number;
  gateRequiredValue?: number;
}

export interface ImbalancePreviewMove {
  from: SquareCoord;
  to: SquareCoord;
  uci: string;
  san: string;
}

/**
 * Returns true when `LessonCardRunner` should mount `ImbalanceTaggerArena`
 * (`learn-arena__imbalance`) for pure or hybrid Phase 4 imbalance modules.
 */
export function requiresImbalanceTaggerRunner(
  exercises: readonly CurriculumExerciseItem[],
): boolean {
  return exercises.some(isImbalanceExercise);
}

/**
 * Enforces zero-hint lockout on diagnostic gates (`IM-4.1.6`, `4.2.6`, `4.3.6`,
 * `4.4.5`, `4.4.6`) and any diagnostic exercise item (REQ-IMB-002).
 */
export function isZeroHintImbalanceModule(
  module: ModuleSpec,
  exercise?: CurriculumExerciseItem | null,
): boolean {
  if (!module.hintsEnabled || module.isDiagnosticMix || module.exitGate.maxHintsAllowed === 0) {
    return true;
  }
  if (exercise && 'isDiagnostic' in exercise && exercise.isDiagnostic) {
    return true;
  }
  return false;
}

/** Returns true for the Phase 4 15-item 7-Imbalance Synthesis Boss (`IM-4.4.6`). */
export function isPhase4BossModule(module: ModuleSpec): boolean {
  return module.moduleId === 'im_4_4_6';
}

/**
 * Toggles an imbalance chip while keeping selection deduplicated and bounded to
 * at most `MAX_SELECTED_IMBALANCES` (2). Selecting a 3rd tag slides the oldest out.
 */
export function toggleImbalanceSelection(
  current: readonly ImbalanceCategory[],
  category: ImbalanceCategory,
  maxCount: number = MAX_SELECTED_IMBALANCES,
): ImbalanceCategory[] {
  const unique = Array.from(new Set(current));
  if (unique.includes(category)) {
    return unique.filter((item) => item !== category);
  }
  const limit = Math.max(1, Math.floor(maxCount));
  if (unique.length >= limit) {
    return [...unique.slice(unique.length - limit + 1), category];
  }
  return [...unique, category];
}

/** Returns legal destination squares for tapping pieces on a standard Phase 4 board. */
export function getImbalanceLegalTargets(fen: string, fromSquare: SquareCoord): SquareCoord[] {
  try {
    const chess = new Chess(fen);
    const moves = chess.moves({
      square: fromSquare as Parameters<Chess['moves']>[0] extends { square?: infer S } ? S : never,
      verbose: true,
    });
    return Array.from(new Set(moves.map((move) => move.to)));
  } catch {
    return [];
  }
}

/** Validates a board click move without mutating external state, returning UCI + SAN. */
export function applyImbalancePreviewMove(
  fen: string,
  fromSquare: SquareCoord,
  toSquare: SquareCoord,
): ImbalancePreviewMove | null {
  try {
    const chess = new Chess(fen);
    const result = chess.move({
      from: fromSquare,
      to: toSquare,
      promotion: 'q',
    });
    if (!result) {
      return null;
    }
    const uci = `${result.from}${result.to}${result.promotion ?? ''}`.toLowerCase();
    return {
      from: result.from,
      to: result.to,
      uci,
      san: result.san,
    };
  } catch {
    return null;
  }
}

/** Formats a UCI coordinate move (e.g. `g8e7`) into readable SAN (`Ne7`) for a given FEN. */
export function formatUciMoveSan(fen: string, uci: string | null | undefined): string | null {
  if (!uci || uci.length < 4) {
    return null;
  }
  const normalized = uci.trim().toLowerCase();
  const from = normalized.slice(0, 2);
  const to = normalized.slice(2, 4);
  const promotion = normalized.length >= 5 ? normalized[4] : undefined;
  try {
    const chess = new Chess(fen);
    const moved = chess.move({
      from,
      to,
      ...(promotion ? { promotion } : {}),
    });
    return moved ? moved.san : uci;
  } catch {
    return uci;
  }
}

/**
 * Finds a plan option whose `candidateUci` matches a board move played by the learner.
 */
export function matchPlanOptionByMove(
  exercise: ImbalanceExerciseSpec,
  moveUci: string | null | undefined,
): ImbalancePlanOption | null {
  if (!moveUci) {
    return null;
  }
  const normalized = moveUci.trim().toLowerCase();
  return (
    exercise.imbalanceConfig.planOptions.find(
      (opt) => opt.candidateUci?.trim().toLowerCase() === normalized,
    ) ?? null
  );
}

/**
 * Deterministic scoring engine for a single `IMBALANCE_TAGGER` submission (REQ-IMB-002):
 * - Top-2 Imbalance Match: 0..40 pts
 * - Favored Side Match:    0..20 pts
 * - Plan Choice Match:     0..40 pts
 * - Tactical Safety:       -20 pts penalty if selected wrong plan has a concrete
 *                          refutation (`refutationUci`) or committed board move violates
 *                          `tacticalSafetyUci`
 * - Hint Penalty:          -10 pts per hint used (non-diagnostic drills only)
 */
export function scoreImbalanceSubmission(
  exercise: ImbalanceExerciseSpec,
  input: ImbalanceSubmissionInput,
): ImbalanceEvaluationResult {
  const config = exercise.imbalanceConfig;
  const correctOption =
    config.planOptions.find((opt) => opt.isCorrect) ?? config.planOptions[0];
  const hintsUsed = Math.max(0, Math.floor(input.hintsUsed ?? 0));
  const timedOut = Boolean(input.timedOut);

  const uniqueSelected = Array.from(new Set(input.selectedImbalances)).slice(
    0,
    MAX_SELECTED_IMBALANCES,
  );
  const targetSet = new Set<ImbalanceCategory>(config.primaryImbalances);
  const matchedImbalances = uniqueSelected.filter((item) => targetSet.has(item));
  const wrongImbalances = uniqueSelected.filter((item) => !targetSet.has(item));
  const selectedSet = new Set<ImbalanceCategory>(uniqueSelected);
  const missedImbalances = config.primaryImbalances.filter((item) => !selectedSet.has(item));

  const targetCount = Math.max(1, config.primaryImbalances.length);
  const rawImbalancePts =
    Math.round((IMBALANCE_MATCH_MAX_POINTS * matchedImbalances.length) / targetCount) -
    (targetCount === 1 && wrongImbalances.length > 0 ? 10 : 0);
  const imbalancePoints = timedOut
    ? 0
    : Math.max(0, Math.min(IMBALANCE_MATCH_MAX_POINTS, rawImbalancePts));

  const favoredSideCorrect = !timedOut && input.selectedFavoredSide === config.favoredSide;
  const favoredSidePoints = favoredSideCorrect ? IMBALANCE_SIDE_MAX_POINTS : 0;

  let selectedOption: ImbalancePlanOption | null = null;
  if (input.selectedOptionId) {
    selectedOption =
      config.planOptions.find((opt) => opt.optionId === input.selectedOptionId) ?? null;
  }
  if (!selectedOption && input.committedMoveUci) {
    selectedOption = matchPlanOptionByMove(exercise, input.committedMoveUci);
  }

  const normalizedMove = input.committedMoveUci?.trim().toLowerCase() ?? null;
  const normalizedSafety = new Set(
    config.tacticalSafetyUci.map((uci) => uci.trim().toLowerCase()),
  );
  const correctCandidateUci = correctOption.candidateUci?.trim().toLowerCase() ?? null;

  const moveMatchesCorrect =
    normalizedMove !== null &&
    (normalizedMove === correctCandidateUci || normalizedSafety.has(normalizedMove));

  const planCorrect =
    !timedOut &&
    (selectedOption !== null ? selectedOption.isCorrect : moveMatchesCorrect);
  const planPoints = planCorrect ? IMBALANCE_PLAN_MAX_POINTS : 0;

  let tacticalBlunder = false;
  let refutationUci: string[] = [];

  if (!timedOut) {
    if (selectedOption && !selectedOption.isCorrect && selectedOption.refutationUci.length > 0) {
      tacticalBlunder = true;
      refutationUci = [...selectedOption.refutationUci];
    } else if (
      normalizedMove !== null &&
      normalizedSafety.size > 0 &&
      !normalizedSafety.has(normalizedMove) &&
      normalizedMove !== correctCandidateUci
    ) {
      tacticalBlunder = true;
      if (selectedOption?.refutationUci.length) {
        refutationUci = [...selectedOption.refutationUci];
      }
    }
  }

  const tacticalPenalty = tacticalBlunder ? IMBALANCE_TACTICAL_PENALTY : 0;
  const hintPenalty = timedOut ? 0 : hintsUsed * IMBALANCE_HINT_PENALTY;

  const pointsEarned = timedOut
    ? 0
    : Math.max(
        0,
        Math.min(
          IMBALANCE_MAX_POINTS,
          imbalancePoints + favoredSidePoints + planPoints - tacticalPenalty - hintPenalty,
        ),
      );

  const solved = !timedOut && planCorrect && pointsEarned >= IMBALANCE_ITEM_PASS_MIN_POINTS;

  let mistakesCount = 0;
  if (timedOut) {
    mistakesCount = 1;
  } else {
    if (matchedImbalances.length < targetCount) {
      mistakesCount += 1;
    }
    if (!favoredSideCorrect) {
      mistakesCount += 1;
    }
    if (!planCorrect) {
      mistakesCount += 1;
    }
  }

  return {
    pointsEarned,
    maxPoints: IMBALANCE_MAX_POINTS,
    imbalancePoints,
    favoredSidePoints,
    planPoints,
    tacticalPenalty,
    hintPenalty,
    matchedImbalances,
    wrongImbalances,
    missedImbalances,
    favoredSideCorrect,
    planCorrect,
    tacticalBlunder,
    refutationUci,
    correctOption,
    selectedOption,
    solved,
    timedOut,
    mistakesCount,
    hintsUsed,
  };
}

/**
 * Builds the `CurriculumExerciseAttempt` payload for backend `POST /api/curriculum/sessions`
 * with explicit `pointsEarned` / `maxPoints: 100` so frontend & backend scores match exactly.
 */
export function buildImbalanceAttemptPayload(
  exercise: ImbalanceExerciseSpec,
  evaluation: ImbalanceEvaluationResult,
  options: {
    solveTimeMs: number;
    flaggedForVault?: boolean;
  },
): CurriculumExerciseAttempt {
  return {
    exerciseId: exercise.exerciseId,
    solved: evaluation.solved,
    mistakesCount: evaluation.mistakesCount,
    hintsUsed: evaluation.hintsUsed,
    solveTimeMs: Math.max(100, Math.round(options.solveTimeMs)),
    timedOut: evaluation.timedOut,
    blundered: evaluation.tacticalBlunder,
    flaggedForVault: Boolean(options.flaggedForVault),
    pointsEarned: evaluation.pointsEarned,
    maxPoints: IMBALANCE_MAX_POINTS,
  };
}

/**
 * Computes a 0..100 explicit `pointsEarned` for inline `SANDBOX_DRILL` / `PUZZLE_GUIDED`
 * attempts inside hybrid Phase 4 modules, matching backend `_score_single_attempt` parity.
 */
export function scoreNonTaggerAttemptPoints(attempt: CurriculumExerciseAttempt): number {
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

/** Maps a 0..100 score onto 0..3 stars using the module's StarRubric. */
export function computeImbalanceStars(score100: number, rubric: StarRubric): number {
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
 * Mirrors backend `progression_gate.py` scoring & exit-gate evaluation for
 * pure `IMBALANCE_TAGGER` and hybrid Phase 4 sessions.
 */
export function summarizeImbalanceSession(
  attempts: readonly CurriculumExerciseAttempt[],
  module: ModuleSpec,
  durationSec: number,
  moduleTimedOut = false,
): ImbalanceSessionSummary {
  const totalCount = attempts.length;
  const solvedCount = attempts.filter((item) => item.solved && !item.timedOut).length;
  const accuracyPct =
    totalCount > 0 ? Math.round((10000 * solvedCount) / totalCount) / 100 : 0;
  const totalHintsUsed = attempts.reduce((sum, item) => sum + item.hintsUsed, 0);
  const totalMistakes = attempts.reduce((sum, item) => sum + item.mistakesCount, 0);
  const blunderCount = attempts.filter((item) => item.blundered).length;

  let score100 = 0;
  if (totalCount > 0) {
    const hasExplicitPoints = attempts.every(
      (item) => item.pointsEarned !== null && item.pointsEarned !== undefined,
    );
    if (hasExplicitPoints) {
      let earnedSum = 0;
      let maxSum = 0;
      for (const item of attempts) {
        const itemMax = item.maxPoints ?? IMBALANCE_MAX_POINTS;
        const earned = Math.min(item.pointsEarned ?? 0, itemMax);
        earnedSum += earned;
        maxSum += itemMax;
      }
      score100 =
        maxSum > 0 ? Math.max(0, Math.min(100, Math.round((100 * earnedSum) / maxSum))) : 0;
    } else {
      const avg =
        attempts.reduce((sum, item) => sum + scoreNonTaggerAttemptPoints(item), 0) / totalCount;
      score100 = Math.max(0, Math.min(100, Math.round(avg)));
    }
  }

  const stars = computeImbalanceStars(score100, module.exitGate.starRubric);
  const gate = module.exitGate;
  const maxHints = gate.maxHintsAllowed ?? (module.isDiagnosticMix ? 0 : null);

  let passedGate = true;
  let gateReasonKey: ImbalanceGateReasonKey = 'passed';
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
  } else if (gate.ruleType === 'diagnostic_accuracy') {
    const minAcc = gate.minAccuracyPct ?? IMBALANCE_DEFAULT_MIN_ACCURACY_PCT;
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
    blunderCount,
    passedGate,
    gateReasonKey,
    gateDetailValue,
    gateRequiredValue,
  };
}

function uciToArrow(uci: string | null | undefined, color: ArrowHint['color']): ArrowHint | null {
  if (!uci || uci.length < 4) {
    return null;
  }
  const clean = uci.trim().toLowerCase();
  return {
    from: clean.slice(0, 2),
    to: clean.slice(2, 4),
    color,
  };
}

/**
 * Builds post-commit visual feedback arrows:
 * - Green arrow for the winning strategic candidate move (`correctOption.candidateUci`)
 * - Red arrow for the tactical refutation (`refutationUci[0]`) or wrong candidate move
 */
export function buildImbalanceFeedbackArrows(
  exercise: ImbalanceExerciseSpec,
  evaluation: ImbalanceEvaluationResult,
): ArrowHint[] {
  const arrows: ArrowHint[] = [];
  const goodArrow = uciToArrow(
    evaluation.correctOption.candidateUci ?? exercise.imbalanceConfig.tacticalSafetyUci[0],
    'green',
  );
  if (goodArrow) {
    arrows.push(goodArrow);
  }
  if (!evaluation.planCorrect) {
    const refArrow = uciToArrow(
      evaluation.refutationUci[0] ?? evaluation.selectedOption?.candidateUci,
      'red',
    );
    if (refArrow && !arrows.some((item) => item.from === refArrow.from && item.to === refArrow.to)) {
      arrows.push(refArrow);
    }
  }
  return arrows;
}
