import { describe, expect, it } from 'vitest';
import type { ModuleSpec, Phase2ExerciseSpec } from '../shared/types';
import {
  advanceToNextPuzzle,
  applyModuleTimeout,
  applyPuzzleItemTimeout,
  buildPuzzleHintArrow,
  computePuzzleItemScore,
  computePuzzleStars,
  createPuzzleSession,
  formatThemeTag,
  getActivePuzzleItem,
  getPuzzleLegalTargets,
  isPuzzleHintAvailable,
  isSlowPuzzleSolve,
  requestPuzzleHint,
  revealSolutionAndSkipPuzzle,
  submitPuzzleMove,
  summarizePuzzleSession,
  toggleVaultFlag,
  willFlagForMistakeVault,
} from './puzzleRunner';

const DEFAULT_RUBRIC = { oneStarMin: 60, twoStarMin: 75, threeStarMin: 90 } as const;

const GUIDED_MODULE: ModuleSpec = {
  moduleId: 'st_2_1_5',
  code: 'ST-2.1.5',
  phaseId: 'phase_2',
  tierCode: '2.1',
  order: 5,
  title: { en: 'Back-Rank Mates', uk: 'Мат по останній горизонталі' },
  objective: { en: 'Deliver back-rank mates accurately.', uk: 'Ставте мат по 8-й горизонталі.' },
  subTier: 'Core',
  playableInRelease: 'v0.2.0',
  primaryMode: 'PUZZLE_GUIDED',
  isDiagnosticMix: false,
  hintsEnabled: true,
  sessionDrawCount: 2,
  poolSize: 4,
  skillWeights: { material: 0.15, tactics: 0.4, calculation: 0.25, kingSafety: 0.1, tempo: 0.1 },
  exitGate: {
    ruleType: 'min_score',
    minScore100: 75,
    starRubric: DEFAULT_RUBRIC,
  },
};

const DIAGNOSTIC_GATE_MODULE: ModuleSpec = {
  moduleId: 'st_2_4_6',
  code: 'ST-2.4.6',
  phaseId: 'phase_2',
  tierCode: '2.4',
  order: 24,
  title: { en: 'Phase 2 Gate: Unlabeled Mix', uk: 'Ворота етапу 2: Діагностичний мікс' },
  objective: { en: 'Pass >=80% unlabeled tactics in 15m.', uk: 'Пройдіть >=80% задач за 15 хв.' },
  subTier: 'Gate',
  playableInRelease: 'v0.2.0',
  primaryMode: 'PUZZLE_DIAGNOSTIC',
  isDiagnosticMix: true,
  hintsEnabled: false,
  sessionDrawCount: 2,
  poolSize: 6,
  skillWeights: { material: 0.15, tactics: 0.35, calculation: 0.3, kingSafety: 0.1, tempo: 0.1 },
  exitGate: {
    ruleType: 'diagnostic_accuracy',
    minAccuracyPct: 80,
    maxHintsAllowed: 0,
    timeLimitSec: 900,
    starRubric: DEFAULT_RUBRIC,
  },
};

const MULTI_PLY_PUZZLE: Phase2ExerciseSpec = {
  exerciseId: 'ex_multi_01',
  moduleId: 'st_2_1_5',
  phaseId: 'phase_2',
  mode: 'PUZZLE_GUIDED',
  source: 'jodachess_original',
  sourcePuzzleId: null,
  fen: '2rr2k1/5ppp/8/8/8/8/5PPP/3RR1K1 w - - 0 1',
  playerColor: 'w',
  themeTags: ['backRankMate'],
  ratingBand: 855,
  prompt: { en: 'Overpower the back rank.', uk: 'Пробийте 8-му горизонталь.' },
  hintText: { en: 'Trade on d8 first.', uk: 'Почніть із взяття на d8.' },
  timeLimitSec: 60,
  solutionTree: {
    uciMoves: ['d1d8', 'c8d8', 'e1e8'],
    altWinningMoves: [],
    maxPoints: 10,
    remedialModuleId: 'st_2_1_5',
  },
};

const ALT_MOVE_PUZZLE: Phase2ExerciseSpec = {
  exerciseId: 'ex_alt_02',
  moduleId: 'st_2_1_5',
  phaseId: 'phase_2',
  mode: 'PUZZLE_GUIDED',
  source: 'jodachess_original',
  sourcePuzzleId: null,
  fen: '6k1/5ppp/8/8/8/8/5PPP/3RR1K1 w - - 0 1',
  playerColor: 'w',
  themeTags: ['mateIn1'],
  ratingBand: 780,
  prompt: { en: 'Deliver mate in one.', uk: 'Поставте мат в один хід.' },
  hintText: { en: 'Use either rook on the 8th rank.', uk: 'Використайте туру на 8-й лінії.' },
  timeLimitSec: 60,
  solutionTree: {
    uciMoves: ['e1e8'],
    altWinningMoves: ['d1d8'],
    maxPoints: 10,
    remedialModuleId: 'st_2_1_1',
  },
};

const PROMOTION_DIAGNOSTIC_PUZZLE: Phase2ExerciseSpec = {
  exerciseId: 'ex_st_2_4_6_001',
  moduleId: 'st_2_4_6',
  phaseId: 'phase_2',
  mode: 'PUZZLE_DIAGNOSTIC',
  source: 'jodachess_original',
  sourcePuzzleId: null,
  fen: '6k1/3P1ppp/8/8/8/8/5PPP/6K1 w - - 0 1',
  playerColor: 'w',
  themeTags: ['step3bGate'],
  ratingBand: 1120,
  prompt: { en: 'Find the winning move for White.', uk: 'Знайдіть виграшний хід за білих.' },
  hintText: null,
  timeLimitSec: 45,
  solutionTree: {
    uciMoves: ['d7d8q'],
    altWinningMoves: [],
    maxPoints: 10,
    remedialModuleId: 'st_2_4_4',
  },
};

describe('puzzleRunner domain engine (#40)', () => {
  it('validates multi-ply UCI solution trees with forced opponent auto-reply', () => {
    const session = createPuzzleSession(GUIDED_MODULE, [MULTI_PLY_PUZZLE]);
    expect(getPuzzleLegalTargets(MULTI_PLY_PUZZLE.fen, 'd1')).toContain('d8');

    const step1 = submitPuzzleMove(session, 'd1', 'd8', 4200);
    expect(step1.kind).toBe('correct_step');
    expect(step1.playerMoveSan).toBe('Rxd8+');
    expect(step1.opponentReplySan).toBe('Rxd8');
    expect(step1.isCapture).toBe(true);

    const activeAfterStep1 = getActivePuzzleItem(step1.state);
    expect(activeAfterStep1?.status).toBe('active');
    expect(activeAfterStep1?.plyIndex).toBe(2);
    expect(activeAfterStep1?.moveHistory).toEqual(['Rxd8+', 'Rxd8']);

    const step2 = submitPuzzleMove(step1.state, 'e1', 'e8', 7800);
    expect(step2.kind).toBe('solved');
    expect(step2.playerMoveSan).toBe('Re8+');

    const solvedItem = getActivePuzzleItem(step2.state);
    expect(solvedItem?.status).toBe('solved');
    expect(solvedItem?.solveTimeMs).toBe(7800);
    expect(computePuzzleItemScore(solvedItem!)).toBe(100);
    expect(willFlagForMistakeVault(solvedItem!)).toBe(false);
  });

  it('accepts altWinningMoves on ply 0 and marks matchedAltMove', () => {
    const session = createPuzzleSession(GUIDED_MODULE, [ALT_MOVE_PUZZLE]);
    const outcome = submitPuzzleMove(session, 'd1', 'd8', 3100);
    expect(outcome.kind).toBe('solved');
    const item = getActivePuzzleItem(outcome.state);
    expect(item?.status).toBe('solved');
    expect(item?.matchedAltMove).toBe(true);
    expect(computePuzzleItemScore(item!)).toBe(100);
  });

  it('auto-resolves pawn promotion UCI moves cleanly', () => {
    const session = createPuzzleSession(DIAGNOSTIC_GATE_MODULE, [PROMOTION_DIAGNOSTIC_PUZZLE]);
    const outcome = submitPuzzleMove(session, 'd7', 'd8', 5000);
    expect(outcome.kind).toBe('solved');
    expect(outcome.playerMoveSan).toBe('d8=Q#');
  });

  it('enforces max 1 hint per puzzle in PUZZLE_GUIDED and 0 hints in PUZZLE_DIAGNOSTIC', () => {
    const guided = createPuzzleSession(GUIDED_MODULE, [MULTI_PLY_PUZZLE]);
    expect(isPuzzleHintAvailable(guided)).toBe(true);

    const hint1 = requestPuzzleHint(guided);
    expect(hint1.applied).toBe(true);
    expect(hint1.arrow).toEqual({ from: 'd1', to: 'd8', color: 'green' });
    expect(isPuzzleHintAvailable(hint1.state)).toBe(false);

    // Second hint on same puzzle is rejected
    const hint2 = requestPuzzleHint(hint1.state);
    expect(hint2.applied).toBe(false);
    expect(getActivePuzzleItem(hint2.state)?.hintsUsed).toBe(1);

    // Diagnostic mode strictly forbids hints
    const diagnostic = createPuzzleSession(DIAGNOSTIC_GATE_MODULE, [PROMOTION_DIAGNOSTIC_PUZZLE]);
    expect(diagnostic.isDiagnosticMix).toBe(true);
    expect(diagnostic.hintsAllowedPerPuzzle).toBe(0);
    expect(isPuzzleHintAvailable(diagnostic)).toBe(false);
    expect(requestPuzzleHint(diagnostic).applied).toBe(false);
  });

  it('allows retries in guided mode (flagging Mistake Vault) but enforces 1-try miss in diagnostic mode', () => {
    // Guided retry
    const guided = createPuzzleSession(GUIDED_MODULE, [ALT_MOVE_PUZZLE]);
    const wrongGuided = submitPuzzleMove(guided, 'g1', 'h1', 4000);
    expect(wrongGuided.kind).toBe('wrong_retry');
    const retryItem = getActivePuzzleItem(wrongGuided.state)!;
    expect(retryItem.status).toBe('active');
    expect(retryItem.mistakesCount).toBe(1);

    const solvedAfterRetry = submitPuzzleMove(wrongGuided.state, 'e1', 'e8', 9000);
    expect(solvedAfterRetry.kind).toBe('solved');
    const finalGuidedItem = getActivePuzzleItem(solvedAfterRetry.state)!;
    expect(computePuzzleItemScore(finalGuidedItem)).toBe(85);
    expect(willFlagForMistakeVault(finalGuidedItem)).toBe(true);

    // Diagnostic 1-try miss
    const diag = createPuzzleSession(DIAGNOSTIC_GATE_MODULE, [PROMOTION_DIAGNOSTIC_PUZZLE]);
    const wrongDiag = submitPuzzleMove(diag, 'g1', 'h1', 4000);
    expect(wrongDiag.kind).toBe('wrong_failed');
    const failedDiagItem = getActivePuzzleItem(wrongDiag.state)!;
    expect(failedDiagItem.status).toBe('failed');
    expect(failedDiagItem.solutionRevealed).toBe(true);
    expect(buildPuzzleHintArrow(failedDiagItem)).toEqual({
      from: 'd7',
      to: 'd8',
      color: 'amber',
    });
    expect(willFlagForMistakeVault(failedDiagItem)).toBe(true);
  });

  it('computes 100-pt / 0-3★ rubric, ST-2.4.6 >=80% / 15m gate pass vs reset, slow solves & Mistake Vault flags', () => {
    expect(computePuzzleStars(90, DEFAULT_RUBRIC)).toBe(3);
    expect(computePuzzleStars(75, DEFAULT_RUBRIC)).toBe(2);
    expect(computePuzzleStars(60, DEFAULT_RUBRIC)).toBe(1);
    expect(computePuzzleStars(59, DEFAULT_RUBRIC)).toBe(0);

    // Slow solve detection mirrors backend 0.85 * timeLimitSec
    expect(isSlowPuzzleSolve(38_250, false, 45)).toBe(true);
    expect(isSlowPuzzleSolve(20_000, false, 45)).toBe(false);

    // 5-puzzle ST-2.4.6 diagnostic: 4/5 solved (80%) inside 15m -> PASSES gate
    const fiveDiag = Array.from({ length: 5 }, (_, idx) => ({
      ...PROMOTION_DIAGNOSTIC_PUZZLE,
      exerciseId: `ex_diag_${idx + 1}`,
    }));
    let state = createPuzzleSession(DIAGNOSTIC_GATE_MODULE, fiveDiag);
    for (let i = 0; i < 4; i += 1) {
      state = submitPuzzleMove(state, 'd7', 'd8', 10_000).state;
      state = advanceToNextPuzzle(state, (i + 1) * 10);
    }
    // Miss the 5th puzzle
    state = submitPuzzleMove(state, 'g1', 'h1', 12_000).state;
    state = advanceToNextPuzzle(state, 52);

    const passSummary = summarizePuzzleSession(state, DIAGNOSTIC_GATE_MODULE, 52);
    expect(passSummary.accuracyPct).toBe(80);
    expect(passSummary.score100).toBe(80);
    expect(passSummary.stars).toBe(2);
    expect(passSummary.passedGate).toBe(true);
    expect(passSummary.gateReset).toBe(false);
    expect(passSummary.vaultFlaggedIds).toEqual(['ex_diag_5']);
    expect(passSummary.remedialModuleIds).toEqual(['st_2_4_4']);

    // Same score but exceeding 900s (15m) -> GATE RESET
    const slowGateSummary = summarizePuzzleSession(state, DIAGNOSTIC_GATE_MODULE, 905);
    expect(slowGateSummary.passedGate).toBe(false);
    expect(slowGateSummary.gateReset).toBe(true);
    expect(slowGateSummary.gateReasonKey).toBe('time_exceeded');
  });

  it('handles item timeouts, module clock expiration, skip & manual Mistake Vault flagging', () => {
    let state = createPuzzleSession(DIAGNOSTIC_GATE_MODULE, [
      PROMOTION_DIAGNOSTIC_PUZZLE,
      { ...PROMOTION_DIAGNOSTIC_PUZZLE, exerciseId: 'ex_diag_2' },
    ]);

    // Manual vault flag toggle
    state = toggleVaultFlag(state);
    expect(getActivePuzzleItem(state)?.flaggedForVault).toBe(true);
    expect(willFlagForMistakeVault(getActivePuzzleItem(state)!)).toBe(true);

    // Item timeout marks item timed_out
    state = applyPuzzleItemTimeout(state, 45_000);
    expect(getActivePuzzleItem(state)?.status).toBe('timed_out');
    state = advanceToNextPuzzle(state, 45);

    // Module timeout marks remaining items timed_out and finishes session
    state = applyModuleTimeout(state, 12_000, 900);
    expect(state.sessionStatus).toBe('completed');
    expect(state.moduleTimedOut).toBe(true);
    expect(state.items[1].status).toBe('timed_out');

    const summary = summarizePuzzleSession(state, DIAGNOSTIC_GATE_MODULE, 900);
    expect(summary.passedGate).toBe(false);
    expect(summary.gateReasonKey).toBe('time_exceeded');
    expect(summary.vaultFlaggedIds).toEqual(['ex_st_2_4_6_001', 'ex_diag_2']);

    // Reveal & skip in guided mode + theme tag bilingual formatter
    const guided = createPuzzleSession(GUIDED_MODULE, [MULTI_PLY_PUZZLE]);
    const skipped = revealSolutionAndSkipPuzzle(guided, 8000);
    expect(getActivePuzzleItem(skipped)?.status).toBe('failed');
    expect(formatThemeTag('backRankMate', 'en')).toBe('Back-Rank Mate');
    expect(formatThemeTag('backRankMate', 'uk')).toBe('Мат по останній горизонталі');
  });
});
