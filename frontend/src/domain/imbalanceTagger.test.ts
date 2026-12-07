import fs from 'node:fs';
import path from 'node:path';
import { describe, expect, it } from 'vitest';
import type {
  CurriculumExerciseItem,
  ImbalanceExerciseSpec,
  ModuleSpec,
} from '../shared/types';
import { isImbalanceExercise } from '../shared/types';
import { requiresHybridEndgameRunner } from './endgameJudge';
import {
  applyImbalancePreviewMove,
  buildImbalanceAttemptPayload,
  buildImbalanceFeedbackArrows,
  CANONICAL_SEVEN_IMBALANCES,
  computeImbalanceStars,
  formatUciMoveSan,
  getImbalanceLegalTargets,
  IMBALANCE_MAX_POINTS,
  IMBALANCE_TACTICAL_PENALTY,
  isPhase4BossModule,
  isZeroHintImbalanceModule,
  matchPlanOptionByMove,
  requiresImbalanceTaggerRunner,
  scoreImbalanceSubmission,
  scoreNonTaggerAttemptPoints,
  summarizeImbalanceSession,
  toggleImbalanceSelection,
} from './imbalanceTagger';

const SAMPLE_IMBALANCE_EXERCISE: ImbalanceExerciseSpec = {
  exerciseId: 'ex_im_4_1_1_001',
  moduleId: 'im_4_1_1',
  phaseId: 'phase_4',
  mode: 'IMBALANCE_TAGGER',
  source: 'jodachess_original',
  sourcePuzzleId: null,
  fen: 'r3kbnr/pp1b1ppp/1q2p3/n2pP3/2pP4/P1P2N2/1P1NBPPP/R1BQ1RK1 b kq - 5 9',
  playerColor: 'b',
  themeTags: ['space', 'bad_bishop', 'french_advance'],
  ratingBand: 1250,
  prompt: {
    en: 'French Advance structure. Identify the top 2 imbalances and choose Black best plan.',
    uk: 'Структура французького захисту. Визначте 2 головні дисбаланси та оберіть план чорних.',
  },
  hintText: {
    en: 'Notice White e5 space wedge and Black hemmed-in d7 bishop.',
    uk: 'Зверніть увагу на клин білих e5 та обмеженого слона d7.',
  },
  timeLimitSec: 60,
  isDiagnostic: false,
  imbalanceConfig: {
    primaryImbalances: ['space', 'superior_minor_piece'],
    favoredSide: 'w',
    planOptions: [
      {
        optionId: 'a',
        label: { en: 'Reroute ...Ne7 flexibly', uk: 'Перевести ...Ne7 гнучко' },
        explanation: { en: 'Improves g8 knight safely.', uk: 'Покращує коня g8.' },
        isCorrect: true,
        candidateUci: 'g8e7',
        refutationUci: [],
      },
      {
        optionId: 'b',
        label: { en: 'Rip open with ...f6 immediately', uk: 'Одразу зіграти ...f6' },
        explanation: { en: 'Weakens e6 and invites exf6.', uk: 'Послаблює e6 після exf6.' },
        isCorrect: false,
        candidateUci: 'f7f6',
        refutationUci: ['e5f6'],
      },
      {
        optionId: 'c',
        label: { en: 'Passive king sidestep', uk: 'Пасивний відхід короля' },
        explanation: { en: 'Wastes tempo with no tactical blunder.', uk: 'Втрачає темп.' },
        isCorrect: false,
        candidateUci: null,
        refutationUci: [],
      },
    ],
    keySquares: ['e5', 'c4', 'd7', 'f4'],
    tacticalSafetyUci: ['g8e7'],
  },
  sandboxConfig: null,
  solutionTree: null,
};

const SAMPLE_BOSS_MODULE: ModuleSpec = {
  moduleId: 'im_4_4_6',
  code: 'IM-4.4.6',
  phaseId: 'phase_4',
  tierCode: '4.4',
  order: 24,
  title: { en: 'Phase 4 Boss Exam', uk: 'Фінальний іспит Етапу 4' },
  objective: { en: '15 unseen positions across all 7 imbalances.', uk: '15 позицій з усіх 7 дисбалансів.' },
  subTier: 'Gate',
  playableInRelease: 'v0.3.0',
  primaryMode: 'IMBALANCE_TAGGER',
  secondaryModes: [],
  isDiagnosticMix: true,
  hintsEnabled: false,
  sessionDrawCount: 15,
  poolSize: 15,
  skillWeights: { material: 0.2, tactics: 0.2, calculation: 0.2, kingSafety: 0.2, tempo: 0.2 },
  exitGate: {
    ruleType: 'diagnostic_accuracy',
    minScore100: 80,
    minAccuracyPct: 80,
    maxHintsAllowed: 0,
    timeLimitSec: 900,
    starRubric: { oneStarMin: 60, twoStarMin: 75, threeStarMin: 90 },
  },
};

const SAMPLE_GUIDED_MODULE: ModuleSpec = {
  ...SAMPLE_BOSS_MODULE,
  moduleId: 'im_4_1_1',
  code: 'IM-4.1.1',
  tierCode: '4.1',
  order: 1,
  subTier: 'Intro',
  isDiagnosticMix: false,
  hintsEnabled: true,
  exitGate: {
    ruleType: 'min_score',
    minScore100: 75,
    minAccuracyPct: 80,
    maxHintsAllowed: 1,
    timeLimitSec: 540,
    starRubric: { oneStarMin: 60, twoStarMin: 75, threeStarMin: 90 },
  },
};

describe('imbalanceTagger domain scoring engine (#64, REQ-IMB-002)', () => {
  it('exposes the 7 canonical Silman imbalances and enforces max-2 toggle selection', () => {
    expect(CANONICAL_SEVEN_IMBALANCES).toHaveLength(7);
    let sel = toggleImbalanceSelection([], 'space');
    expect(sel).toEqual(['space']);
    sel = toggleImbalanceSelection(sel, 'pawn_structure');
    expect(sel).toEqual(['space', 'pawn_structure']);
    // Selecting a 3rd tag slides out the oldest
    sel = toggleImbalanceSelection(sel, 'initiative');
    expect(sel).toEqual(['pawn_structure', 'initiative']);
    // Clicking an active tag unselects it
    sel = toggleImbalanceSelection(sel, 'pawn_structure');
    expect(sel).toEqual(['initiative']);
  });

  it('scores perfect, partial, hint-penalized, tactical-blunder, and timed-out submissions deterministically', () => {
    // 1. Perfect 2/2 imbalances + favored side + correct plan = 100/100
    const perfect = scoreImbalanceSubmission(SAMPLE_IMBALANCE_EXERCISE, {
      selectedImbalances: ['space', 'superior_minor_piece'],
      selectedFavoredSide: 'w',
      selectedOptionId: 'a',
    });
    expect(perfect.pointsEarned).toBe(100);
    expect(perfect.imbalancePoints).toBe(40);
    expect(perfect.favoredSidePoints).toBe(20);
    expect(perfect.planPoints).toBe(40);
    expect(perfect.tacticalPenalty).toBe(0);
    expect(perfect.tacticalBlunder).toBe(false);
    expect(perfect.solved).toBe(true);
    expect(perfect.mistakesCount).toBe(0);

    // 2. Partial 1/2 imbalances + favored side + correct plan = 80/100 (solved)
    const partial = scoreImbalanceSubmission(SAMPLE_IMBALANCE_EXERCISE, {
      selectedImbalances: ['space', 'material'],
      selectedFavoredSide: 'w',
      selectedOptionId: 'a',
    });
    expect(partial.pointsEarned).toBe(80);
    expect(partial.imbalancePoints).toBe(20);
    expect(partial.matchedImbalances).toEqual(['space']);
    expect(partial.wrongImbalances).toEqual(['material']);
    expect(partial.missedImbalances).toEqual(['superior_minor_piece']);
    expect(partial.solved).toBe(true);

    // 3. 1/2 imbalances + wrong side + correct plan = 60/100 (<70 -> not solved)
    const belowPass = scoreImbalanceSubmission(SAMPLE_IMBALANCE_EXERCISE, {
      selectedImbalances: ['space'],
      selectedFavoredSide: 'b',
      selectedOptionId: 'a',
    });
    expect(belowPass.pointsEarned).toBe(60);
    expect(belowPass.solved).toBe(false);

    // 4. Perfect diagnosis + 1 hint used = 90/100
    const withHint = scoreImbalanceSubmission(SAMPLE_IMBALANCE_EXERCISE, {
      selectedImbalances: ['space', 'superior_minor_piece'],
      selectedFavoredSide: 'w',
      selectedOptionId: 'a',
      hintsUsed: 1,
    });
    expect(withHint.pointsEarned).toBe(90);
    expect(withHint.hintPenalty).toBe(10);
    expect(withHint.solved).toBe(true);

    // 5. Wrong plan with tactical refutation -> -20 tactical safety penalty (40 + 20 + 0 - 20 = 40)
    const blunderPlan = scoreImbalanceSubmission(SAMPLE_IMBALANCE_EXERCISE, {
      selectedImbalances: ['space', 'superior_minor_piece'],
      selectedFavoredSide: 'w',
      selectedOptionId: 'b',
    });
    expect(blunderPlan.planCorrect).toBe(false);
    expect(blunderPlan.tacticalBlunder).toBe(true);
    expect(blunderPlan.tacticalPenalty).toBe(IMBALANCE_TACTICAL_PENALTY);
    expect(blunderPlan.refutationUci).toEqual(['e5f6']);
    expect(blunderPlan.pointsEarned).toBe(40);
    expect(blunderPlan.solved).toBe(false);

    // 6. Wrong plan WITHOUT refutation -> no tactical penalty (40 + 20 + 0 = 60)
    const passiveWrong = scoreImbalanceSubmission(SAMPLE_IMBALANCE_EXERCISE, {
      selectedImbalances: ['space', 'superior_minor_piece'],
      selectedFavoredSide: 'w',
      selectedOptionId: 'c',
    });
    expect(passiveWrong.tacticalBlunder).toBe(false);
    expect(passiveWrong.tacticalPenalty).toBe(0);
    expect(passiveWrong.pointsEarned).toBe(60);
    expect(passiveWrong.solved).toBe(false);

    // 7. Unsafe board move violating tacticalSafetyUci -> tactical blunder penalty
    const unsafeBoardMove = scoreImbalanceSubmission(SAMPLE_IMBALANCE_EXERCISE, {
      selectedImbalances: ['space', 'superior_minor_piece'],
      selectedFavoredSide: 'w',
      selectedOptionId: null,
      committedMoveUci: 'h7h6',
    });
    expect(unsafeBoardMove.tacticalBlunder).toBe(true);
    expect(unsafeBoardMove.tacticalPenalty).toBe(20);
    expect(unsafeBoardMove.pointsEarned).toBe(40);
    expect(unsafeBoardMove.solved).toBe(false);

    // 8. Timed out -> 0/100, solved=false
    const timedOut = scoreImbalanceSubmission(SAMPLE_IMBALANCE_EXERCISE, {
      selectedImbalances: ['space', 'superior_minor_piece'],
      selectedFavoredSide: 'w',
      selectedOptionId: 'a',
      timedOut: true,
    });
    expect(timedOut.pointsEarned).toBe(0);
    expect(timedOut.solved).toBe(false);
    expect(timedOut.timedOut).toBe(true);
  });

  it('builds feedback arrows, parses legal board moves, and formats SAN', () => {
    const targets = getImbalanceLegalTargets(SAMPLE_IMBALANCE_EXERCISE.fen, 'g8');
    expect(targets).toContain('e7');
    const preview = applyImbalancePreviewMove(SAMPLE_IMBALANCE_EXERCISE.fen, 'g8', 'e7');
    expect(preview).toEqual({ from: 'g8', to: 'e7', uci: 'g8e7', san: 'Ne7' });
    expect(formatUciMoveSan(SAMPLE_IMBALANCE_EXERCISE.fen, 'g8e7')).toBe('Ne7');
    expect(matchPlanOptionByMove(SAMPLE_IMBALANCE_EXERCISE, 'g8e7')?.optionId).toBe('a');

    const missEval = scoreImbalanceSubmission(SAMPLE_IMBALANCE_EXERCISE, {
      selectedImbalances: ['space'],
      selectedFavoredSide: 'w',
      selectedOptionId: 'b',
    });
    const arrows = buildImbalanceFeedbackArrows(SAMPLE_IMBALANCE_EXERCISE, missEval);
    expect(arrows).toEqual([
      { from: 'g8', to: 'e7', color: 'green' },
      { from: 'e5', to: 'f6', color: 'red' },
    ]);
  });

  it('evaluates 0..3 star rubric and session exit gates matching backend progression_gate.py', () => {
    expect(computeImbalanceStars(59, SAMPLE_BOSS_MODULE.exitGate.starRubric)).toBe(0);
    expect(computeImbalanceStars(60, SAMPLE_BOSS_MODULE.exitGate.starRubric)).toBe(1);
    expect(computeImbalanceStars(75, SAMPLE_BOSS_MODULE.exitGate.starRubric)).toBe(2);
    expect(computeImbalanceStars(90, SAMPLE_BOSS_MODULE.exitGate.starRubric)).toBe(3);
    expect(isZeroHintImbalanceModule(SAMPLE_BOSS_MODULE)).toBe(true);
    expect(isPhase4BossModule(SAMPLE_BOSS_MODULE)).toBe(true);
    expect(isZeroHintImbalanceModule(SAMPLE_GUIDED_MODULE)).toBe(false);

    const perfectEval = scoreImbalanceSubmission(SAMPLE_IMBALANCE_EXERCISE, {
      selectedImbalances: ['space', 'superior_minor_piece'],
      selectedFavoredSide: 'w',
      selectedOptionId: 'a',
    });
    const blunderEval = scoreImbalanceSubmission(SAMPLE_IMBALANCE_EXERCISE, {
      selectedImbalances: ['space', 'superior_minor_piece'],
      selectedFavoredSide: 'w',
      selectedOptionId: 'b',
    });

    const attempts = [
      ...Array.from({ length: 12 }, (_, idx) =>
        buildImbalanceAttemptPayload(
          { ...SAMPLE_IMBALANCE_EXERCISE, exerciseId: `ex_${idx}` },
          perfectEval,
          { solveTimeMs: 12_000 },
        ),
      ),
      ...Array.from({ length: 3 }, (_, idx) =>
        buildImbalanceAttemptPayload(
          { ...SAMPLE_IMBALANCE_EXERCISE, exerciseId: `ex_miss_${idx}` },
          blunderEval,
          { solveTimeMs: 25_000 },
        ),
      ),
    ];

    const summary = summarizeImbalanceSession(attempts, SAMPLE_BOSS_MODULE, 420, false);
    expect(summary.accuracyPct).toBe(80);
    expect(summary.score100).toBe(88);
    expect(summary.stars).toBe(2);
    expect(summary.blunderCount).toBe(3);
    expect(summary.passedGate).toBe(true);

    // Exceeding time limit fails gate
    const timedSummary = summarizeImbalanceSession(attempts, SAMPLE_BOSS_MODULE, 905, true);
    expect(timedSummary.passedGate).toBe(false);
    expect(timedSummary.gateReasonKey).toBe('time_exceeded');

    // Non-tagger hybrid helper parity
    expect(
      scoreNonTaggerAttemptPoints({
        exerciseId: 'ex_sp',
        solved: true,
        mistakesCount: 1,
        hintsUsed: 0,
        solveTimeMs: 5000,
        timedOut: false,
        blundered: false,
      }),
    ).toBe(85);
    expect(IMBALANCE_MAX_POINTS).toBe(100);
  });

  it('validates all 277 real Phase 4 catalog exercises across all 24 IM-4.* modules', () => {
    const repoRoot = path.resolve(__dirname, '..', '..', '..');
    const exercisesPath = path.join(
      repoRoot,
      'backend',
      'src',
      'jodachess',
      'catalog',
      'v1',
      'exercises_p4.json',
    );
    const modulesPath = path.join(
      repoRoot,
      'backend',
      'src',
      'jodachess',
      'catalog',
      'v1',
      'modules.json',
    );

    const exBundle = JSON.parse(fs.readFileSync(exercisesPath, 'utf-8')) as {
      exercises: CurriculumExerciseItem[];
    };
    const modBundle = JSON.parse(fs.readFileSync(modulesPath, 'utf-8')) as {
      modules: ModuleSpec[];
    };

    const p4Modules = modBundle.modules.filter((m) => m.phaseId === 'phase_4');
    expect(p4Modules).toHaveLength(24);
    expect(exBundle.exercises).toHaveLength(277);

    const taggerExercises = exBundle.exercises.filter(isImbalanceExercise);
    expect(taggerExercises).toHaveLength(206);

    for (const ex of taggerExercises) {
      const correctOpt = ex.imbalanceConfig.planOptions.find((o) => o.isCorrect);
      expect(correctOpt, ex.exerciseId).toBeDefined();
      const perfect = scoreImbalanceSubmission(ex, {
        selectedImbalances: ex.imbalanceConfig.primaryImbalances,
        selectedFavoredSide: ex.imbalanceConfig.favoredSide,
        selectedOptionId: correctOpt?.optionId ?? null,
      });
      expect(perfect.pointsEarned, ex.exerciseId).toBe(100);
      expect(perfect.solved, ex.exerciseId).toBe(true);
      expect(perfect.tacticalBlunder, ex.exerciseId).toBe(false);

      // Every refuted wrong option triggers tactical safety penalty
      const refutedOpt = ex.imbalanceConfig.planOptions.find(
        (o) => !o.isCorrect && o.refutationUci.length > 0,
      );
      expect(refutedOpt, ex.exerciseId).toBeDefined();
      const refuted = scoreImbalanceSubmission(ex, {
        selectedImbalances: ex.imbalanceConfig.primaryImbalances,
        selectedFavoredSide: ex.imbalanceConfig.favoredSide,
        selectedOptionId: refutedOpt?.optionId ?? null,
      });
      expect(refuted.tacticalBlunder, ex.exerciseId).toBe(true);
      expect(refuted.tacticalPenalty, ex.exerciseId).toBe(20);
      expect(refuted.solved, ex.exerciseId).toBe(false);
    }

    // Verify routing dispatch: 21 modules -> ImbalanceTaggerArena, 1 -> HybridEndgame, 2 -> Puzzle
    const byModule = new Map<string, CurriculumExerciseItem[]>();
    for (const ex of exBundle.exercises) {
      const list = byModule.get(ex.moduleId) ?? [];
      list.push(ex);
      byModule.set(ex.moduleId, list);
    }

    let taggerModCount = 0;
    for (const mod of p4Modules) {
      const items = byModule.get(mod.moduleId) ?? [];
      if (requiresImbalanceTaggerRunner(items)) {
        taggerModCount += 1;
        // Must never simultaneously match requiresHybridEndgameRunner
        expect(requiresHybridEndgameRunner(items), mod.moduleId).toBe(false);
      }
      if (['im_4_1_6', 'im_4_2_6', 'im_4_3_6', 'im_4_4_5', 'im_4_4_6'].includes(mod.moduleId)) {
        expect(isZeroHintImbalanceModule(mod), mod.moduleId).toBe(true);
      }
    }
    expect(taggerModCount).toBe(21);
  });
});
