import { readFileSync } from 'node:fs';
import { resolve } from 'node:path';
import { describe, expect, it } from 'vitest';
import {
  buildExamCurriculumSessionPayload,
  buildExamSessionUpsertPayload,
  clearExamQuestionAnswer,
  computeLocalExamSummary,
  createExamRunState,
  evaluateExamItemPoints,
  formatCooldownCountdown,
  formatExamClock,
  getYusupovBookInfo,
  getYusupovExamConfig,
  groupPhase6ByColorTier,
  requiresLessonExamArena,
  selectExamQuestion,
  submitExamMove,
  YUSUPOV_GRAND_GRAD_MODULE_ID,
} from './lessonExam';
import type {
  ExamExerciseSpec,
  ModuleSpec,
  ModuleWithProgress,
  UserExamSession,
} from '../shared/types';
import type { SquareCoord } from './chessTypes';

function makeChapterModule(overrides: Partial<ModuleSpec> = {}): ModuleSpec {
  return {
    moduleId: 'yu_6_1_1',
    code: 'YU-6.1.1',
    phaseId: 'phase_6',
    tierCode: '6.1',
    order: 1,
    title: { en: 'Mating Motifs & Calculation', uk: 'Матові мотиви та розрахунок' },
    objective: { en: 'Score >=17/24 on 12 chapter puzzles.', uk: 'Наберіть >=17/24 на 12 задачах.' },
    subTier: 'Orange',
    playableInRelease: 'v0.4.0',
    primaryMode: 'LESSON_EXAM',
    isDiagnosticMix: true,
    hintsEnabled: false,
    sessionDrawCount: 12,
    poolSize: 12,
    skillWeights: { material: 0.2, tactics: 0.25, calculation: 0.25, kingSafety: 0.15, tempo: 0.15 },
    exitGate: {
      ruleType: 'exam_points',
      minScore100: 71,
      maxHintsAllowed: 0,
      timeLimitSec: 3600,
      cooldownDaysOnPartial: 21,
      minExamPoints: 17,
      partialMinExamPoints: 13,
      resetBlockModuleIds: ['yu_6_1_1'],
      starRubric: { oneStarMin: 54, twoStarMin: 71, threeStarMin: 88 },
    },
    ...overrides,
  };
}

function makeGrandGradModule(): ModuleSpec {
  return makeChapterModule({
    moduleId: YUSUPOV_GRAND_GRAD_MODULE_ID,
    code: 'YU-6.3.18',
    tierCode: '6.3',
    order: 54,
    subTier: 'Green',
    sessionDrawCount: 24,
    poolSize: 24,
    exitGate: {
      ruleType: 'exam_points',
      minScore100: 75,
      maxHintsAllowed: 0,
      timeLimitSec: 10800,
      cooldownDaysOnPartial: 30,
      minExamPoints: 18,
      partialMinExamPoints: 14,
      resetBlockModuleIds: [
        'yu_6_3_13',
        'yu_6_3_14',
        'yu_6_3_15',
        'yu_6_3_16',
        'yu_6_3_17',
        'yu_6_3_18',
      ],
      starRubric: { oneStarMin: 58, twoStarMin: 75, threeStarMin: 88 },
    },
  });
}

function makeExamItem(slot: number, maxPoints: 1 | 2 = 2): ExamExerciseSpec {
  return {
    exerciseId: `ex_yu_6_1_1_${String(slot).padStart(2, '0')}`,
    moduleId: maxPoints === 1 ? YUSUPOV_GRAND_GRAD_MODULE_ID : 'yu_6_1_1',
    phaseId: 'phase_6',
    mode: 'LESSON_EXAM',
    source: 'jodachess_original',
    sourcePuzzleId: null,
    colorTier: maxPoints === 1 ? 'Green' : 'Orange',
    bookNumber: maxPoints === 1 ? 9 : 1,
    examSlot: slot,
    fen: 'r5k1/1p3ppp/p7/8/8/7P/P2R1PP1/3R2K1 w - - 0 31',
    playerColor: 'w',
    themeTags: ['deflection', 'backRankMate'],
    ratingBand: 1600,
    maxPoints,
    prompt: { en: 'Find the winning line.', uk: 'Знайдіть виграшний варіант.' },
    timeLimitSec: 300,
    solutionTree: {
      uciMoves: ['d2d8', 'a8d8', 'd1d8'],
      altWinningMoves: [],
      maxPoints,
      remedialModuleId: 'yu_6_1_2',
    },
    partialCreditLines:
      maxPoints === 2
        ? [
            {
              uciMoves: ['h3h4'],
              awardedPoints: 1,
              note: {
                en: 'Practical move earning 1/2 pt.',
                uk: 'Практичний хід на 1/2 бала.',
              },
            },
          ]
        : [],
  };
}

describe('lessonExam domain engine (#81, REQ-YUS-001/003)', () => {
  it('resolves chapter exam, synthesis exam, and YU-6.3.18 Grand Graduation configs accurately', () => {
    const chMod = makeChapterModule();
    const chCfg = getYusupovExamConfig(chMod, 12);
    expect(chCfg.isGrandGraduation).toBe(false);
    expect(chCfg.isSynthesisExam).toBe(false);
    expect(chCfg.totalLimitSec).toBe(3600);
    expect(chCfg.passPoints).toBe(17);
    expect(chCfg.partialMinPoints).toBe(13);
    expect(chCfg.cooldownDays).toBe(21);
    expect(chCfg.itemMaxPoints).toBe(2);

    const ggMod = makeGrandGradModule();
    const ggCfg = getYusupovExamConfig(ggMod, 24);
    expect(ggCfg.isGrandGraduation).toBe(true);
    expect(ggCfg.isSynthesisExam).toBe(true);
    expect(ggCfg.totalLimitSec).toBe(10800);
    expect(ggCfg.passPoints).toBe(18);
    expect(ggCfg.partialMinPoints).toBe(14);
    expect(ggCfg.cooldownDays).toBe(30);
    expect(ggCfg.itemMaxPoints).toBe(1);
    expect(ggCfg.resetBlockModuleIds).toHaveLength(6);

    expect(requiresLessonExamArena(chMod, [makeExamItem(1, 2)])).toBe(true);
  });

  it('scores full credit (2/2), partial credit (1/2), and wrong/unanswered (0/2) identically to backend', () => {
    const ex = makeExamItem(1, 2);
    expect(evaluateExamItemPoints(ex, ['d2d8', 'a8d8', 'd1d8'])).toEqual({
      pointsEarned: 2,
      matchedPartialNote: null,
    });
    const partial = evaluateExamItemPoints(ex, ['h3h4']);
    expect(partial.pointsEarned).toBe(1);
    expect(partial.matchedPartialNote?.en).toContain('1/2 pt');
    expect(evaluateExamItemPoints(ex, ['g1f1']).pointsEarned).toBe(0);
    expect(evaluateExamItemPoints(ex, [], false).pointsEarned).toBe(0);
    expect(evaluateExamItemPoints(ex, ['d2d8', 'a8d8', 'd1d8'], true).pointsEarned).toBe(0);
  });

  it('handles multi-ply auto-replies, partial lines, clear/revise, and server checkpoint hydration', () => {
    const mod = makeChapterModule();
    const items = Array.from({ length: 12 }, (_, idx) => makeExamItem(idx + 1, 2));
    let state = createExamRunState({ module: mod, exercises: items });

    // Multi-ply solution on slot 1: d2d8 -> auto reply a8d8 -> continue_line -> d1d8 -> answered
    const step1 = submitExamMove(state, 'd2', 'd8', 15);
    expect(step1.kind).toBe('continue_line');
    expect(step1.opponentReplySan).toBe('Rxd8');
    state = step1.state;
    expect(state.items[0].status).toBe('in_progress');
    expect(state.items[0].submittedUciMoves).toEqual(['d2d8', 'a8d8']);

    const step2 = submitExamMove(state, 'd1', 'd8', 12);
    expect(step2.kind).toBe('answered');
    state = step2.state;
    expect(state.items[0].status).toBe('answered');
    expect(state.items[0].submittedUciMoves).toEqual(['d2d8', 'a8d8', 'd1d8']);

    // Partial credit on slot 2
    state = selectExamQuestion(state, 1);
    const partialMove = submitExamMove(state, 'h3', 'h4', 10);
    expect(partialMove.kind).toBe('answered');
    state = partialMove.state;

    // Build PUT checkpoint payload & re-hydrate into a fresh session
    const upsert = buildExamSessionUpsertPayload(state, 3100, 'in_progress');
    expect(upsert.remainingSec).toBe(3100);
    expect(Object.keys(upsert.answersByExerciseId)).toHaveLength(2);
    expect(upsert.answersByExerciseId[items[0].exerciseId].partialPoints).toBe(2);
    expect(upsert.answersByExerciseId[items[1].exerciseId].partialPoints).toBe(1);

    const saved: UserExamSession = {
      id: 'dev__yu_6_1_1',
      uid: 'dev',
      moduleId: 'yu_6_1_1',
      phaseId: 'phase_6',
      status: 'in_progress',
      totalLimitSec: 3600,
      remainingSec: 3100,
      answersByExerciseId: upsert.answersByExerciseId,
      startedAt: '2026-12-09T07:00:00Z',
      updatedAt: '2026-12-09T07:08:20Z',
    };
    const resumed = createExamRunState({ module: mod, exercises: items, savedSession: saved });
    expect(resumed.resumedFromServer).toBe(true);
    expect(resumed.remainingSec).toBe(3100);
    expect(resumed.currentIndex).toBe(2); // Automatically jumped to first unanswered slot (#3)

    // Clear answer resets slot back to unanswered
    const cleared = clearExamQuestionAnswer(resumed, 1);
    expect(cleared.items[1].status).toBe('unanswered');
    expect(cleared.items[1].submittedUciMoves).toEqual([]);
  });

  it('classifies Pass (>=17/24), Cooldown (13-16/24), Reset (<=12/24), and YU-6.3.18 Rapid dual-gate bands', () => {
    const mod = makeChapterModule();
    const items = Array.from({ length: 12 }, (_, idx) => makeExamItem(idx + 1, 2));

    const buildWithPoints = (fullCount: number, partialCount: number) => {
      const state = createExamRunState({ module: mod, exercises: items });
      const populated = state.items.map((item, idx) => {
        if (idx < fullCount) {
          return { ...item, submittedUciMoves: ['d2d8', 'a8d8', 'd1d8'], status: 'answered' as const };
        }
        if (idx < fullCount + partialCount) {
          return { ...item, submittedUciMoves: ['h3h4'], status: 'answered' as const };
        }
        return { ...item, submittedUciMoves: ['g1f1'], status: 'answered' as const };
      });
      return { ...state, items: populated, runStatus: 'submitted' as const };
    };

    // 8 full + 1 partial = 17/24 -> PASS
    const passSummary = computeLocalExamSummary(buildWithPoints(8, 1), mod);
    expect(passSummary.pointsEarned).toBe(17);
    expect(passSummary.outcomeBand).toBe('passed');
    expect(passSummary.passedGate).toBe(true);

    // 7 full + 1 partial = 15/24 -> COOLDOWN (21d)
    const cdSummary = computeLocalExamSummary(buildWithPoints(7, 1), mod);
    expect(cdSummary.pointsEarned).toBe(15);
    expect(cdSummary.outcomeBand).toBe('cooldown');
    expect(cdSummary.passedGate).toBe(false);

    // 6 full = 12/24 -> RESET
    const resetSummary = computeLocalExamSummary(buildWithPoints(6, 0), mod);
    expect(resetSummary.pointsEarned).toBe(12);
    expect(resetSummary.outcomeBand).toBe('reset');
    expect(resetSummary.passedGate).toBe(false);

    // Payload sends zero hints and submittedUciMoves
    const payload = buildExamCurriculumSessionPayload(buildWithPoints(8, 1), 'yexam-1', 1200);
    expect(payload.hintsUsed).toBe(0);
    expect(payload.attempts).toHaveLength(12);
    expect(payload.attempts[0].submittedUciMoves).toEqual(['d2d8', 'a8d8', 'd1d8']);

    // Grand Graduation 18/24 with 6/10 Rapid games -> passed_pending_rapid (no cooldown)
    const ggMod = makeGrandGradModule();
    const ggItems = Array.from({ length: 24 }, (_, idx) => makeExamItem(idx + 1, 1));
    const ggBase = createExamRunState({ module: ggMod, exercises: ggItems });
    const gg18 = {
      ...ggBase,
      runStatus: 'submitted' as const,
      items: ggBase.items.map((item, idx) =>
        idx < 18
          ? { ...item, submittedUciMoves: ['d2d8', 'a8d8', 'd1d8'], status: 'answered' as const }
          : { ...item, submittedUciMoves: ['g1f1'], status: 'answered' as const },
      ),
    };
    const pendingRapid = computeLocalExamSummary(gg18, ggMod, 6);
    expect(pendingRapid.pointsEarned).toBe(18);
    expect(pendingRapid.outcomeBand).toBe('passed_pending_rapid');
    expect(pendingRapid.passedGate).toBe(false);

    const graduated = computeLocalExamSummary(gg18, ggMod, 10);
    expect(graduated.outcomeBand).toBe('passed');
    expect(graduated.passedGate).toBe(true);
  });

  it('formats 60–180m clocks, bilingual cooldown countdowns, and groups Phase 6 by Orange/Blue/Green & Books 1–9', () => {
    expect(formatExamClock(3600)).toBe('01:00:00');
    expect(formatExamClock(5400)).toBe('01:30:00');
    expect(formatExamClock(10800)).toBe('03:00:00');
    expect(formatCooldownCountdown(21 * 86400 - 120, 'en')).toBe('20d 23h 58m');
    expect(formatCooldownCountdown(21 * 86400 - 120, 'uk')).toBe('20д 23г 58хв');

    const mods: ModuleWithProgress[] = [
      {
        module: makeChapterModule({ moduleId: 'yu_6_1_1', code: 'YU-6.1.1', subTier: 'Orange', tierCode: '6.1', order: 1 }),
        progress: { uid: 'u', moduleId: 'yu_6_1_1', phaseId: 'phase_6', status: 'mastered', bestScore100: 92, stars: 3, currentStreak: 1, bestStreak: 1, attemptsCount: 1, updatedAt: '' },
      },
      {
        module: makeChapterModule({ moduleId: 'yu_6_1_6', code: 'YU-6.1.6', subTier: 'Orange', tierCode: '6.1', order: 6 }),
        progress: { uid: 'u', moduleId: 'yu_6_1_6', phaseId: 'phase_6', status: 'cooldown', bestScore100: 63, stars: 1, currentStreak: 0, bestStreak: 0, attemptsCount: 1, updatedAt: '' },
      },
      {
        module: makeChapterModule({ moduleId: 'yu_6_2_1', code: 'YU-6.2.1', subTier: 'Blue', tierCode: '6.2', order: 19 }),
        progress: { uid: 'u', moduleId: 'yu_6_2_1', phaseId: 'phase_6', status: 'locked', bestScore100: 0, stars: 0, currentStreak: 0, bestStreak: 0, attemptsCount: 0, updatedAt: '' },
      },
      {
        module: makeGrandGradModule(),
        progress: { uid: 'u', moduleId: 'yu_6_3_18', phaseId: 'phase_6', status: 'locked', bestScore100: 0, stars: 0, currentStreak: 0, bestStreak: 0, attemptsCount: 0, updatedAt: '' },
      },
    ];

    expect(getYusupovBookInfo(mods[0].module)).toMatchObject({ colorTier: 'Orange', bookNumber: 1, isSynthesisExam: false });
    expect(getYusupovBookInfo(mods[1].module)).toMatchObject({ colorTier: 'Orange', bookNumber: 1, isSynthesisExam: true });
    expect(getYusupovBookInfo(mods[2].module)).toMatchObject({ colorTier: 'Blue', bookNumber: 4, isSynthesisExam: false });
    expect(getYusupovBookInfo(mods[3].module)).toMatchObject({ colorTier: 'Green', bookNumber: 9, isSynthesisExam: true, isGrandGraduation: true });

    const groups = groupPhase6ByColorTier(mods);
    expect(groups.map((g) => g.colorTier)).toEqual(['Orange', 'Blue', 'Green']);
    expect(groups[0].masteredCount).toBe(1);
    expect(groups[0].cooldownCount).toBe(1);
    expect(groups[0].books[0].bookNumber).toBe(1);
    expect(groups[2].books[0].bookNumber).toBe(9);
  });

  it('replays all 756 Phase 6 static catalog exam items cleanly to full 24/24 per module', () => {
    const catalogDir = resolve(process.cwd(), '../backend/src/jodachess/catalog/v1');
    const bundles = [
      'exercises_p6_orange.json',
      'exercises_p6_blue.json',
      'exercises_p6_green.json',
    ];
    let totalChecked = 0;

    for (const file of bundles) {
      const parsed = JSON.parse(readFileSync(resolve(catalogDir, file), 'utf-8')) as {
        exercises: ExamExerciseSpec[];
      };
      const byMod = new Map<string, ExamExerciseSpec[]>();
      for (const ex of parsed.exercises) {
        const list = byMod.get(ex.moduleId) ?? [];
        list.push(ex);
        byMod.set(ex.moduleId, list);
      }

      for (const [modId, exList] of byMod.entries()) {
        const mod = makeChapterModule({
          moduleId: modId,
          sessionDrawCount: exList.length,
          poolSize: exList.length,
        });
        let state = createExamRunState({ module: mod, exercises: exList });
        for (let idx = 0; idx < state.items.length; idx += 1) {
          state = selectExamQuestion(state, idx);
          const uciMoves = state.items[idx].exercise.solutionTree.uciMoves;
          for (let ply = 0; ply < uciMoves.length; ply += 2) {
            const uci = uciMoves[ply];
            const res = submitExamMove(
              state,
              uci.slice(0, 2) as SquareCoord,
              uci.slice(2, 4) as SquareCoord,
              5,
            );
            expect(res.kind, `${modId} #${idx + 1} ply ${ply} (${uci})`).not.toBe('illegal');
            state = res.state;
          }
          expect(state.items[idx].status).toBe('answered');
          totalChecked += 1;
        }
        const summary = computeLocalExamSummary(state, mod, 10);
        expect(summary.pointsEarned, modId).toBe(24);
      }
    }

    expect(totalChecked).toBe(756);
  });
});
