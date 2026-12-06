import { render, screen, waitFor } from '@testing-library/react';
import userEvent from '@testing-library/user-event';
import { describe, expect, it, vi } from 'vitest';
import type { ApiPort } from '../ports/apiPort';
import { ANCHORS } from '../shared/anchors';
import { COPY } from '../shared/i18n';
import type { CurriculumPhasesResponse, ModuleWithProgress } from '../shared/types';
import { RoadmapView } from './RoadmapView';

const RUBRIC = { oneStarMin: 60, twoStarMin: 75, threeStarMin: 90 } as const;

function makeModule(
  moduleId: string,
  code: string,
  phaseId: 'phase_1' | 'phase_2' | 'phase_3' | 'phase_5',
  tierCode: string,
  order: number,
  status: 'locked' | 'unlocked' | 'in_progress' | 'mastered',
  stars: number,
  playableInRelease: 'v0.2.0' | 'v0.3.0' | 'v0.4.0' = 'v0.2.0',
  isDiagnosticMix = false,
): ModuleWithProgress {
  return {
    module: {
      moduleId,
      code,
      phaseId,
      tierCode,
      order,
      title: { en: `Title ${code}`, uk: `Назва ${code}` },
      objective: { en: `Objective for ${code}`, uk: `Мета для ${code}` },
      subTier: isDiagnosticMix ? 'Gate' : 'Intro',
      playableInRelease,
      primaryMode: isDiagnosticMix ? 'PUZZLE_DIAGNOSTIC' : 'SANDBOX_DRILL',
      isDiagnosticMix,
      hintsEnabled: !isDiagnosticMix,
      sessionDrawCount: 1,
      poolSize: 1,
      skillWeights: { material: 0.2, tactics: 0.2, calculation: 0.2, kingSafety: 0.2, tempo: 0.2 },
      exitGate: { ruleType: 'min_score', minScore100: 60, starRubric: RUBRIC },
    },
    progress: {
      uid: 'u1',
      moduleId,
      phaseId,
      status,
      bestScore100: stars > 0 ? 92 : 0,
      stars,
      currentStreak: 0,
      bestStreak: 0,
      attemptsCount: stars > 0 ? 2 : 0,
      updatedAt: '',
    },
  };
}

const SAMPLE_PHASES: CurriculumPhasesResponse = {
  schemaVersion: 'v1',
  catalogRevision: '2026-12-06.v1',
  etag: '"v1-test"',
  activeReleases: ['v0.2.0', 'v0.3.0'],
  phases: [
    {
      phase: {
        phaseId: 'phase_1',
        order: 1,
        pedagogySystem: 'MINIGAMES',
        title: { en: 'Phase 1: Mini-Games', uk: 'Етап 1: Міні-ігри' },
        summary: { en: 'Master piece basics.', uk: 'Опануйте основи фігур.' },
        targetEloBand: { min: 0, max: 800 },
        playableInRelease: 'v0.2.0',
        unlockGate: { ruleType: 'none', starRubric: RUBRIC },
      },
      unlocked: true,
      totalModules: 4,
      playableModules: 4,
      masteredModules: 1,
      earnedStars: 3,
      maxStars: 12,
      modules: [
        makeModule('mg_1_1_1', 'MG-1.1.1', 'phase_1', '1.1', 1, 'mastered', 3),
        makeModule('mg_1_2_1', 'MG-1.2.1', 'phase_1', '1.2', 2, 'unlocked', 0),
        makeModule('mg_1_3_1', 'MG-1.3.1', 'phase_1', '1.3', 3, 'locked', 0),
        makeModule('mg_1_4_6', 'MG-1.4.6', 'phase_1', '1.4', 4, 'locked', 0),
      ],
    },
    {
      phase: {
        phaseId: 'phase_2',
        order: 2,
        pedagogySystem: 'STEPS',
        title: { en: 'Phase 2: Steps Method', uk: 'Етап 2: Метод Кроків' },
        summary: { en: 'Tactical vision drills.', uk: 'Тренування тактичного бачення.' },
        targetEloBand: { min: 800, max: 1200 },
        playableInRelease: 'v0.2.0',
        unlockGate: {
          ruleType: 'consecutive_clears',
          requiredModuleId: 'mg_1_4_6',
          consecutiveClears: 3,
          starRubric: RUBRIC,
        },
      },
      unlocked: false,
      totalModules: 1,
      playableModules: 1,
      masteredModules: 0,
      earnedStars: 0,
      maxStars: 3,
      modules: [
        makeModule('st_2_4_6', 'ST-2.4.6', 'phase_2', '2.4', 24, 'locked', 0, 'v0.2.0', true),
      ],
    },
    {
      phase: {
        phaseId: 'phase_3',
        order: 3,
        pedagogySystem: 'ENDGAMES',
        title: { en: 'Phase 3: Endgames', uk: 'Етап 3: Ендшпілі' },
        summary: { en: 'Endgame conversion.', uk: 'Реалізація ендшпілів.' },
        targetEloBand: { min: 1150, max: 1350 },
        playableInRelease: 'v0.3.0',
        unlockGate: { ruleType: 'diagnostic_accuracy', minAccuracyPct: 80, starRubric: RUBRIC },
      },
      unlocked: false,
      totalModules: 1,
      playableModules: 1,
      masteredModules: 0,
      earnedStars: 0,
      maxStars: 3,
      modules: [
        makeModule('eg_3_1_1', 'EG-3.1.1', 'phase_3', '3.1', 1, 'locked', 0, 'v0.3.0'),
      ],
    },
    {
      phase: {
        phaseId: 'phase_4',
        order: 4,
        pedagogySystem: 'IMBALANCES',
        title: { en: 'Phase 4: Imbalances', uk: 'Етап 4: Дисбаланси' },
        summary: { en: 'Imbalances.', uk: 'Дисбаланси.' },
        targetEloBand: { min: 1300, max: 1550 },
        playableInRelease: 'v0.3.0',
        unlockGate: { ruleType: 'diagnostic_accuracy', minAccuracyPct: 80, starRubric: RUBRIC },
      },
      unlocked: false,
      totalModules: 0,
      playableModules: 0,
      masteredModules: 0,
      earnedStars: 0,
      maxStars: 0,
      modules: [],
    },
    {
      phase: {
        phaseId: 'phase_5',
        order: 5,
        pedagogySystem: 'WOODPECKER',
        title: { en: 'Phase 5: Woodpecker', uk: 'Етап 5: Вудпекер' },
        summary: { en: 'Woodpecker.', uk: 'Вудпекер.' },
        targetEloBand: { min: 1500, max: 1750 },
        playableInRelease: 'v0.4.0',
        unlockGate: { ruleType: 'diagnostic_accuracy', minAccuracyPct: 80, starRubric: RUBRIC },
      },
      unlocked: false,
      totalModules: 1,
      playableModules: 0,
      masteredModules: 0,
      earnedStars: 0,
      maxStars: 0,
      modules: [
        makeModule('wp_5_1_1', 'WP-5.1.1', 'phase_5', '5.1', 1, 'locked', 0, 'v0.4.0'),
      ],
    },
    {
      phase: {
        phaseId: 'phase_6',
        order: 6,
        pedagogySystem: 'YUSUPOV',
        title: { en: 'Phase 6: Mastery Exams', uk: 'Етап 6: Іспити' },
        summary: { en: 'Exams.', uk: 'Іспити.' },
        targetEloBand: { min: 1700, max: 2200 },
        playableInRelease: 'v0.4.0',
        unlockGate: { ruleType: 'woodpecker_sprint', minAccuracyPct: 85, starRubric: RUBRIC },
      },
      unlocked: false,
      totalModules: 0,
      playableModules: 0,
      masteredModules: 0,
      earnedStars: 0,
      maxStars: 0,
      modules: [],
    },
  ],
};

function createMockApi(overrides?: Partial<ApiPort>): ApiPort {
  return {
    getMe: vi.fn(),
    patchMe: vi.fn(),
    getGamificationSummary: vi.fn(),
    saveGame: vi.fn(),
    getGame: vi.fn(),
    getAdminFeedback: vi.fn(),
    requestCoachComment: vi.fn(),
    submitFeedbackReaction: vi.fn(),
    submitFeedbackPulse: vi.fn(),
    getCurriculumPhases: vi.fn(async () => SAMPLE_PHASES),
    getCurriculumModule: vi.fn(async () => null),
    getMistakeVault: vi.fn(),
    submitCurriculumSession: vi.fn(),
    ...overrides,
  };
}

describe('RoadmapView (#38, #50)', () => {
  it('displays 6 phases, 4 tiers in Phase 1, star ratings, Coming in v0.4.0 badges, and opens a lesson', async () => {
    const user = userEvent.setup();
    const api = createMockApi();
    const onSelectPhase = vi.fn();
    const onOpenModule = vi.fn();
    const onBackToBoard = vi.fn();

    render(
      <RoadmapView
        t={COPY.en}
        lang="en"
        selectedPhase="phase_1"
        api={api}
        onSelectPhase={onSelectPhase}
        onOpenModule={onOpenModule}
        onToggleLang={vi.fn()}
        onBackToBoard={onBackToBoard}
      />,
    );

    await waitFor(() => {
      expect(document.getElementById(ANCHORS.roadmapDrawerPhaseList)).not.toBeNull();
    });

    // All 6 phases are listed
    expect(screen.getAllByRole('button', { name: /Phase [1-6]:/i })).toHaveLength(6);
    // Phases 5-6 clearly marked Coming in v0.4.0 while Phases 3-4 are active v0.3.0
    expect(screen.getAllByText(/Coming in v0\.4\.0/i).length).toBeGreaterThanOrEqual(2);
    expect(screen.queryByText(/Coming in v0\.3\.0/i)).toBeNull();
    // All 4 tiers of Phase 1 rendered
    expect(screen.getByRole('heading', { name: /Tier 1\.1/i })).toBeInTheDocument();
    expect(screen.getByRole('heading', { name: /Tier 1\.2/i })).toBeInTheDocument();
    expect(screen.getByRole('heading', { name: /Tier 1\.3/i })).toBeInTheDocument();
    expect(screen.getByRole('heading', { name: /Tier 1\.4/i })).toBeInTheDocument();
    // Star rating accessible label
    expect(screen.getByLabelText(/3 of 3 stars earned/i)).toBeInTheDocument();

    // Open lesson CTA for unlocked module
    const moduleCard = document.getElementById(ANCHORS.roadmapDrawerModuleCard);
    expect(moduleCard).not.toBeNull();
    await user.click(screen.getByRole('button', { name: /^Open Lesson →$/i }));
    expect(onOpenModule).toHaveBeenCalledWith('mg_1_2_1', 'lesson');

    // Selecting Phase 3 notifies parent route
    await user.click(screen.getByRole('button', { name: /Phase 3: Endgames/i }));
    expect(onSelectPhase).toHaveBeenCalledWith('phase_3');

    // Escape closes drawer back to board (RULE-OVERLAY-DISMISS)
    await user.keyboard('{Escape}');
    expect(onBackToBoard).toHaveBeenCalled();
  });

  it('renders Ukrainian (UK) labels and disabled Coming in v0.4.0 CTA on Phase 5', async () => {
    const api = createMockApi();
    render(
      <RoadmapView
        t={COPY.uk}
        lang="uk"
        selectedPhase="phase_5"
        api={api}
        onSelectPhase={vi.fn()}
        onOpenModule={vi.fn()}
        onToggleLang={vi.fn()}
        onBackToBoard={vi.fn()}
      />,
    );

    await waitFor(() => {
      expect(screen.getByRole('heading', { name: /Етап 5: Вудпекер/i })).toBeInTheDocument();
    });

    const disabledBtns = screen
      .getAllByRole('button', { name: /Скоро у v0\.4\.0/i })
      .filter((btn) => (btn as HTMLButtonElement).disabled);
    expect(disabledBtns.length).toBe(1);
  });

  it('supports configurable activeReleases prop to gate v0.3.0 when only v0.2.0 is active', async () => {
    const api = createMockApi();
    render(
      <RoadmapView
        t={COPY.en}
        lang="en"
        selectedPhase="phase_3"
        api={api}
        activeReleases={['v0.2.0']}
        onSelectPhase={vi.fn()}
        onOpenModule={vi.fn()}
        onToggleLang={vi.fn()}
        onBackToBoard={vi.fn()}
      />,
    );

    await waitFor(() => {
      expect(screen.getByRole('heading', { name: /Phase 3: Endgames/i })).toBeInTheDocument();
    });

    const disabledBtns = screen
      .getAllByRole('button', { name: /Coming in v0\.3\.0/i })
      .filter((btn) => (btn as HTMLButtonElement).disabled);
    expect(disabledBtns.length).toBe(1);
  });
});
