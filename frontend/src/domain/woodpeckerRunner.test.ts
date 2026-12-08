import { describe, expect, it } from 'vitest';
import type {
  ModuleSpec,
  WoodpeckerCycleRecord,
  WoodpeckerPuzzleExerciseSpec,
} from '../shared/types';
import {
  advanceWoodpeckerItem,
  applyCheckpointedBatch,
  applyOfflineWoodpeckerBatch,
  applyWoodpeckerModuleTimeout,
  assembleBottleneckQueue,
  buildOfflineWoodpeckerList,
  buildWoodpeckerBatchPayload,
  buildWoodpeckerSessionPayload,
  computeSpeedCompressionRatio,
  createWoodpeckerRun,
  extractBottleneckDashboardPreview,
  formatCountdownSec,
  formatWindowDuration,
  getBottleneckModeForModule,
  getCycleNumberForModule,
  requiresWoodpeckerArena,
  resolveWoodpeckerSessionType,
  submitWoodpeckerMove,
  summarizeWoodpeckerRun,
  WOODPECKER_BLIND_GUESS_PENALTY_PTS,
} from './woodpeckerRunner';

function makeModule(
  moduleId: string,
  code: string,
  primaryMode: ModuleSpec['primaryMode'] = 'WOODPECKER_ITEM',
  ruleType: ModuleSpec['exitGate']['ruleType'] = 'woodpecker_sprint',
): ModuleSpec {
  return {
    moduleId,
    code,
    phaseId: 'phase_5',
    tierCode: '5.3',
    order: 1,
    title: { en: `${code} Test`, uk: `${code} Тест` },
    objective: { en: 'Compress tactical recall.', uk: 'Стиснути тактичне впізнавання.' },
    subTier: 'Core',
    playableInRelease: 'v0.4.0',
    primaryMode,
    isDiagnosticMix: primaryMode === 'PUZZLE_DIAGNOSTIC',
    hintsEnabled: false,
    sessionDrawCount: 10,
    poolSize: 10,
    skillWeights: { material: 0.2, tactics: 0.4, calculation: 0.2, kingSafety: 0.1, tempo: 0.1 },
    exitGate: {
      ruleType,
      minAccuracyPct: 85,
      maxHintsAllowed: 0,
      starRubric: { oneStarMin: 65, twoStarMin: 80, threeStarMin: 90 },
    },
  };
}

function makeExercise(
  exerciseId: string,
  deckIndex: number,
  moduleId = 'wp_5_1_3',
  mode: WoodpeckerPuzzleExerciseSpec['mode'] = 'WOODPECKER_ITEM',
): WoodpeckerPuzzleExerciseSpec {
  // Mate in 1: White Rook a1 -> a8# (Black King g8 behind f7/g7/h7)
  return {
    exerciseId,
    moduleId,
    phaseId: 'phase_5',
    mode,
    source: 'jodachess_original',
    fen: '6k1/5ppp/8/8/8/8/5PPP/R5K1 w - - 0 1',
    playerColor: 'w',
    themeTags: ['backRankMate'],
    ratingBand: 1450,
    batch: 'A',
    deckIndex,
    parTimeSec: 20,
    prompt: { en: 'Find the forced mate.', uk: 'Знайдіть форсований мат.' },
    solutionTree: {
      uciMoves: ['a1a8'],
      altWinningMoves: [],
      maxPoints: 10,
    },
  };
}

function makeCycleRecord(overrides: Partial<WoodpeckerCycleRecord> = {}): WoodpeckerCycleRecord {
  return {
    id: 'u1__c1',
    uid: 'u1',
    cycleNumber: 1,
    status: 'in_progress',
    deckSize: 5,
    completedCount: 2,
    correctCount: 2,
    accuracyPct: 100,
    targetWindowHours: 672,
    activeElapsedSec: 40,
    batchCheckpointsCount: 1,
    bottleneckIds: ['wp_ex_2'],
    startedAt: '2026-12-01T10:00:00Z',
    updatedAt: '2026-12-01T10:05:00Z',
    processedBatchIds: ['b-1'],
    missedExerciseIds: ['wp_ex_2'],
    exerciseTimingsMs: {
      wp_ex_1: 4200,
      wp_ex_2: 22_500,
    },
    blindGuessCount: 0,
    avgSolveTimeSec: 20,
    speedCompressionRatio: 1,
    windowDeadlineAt: '2026-12-29T10:00:00Z',
    windowRemainingSec: 200_000,
    ...overrides,
  };
}

describe('woodpeckerRunner domain engine (#72)', () => {
  it('maps modules to cycles, bottleneck modes, and STRK-06 sprint exemption accurately', () => {
    expect(getCycleNumberForModule('wp_5_1_3')).toBe(1);
    expect(getCycleNumberForModule('wp_5_2_1')).toBe(2);
    expect(getCycleNumberForModule('wp_5_3_2')).toBe(6);
    expect(getCycleNumberForModule('wp_5_3_4')).toBe(7);
    expect(getCycleNumberForModule('wp_5_2_2')).toBeNull();

    expect(getBottleneckModeForModule('wp_5_2_2')).toBe('slowest_and_missed');
    expect(getBottleneckModeForModule('wp_5_3_3')).toBe('outliers_over_15s');
    expect(getBottleneckModeForModule('wp_5_3_2')).toBeNull();

    // STRK-06 exemption emits sessionType='woodpecker_sprint' on Cycle 6 & 7 runs
    expect(resolveWoodpeckerSessionType(makeModule('wp_5_3_2', 'WP-5.3.2'), 6)).toBe(
      'woodpecker_sprint',
    );
    expect(resolveWoodpeckerSessionType(makeModule('wp_5_3_4', 'WP-5.3.4'), 7)).toBe(
      'woodpecker_sprint',
    );
    expect(resolveWoodpeckerSessionType(makeModule('wp_5_3_6', 'WP-5.3.6'), 6)).toBe(
      'woodpecker_sprint',
    );
    expect(resolveWoodpeckerSessionType(makeModule('wp_5_1_3', 'WP-5.1.3', 'WOODPECKER_ITEM', 'min_score'), 1)).toBe(
      'standard',
    );
    expect(resolveWoodpeckerSessionType(makeModule('wp_5_2_1', 'WP-5.2.1'), 2)).toBe('standard');

    const ex = [makeExercise('wp_ex_1', 1)];
    expect(requiresWoodpeckerArena(makeModule('wp_5_2_1', 'WP-5.2.1'), ex)).toBe(true);
    expect(
      requiresWoodpeckerArena(
        makeModule('wp_5_2_2', 'WP-5.2.2', 'PUZZLE_DIAGNOSTIC', 'diagnostic_accuracy'),
        [makeExercise('wp_ex_1', 1, 'wp_5_2_2', 'PUZZLE_DIAGNOSTIC')],
      ),
    ).toBe(true);
    expect(
      requiresWoodpeckerArena(
        makeModule('wp_5_4_1', 'WP-5.4.1', 'PUZZLE_DIAGNOSTIC', 'diagnostic_accuracy'),
        [makeExercise('wp_ex_1', 1, 'wp_5_4_1', 'PUZZLE_DIAGNOSTIC')],
      ),
    ).toBe(true);
    expect(
      requiresWoodpeckerArena(
        { ...makeModule('st_2_1_1', 'ST-2.1.1', 'PUZZLE_GUIDED', 'min_score'), phaseId: 'phase_2' },
        [makeExercise('wp_ex_1', 1, 'wp_5_4_1', 'PUZZLE_DIAGNOSTIC')],
      ),
    ).toBe(false);
  });

  it('resumes an in-progress cycle by skipping completed exerciseTimingsMs and checkpoints in batches', () => {
    const mod = makeModule('wp_5_1_3', 'WP-5.1.3', 'WOODPECKER_ITEM', 'min_score');
    const deck = [
      makeExercise('wp_ex_1', 1),
      makeExercise('wp_ex_2', 2),
      makeExercise('wp_ex_3', 3),
      makeExercise('wp_ex_4', 4),
    ];
    const existing = makeCycleRecord({
      cycleNumber: 1,
      deckSize: 4,
      completedCount: 2,
      correctCount: 2,
      exerciseTimingsMs: { wp_ex_1: 4000, wp_ex_2: 5000 },
    });

    let run = createWoodpeckerRun({
      module: mod,
      exercises: deck,
      cycleNumber: 1,
      existingCycle: existing,
      batchSize: 2,
    });

    expect(run.resumedCompletedCount).toBe(2);
    expect(run.items.map((item) => item.exercise.exerciseId)).toEqual(['wp_ex_3', 'wp_ex_4']);

    // Solve #3 -> pending batch size 1 (below threshold 2)
    const out1 = submitWoodpeckerMove(run, 'a1', 'a8', 3200);
    expect(out1.kind).toBe('solved');
    expect(out1.shouldCheckpointBatch).toBe(false);
    run = advanceWoodpeckerItem(out1.state, 4);

    // Solve #4 -> pending batch size 2 -> triggers batch checkpoint!
    const out2 = submitWoodpeckerMove(run, 'a1', 'a8', 2800);
    expect(out2.kind).toBe('solved');
    expect(out2.shouldCheckpointBatch).toBe(true);
    run = out2.state;

    const batchReq = buildWoodpeckerBatchPayload(run, 'wpb-test-1');
    expect(batchReq).not.toBeNull();
    expect(batchReq?.attempts).toHaveLength(2);
    expect(batchReq?.deckSize).toBe(4);

    run = applyCheckpointedBatch(run, 2);
    expect(run.pendingBatchAttempts).toHaveLength(0);
    expect(run.checkpointsSaved).toBe(2);
  });

  it('detects anti-guessing spam (<1.5s wrong moves), penalizes score, and escalates streak alert at 3', () => {
    const mod = makeModule('wp_5_3_2', 'WP-5.3.2');
    const deck = [
      makeExercise('wp_ex_1', 1),
      makeExercise('wp_ex_2', 2),
      makeExercise('wp_ex_3', 3),
    ];
    let run = createWoodpeckerRun({
      module: mod,
      exercises: deck,
      cycleNumber: 6,
      cycle1BaselineAvgSec: 12,
    });

    // 3 consecutive <1.5s wrong moves (a1->b1 instead of a1->a8)
    const r1 = submitWoodpeckerMove(run, 'a1', 'b1', 750);
    expect(r1.kind).toBe('wrong_failed');
    expect(r1.blindGuessTriggered).toBe(true);
    expect(r1.blindGuessStreakAlert).toBe(false);
    expect(r1.state.blindGuessPenaltyPts).toBe(WOODPECKER_BLIND_GUESS_PENALTY_PTS);
    expect(r1.state.pendingBatchAttempts[0]?.blindGuessFlagged).toBe(true);

    run = advanceWoodpeckerItem(r1.state, 2);
    const r2 = submitWoodpeckerMove(run, 'a1', 'b1', 900);
    expect(r2.blindGuessTriggered).toBe(true);
    expect(r2.blindGuessStreakAlert).toBe(false);

    run = advanceWoodpeckerItem(r2.state, 3);
    const r3 = submitWoodpeckerMove(run, 'a1', 'b1', 600);
    expect(r3.blindGuessTriggered).toBe(true);
    expect(r3.blindGuessStreakAlert).toBe(true);
    expect(r3.state.consecutiveBlindGuesses).toBe(3);
    expect(r3.state.blindGuessPenaltyPts).toBe(30);

    const finished = advanceWoodpeckerItem(r3.state, 4);
    const summary = summarizeWoodpeckerRun(finished, mod, 4);
    expect(summary.totalBlindGuesses).toBe(3);
    expect(summary.sessionType).toBe('woodpecker_sprint');
    expect(summary.sprintExempt).toBe(true);

    const payload = buildWoodpeckerSessionPayload(finished, mod, 'wpsess-c6-1', 4);
    expect(payload.sessionType).toBe('woodpecker_sprint');
  });

  it('dynamically assembles WP-5.2.2 (slowest 15% + missed) and WP-5.3.3 (>15s outliers) queues', () => {
    const deck = Array.from({ length: 10 }, (_, idx) =>
      makeExercise(`wp_ex_${idx + 1}`, idx + 1, 'wp_5_2_2', 'PUZZLE_DIAGNOSTIC'),
    );
    const cycle = makeCycleRecord({
      cycleNumber: 2,
      missedExerciseIds: ['wp_ex_3'],
      exerciseTimingsMs: {
        wp_ex_1: 4000,
        wp_ex_2: 19_500,
        wp_ex_3: 8000,
        wp_ex_4: 16_200,
        wp_ex_5: 5000,
        wp_ex_6: 6200,
        wp_ex_7: 7100,
        wp_ex_8: 3900,
        wp_ex_9: 9500,
        wp_ex_10: 11_000,
      },
      bottleneckIds: ['wp_ex_3', 'wp_ex_2', 'wp_ex_4'],
    });

    const queue522 = assembleBottleneckQueue(deck, [cycle], 'slowest_and_missed', 10);
    expect(queue522.fromLiveTelemetry).toBe(true);
    expect(queue522.exercises.map((ex) => ex.exerciseId)).toEqual(['wp_ex_3', 'wp_ex_2', 'wp_ex_4']);
    expect(queue522.missedCount).toBe(1);
    expect(queue522.priorTimingsById['wp_ex_2']).toBe(19_500);

    const queue533 = assembleBottleneckQueue(deck, [cycle], 'outliers_over_15s', 10);
    expect(queue533.fromLiveTelemetry).toBe(true);
    expect(queue533.outlierCount).toBe(2);
    expect(queue533.exercises.map((ex) => ex.exerciseId)).toEqual(['wp_ex_2', 'wp_ex_4', 'wp_ex_3']);

    const preview = extractBottleneckDashboardPreview([cycle], 5);
    expect(preview.slowestAndMissedCount).toBe(3);
    expect(preview.outliersOver15sCount).toBe(2);
    expect(preview.topOutliersOver15s[0]?.exerciseId).toBe('wp_ex_2');
  });

  it('computes speed compression ratios, localized timers, and offline cycle parity', () => {
    expect(computeSpeedCompressionRatio(1, 20, null)).toBe(1);
    expect(computeSpeedCompressionRatio(4, 5, 20)).toBe(4);
    expect(formatWindowDuration(672, 'en')).toBe('28d');
    expect(formatWindowDuration(24, 'uk')).toBe('24 год');
    expect(formatCountdownSec(90_000, 'en')).toBe('1d 1h');
    expect(formatCountdownSec(3661, 'en')).toBe('01:01:01');

    const map = new Map<number, WoodpeckerCycleRecord>();
    const res1 = applyOfflineWoodpeckerBatch(map, 1, {
      batchId: 'b-c1',
      deckSize: 2,
      attempts: [
        {
          exerciseId: 'wp_ex_1',
          deckIndex: 1,
          solved: true,
          firstTry: true,
          timeSpentMs: 20_000,
          wrongMovesCount: 0,
          blindGuessFlagged: false,
        },
        {
          exerciseId: 'wp_ex_2',
          deckIndex: 2,
          solved: true,
          firstTry: true,
          timeSpentMs: 20_000,
          wrongMovesCount: 0,
          blindGuessFlagged: false,
        },
      ],
      activeElapsedSec: 40,
    });
    expect(res1.cycleCompletedNow).toBe(true);
    expect(res1.cycle.avgSolveTimeSec).toBe(20);

    // Idempotent replay produces 0 accepted attempts
    const replay = applyOfflineWoodpeckerBatch(map, 1, {
      batchId: 'b-c1',
      deckSize: 2,
      attempts: [],
    });
    expect(replay.idempotentReplay).toBe(true);

    // Cycle 6 sprint twice as fast -> 2x speed compression & singleDaySprintVerified=true
    const res6 = applyOfflineWoodpeckerBatch(map, 6, {
      batchId: 'b-c6',
      deckSize: 1,
      attempts: [
        {
          exerciseId: 'wp_ex_1',
          deckIndex: 1,
          solved: true,
          firstTry: true,
          timeSpentMs: 10_000,
          wrongMovesCount: 0,
          blindGuessFlagged: false,
        },
      ],
      activeElapsedSec: 10,
    });
    expect(res6.cycle.speedCompressionRatio).toBe(2);

    const list = buildOfflineWoodpeckerList(map);
    expect(list.cycle1BaselineAvgSec).toBe(20);
    expect(list.bestSpeedCompressionRatio).toBe(2);
    expect(list.singleDaySprintVerified).toBe(true);
  });

  it('routes Tier 5.4 transfer puzzle modules into WoodpeckerArena and enforces 10-min Boss timeout (#73)', () => {
    const bossMod = {
      ...makeModule('wp_5_4_6', 'WP-5.4.6', 'PUZZLE_DIAGNOSTIC', 'woodpecker_sprint'),
      exitGate: {
        ruleType: 'woodpecker_sprint' as const,
        minAccuracyPct: 85,
        maxHintsAllowed: 0,
        timeLimitSec: 600,
        starRubric: { oneStarMin: 70, twoStarMin: 85, threeStarMin: 90 },
      },
    };
    const ex1 = makeExercise('ex_wp_5_4_6_001', 1, 'wp_5_4_6', 'PUZZLE_DIAGNOSTIC');
    const ex2 = makeExercise('ex_wp_5_4_6_002', 2, 'wp_5_4_6', 'PUZZLE_DIAGNOSTIC');

    expect(requiresWoodpeckerArena(bossMod, [ex1, ex2])).toBe(true);
    expect(
      requiresWoodpeckerArena(
        makeModule('wp_5_4_5', 'WP-5.4.5', 'PUZZLE_DIAGNOSTIC', 'min_score'),
        [makeExercise('ex_wp_5_4_5_001', 1, 'wp_5_4_5', 'PUZZLE_DIAGNOSTIC')],
      ),
    ).toBe(true);

    const run = createWoodpeckerRun({ module: bossMod, exercises: [ex1, ex2] });
    expect(run.cycleNumber).toBeNull();
    expect(run.sessionType).toBe('standard');

    const solvedFirst = submitWoodpeckerMove(run, 'a1', 'a8', 5000);
    const onSecond = advanceWoodpeckerItem(solvedFirst.state, 5);
    const timedOut = applyWoodpeckerModuleTimeout(onSecond, 12_000, 600);

    expect(timedOut.runStatus).toBe('completed');
    expect(timedOut.moduleTimedOut).toBe(true);
    expect(timedOut.items[0]?.status).toBe('solved');
    expect(timedOut.items[1]?.timedOut).toBe(true);

    const summary = summarizeWoodpeckerRun(timedOut, bossMod, 600);
    expect(summary.passedGate).toBe(false);
    expect(summary.attempts[1]?.timedOut).toBe(true);
    expect(summary.attempts[1]?.solved).toBe(false);
  });
});
