import { useCallback, useEffect, useMemo, useState } from 'react';
import {
  computeCooldownRemainingSecFromIso,
  formatCooldownCountdown,
  getYusupovBookInfo,
  groupPhase6ByColorTier,
  YUSUPOV_ANNOTATED_GAMES_REQUIRED,
  YUSUPOV_GRADUATION_BADGE_ID,
  YUSUPOV_GRAND_GRAD_MODULE_ID,
  YUSUPOV_TOTAL_PHASE6_MODULES,
} from '../domain/lessonExam';
import type { ApiPort } from '../ports/apiPort';
import { ANCHORS } from '../shared/anchors';
import type { CopyDictionary } from '../shared/i18n';
import { DEFAULT_ACTIVE_PLAYABLE_RELEASES, isReleasePlayable } from '../shared/releases';
import type { LearnTab, PhaseId } from '../shared/routes';
import type {
  CurriculumPhasesResponse,
  CurriculumPhaseSummary,
  CurriculumReleaseTag,
  GamificationSummaryResponse,
  Lang,
  ModuleProgressStatus,
  ModuleWithProgress,
  YusupovColorTier,
} from '../shared/types';
import { FatigueBanner } from './FatigueBanner';
import { StreakHudPill } from './StreakHudPill';

export interface RoadmapViewProps {
  t: CopyDictionary;
  lang: Lang;
  selectedPhase: PhaseId;
  api: ApiPort;
  activeReleases?: readonly CurriculumReleaseTag[];
  gamificationSummary?: GamificationSummaryResponse | null;
  settingsOpen?: boolean;
  onSelectPhase: (phase: PhaseId) => void;
  onOpenModule: (moduleId: string, tab?: LearnTab) => void;
  onOpenMistakeVault?: (moduleId?: string) => void;
  onOpenWoodpecker?: () => void;
  onOpenBadges?: () => void;
  onOpenSettings?: () => void;
  onToggleLang: () => void;
  onBackToBoard: () => void;
}

const STATUS_BADGE_CLASSES: Record<ModuleProgressStatus, string> = {
  mastered: 'border-emerald-400/60 bg-emerald-500/20 text-emerald-200',
  in_progress: 'border-sky-400/60 bg-sky-500/20 text-sky-200',
  unlocked: 'border-indigo-400/60 bg-indigo-500/20 text-indigo-200',
  cooldown: 'border-amber-400/60 bg-amber-500/20 text-amber-200',
  locked: 'border-slate-600 bg-slate-800 text-slate-400',
};

const COLOR_TIER_CARD_STYLES: Record<
  YusupovColorTier,
  { container: string; pill: string; heading: string; activeBtn: string }
> = {
  Orange: {
    container: 'border-orange-400/45 bg-orange-500/5',
    pill: 'border-orange-400/60 bg-orange-500/20 text-orange-100',
    heading: 'text-orange-200',
    activeBtn: 'border-orange-400 bg-orange-500/25 text-orange-50',
  },
  Blue: {
    container: 'border-sky-400/45 bg-sky-500/5',
    pill: 'border-sky-400/60 bg-sky-500/20 text-sky-100',
    heading: 'text-sky-200',
    activeBtn: 'border-sky-400 bg-sky-500/25 text-sky-50',
  },
  Green: {
    container: 'border-emerald-400/45 bg-emerald-500/5',
    pill: 'border-emerald-400/60 bg-emerald-500/20 text-emerald-100',
    heading: 'text-emerald-200',
    activeBtn: 'border-emerald-400 bg-emerald-500/25 text-emerald-50',
  },
};

function StarMeter({ stars, label }: { stars: number; label: string }) {
  const clamped = Math.max(0, Math.min(3, Math.round(stars)));
  return (
    <span
      aria-label={label}
      className="inline-flex shrink-0 items-center gap-0.5 text-[11px] leading-none"
    >
      {[1, 2, 3].map((idx) => (
        <span
          key={idx}
          aria-hidden="true"
          className={idx <= clamped ? 'text-amber-400' : 'text-slate-600'}
        >
          {idx <= clamped ? '★' : '☆'}
        </span>
      ))}
    </span>
  );
}

interface TierGroup {
  tierCode: string;
  items: ModuleWithProgress[];
  masteredCount: number;
}

function groupModulesByTier(modules: readonly ModuleWithProgress[]): TierGroup[] {
  const map = new Map<string, ModuleWithProgress[]>();
  for (const item of modules) {
    const existing = map.get(item.module.tierCode);
    if (existing) {
      existing.push(item);
    } else {
      map.set(item.module.tierCode, [item]);
    }
  }
  return Array.from(map.entries()).map(([tierCode, items]) => ({
    tierCode,
    items,
    masteredCount: items.filter((entry) => entry.progress.status === 'mastered').length,
  }));
}

export function RoadmapView({
  t,
  lang,
  selectedPhase,
  api,
  activeReleases,
  gamificationSummary = null,
  settingsOpen = false,
  onSelectPhase,
  onOpenModule,
  onOpenMistakeVault,
  onOpenWoodpecker,
  onOpenBadges,
  onOpenSettings,
  onToggleLang,
  onBackToBoard,
}: RoadmapViewProps) {
  const [data, setData] = useState<CurriculumPhasesResponse | null>(null);
  const [loading, setLoading] = useState<boolean>(true);
  const [loadError, setLoadError] = useState<boolean>(false);
  const [selectedModuleId, setSelectedModuleId] = useState<string | null>(null);
  const [selectedColorTier, setSelectedColorTier] = useState<YusupovColorTier | 'all'>('all');

  const loadPhases = useCallback(async () => {
    setLoading(true);
    setLoadError(false);
    try {
      const response = await api.getCurriculumPhases();
      setData(response);
    } catch {
      setLoadError(true);
    } finally {
      setLoading(false);
    }
  }, [api]);

  useEffect(() => {
    void loadPhases();
  }, [loadPhases]);

  // RULE-OVERLAY-DISMISS: Pressing Escape closes the Roadmap Drawer back to Play Arena
  useEffect(() => {
    if (settingsOpen) {
      return undefined;
    }
    const handleKeyDown = (event: KeyboardEvent) => {
      if (event.key === 'Escape') {
        onBackToBoard();
      }
    };
    document.addEventListener('keydown', handleKeyDown);
    return () => {
      document.removeEventListener('keydown', handleKeyDown);
    };
  }, [onBackToBoard, settingsOpen]);

  const activePhaseSummary: CurriculumPhaseSummary | null = useMemo(() => {
    if (!data || data.phases.length === 0) {
      return null;
    }
    return (
      data.phases.find((item) => item.phase.phaseId === selectedPhase) ?? data.phases[0]
    );
  }, [data, selectedPhase]);

  const tierGroups = useMemo(
    () => (activePhaseSummary ? groupModulesByTier(activePhaseSummary.modules) : []),
    [activePhaseSummary],
  );

  const isPhase6 = activePhaseSummary?.phase.phaseId === 'phase_6';

  const phase6ColorTierGroups = useMemo(
    () => (isPhase6 && activePhaseSummary ? groupPhase6ByColorTier(activePhaseSummary.modules) : []),
    [activePhaseSummary, isPhase6],
  );

  const visiblePhase6ColorTierGroups = useMemo(
    () =>
      selectedColorTier === 'all'
        ? phase6ColorTierGroups
        : phase6ColorTierGroups.filter((group) => group.colorTier === selectedColorTier),
    [phase6ColorTierGroups, selectedColorTier],
  );

  const phase6GraduationStats = useMemo(() => {
    if (!isPhase6 || !activePhaseSummary) {
      return null;
    }
    const grandMod = activePhaseSummary.modules.find(
      (entry) => entry.module.moduleId === YUSUPOV_GRAND_GRAD_MODULE_ID,
    );
    const grandExamPassed = grandMod?.progress.status === 'mastered';
    const rapidDone = Math.min(
      YUSUPOV_ANNOTATED_GAMES_REQUIRED,
      gamificationSummary?.streak.validSelfReviewsCount ?? 0,
    );
    const achPh08 = gamificationSummary?.achievements.find(
      (item) => item.badgeId === YUSUPOV_GRADUATION_BADGE_ID,
    );
    const graduated = Boolean(achPh08?.unlocked) || (
      activePhaseSummary.masteredModules >= YUSUPOV_TOTAL_PHASE6_MODULES &&
      grandExamPassed &&
      rapidDone >= YUSUPOV_ANNOTATED_GAMES_REQUIRED
    );
    return {
      masteredModules: activePhaseSummary.masteredModules,
      totalModules: activePhaseSummary.totalModules || YUSUPOV_TOTAL_PHASE6_MODULES,
      grandExamPassed,
      rapidDone,
      rapidRequired: YUSUPOV_ANNOTATED_GAMES_REQUIRED,
      graduated,
    };
  }, [activePhaseSummary, gamificationSummary, isPhase6]);

  // Keep a valid focused module inside the active phase for #roadmap-drawer__module-card
  const inspectedModule: ModuleWithProgress | null = useMemo(() => {
    if (!activePhaseSummary || activePhaseSummary.modules.length === 0) {
      return null;
    }
    if (selectedModuleId) {
      const found = activePhaseSummary.modules.find(
        (entry) => entry.module.moduleId === selectedModuleId,
      );
      if (found) {
        return found;
      }
    }
    return (
      activePhaseSummary.modules.find((entry) => entry.progress.status === 'in_progress') ??
      activePhaseSummary.modules.find((entry) => entry.progress.status === 'unlocked') ??
      activePhaseSummary.modules[0]
    );
  }, [activePhaseSummary, selectedModuleId]);

  const resolvedActiveReleases = useMemo(
    () => activeReleases ?? data?.activeReleases ?? DEFAULT_ACTIVE_PLAYABLE_RELEASES,
    [activeReleases, data?.activeReleases],
  );

  const overallStats = useMemo(() => {
    if (!data) {
      return { mastered: 0, playable: 0, earnedStars: 0, maxStars: 0 };
    }
    let mastered = 0;
    let playable = 0;
    let earnedStars = 0;
    let maxStars = 0;
    for (const item of data.phases) {
      if (isReleasePlayable(item.phase.playableInRelease, resolvedActiveReleases)) {
        mastered += item.masteredModules;
        playable += item.playableModules;
        earnedStars += item.earnedStars;
        maxStars += item.maxStars;
      }
    }
    return { mastered, playable, earnedStars, maxStars };
  }, [data, resolvedActiveReleases]);

  const c = t.curriculum;

  return (
    <main
      id={ANCHORS.roadmapDrawer}
      aria-label={c.roadmapAria}
      className="flex h-[100dvh] w-full flex-col overflow-hidden bg-slate-950 text-slate-100"
    >
      <header className="flex h-[36px] shrink-0 items-center justify-between gap-2 border-b border-slate-800 bg-slate-900 px-2.5">
        <div className="flex min-w-0 items-center gap-2">
          <span aria-hidden="true" className="text-sm">
            🗺️
          </span>
          <h1 className="truncate text-xs font-extrabold text-slate-100 sm:text-sm">
            {c.roadmapTitle}
          </h1>
          {data && (
            <span className="hidden rounded-full border border-slate-700 bg-slate-800 px-2 py-0.5 text-[10px] font-bold text-amber-300 sm:inline-block">
              {c.phaseProgressPill(
                overallStats.mastered,
                overallStats.playable,
                overallStats.earnedStars,
                overallStats.maxStars,
              )}
            </span>
          )}
        </div>

        <div className="flex shrink-0 items-center gap-1.5">
          {onOpenBadges && onOpenSettings && (
            <StreakHudPill
              t={t}
              summary={gamificationSummary}
              onOpenBadges={onOpenBadges}
              onOpenSettings={onOpenSettings}
            />
          )}
          {onOpenMistakeVault && (
            <button
              type="button"
              onClick={() => onOpenMistakeVault()}
              className="min-h-[26px] rounded-md border border-amber-400/50 bg-amber-500/15 px-2 text-[10px] font-bold text-amber-100 hover:bg-amber-500/25"
            >
              {c.mistakeVaultBtn}
            </button>
          )}
          <button
            type="button"
            onClick={onToggleLang}
            aria-label={t.switchLangAria}
            className="min-h-[26px] rounded-md border border-slate-600 bg-slate-800 px-2 text-[10px] font-bold text-slate-100 hover:bg-slate-700"
          >
            {lang.toUpperCase()}
          </button>
          <button
            type="button"
            onClick={onBackToBoard}
            className="min-h-[26px] rounded-md border border-sky-500/60 bg-sky-500/15 px-2.5 text-[10px] font-bold text-sky-100 hover:bg-sky-500/25"
          >
            {t.backBoard}
          </button>
        </div>
      </header>

      <FatigueBanner t={t} summary={gamificationSummary} onOpenSettings={onOpenSettings} />

      {loading ? (
        <div className="flex min-h-0 flex-1 items-center justify-center p-4 text-xs font-semibold text-slate-300">
          {c.roadmapLoading}
        </div>
      ) : loadError || !data || !activePhaseSummary ? (
        <div className="flex min-h-0 flex-1 flex-col items-center justify-center gap-3 p-4 text-center">
          <p className="text-xs font-semibold text-rose-200">{c.roadmapLoadError}</p>
          <button
            type="button"
            onClick={() => void loadPhases()}
            className="rounded-lg border border-sky-400 bg-sky-500/20 px-3 py-1.5 text-xs font-bold text-sky-100 hover:bg-sky-500/30"
          >
            {c.roadmapRetryBtn}
          </button>
        </div>
      ) : (
        <div className="flex min-h-0 flex-1 flex-row">
          <nav
            id={ANCHORS.roadmapDrawerPhaseList}
            aria-label={c.roadmapPhasesAria}
            className="flex min-h-0 w-[172px] shrink-0 flex-col gap-1.5 overflow-y-auto border-r border-slate-800 bg-slate-900/70 p-1.5 sm:w-[216px] md:w-[252px]"
          >
            {data.phases.map((summary) => {
              const isSelected = summary.phase.phaseId === activePhaseSummary.phase.phaseId;
              const isPlayablePhase = isReleasePlayable(
                summary.phase.playableInRelease,
                resolvedActiveReleases,
              );
              return (
                <button
                  key={summary.phase.phaseId}
                  type="button"
                  aria-current={isSelected ? 'page' : undefined}
                  aria-pressed={isSelected}
                  onClick={() => {
                    setSelectedModuleId(null);
                    onSelectPhase(summary.phase.phaseId);
                  }}
                  className={`flex w-full min-w-0 flex-col gap-1 rounded-lg border p-2 text-left transition-colors ${
                    isSelected
                      ? 'border-sky-400 bg-sky-500/15 text-slate-50'
                      : 'border-slate-800 bg-slate-900 text-slate-200 hover:border-slate-700 hover:bg-slate-800/80'
                  }`}
                >
                  <div className="flex min-w-0 items-center justify-between gap-1">
                    <span className="truncate text-[11px] font-extrabold">
                      {summary.phase.title[lang]}
                    </span>
                  </div>
                  <div className="flex flex-wrap items-center justify-between gap-1 text-[9px] font-bold">
                    <span className="text-slate-400">
                      {c.eloBandLabel(
                        summary.phase.targetEloBand.min,
                        summary.phase.targetEloBand.max,
                      )}
                    </span>
                    {!isPlayablePhase ? (
                      <span className="rounded bg-amber-500/20 px-1.5 py-0.5 text-amber-200">
                        {c.comingInRelease(summary.phase.playableInRelease)}
                      </span>
                    ) : (
                      <span
                        className={`rounded px-1.5 py-0.5 ${
                          summary.unlocked
                            ? 'bg-emerald-500/20 text-emerald-200'
                            : 'bg-slate-800 text-slate-400'
                        }`}
                      >
                        {summary.unlocked ? c.phaseUnlockedBadge : c.phaseLockedBadge}
                      </span>
                    )}
                  </div>
                  {isPlayablePhase && (
                    <div className="flex items-center justify-between text-[9px] font-semibold text-slate-300">
                      <span>
                        {summary.masteredModules}/{summary.totalModules}
                      </span>
                      <span className="text-amber-300">
                        ★ {summary.earnedStars}/{summary.maxStars}
                      </span>
                    </div>
                  )}
                </button>
              );
            })}
          </nav>

          <section
            id={ANCHORS.roadmapDrawerTierList}
            aria-label={c.roadmapTiersAria}
            className="flex min-h-0 min-w-0 flex-1 flex-col gap-2 overflow-y-auto p-2 sm:p-3"
          >
            <div className="rounded-xl border border-slate-800 bg-slate-900 p-2.5">
              <div className="flex flex-wrap items-center justify-between gap-1.5">
                <div className="flex min-w-0 flex-wrap items-center gap-1.5">
                  <h2 className="text-xs font-extrabold text-slate-50 sm:text-sm">
                    {activePhaseSummary.phase.title[lang]}
                  </h2>
                  <span className="rounded-full border border-slate-700 bg-slate-800 px-2 py-0.5 text-[10px] font-bold text-slate-300">
                    {c.eloBandLabel(
                      activePhaseSummary.phase.targetEloBand.min,
                      activePhaseSummary.phase.targetEloBand.max,
                    )}
                  </span>
                </div>
                {!isReleasePlayable(
                  activePhaseSummary.phase.playableInRelease,
                  resolvedActiveReleases,
                ) ? (
                  <span className="rounded-full border border-amber-400/50 bg-amber-500/20 px-2 py-0.5 text-[10px] font-extrabold text-amber-200">
                    {c.comingInRelease(activePhaseSummary.phase.playableInRelease)}
                  </span>
                ) : (
                  <span
                    className={`rounded-full border px-2 py-0.5 text-[10px] font-extrabold ${
                      activePhaseSummary.unlocked
                        ? 'border-emerald-400/50 bg-emerald-500/20 text-emerald-200'
                        : 'border-slate-600 bg-slate-800 text-slate-300'
                    }`}
                  >
                    {activePhaseSummary.unlocked
                      ? c.phaseUnlockedBadge
                      : c.phaseLockedBadge}
                  </span>
                )}
              </div>

              <p className="mt-1 text-[11px] leading-snug text-slate-300">
                {activePhaseSummary.phase.summary[lang]}
              </p>

              <div className="mt-1.5 flex flex-wrap items-center gap-2 text-[10px] font-semibold text-slate-400">
                <span>{c.formatGateRule(activePhaseSummary.phase.unlockGate)}</span>
                {isReleasePlayable(
                  activePhaseSummary.phase.playableInRelease,
                  resolvedActiveReleases,
                ) && (
                  <span className="text-amber-300">
                    {c.phaseProgressPill(
                      activePhaseSummary.masteredModules,
                      activePhaseSummary.totalModules,
                      activePhaseSummary.earnedStars,
                      activePhaseSummary.maxStars,
                    )}
                  </span>
                )}
              </div>

              {!isReleasePlayable(
                activePhaseSummary.phase.playableInRelease,
                resolvedActiveReleases,
              ) && (
                <p className="mt-1.5 rounded-lg border border-amber-400/30 bg-amber-500/10 px-2 py-1 text-[10px] font-semibold text-amber-100">
                  {c.comingInReleaseDesc(activePhaseSummary.phase.playableInRelease)}
                </p>
              )}

              {activePhaseSummary.phase.phaseId === 'phase_5' && onOpenWoodpecker && (
                <div className="mt-1.5 flex flex-wrap items-center justify-end">
                  <button
                    type="button"
                    onClick={onOpenWoodpecker}
                    className="min-h-[26px] shrink-0 rounded-md border border-emerald-400/60 bg-emerald-500/20 px-2.5 py-0.5 text-[10px] font-extrabold text-emerald-100 hover:bg-emerald-500/30"
                  >
                    {t.woodpecker.openWoodpeckerFromRoadmapBtn}
                  </button>
                </div>
              )}

              {phase6GraduationStats && (
                <div
                  data-testid="phase6-graduation-indicator"
                  data-graduated={phase6GraduationStats.graduated ? 'true' : 'false'}
                  className={`mt-2 flex flex-col gap-1.5 rounded-lg border p-2 text-[10px] ${
                    phase6GraduationStats.graduated
                      ? 'border-emerald-400/70 bg-emerald-500/15'
                      : 'border-indigo-400/40 bg-indigo-500/10'
                  }`}
                >
                  <div className="flex flex-wrap items-center justify-between gap-1.5">
                    <span className="font-extrabold text-slate-50">
                      🎓 {t.exam.grandGradRoadmapTitle}
                    </span>
                    <span
                      className={`rounded-full border px-2 py-0.5 text-[9px] font-extrabold ${
                        phase6GraduationStats.graduated
                          ? 'border-emerald-400/70 bg-emerald-500/25 text-emerald-100'
                          : 'border-slate-600 bg-slate-800 text-slate-200'
                      }`}
                    >
                      {phase6GraduationStats.graduated
                        ? t.exam.grandGradUnlockedBadge
                        : t.exam.grandGradPendingBadge}
                    </span>
                  </div>
                  <div className="flex flex-wrap items-center gap-1.5 font-bold tabular-nums">
                    <span className="rounded bg-slate-900/90 px-1.5 py-0.5 text-slate-200">
                      {t.exam.grandGradRoadmapModules(
                        phase6GraduationStats.masteredModules,
                        phase6GraduationStats.totalModules,
                      )}
                    </span>
                    <span
                      className={`rounded px-1.5 py-0.5 ${
                        phase6GraduationStats.grandExamPassed
                          ? 'bg-emerald-500/25 text-emerald-100'
                          : 'bg-slate-900/90 text-slate-300'
                      }`}
                    >
                      {t.exam.grandGradRoadmapExam(phase6GraduationStats.grandExamPassed)}
                    </span>
                    <span className="rounded bg-slate-900/90 px-1.5 py-0.5 text-sky-200">
                      {t.exam.grandGradRoadmapRapid(
                        phase6GraduationStats.rapidDone,
                        phase6GraduationStats.rapidRequired,
                      )}
                    </span>
                  </div>
                </div>
              )}
            </div>

            {inspectedModule && (
              <article
                id={ANCHORS.roadmapDrawerModuleCard}
                aria-label={`${inspectedModule.module.code} ${inspectedModule.module.title[lang]}`}
                className="flex flex-col gap-1.5 rounded-xl border border-sky-500/40 bg-slate-900/95 p-2.5"
              >
                <div className="flex flex-wrap items-center justify-between gap-2">
                  <div className="flex min-w-0 flex-wrap items-center gap-1.5">
                    <span className="rounded bg-sky-500/20 px-1.5 py-0.5 text-[10px] font-extrabold text-sky-200">
                      {inspectedModule.module.code}
                    </span>
                    <span className="rounded bg-slate-800 px-1.5 py-0.5 text-[10px] font-bold text-slate-300">
                      {inspectedModule.module.subTier}
                    </span>
                    <h3 className="text-xs font-extrabold text-slate-50">
                      {inspectedModule.module.title[lang]}
                    </h3>
                  </div>
                  <div className="flex shrink-0 items-center gap-1.5">
                    <StarMeter
                      stars={inspectedModule.progress.stars}
                      label={c.starsAria(inspectedModule.progress.stars)}
                    />
                    <span
                      className={`rounded-full border px-1.5 py-0.5 text-[9px] font-bold ${
                        !isReleasePlayable(
                          inspectedModule.module.playableInRelease,
                          resolvedActiveReleases,
                        )
                          ? 'border-amber-400/50 bg-amber-500/20 text-amber-200'
                          : STATUS_BADGE_CLASSES[inspectedModule.progress.status]
                      }`}
                    >
                      {!isReleasePlayable(
                        inspectedModule.module.playableInRelease,
                        resolvedActiveReleases,
                      )
                        ? c.comingInRelease(inspectedModule.module.playableInRelease)
                        : c.statusLabels[inspectedModule.progress.status]}
                    </span>
                  </div>
                </div>

                <p className="text-[11px] leading-snug text-slate-200">
                  {inspectedModule.module.objective[lang]}
                </p>

                <div className="flex flex-wrap items-center justify-between gap-2">
                  <div className="flex flex-wrap items-center gap-1.5 text-[10px] text-slate-400">
                    <span className="rounded bg-slate-800 px-1.5 py-0.5 font-semibold text-slate-200">
                      {c.modeLabels[inspectedModule.module.primaryMode]}
                    </span>
                    {(inspectedModule.module.secondaryModes ?? []).map((secMode) => (
                      <span
                        key={secMode}
                        className="rounded bg-emerald-500/15 px-1.5 py-0.5 font-semibold text-emerald-200"
                      >
                        {c.modeLabels[secMode]}
                      </span>
                    ))}
                    {inspectedModule.module.isDiagnosticMix && (
                      <span className="rounded bg-rose-500/20 px-1.5 py-0.5 font-bold text-rose-200">
                        {c.diagnosticNoHintsBadge}
                      </span>
                    )}
                    {inspectedModule.module.exitGate.ruleType === 'consecutive_clears' &&
                      inspectedModule.module.exitGate.consecutiveClears && (
                        <span className="rounded bg-indigo-500/25 px-1.5 py-0.5 font-bold text-indigo-100">
                          {c.sandboxStreakBadge(
                            inspectedModule.progress.currentStreak,
                            inspectedModule.module.exitGate.consecutiveClears,
                          )}
                        </span>
                      )}
                    <span>{c.formatGateRule(inspectedModule.module.exitGate)}</span>
                    <span>
                      {c.rubricSummary(
                        inspectedModule.module.exitGate.starRubric.oneStarMin,
                        inspectedModule.module.exitGate.starRubric.twoStarMin,
                        inspectedModule.module.exitGate.starRubric.threeStarMin,
                      )}
                    </span>
                    <span>
                      {c.bestScoreLabel(
                        inspectedModule.progress.bestScore100,
                        inspectedModule.progress.attemptsCount,
                      )}
                    </span>
                  </div>

                  {isReleasePlayable(
                    inspectedModule.module.playableInRelease,
                    resolvedActiveReleases,
                  ) ? (
                    <button
                      type="button"
                      onClick={() => onOpenModule(inspectedModule.module.moduleId, 'lesson')}
                      className="min-h-[28px] shrink-0 rounded-lg border border-emerald-400/70 bg-emerald-500/20 px-3 py-1 text-[11px] font-extrabold text-emerald-100 hover:bg-emerald-500/30"
                    >
                      {inspectedModule.progress.status === 'locked'
                        ? c.previewLessonBtn
                        : c.openLessonBtn}
                    </button>
                  ) : (
                    <button
                      type="button"
                      disabled
                      className="min-h-[28px] shrink-0 cursor-not-allowed rounded-lg border border-amber-400/40 bg-amber-500/10 px-3 py-1 text-[11px] font-bold text-amber-200/80"
                    >
                      {c.comingInRelease(inspectedModule.module.playableInRelease)}
                    </button>
                  )}
                </div>

                {isReleasePlayable(
                  inspectedModule.module.playableInRelease,
                  resolvedActiveReleases,
                ) &&
                  inspectedModule.progress.status === 'locked' && (
                    <p className="text-[10px] font-semibold text-slate-400">
                      {c.lockedPrerequisiteNote}
                    </p>
                  )}
              </article>
            )}

            {isPhase6 && phase6ColorTierGroups.length > 0 ? (
              <div className="flex flex-col gap-2.5">
                <div
                  role="group"
                  aria-label={t.exam.colorTierFilterAria}
                  data-testid="phase6-color-tier-strip"
                  className="flex flex-wrap items-center gap-1.5"
                >
                  <button
                    type="button"
                    aria-pressed={selectedColorTier === 'all'}
                    onClick={() => setSelectedColorTier('all')}
                    className={`min-h-[26px] rounded-md border px-2 py-0.5 text-[10px] font-extrabold ${
                      selectedColorTier === 'all'
                        ? 'border-sky-400 bg-sky-500/25 text-sky-50'
                        : 'border-slate-700 bg-slate-900 text-slate-300 hover:border-slate-600'
                    }`}
                  >
                    {t.exam.colorTierFilterAll}
                  </button>
                  {phase6ColorTierGroups.map((group) => {
                    const styles = COLOR_TIER_CARD_STYLES[group.colorTier];
                    const isActive = selectedColorTier === group.colorTier;
                    return (
                      <button
                        key={group.colorTier}
                        type="button"
                        aria-pressed={isActive}
                        data-color-tier-filter={group.colorTier}
                        onClick={() => setSelectedColorTier(group.colorTier)}
                        className={`min-h-[26px] rounded-md border px-2 py-0.5 text-[10px] font-extrabold tabular-nums ${
                          isActive
                            ? styles.activeBtn
                            : 'border-slate-700 bg-slate-900 text-slate-300 hover:border-slate-600'
                        }`}
                      >
                        {t.exam.colorTierLabels[group.colorTier]} ({group.masteredCount}/
                        {group.items.length})
                      </button>
                    );
                  })}
                </div>

                {visiblePhase6ColorTierGroups.map((group) => {
                  const styles = COLOR_TIER_CARD_STYLES[group.colorTier];
                  return (
                    <section
                      key={group.colorTier}
                      data-color-tier-group={group.colorTier}
                      aria-label={t.exam.colorTierTitles[group.colorTier]}
                      className={`flex flex-col gap-2 rounded-xl border p-2 ${styles.container}`}
                    >
                      <div className="flex flex-wrap items-center justify-between gap-1.5">
                        <div className="flex min-w-0 flex-wrap items-center gap-1.5">
                          <span
                            className={`rounded border px-1.5 py-0.5 text-[9px] font-extrabold uppercase ${styles.pill}`}
                          >
                            {t.exam.colorTierLabels[group.colorTier]}
                          </span>
                          <h3 className={`text-[11px] font-extrabold ${styles.heading}`}>
                            {t.exam.colorTierTitles[group.colorTier]}
                          </h3>
                        </div>
                        <div className="flex shrink-0 items-center gap-1.5 text-[10px] font-bold text-slate-300 tabular-nums">
                          <span>
                            {c.eloBandLabel(group.eloBand[0], group.eloBand[1])}
                          </span>
                          <span>
                            {group.masteredCount}/{group.items.length}
                          </span>
                          <span className="text-amber-300">
                            ★ {group.earnedStars}/{group.maxStars}
                          </span>
                        </div>
                      </div>

                      <div className="flex flex-col gap-2">
                        {group.books.map((book) => (
                          <div
                            key={book.bookNumber}
                            data-book-group={book.bookNumber}
                            className="flex flex-col gap-1.5 rounded-lg border border-slate-800/80 bg-slate-950/60 p-1.5"
                          >
                            <div className="flex items-center justify-between gap-2 px-0.5">
                              <h4 className="text-[10px] font-extrabold tracking-wide text-slate-300 uppercase">
                                {t.exam.bookGroupHeader(book.bookNumber)}
                              </h4>
                              <span className="text-[10px] font-semibold text-slate-400 tabular-nums">
                                {book.masteredCount}/{book.items.length}
                              </span>
                            </div>

                            <div className="grid grid-cols-1 gap-1.5 sm:grid-cols-2 lg:grid-cols-3">
                              {book.items.map((entry) => {
                                const { module: mod, progress } = entry;
                                const isSelected =
                                  inspectedModule?.module.moduleId === mod.moduleId;
                                const isPlayableMod = isReleasePlayable(
                                  mod.playableInRelease,
                                  resolvedActiveReleases,
                                );
                                const bInfo = getYusupovBookInfo(mod);
                                const cdRem =
                                  progress.status === 'cooldown'
                                    ? computeCooldownRemainingSecFromIso(progress.cooldownUntil)
                                    : 0;
                                return (
                                  <div
                                    key={mod.moduleId}
                                    className={`flex min-w-0 flex-col justify-between gap-1.5 rounded-lg border p-2 transition-colors ${
                                      isSelected
                                        ? 'border-sky-400 bg-sky-500/10'
                                        : 'border-slate-800 bg-slate-900 hover:border-slate-700'
                                    }`}
                                  >
                                    <button
                                      type="button"
                                      aria-pressed={isSelected}
                                      onClick={() => setSelectedModuleId(mod.moduleId)}
                                      className="flex w-full min-w-0 flex-col gap-1 text-left"
                                    >
                                      <div className="flex min-w-0 items-center justify-between gap-1">
                                        <span className="truncate text-[10px] font-extrabold text-sky-300">
                                          {mod.code} · {t.exam.colorTierLabels[bInfo.colorTier]}
                                        </span>
                                        <StarMeter
                                          stars={progress.stars}
                                          label={c.starsAria(progress.stars)}
                                        />
                                      </div>
                                      <span className="line-clamp-2 text-[11px] leading-snug font-bold text-slate-100">
                                        {mod.title[lang]}
                                      </span>
                                      <div className="flex flex-wrap items-center gap-1">
                                        <span
                                          className={`rounded border px-1.5 py-0.5 text-[9px] font-bold ${
                                            !isPlayableMod
                                              ? 'border-amber-400/40 bg-amber-500/15 text-amber-200'
                                              : STATUS_BADGE_CLASSES[progress.status]
                                          }`}
                                        >
                                          {!isPlayableMod
                                            ? c.comingInRelease(mod.playableInRelease)
                                            : progress.status === 'cooldown' && cdRem > 0
                                              ? t.exam.cooldownRoadmapChip(
                                                  formatCooldownCountdown(cdRem, lang),
                                                )
                                              : c.statusLabels[progress.status]}
                                        </span>
                                        {bInfo.isGrandGraduation ? (
                                          <span className="rounded bg-amber-500/20 px-1.5 py-0.5 text-[9px] font-extrabold text-amber-200">
                                            🎓 18/24
                                          </span>
                                        ) : bInfo.isSynthesisExam ? (
                                          <span className="rounded bg-indigo-500/20 px-1.5 py-0.5 text-[9px] font-bold text-indigo-200">
                                            24-Q
                                          </span>
                                        ) : null}
                                      </div>
                                    </button>

                                    {isPlayableMod && (
                                      <button
                                        type="button"
                                        onClick={() => onOpenModule(mod.moduleId, 'lesson')}
                                        aria-label={`${mod.code} ${mod.title[lang]} — ${
                                          progress.status === 'locked'
                                            ? c.previewLessonBtn
                                            : c.openLessonBtn
                                        }`}
                                        className="min-h-[24px] w-full rounded-md border border-slate-700 bg-slate-800 px-2 py-0.5 text-[10px] font-bold text-emerald-200 hover:border-emerald-500/60 hover:bg-slate-700"
                                      >
                                        {progress.status === 'locked'
                                          ? c.previewLessonBtn
                                          : c.openLessonBtn}
                                      </button>
                                    )}
                                  </div>
                                );
                              })}
                            </div>
                          </div>
                        ))}
                      </div>
                    </section>
                  );
                })}
              </div>
            ) : (
              <div className="flex flex-col gap-2.5">
                {tierGroups.map((tier) => (
                  <div
                    key={tier.tierCode}
                    className="flex flex-col gap-1.5 rounded-xl border border-slate-800/90 bg-slate-900/50 p-2"
                  >
                    <div className="flex items-center justify-between gap-2">
                      <h3 className="text-[11px] font-extrabold tracking-wide text-slate-200 uppercase">
                        {c.tierLabel(tier.tierCode)}
                      </h3>
                      <span className="text-[10px] font-semibold text-slate-400">
                        {tier.masteredCount}/{tier.items.length}
                      </span>
                    </div>

                    <div className="grid grid-cols-1 gap-1.5 sm:grid-cols-2 lg:grid-cols-3">
                      {tier.items.map((entry) => {
                        const { module: mod, progress } = entry;
                        const isSelected = inspectedModule?.module.moduleId === mod.moduleId;
                        const isPlayableMod = isReleasePlayable(
                          mod.playableInRelease,
                          resolvedActiveReleases,
                        );
                        return (
                          <div
                            key={mod.moduleId}
                            className={`flex min-w-0 flex-col justify-between gap-1.5 rounded-lg border p-2 transition-colors ${
                              isSelected
                                ? 'border-sky-400 bg-sky-500/10'
                                : 'border-slate-800 bg-slate-900 hover:border-slate-700'
                            }`}
                          >
                            <button
                              type="button"
                              aria-pressed={isSelected}
                              onClick={() => setSelectedModuleId(mod.moduleId)}
                              className="flex w-full min-w-0 flex-col gap-1 text-left"
                            >
                              <div className="flex min-w-0 items-center justify-between gap-1">
                                <span className="truncate text-[10px] font-extrabold text-sky-300">
                                  {mod.code} · {mod.subTier}
                                </span>
                                <StarMeter
                                  stars={progress.stars}
                                  label={c.starsAria(progress.stars)}
                                />
                              </div>
                              <span className="line-clamp-2 text-[11px] leading-snug font-bold text-slate-100">
                                {mod.title[lang]}
                              </span>
                              <div className="flex flex-wrap items-center gap-1">
                                <span
                                  className={`rounded border px-1.5 py-0.5 text-[9px] font-bold ${
                                    !isPlayableMod
                                      ? 'border-amber-400/40 bg-amber-500/15 text-amber-200'
                                      : STATUS_BADGE_CLASSES[progress.status]
                                  }`}
                                >
                                  {!isPlayableMod
                                    ? c.comingInRelease(mod.playableInRelease)
                                    : c.statusLabels[progress.status]}
                                </span>
                                {mod.isDiagnosticMix && (
                                  <span className="rounded bg-rose-500/20 px-1.5 py-0.5 text-[9px] font-bold text-rose-200">
                                    {c.diagnosticNoHintsBadge}
                                  </span>
                                )}
                              </div>
                            </button>

                            {isPlayableMod && (
                              <button
                                type="button"
                                onClick={() => onOpenModule(mod.moduleId, 'lesson')}
                                aria-label={`${mod.code} ${mod.title[lang]} — ${
                                  progress.status === 'locked'
                                    ? c.previewLessonBtn
                                    : c.openLessonBtn
                                }`}
                                className="min-h-[24px] w-full rounded-md border border-slate-700 bg-slate-800 px-2 py-0.5 text-[10px] font-bold text-emerald-200 hover:border-emerald-500/60 hover:bg-slate-700"
                              >
                                {progress.status === 'locked'
                                  ? c.previewLessonBtn
                                  : c.openLessonBtn}
                              </button>
                            )}
                          </div>
                        );
                      })}
                    </div>
                  </div>
                ))}
              </div>
            )}
          </section>
        </div>
      )}
    </main>
  );
}
