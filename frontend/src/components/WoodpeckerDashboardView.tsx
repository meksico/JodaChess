import { useCallback, useEffect, useMemo, useState } from 'react';
import {
  extractBottleneckDashboardPreview,
  formatCountdownSec,
  formatSolveTimeSec,
  formatWindowDuration,
  getModuleIdForCycle,
  WOODPECKER_CLOCK_ECONOMY_MODULE_ID,
  WOODPECKER_CONVERSION_SPARRING_MODULE_ID,
  WOODPECKER_CYCLE1_BATCHES,
  WOODPECKER_RAPID_AUDIT_MODULE_ID,
  WOODPECKER_RAPID_AUDIT_TARGET_GAMES,
  WOODPECKER_TRANSFER_BOSS_MODULE_ID,
  WOODPECKER_WINDOW_SPECS,
} from '../domain/woodpeckerRunner';
import type { ApiPort } from '../ports/apiPort';
import { ANCHORS } from '../shared/anchors';
import type { CopyDictionary } from '../shared/i18n';
import type { LearnTab, PhaseId, WoodpeckerCycleNumber } from '../shared/routes';
import type {
  GamificationSummaryResponse,
  Lang,
  WoodpeckerCycleRecord,
  WoodpeckerCyclesListResponse,
} from '../shared/types';
import { FatigueBanner } from './FatigueBanner';
import { StreakHudPill } from './StreakHudPill';

export interface WoodpeckerDashboardViewProps {
  t: CopyDictionary;
  lang: Lang;
  selectedCycle?: WoodpeckerCycleNumber;
  api: ApiPort;
  gamificationSummary?: GamificationSummaryResponse | null;
  settingsOpen?: boolean;
  onSelectCycle: (cycle: WoodpeckerCycleNumber) => void;
  onOpenModule: (moduleId: string, tab?: LearnTab) => void;
  onOpenRoadmap: (phase?: PhaseId) => void;
  onOpenBadges?: () => void;
  onOpenSettings?: () => void;
  onToggleLang: () => void;
  onBackToBoard: () => void;
}

const CYCLE_STATUS_CLASSES: Record<
  'not_started' | 'in_progress' | 'completed' | 'expired',
  string
> = {
  completed: 'border-emerald-400/60 bg-emerald-500/20 text-emerald-200',
  in_progress: 'border-sky-400/60 bg-sky-500/20 text-sky-200',
  expired: 'border-rose-400/60 bg-rose-500/20 text-rose-200',
  not_started: 'border-slate-600 bg-slate-800 text-slate-400',
};

export function WoodpeckerDashboardView({
  t,
  lang,
  selectedCycle,
  api,
  gamificationSummary = null,
  settingsOpen = false,
  onSelectCycle,
  onOpenModule,
  onOpenRoadmap,
  onOpenBadges,
  onOpenSettings,
  onToggleLang,
  onBackToBoard,
}: WoodpeckerDashboardViewProps) {
  const [data, setData] = useState<WoodpeckerCyclesListResponse | null>(null);
  const [loading, setLoading] = useState<boolean>(true);
  const [loadError, setLoadError] = useState<boolean>(false);
  const [elapsedTickSec, setElapsedTickSec] = useState<number>(0);

  const loadCycles = useCallback(async () => {
    setLoading(true);
    setLoadError(false);
    try {
      if (!api.getWoodpeckerCycles) {
        setData({
          cycles: [],
          activeCycleNumber: null,
          latestCompletedCycleNumber: null,
          recommendedNextCycleNumber: 1,
          totalCycles: 7,
          targetWindows: [...WOODPECKER_WINDOW_SPECS],
          bottleneckQueueIds: [],
          cycle1BaselineAvgSec: null,
          bestSpeedCompressionRatio: null,
          singleDaySprintVerified: false,
        });
      } else {
        const res = await api.getWoodpeckerCycles();
        setData(res);
      }
      setElapsedTickSec(0);
    } catch {
      setLoadError(true);
    } finally {
      setLoading(false);
    }
  }, [api]);

  useEffect(() => {
    void loadCycles();
  }, [loadCycles]);

  // Live 1s countdown ticker for active compression window clock
  useEffect(() => {
    if (!data?.activeCycleNumber) {
      return undefined;
    }
    const timer = window.setInterval(() => {
      setElapsedTickSec((prev) => prev + 1);
    }, 1000);
    return () => {
      window.clearInterval(timer);
    };
  }, [data?.activeCycleNumber]);

  // RULE-OVERLAY-DISMISS: Pressing Escape closes the dashboard back to Play Arena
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

  const cyclesByNumber = useMemo(() => {
    const map = new Map<number, WoodpeckerCycleRecord>();
    for (const item of data?.cycles ?? []) {
      map.set(item.cycleNumber, item);
    }
    return map;
  }, [data]);

  const activeCycleNum: WoodpeckerCycleNumber = useMemo(() => {
    if (selectedCycle !== undefined) {
      return selectedCycle;
    }
    const rec = data?.recommendedNextCycleNumber ?? 1;
    return Math.max(1, Math.min(7, rec)) as WoodpeckerCycleNumber;
  }, [data?.recommendedNextCycleNumber, selectedCycle]);

  const windowSpecs = useMemo(
    () => (data && data.targetWindows.length > 0 ? data.targetWindows : WOODPECKER_WINDOW_SPECS),
    [data],
  );

  const selectedSpec = useMemo(
    () => windowSpecs.find((spec) => spec.cycleNumber === activeCycleNum) ?? WOODPECKER_WINDOW_SPECS[0],
    [activeCycleNum, windowSpecs],
  );

  const selectedRecord = cyclesByNumber.get(activeCycleNum) ?? null;
  const isSprintExemptCycle = activeCycleNum === 6 || activeCycleNum === 7;

  const selectedRemainingSec = useMemo(() => {
    if (!selectedRecord || selectedRecord.status !== 'in_progress') {
      return 0;
    }
    const base = selectedRecord.windowRemainingSec ?? selectedSpec.targetWindowHours * 3600;
    return Math.max(0, base - elapsedTickSec);
  }, [elapsedTickSec, selectedRecord, selectedSpec.targetWindowHours]);

  const bottleneckPreview = useMemo(
    () => extractBottleneckDashboardPreview(data?.cycles ?? [], 6),
    [data?.cycles],
  );

  const maxSpeedRatio = useMemo(() => {
    const ratios = (data?.cycles ?? [])
      .map((item) => item.speedCompressionRatio ?? 0)
      .filter((val) => val > 0);
    return Math.max(4, ...ratios);
  }, [data?.cycles]);

  const w = t.woodpecker;

  return (
    <main
      id={ANCHORS.woodpeckerDashboard}
      aria-label={w.dashboardAria}
      className="flex h-[100dvh] w-full flex-col overflow-hidden bg-slate-950 text-slate-100"
    >
      <header className="flex h-[36px] shrink-0 items-center justify-between gap-1.5 border-b border-slate-800 bg-slate-900 px-2">
        <div className="flex min-w-0 items-center gap-1.5">
          <span aria-hidden="true" className="text-sm">
            🪶
          </span>
          <h1 className="truncate text-xs font-extrabold text-slate-100 sm:text-sm">
            {w.dashboardTitle}
          </h1>
          <span className="hidden rounded-full border border-emerald-500/40 bg-emerald-500/15 px-2 py-0.5 text-[10px] font-bold text-emerald-200 md:inline-block">
            {w.cycleLabel(activeCycleNum)} · {formatWindowDuration(selectedSpec.targetWindowHours, lang)}
          </span>
        </div>

        <div className="flex shrink-0 items-center gap-1">
          {onOpenBadges && onOpenSettings && (
            <StreakHudPill
              t={t}
              summary={gamificationSummary}
              onOpenBadges={onOpenBadges}
              onOpenSettings={onOpenSettings}
            />
          )}
          <button
            type="button"
            onClick={() => onOpenRoadmap('phase_5')}
            className="min-h-[26px] rounded-md border border-slate-700 bg-slate-800 px-2 text-[10px] font-bold text-slate-100 hover:bg-slate-700"
          >
            {t.curriculum.learnBackRoadmap}
          </button>
          <button
            type="button"
            onClick={onToggleLang}
            aria-label={t.switchLangAria}
            className="min-h-[26px] rounded-md border border-slate-600 bg-slate-800 px-1.5 text-[10px] font-bold text-slate-100 hover:bg-slate-700"
          >
            {lang.toUpperCase()}
          </button>
          <button
            type="button"
            onClick={onBackToBoard}
            className="min-h-[26px] rounded-md border border-sky-500/60 bg-sky-500/15 px-2 text-[10px] font-bold text-sky-100 hover:bg-sky-500/25"
          >
            {t.backBoard}
          </button>
        </div>
      </header>

      <FatigueBanner t={t} summary={gamificationSummary} onOpenSettings={onOpenSettings} />

      {loading ? (
        <div className="flex min-h-0 flex-1 items-center justify-center p-4 text-xs font-semibold text-slate-300">
          {w.dashboardLoading}
        </div>
      ) : loadError || !data ? (
        <div className="flex min-h-0 flex-1 flex-col items-center justify-center gap-3 p-4 text-center">
          <p className="text-xs font-semibold text-rose-200">{w.dashboardLoadError}</p>
          <button
            type="button"
            onClick={() => void loadCycles()}
            className="rounded-lg border border-sky-400 bg-sky-500/20 px-3 py-1.5 text-xs font-bold text-sky-100 hover:bg-sky-500/30"
          >
            {w.dashboardRetryBtn}
          </button>
        </div>
      ) : (
        <div className="flex min-h-0 flex-1 flex-row">
          <nav
            id={ANCHORS.woodpeckerDashboardCycles}
            aria-label={w.cyclesRailAria}
            className="flex min-h-0 w-[164px] shrink-0 flex-col gap-1 overflow-y-auto border-r border-slate-800 bg-slate-900/70 p-1.5 sm:w-[208px] md:w-[238px]"
          >
            {windowSpecs.map((spec) => {
              const cycleNum = spec.cycleNumber as WoodpeckerCycleNumber;
              const rec = cyclesByNumber.get(cycleNum) ?? null;
              const statusKey = rec ? rec.status : 'not_started';
              const isSelected = cycleNum === activeCycleNum;
              const pct = rec && rec.deckSize > 0
                ? Math.min(100, Math.round((100 * rec.completedCount) / rec.deckSize))
                : 0;
              const isExempt = cycleNum === 6 || cycleNum === 7;

              return (
                <button
                  key={cycleNum}
                  type="button"
                  data-woodpecker-cycle={cycleNum}
                  aria-current={isSelected ? 'page' : undefined}
                  aria-pressed={isSelected}
                  onClick={() => onSelectCycle(cycleNum)}
                  className={`flex w-full min-w-0 flex-col gap-1 rounded-lg border p-2 text-left transition-colors ${
                    isSelected
                      ? 'border-sky-400 bg-sky-500/15 text-slate-50'
                      : 'border-slate-800 bg-slate-900 text-slate-200 hover:border-slate-700 hover:bg-slate-800/80'
                  }`}
                >
                  <div className="flex min-w-0 items-center justify-between gap-1">
                    <span className="truncate text-[11px] font-extrabold">
                      {w.cycleLabel(cycleNum)}
                    </span>
                    <span
                      className={`shrink-0 rounded border px-1 py-0.5 text-[8px] font-bold ${CYCLE_STATUS_CLASSES[statusKey]}`}
                    >
                      {w.cycleStatusLabels[statusKey]}
                    </span>
                  </div>

                  <div className="flex flex-wrap items-center justify-between gap-1 text-[9px] font-semibold text-slate-300">
                    <span>
                      {w.cycleWindowTag(
                        formatWindowDuration(spec.targetWindowHours, lang),
                        spec.windowCompressionFactor,
                      )}
                    </span>
                    {isExempt && (
                      <span className="rounded bg-emerald-500/20 px-1 py-0.5 text-[8px] font-extrabold text-emerald-200">
                        STRK-06
                      </span>
                    )}
                  </div>

                  <div className="h-1.5 w-full overflow-hidden rounded-full bg-slate-800">
                    <div
                      className={`h-full transition-[width] duration-200 ${
                        statusKey === 'completed'
                          ? 'bg-emerald-400'
                          : statusKey === 'expired'
                            ? 'bg-rose-400'
                            : 'bg-sky-400'
                      }`}
                      style={{ width: `${pct}%` }}
                    />
                  </div>

                  <div className="flex min-w-0 items-center justify-between gap-1 text-[9px] font-semibold text-slate-400 tabular-nums">
                    <span className="truncate">
                      {rec ? `${rec.completedCount}/${rec.deckSize}` : '0/700'}
                    </span>
                    <span className="shrink-0 text-amber-200">
                      {rec && rec.completedCount > 0
                        ? `${rec.accuracyPct}%${
                            rec.speedCompressionRatio
                              ? ` · ${w.compressionRatioValue(rec.speedCompressionRatio)}`
                              : ''
                          }`
                        : w.targetAccuracyLine(spec.targetAccuracyPct)}
                    </span>
                  </div>
                </button>
              );
            })}
          </nav>

          <div className="flex min-h-0 min-w-0 flex-1 flex-col gap-2 overflow-y-auto p-2 sm:p-3">
            <section
              id={ANCHORS.woodpeckerDashboardMetrics}
              aria-label={w.metricsSectionAria}
              className="flex flex-col gap-2 rounded-xl border border-slate-800 bg-slate-900 p-2.5"
            >
              <div className="flex flex-wrap items-start justify-between gap-2">
                <div className="min-w-0 flex-1">
                  <div className="flex flex-wrap items-center gap-1.5">
                    <h2 className="text-xs font-extrabold text-slate-50 sm:text-sm">
                      {w.cycleLabel(activeCycleNum)} —{' '}
                      {formatWindowDuration(selectedSpec.targetWindowHours, lang)}
                    </h2>
                    <span className="rounded-full border border-sky-400/40 bg-sky-500/15 px-2 py-0.5 text-[10px] font-extrabold text-sky-200">
                      {selectedSpec.windowCompressionFactor}×
                    </span>
                    <span className="rounded-full border border-slate-700 bg-slate-800 px-2 py-0.5 text-[10px] font-bold text-slate-200">
                      {w.targetAccuracyLine(selectedSpec.targetAccuracyPct)}
                    </span>
                    {isSprintExemptCycle && (
                      <span
                        data-testid="woodpecker-strk06-badge"
                        className="rounded-full border border-emerald-400/60 bg-emerald-500/20 px-2 py-0.5 text-[10px] font-extrabold text-emerald-200"
                      >
                        {w.strk06ExemptBadge}
                      </span>
                    )}
                  </div>
                  <p className="mt-1 text-[10px] text-slate-300">{w.dashboardSubtitle}</p>
                </div>

                <div className="flex shrink-0 flex-wrap items-center gap-1.5">
                  <button
                    type="button"
                    onClick={() => void loadCycles()}
                    className="min-h-[28px] rounded-lg border border-slate-700 bg-slate-800 px-2 py-1 text-[10px] font-bold text-slate-200 hover:bg-slate-700"
                  >
                    {w.dashboardRefreshBtn}
                  </button>
                  <button
                    type="button"
                    onClick={() => onOpenModule(getModuleIdForCycle(activeCycleNum), 'practice')}
                    className="min-h-[28px] rounded-lg border border-emerald-400/70 bg-emerald-500/20 px-3 py-1 text-[11px] font-extrabold text-emerald-100 hover:bg-emerald-500/30"
                  >
                    {selectedRecord?.status === 'in_progress'
                      ? w.resumeCycleBtn(
                          activeCycleNum,
                          selectedRecord.completedCount,
                          selectedRecord.deckSize,
                        )
                      : selectedRecord?.status === 'expired' || selectedRecord?.status === 'completed'
                        ? w.restartCycleBtn(activeCycleNum)
                        : w.startCycleBtn(activeCycleNum)}
                  </button>
                </div>
              </div>

              {isSprintExemptCycle && (
                <p className="rounded-lg border border-emerald-500/35 bg-emerald-500/10 px-2 py-1 text-[10px] font-semibold text-emerald-100">
                  {w.strk06ExemptNote}
                </p>
              )}

              {activeCycleNum === 1 && (
                <div className="flex flex-wrap items-center gap-1.5 rounded-lg border border-slate-800 bg-slate-950/60 px-2 py-1.5 text-[10px]">
                  <span className="font-bold text-slate-300">{w.cycle1BatchPrompt}</span>
                  {WOODPECKER_CYCLE1_BATCHES.map((batchItem) => (
                    <button
                      key={batchItem.moduleId}
                      type="button"
                      onClick={() => onOpenModule(batchItem.moduleId, 'practice')}
                      className="min-h-[26px] rounded-md border border-sky-500/40 bg-sky-500/15 px-2 py-0.5 text-[10px] font-bold text-sky-100 hover:bg-sky-500/25"
                    >
                      {batchItem.code} ({batchItem.rangeLabel})
                    </button>
                  ))}
                </div>
              )}

              <div className="grid grid-cols-2 gap-1.5 lg:grid-cols-4">
                <div className="min-w-0 rounded-lg border border-slate-800 bg-slate-950/70 p-2">
                  <div className="truncate text-[9px] font-bold text-slate-400 uppercase">
                    {w.kpiCycle1Baseline}
                  </div>
                  <div className="mt-0.5 truncate text-xs font-extrabold text-slate-100 tabular-nums">
                    {data.cycle1BaselineAvgSec !== null && data.cycle1BaselineAvgSec !== undefined
                      ? `${data.cycle1BaselineAvgSec.toFixed(1)}s`
                      : w.kpiPending}
                  </div>
                </div>

                <div className="min-w-0 rounded-lg border border-slate-800 bg-slate-950/70 p-2">
                  <div className="truncate text-[9px] font-bold text-slate-400 uppercase">
                    {w.kpiBestCompression}
                  </div>
                  <div className="mt-0.5 truncate text-xs font-extrabold text-emerald-300 tabular-nums">
                    {data.bestSpeedCompressionRatio !== null &&
                    data.bestSpeedCompressionRatio !== undefined
                      ? w.compressionRatioValue(data.bestSpeedCompressionRatio)
                      : w.kpiPending}
                  </div>
                </div>

                <div className="min-w-0 rounded-lg border border-slate-800 bg-slate-950/70 p-2">
                  <div className="truncate text-[9px] font-bold text-slate-400 uppercase">
                    {w.kpiSingleDayGate}
                  </div>
                  <div className="mt-0.5 truncate text-xs font-extrabold">
                    <span
                      className={
                        data.singleDaySprintVerified ? 'text-emerald-300' : 'text-amber-200'
                      }
                    >
                      {data.singleDaySprintVerified ? w.kpiVerifiedBadge : w.kpiPendingBadge}
                    </span>
                  </div>
                </div>

                <div className="min-w-0 rounded-lg border border-slate-800 bg-slate-950/70 p-2">
                  <div className="truncate text-[9px] font-bold text-slate-400 uppercase">
                    {w.kpiWindowCountdown}
                  </div>
                  <div className="mt-0.5 truncate text-xs font-extrabold text-sky-200 tabular-nums">
                    {selectedRecord?.status === 'in_progress'
                      ? formatCountdownSec(selectedRemainingSec, lang)
                      : formatWindowDuration(selectedSpec.targetWindowHours, lang)}
                  </div>
                  {selectedRecord && (
                    <div className="truncate text-[9px] font-semibold text-slate-400">
                      {w.kpiCheckpointsLabel(selectedRecord.batchCheckpointsCount)}
                    </div>
                  )}
                </div>
              </div>

              <div
                aria-label={w.compressionChartAria}
                className="flex flex-col gap-1.5 rounded-lg border border-slate-800 bg-slate-950/60 p-2"
              >
                <div className="flex flex-wrap items-center justify-between gap-1">
                  <h3 className="text-[10px] font-extrabold text-slate-200 uppercase">
                    {w.compressionChartTitle}
                  </h3>
                  {selectedRecord && selectedRecord.blindGuessCount > 0 && (
                    <span className="rounded bg-amber-500/20 px-1.5 py-0.5 text-[9px] font-bold text-amber-200">
                      {w.antiGuessCountBadge(selectedRecord.blindGuessCount)}
                    </span>
                  )}
                </div>

                <div className="grid grid-cols-7 gap-1.5">
                  {windowSpecs.map((spec) => {
                    const cNum = spec.cycleNumber as WoodpeckerCycleNumber;
                    const rec = cyclesByNumber.get(cNum) ?? null;
                    const ratio = rec?.speedCompressionRatio ?? null;
                    const barHeightPct =
                      ratio !== null
                        ? Math.max(18, Math.min(100, Math.round((ratio / maxSpeedRatio) * 100)))
                        : Math.max(
                            12,
                            Math.min(
                              100,
                              Math.round((Math.log2(spec.windowCompressionFactor + 1) / 7) * 100),
                            ),
                          );
                    const isSelected = cNum === activeCycleNum;

                    return (
                      <div
                        key={cNum}
                        data-compression-bar={cNum}
                        className={`flex min-w-0 flex-col items-center gap-1 rounded-md border p-1 text-center ${
                          isSelected
                            ? 'border-sky-400/70 bg-sky-500/10'
                            : 'border-slate-800/80 bg-slate-900/70'
                        }`}
                      >
                        <div className="flex h-12 w-full items-end justify-center rounded bg-slate-950/80 p-0.5">
                          <div
                            className={`w-full max-w-[22px] rounded-t transition-all duration-300 ${
                              ratio !== null
                                ? 'bg-emerald-400'
                                : 'bg-slate-700'
                            }`}
                            style={{ height: `${barHeightPct}%` }}
                          />
                        </div>
                        <span className="text-[9px] font-extrabold text-slate-200">C{cNum}</span>
                        <span className="truncate text-[8px] font-bold text-emerald-300 tabular-nums">
                          {ratio !== null ? w.compressionRatioValue(ratio) : `${spec.windowCompressionFactor}×`}
                        </span>
                      </div>
                    );
                  })}
                </div>
              </div>
            </section>

            <section
              id={ANCHORS.woodpeckerDashboardBottleneck}
              aria-label={w.bottleneckSectionAria}
              className="flex flex-col gap-2 rounded-xl border border-amber-500/30 bg-slate-900 p-2.5"
            >
              <div className="flex flex-wrap items-start justify-between gap-2">
                <div className="min-w-0 flex-1">
                  <div className="flex flex-wrap items-center gap-1.5">
                    <h2 className="text-xs font-extrabold text-amber-200">
                      🎯 {w.bottleneckTitle}
                    </h2>
                    {bottleneckPreview.sourceCycleNumber !== null && (
                      <span className="rounded-full bg-slate-800 px-2 py-0.5 text-[9px] font-bold text-slate-300">
                        {w.bottleneckSourceCycle(bottleneckPreview.sourceCycleNumber)}
                      </span>
                    )}
                  </div>
                  <p className="mt-0.5 text-[10px] text-slate-300">{w.bottleneckSubtitle}</p>
                </div>

                <div className="flex shrink-0 flex-wrap items-center gap-1.5">
                  <button
                    type="button"
                    onClick={() => onOpenModule('wp_5_2_2', 'practice')}
                    className="min-h-[28px] rounded-lg border border-amber-400/60 bg-amber-500/15 px-2.5 py-1 text-[10px] font-extrabold text-amber-100 hover:bg-amber-500/25"
                  >
                    {w.launchBottleneck522Btn}
                  </button>
                  <button
                    type="button"
                    onClick={() => onOpenModule('wp_5_3_3', 'practice')}
                    className="min-h-[28px] rounded-lg border border-rose-400/60 bg-rose-500/15 px-2.5 py-1 text-[10px] font-extrabold text-rose-100 hover:bg-rose-500/25"
                  >
                    {w.launchOutliers533Btn}
                  </button>
                </div>
              </div>

              <div className="flex flex-wrap items-center gap-1.5 text-[10px] font-bold">
                <span
                  data-testid="bottleneck-522-count"
                  className="rounded-md border border-amber-400/40 bg-amber-500/10 px-2 py-0.5 text-amber-200"
                >
                  {w.bottleneckSlowMissedLabel(bottleneckPreview.slowestAndMissedCount)}
                </span>
                <span
                  data-testid="bottleneck-533-count"
                  className="rounded-md border border-rose-400/40 bg-rose-500/10 px-2 py-0.5 text-rose-200"
                >
                  {w.bottleneckOutliersLabel(bottleneckPreview.outliersOver15sCount)}
                </span>
              </div>

              {bottleneckPreview.topSlowestAndMissed.length === 0 ? (
                <p className="rounded-lg border border-slate-800 bg-slate-950/60 px-2.5 py-2 text-[10px] text-slate-400">
                  {w.bottleneckEmptyDesc}
                </p>
              ) : (
                <div className="grid grid-cols-1 gap-1 sm:grid-cols-2 lg:grid-cols-3">
                  {bottleneckPreview.topSlowestAndMissed.map((entry) => (
                    <div
                      key={entry.exerciseId}
                      className="flex min-w-0 items-center justify-between gap-1.5 rounded-lg border border-slate-800 bg-slate-950/70 px-2 py-1 text-[10px]"
                    >
                      <span className="truncate font-mono font-bold text-slate-200">
                        {entry.exerciseId}
                      </span>
                      <div className="flex shrink-0 items-center gap-1">
                        {entry.timeSpentMs > 0 && (
                          <span
                            className={`rounded px-1 py-0.5 text-[9px] font-bold tabular-nums ${
                              entry.isOutlierOver15s
                                ? 'bg-rose-500/20 text-rose-200'
                                : 'bg-slate-800 text-slate-300'
                            }`}
                          >
                            {formatSolveTimeSec(entry.timeSpentMs)}
                          </span>
                        )}
                        {entry.missed && (
                          <span className="rounded bg-amber-500/20 px-1 py-0.5 text-[9px] font-bold text-amber-200">
                            {t.curriculum.puzzleStatusMissed}
                          </span>
                        )}
                      </div>
                    </div>
                  ))}
                </div>
              )}
            </section>

            <section
              id={ANCHORS.woodpeckerDashboardTransfer}
              aria-label={w.transferSectionAria}
              className="flex flex-col gap-2 rounded-xl border border-emerald-500/30 bg-slate-900 p-2.5"
            >
              <div className="flex flex-wrap items-start justify-between gap-2">
                <div className="min-w-0 flex-1">
                  <div className="flex flex-wrap items-center gap-1.5">
                    <h2 className="text-xs font-extrabold text-emerald-200">
                      🎓 {w.transferSectionTitle}
                    </h2>
                    <span
                      data-testid="woodpecker-transfer-gate-badge"
                      className={`rounded-full border px-2 py-0.5 text-[9px] font-extrabold ${
                        data.singleDaySprintVerified
                          ? 'border-emerald-400/60 bg-emerald-500/20 text-emerald-100'
                          : 'border-amber-400/60 bg-amber-500/15 text-amber-100'
                      }`}
                    >
                      {data.singleDaySprintVerified
                        ? w.transfer546GateVerifiedBadge
                        : w.transfer546GateLockedBadge}
                    </span>
                  </div>
                  <p className="mt-0.5 text-[10px] text-slate-300">{w.transferSectionSubtitle}</p>
                </div>
              </div>

              <div className="grid grid-cols-1 gap-1.5 sm:grid-cols-2">
                <div className="flex min-w-0 flex-col justify-between gap-1.5 rounded-lg border border-slate-800 bg-slate-950/70 p-2">
                  <div className="min-w-0">
                    <div className="truncate text-[11px] font-extrabold text-sky-200">
                      {w.transfer542Title}
                    </div>
                    <p className="mt-0.5 text-[10px] text-slate-300">{w.transfer542Meta}</p>
                  </div>
                  <button
                    type="button"
                    onClick={() => onOpenModule(WOODPECKER_CLOCK_ECONOMY_MODULE_ID, 'practice')}
                    className="min-h-[26px] self-start rounded-md border border-sky-400/60 bg-sky-500/15 px-2 py-0.5 text-[10px] font-bold text-sky-100 hover:bg-sky-500/25"
                  >
                    {w.transfer542Btn}
                  </button>
                </div>

                <div className="flex min-w-0 flex-col justify-between gap-1.5 rounded-lg border border-slate-800 bg-slate-950/70 p-2">
                  <div className="min-w-0">
                    <div className="truncate text-[11px] font-extrabold text-emerald-200">
                      {w.transfer544Title}
                    </div>
                    <p className="mt-0.5 text-[10px] text-slate-300">{w.transfer544Meta}</p>
                  </div>
                  <button
                    type="button"
                    onClick={() => onOpenModule(WOODPECKER_CONVERSION_SPARRING_MODULE_ID, 'practice')}
                    className="min-h-[26px] self-start rounded-md border border-emerald-400/60 bg-emerald-500/15 px-2 py-0.5 text-[10px] font-bold text-emerald-100 hover:bg-emerald-500/25"
                  >
                    {w.transfer544Btn}
                  </button>
                </div>

                <div className="flex min-w-0 flex-col justify-between gap-1.5 rounded-lg border border-slate-800 bg-slate-950/70 p-2">
                  <div className="min-w-0">
                    <div className="truncate text-[11px] font-extrabold text-indigo-200">
                      {w.transfer545Title}
                    </div>
                    <p className="mt-0.5 text-[10px] text-slate-300 tabular-nums">
                      {w.transfer545Meta(
                        Math.min(
                          WOODPECKER_RAPID_AUDIT_TARGET_GAMES,
                          gamificationSummary?.streak.validRapidGamesCount ?? 0,
                        ),
                        Math.min(
                          WOODPECKER_RAPID_AUDIT_TARGET_GAMES,
                          gamificationSummary?.streak.validSelfReviewsCount ?? 0,
                        ),
                        WOODPECKER_RAPID_AUDIT_TARGET_GAMES,
                      )}
                    </p>
                  </div>
                  <button
                    type="button"
                    onClick={() => onOpenModule(WOODPECKER_RAPID_AUDIT_MODULE_ID, 'lesson')}
                    className="min-h-[26px] self-start rounded-md border border-indigo-400/60 bg-indigo-500/15 px-2 py-0.5 text-[10px] font-bold text-indigo-100 hover:bg-indigo-500/25"
                  >
                    {w.transfer545Btn}
                  </button>
                </div>

                <div className="flex min-w-0 flex-col justify-between gap-1.5 rounded-lg border border-amber-500/35 bg-slate-950/70 p-2">
                  <div className="min-w-0">
                    <div className="truncate text-[11px] font-extrabold text-amber-200">
                      {w.transfer546Title}
                    </div>
                    <p className="mt-0.5 text-[10px] text-slate-300">{w.transfer546Meta}</p>
                  </div>
                  <button
                    type="button"
                    onClick={() => onOpenModule(WOODPECKER_TRANSFER_BOSS_MODULE_ID, 'practice')}
                    className="min-h-[26px] self-start rounded-md border border-amber-400/70 bg-amber-500/20 px-2 py-0.5 text-[10px] font-extrabold text-amber-100 hover:bg-amber-500/30"
                  >
                    {w.transfer546Btn}
                  </button>
                </div>
              </div>
            </section>
          </div>
        </div>
      )}
    </main>
  );
}
