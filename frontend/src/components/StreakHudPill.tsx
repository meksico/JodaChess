import { useCallback, useRef, useState } from 'react';
import { isTodayQualified } from '../domain/gamification';
import { useDismissibleOverlay } from '../hooks/useDismissibleOverlay';
import { ANCHORS } from '../shared/anchors';
import type { CopyDictionary } from '../shared/i18n';
import type { GamificationSummaryResponse } from '../shared/types';

export interface StreakHudPillProps {
  t: CopyDictionary;
  summary: GamificationSummaryResponse | null;
  onOpenBadges: () => void;
  onOpenSettings: () => void;
}

export function StreakHudPill({
  t,
  summary,
  onOpenBadges,
  onOpenSettings,
}: StreakHudPillProps) {
  const [open, setOpen] = useState(false);
  const triggerRef = useRef<HTMLButtonElement | null>(null);
  const popoverRef = useRef<HTMLDivElement | null>(null);

  const closePopover = useCallback(() => setOpen(false), []);

  useDismissibleOverlay({
    isOpen: open,
    onClose: closePopover,
    containerRef: popoverRef,
    triggerRef,
  });

  const g = t.gamification;
  const streak = summary?.streak.currentDailyStreak ?? 0;
  const longest = summary?.streak.longestDailyStreak ?? 0;
  const shields = summary?.streak.streakShieldsAvailable ?? 0;
  const qualifiedToday = isTodayQualified(summary);
  const reboundActive = summary?.streak.reboundWeekActive ?? false;
  const reboundDone = summary?.streak.reboundQualifiedDays ?? 0;
  const pausedPeak = summary?.streak.pausedPeakStreak ?? 0;
  const minutesToday = summary?.streak.dailyActiveMinutesToday ?? 0;
  const dailyGoalMin = summary?.dailyGoalMin ?? 20;
  const ratio = summary?.streak.weeklyLoopRatio ?? {
    curriculumPct: 0,
    rapidPct: 0,
    reviewPct: 0,
    balanced: false,
    phase1GraceActive: true,
    totalActiveMinutes7d: 0,
  };
  const weeklyCadenceStreak = summary?.streak.weeklyCadenceStreak ?? 0;
  const unlockedCount = summary?.unlockedCount ?? 0;
  const totalBadges = summary?.totalBadges ?? 32;
  const fatigueCapReached = summary?.streak.fatigueCapReachedToday ?? false;
  const fatigueWarning = summary?.streak.fatigueWarningActive ?? false;

  const pillAccentClass = fatigueCapReached
    ? 'border-rose-400/70 bg-rose-500/20 text-rose-100 hover:bg-rose-500/30'
    : fatigueWarning
      ? 'border-amber-400/70 bg-amber-500/20 text-amber-100 hover:bg-amber-500/30'
      : qualifiedToday
        ? 'border-emerald-400/60 bg-emerald-500/15 text-emerald-100 hover:bg-emerald-500/25'
        : 'border-slate-600 bg-slate-700 text-slate-100 hover:bg-slate-600';

  const curWidth = Math.max(0, Math.min(100, Math.round(ratio.curriculumPct)));
  const rapWidth = Math.max(0, Math.min(100 - curWidth, Math.round(ratio.rapidPct)));
  const revWidth = Math.max(0, Math.min(100 - curWidth - rapWidth, Math.round(ratio.reviewPct)));

  return (
    <div className="relative shrink-0">
      <button
        ref={triggerRef}
        id={ANCHORS.streakHudPill}
        type="button"
        onClick={() => setOpen((prev) => !prev)}
        aria-expanded={open}
        aria-controls={ANCHORS.streakHudPopover}
        aria-label={g.streakPillAria(streak, shields)}
        data-qualified={qualifiedToday ? 'true' : 'false'}
        className={`inline-flex min-h-[26px] shrink-0 items-center gap-1 rounded-md border px-1.5 text-[10px] font-bold transition-colors ${pillAccentClass}`}
      >
        <span aria-hidden="true">🔥</span>
        <span>{streak}</span>
        <span aria-hidden="true" className="text-slate-400">
          ·
        </span>
        <span aria-hidden="true">🛡️</span>
        <span>{shields}</span>
      </button>

      {open && (
        <div
          ref={popoverRef}
          id={ANCHORS.streakHudPopover}
          role="dialog"
          aria-label={g.streakPopoverTitle}
          className="fixed top-10 right-2 z-40 flex w-[min(18rem,calc(100vw-1rem))] max-h-[calc(100dvh-3rem)] flex-col gap-2 overflow-y-auto rounded-xl border border-amber-400/70 bg-slate-900 p-2.5 text-slate-100 shadow-2xl"
        >
          <div className="flex items-center justify-between gap-2">
            <div className="flex min-w-0 items-center gap-1.5">
              <span aria-hidden="true">🔥</span>
              <span className="truncate text-xs font-extrabold">{g.streakPopoverTitle}</span>
            </div>
            <button
              type="button"
              onClick={closePopover}
              aria-label={g.closeStreakPopoverAria}
              className="rounded-md border border-slate-600 bg-slate-800 px-2 py-0.5 text-[10px] font-bold hover:bg-slate-700"
            >
              ✕
            </button>
          </div>

          <div className="flex items-center justify-between gap-1.5 rounded-lg border border-slate-700/80 bg-slate-800/80 px-2 py-1 text-[10px]">
            <span
              className={`rounded-full px-1.5 py-0.5 font-bold ${
                qualifiedToday
                  ? 'bg-emerald-500/20 text-emerald-200'
                  : 'bg-sky-500/20 text-sky-200'
              }`}
            >
              {qualifiedToday ? `✓ ${g.todayQualifiedBadge}` : g.todayPendingBadge}
            </span>
            <span className="truncate text-slate-300">
              {g.todayMinutesLabel(minutesToday, dailyGoalMin)}
            </span>
          </div>

          <div className="grid grid-cols-3 gap-1.5 text-center">
            <div className="rounded-lg border border-slate-700 bg-slate-800 px-1.5 py-1">
              <div className="text-[9px] font-semibold text-slate-400">{g.currentStreakLabel}</div>
              <div className="text-sm font-extrabold text-amber-300">{streak}d</div>
            </div>
            <div className="rounded-lg border border-slate-700 bg-slate-800 px-1.5 py-1">
              <div className="text-[9px] font-semibold text-slate-400">{g.longestStreakLabel}</div>
              <div className="text-sm font-extrabold text-slate-100">{longest}d</div>
            </div>
            <div className="rounded-lg border border-slate-700 bg-slate-800 px-1.5 py-1">
              <div className="text-[9px] font-semibold text-slate-400">{g.shieldsLabel}</div>
              <div className="text-sm font-extrabold text-sky-300">{g.shieldsValue(shields, 2)}</div>
            </div>
          </div>

          {reboundActive && (
            <div
              role="status"
              className="rounded-lg border border-amber-400/50 bg-amber-950/60 px-2 py-1 text-[10px] leading-snug font-semibold text-amber-100"
            >
              {g.reboundWeekBanner(reboundDone, 5, pausedPeak)}
            </div>
          )}

          <div
            id={ANCHORS.streakHudCadence}
            className="flex flex-col gap-1 rounded-lg border border-slate-700/80 bg-slate-800/70 p-2"
          >
            <div className="flex items-center justify-between gap-1 text-[10px]">
              <span className="font-bold text-slate-200">{g.weeklyCadenceTitle}</span>
              <span
                className={`rounded-full px-1.5 py-0.5 text-[9px] font-bold ${
                  ratio.balanced
                    ? 'bg-emerald-500/20 text-emerald-200'
                    : ratio.phase1GraceActive
                      ? 'bg-indigo-500/20 text-indigo-200'
                      : 'bg-slate-700 text-slate-300'
                }`}
              >
                {ratio.balanced
                  ? g.cadenceBalancedBadge
                  : ratio.phase1GraceActive
                    ? g.cadencePhase1GraceBadge
                    : g.cadenceBuildingBadge}
              </span>
            </div>
            <div
              aria-hidden="true"
              className="flex h-2 w-full overflow-hidden rounded-full bg-slate-950"
            >
              <span className="bg-sky-400" style={{ width: `${curWidth}%` }} />
              <span className="bg-emerald-400" style={{ width: `${rapWidth}%` }} />
              <span className="bg-amber-400" style={{ width: `${revWidth}%` }} />
            </div>
            <div className="flex items-center justify-between gap-1 text-[9px] text-slate-300">
              <span>
                {g.cadenceSegments.curriculum} {Math.round(ratio.curriculumPct)}%
              </span>
              <span>
                {g.cadenceSegments.rapid} {Math.round(ratio.rapidPct)}%
              </span>
              <span>
                {g.cadenceSegments.review} {Math.round(ratio.reviewPct)}%
              </span>
            </div>
            <div className="flex items-center justify-between text-[9px] text-slate-400">
              <span>{g.cadenceWeeksLabel(weeklyCadenceStreak)}</span>
              <span>{summary?.timezone ?? 'UTC'}</span>
            </div>
          </div>

          <p className="m-0 text-[9px] leading-snug text-slate-400">{g.todayRuleHint}</p>

          <div className="grid grid-cols-2 gap-1.5">
            <button
              type="button"
              onClick={() => {
                closePopover();
                onOpenBadges();
              }}
              className="min-h-[30px] rounded-lg border border-amber-400/60 bg-amber-500/20 px-2 py-1 text-[10px] font-bold text-amber-100 hover:bg-amber-500/30"
            >
              {g.openBadgesBtn(unlockedCount, totalBadges)}
            </button>
            <button
              type="button"
              onClick={() => {
                closePopover();
                onOpenSettings();
              }}
              className="min-h-[30px] rounded-lg border border-slate-600 bg-slate-800 px-2 py-1 text-[10px] font-bold text-slate-100 hover:bg-slate-700"
            >
              ⚙️ {g.openSettingsBtn}
            </button>
          </div>
        </div>
      )}
    </div>
  );
}
