import { useEffect, useMemo } from 'react';
import {
  computeBadgeProgressPct,
  filterAchievements,
  formatBadgeMetric,
  getBadgeIconGlyph,
  getLocalizedRestDaySummary,
} from '../domain/gamification';
import { ANCHORS } from '../shared/anchors';
import type { CopyDictionary } from '../shared/i18n';
import { isReleasePlayable } from '../shared/releases';
import {
  BADGE_FAMILY_FILTERS,
  BADGE_RANK_FILTERS,
  type BadgeFamilyFilter,
  type BadgeRankFilter,
} from '../shared/routes';
import type {
  AchievementTierRank,
  GamificationSummaryResponse,
  Lang,
} from '../shared/types';
import { FatigueBanner } from './FatigueBanner';

export interface BadgeCabinetViewProps {
  t: CopyDictionary;
  lang: Lang;
  family: BadgeFamilyFilter;
  rank: BadgeRankFilter;
  summary: GamificationSummaryResponse | null;
  loading?: boolean;
  loadError?: boolean;
  settingsOpen?: boolean;
  onChangeFilters: (next: { family: BadgeFamilyFilter; rank: BadgeRankFilter }) => void;
  onRefresh: () => void;
  onOpenDiary?: () => void;
  onOpenSettings: () => void;
  onToggleLang: () => void;
  onBackToBoard: () => void;
}

const RANK_BADGE_CLASSES: Record<AchievementTierRank, string> = {
  BRONZE: 'border-amber-600/70 bg-amber-900/40 text-amber-200',
  SILVER: 'border-slate-400/70 bg-slate-700/70 text-slate-100',
  GOLD: 'border-yellow-400/80 bg-yellow-500/20 text-yellow-200',
  MASTER: 'border-fuchsia-400/80 bg-fuchsia-500/20 text-fuchsia-200',
};

export function BadgeCabinetView({
  t,
  lang,
  family,
  rank,
  summary,
  loading = false,
  loadError = false,
  settingsOpen = false,
  onChangeFilters,
  onRefresh,
  onOpenDiary,
  onOpenSettings,
  onToggleLang,
  onBackToBoard,
}: BadgeCabinetViewProps) {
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

  const g = t.gamification;
  const allBadges = useMemo(() => summary?.achievements ?? [], [summary]);
  const filteredBadges = useMemo(
    () => filterAchievements(allBadges, family, rank),
    [allBadges, family, rank],
  );

  const hasActiveFilter = family !== 'ALL' || rank !== 'ALL';
  const ratio = summary?.streak.weeklyLoopRatio;
  const restDaysLabel = summary
    ? getLocalizedRestDaySummary(summary.restDays, g.weekdayShortNames)
    : '—';

  return (
    <main
      id={ANCHORS.badgeCabinet}
      aria-label={g.badgeCabinetAria}
      className="flex h-[100dvh] w-full min-w-0 flex-col overflow-hidden bg-slate-950 text-slate-100"
    >
      <header className="flex h-[36px] shrink-0 min-w-0 items-center justify-between gap-2 border-b border-slate-800 bg-slate-900 px-2.5">
        <div className="flex min-w-0 items-center gap-2">
          <button
            type="button"
            onClick={onBackToBoard}
            className="min-h-[26px] shrink-0 rounded-md border border-slate-600 bg-slate-800 px-2 text-[10px] font-bold text-slate-100 hover:bg-slate-700"
          >
            {t.backBoard}
          </button>
          <span aria-hidden="true" className="shrink-0 text-sm">
            🏅
          </span>
          <h1 className="m-0 truncate text-xs font-extrabold text-slate-50 sm:text-sm">
            {g.badgeCabinetTitle}
          </h1>
          {summary && (
            <span className="hidden shrink-0 rounded-full border border-amber-400/50 bg-amber-500/15 px-2 py-0.5 text-[10px] font-bold text-amber-200 sm:inline-block">
              {g.badgeCabinetSubtitle(summary.unlockedCount, summary.totalBadges)}
            </span>
          )}
        </div>

        <div className="flex shrink-0 items-center gap-1.5">
          {onOpenDiary && (
            <button
              type="button"
              onClick={onOpenDiary}
              className="min-h-[26px] rounded-md border border-indigo-400/60 bg-indigo-500/15 px-2 text-[10px] font-bold text-indigo-100 hover:bg-indigo-500/25"
            >
              {t.diary.navDiary}
            </button>
          )}
          <button
            type="button"
            onClick={onOpenSettings}
            className="min-h-[26px] rounded-md border border-slate-600 bg-slate-800 px-2 text-[10px] font-bold text-slate-100 hover:bg-slate-700"
          >
            ⚙️ {g.openSettingsBtn}
          </button>
          <button
            type="button"
            onClick={onToggleLang}
            aria-label={t.switchLangAria}
            className="min-h-[26px] rounded-md border border-slate-600 bg-slate-800 px-2 text-[10px] font-bold text-slate-100 hover:bg-slate-700"
          >
            {lang.toUpperCase()}
          </button>
        </div>
      </header>

      <FatigueBanner t={t} summary={summary} onOpenSettings={onOpenSettings} />

      {summary && (
        <section
          id={ANCHORS.badgeCabinetSummary}
          aria-label={g.badgeCabinetSummaryAria}
          className="flex shrink-0 flex-wrap items-center gap-1.5 border-b border-slate-800 bg-slate-900/75 px-2.5 py-1.5 text-[10px]"
        >
          <span className="inline-flex items-center gap-1 rounded-full border border-amber-500/40 bg-amber-500/10 px-2 py-0.5 font-bold text-amber-200">
            <span aria-hidden="true">🔥</span>
            {g.currentStreakLabel}: {summary.streak.currentDailyStreak}d ({g.longestStreakLabel}{' '}
            {summary.streak.longestDailyStreak}d)
          </span>
          <span className="inline-flex items-center gap-1 rounded-full border border-sky-500/40 bg-sky-500/10 px-2 py-0.5 font-bold text-sky-200">
            <span aria-hidden="true">🛡️</span>
            {g.shieldsLabel}: {g.shieldsValue(summary.streak.streakShieldsAvailable, 2)}
          </span>
          {ratio && (
            <span className="inline-flex items-center gap-1 rounded-full border border-slate-700 bg-slate-800 px-2 py-0.5 font-semibold text-slate-200">
              <span>50/30/20:</span>
              <span>
                {Math.round(ratio.curriculumPct)}/{Math.round(ratio.rapidPct)}/
                {Math.round(ratio.reviewPct)}%
              </span>
              <span
                className={
                  ratio.balanced
                    ? 'font-bold text-emerald-300'
                    : ratio.phase1GraceActive
                      ? 'font-bold text-indigo-300'
                      : 'text-slate-400'
                }
              >
                (
                {ratio.balanced
                  ? g.cadenceBalancedBadge
                  : ratio.phase1GraceActive
                    ? g.cadencePhase1GraceBadge
                    : g.cadenceBuildingBadge}
                )
              </span>
            </span>
          )}
          <span className="inline-flex items-center gap-1 rounded-full border border-slate-700 bg-slate-800 px-2 py-0.5 font-semibold text-slate-300">
            {g.summaryActiveDaysLabel}: {summary.streak.totalActiveDays} · {g.summaryRestDaysLabel}:{' '}
            {restDaysLabel} ({summary.timezone})
          </span>
          {summary.streak.reboundWeekActive && (
            <span className="inline-flex items-center gap-1 rounded-full border border-amber-400/60 bg-amber-950/70 px-2 py-0.5 font-bold text-amber-200">
              {g.reboundWeekBanner(
                summary.streak.reboundQualifiedDays,
                5,
                summary.streak.pausedPeakStreak,
              )}
            </span>
          )}
        </section>
      )}

      <section
        id={ANCHORS.badgeCabinetFilters}
        aria-label={g.badgeCabinetFiltersAria}
        className="flex shrink-0 flex-col gap-1.5 border-b border-slate-800 bg-slate-900/40 px-2.5 py-1.5"
      >
        <div className="flex flex-wrap items-center justify-between gap-1.5">
          <div
            role="group"
            aria-label={g.badgeFamilyFilterAria}
            className="flex flex-wrap items-center gap-1"
          >
            {BADGE_FAMILY_FILTERS.map((item) => {
              const active = family === item;
              return (
                <button
                  key={item}
                  type="button"
                  aria-pressed={active}
                  onClick={() => onChangeFilters({ family: item, rank })}
                  className={`min-h-[26px] rounded-full border px-2 py-0.5 text-[10px] font-bold transition-colors ${
                    active
                      ? 'border-sky-400 bg-sky-500/25 text-sky-100'
                      : 'border-slate-700 bg-slate-800 text-slate-300 hover:bg-slate-700'
                  }`}
                >
                  {g.badgeFamilyLabels[item]}
                </button>
              );
            })}
          </div>

          <div
            role="group"
            aria-label={g.badgeRankFilterAria}
            className="flex flex-wrap items-center gap-1"
          >
            {BADGE_RANK_FILTERS.map((item) => {
              const active = rank === item;
              return (
                <button
                  key={item}
                  type="button"
                  aria-pressed={active}
                  onClick={() => onChangeFilters({ family, rank: item })}
                  className={`min-h-[26px] rounded-full border px-2 py-0.5 text-[10px] font-bold transition-colors ${
                    active
                      ? 'border-amber-400 bg-amber-500/25 text-amber-100'
                      : 'border-slate-700 bg-slate-800 text-slate-300 hover:bg-slate-700'
                  }`}
                >
                  {g.badgeRankLabels[item]}
                </button>
              );
            })}
          </div>
        </div>

        <div className="flex flex-wrap items-center justify-between gap-2 text-[10px] text-slate-400">
          <span>{g.badgeMatchesCount(filteredBadges.length, allBadges.length)}</span>
          {hasActiveFilter && (
            <button
              type="button"
              onClick={() => onChangeFilters({ family: 'ALL', rank: 'ALL' })}
              className="rounded border border-slate-600 bg-slate-800 px-2 py-0.5 text-[10px] font-bold text-slate-200 hover:bg-slate-700"
            >
              {g.badgeResetFiltersBtn}
            </button>
          )}
        </div>
      </section>

      <section
        id={ANCHORS.badgeCabinetGrid}
        aria-label={g.badgeCabinetTitle}
        className="min-h-0 flex-1 overflow-y-auto px-2.5 py-2"
      >
        {loading && !summary ? (
          <div
            role="status"
            aria-busy="true"
            className="flex h-full items-center justify-center text-xs font-semibold text-slate-300"
          >
            {g.badgeCabinetLoading}
          </div>
        ) : loadError && !summary ? (
          <div className="flex h-full flex-col items-center justify-center gap-2 text-center">
            <p className="m-0 text-xs font-semibold text-rose-300">{g.badgeCabinetLoadError}</p>
            <button
              type="button"
              onClick={onRefresh}
              className="min-h-[32px] rounded-lg border border-sky-400 bg-sky-600 px-3 text-xs font-bold text-white hover:bg-sky-500"
            >
              {g.badgeCabinetRetryBtn}
            </button>
          </div>
        ) : filteredBadges.length === 0 ? (
          <div className="flex flex-col items-center justify-center gap-2 rounded-xl border border-slate-800 bg-slate-900/70 p-4 text-center">
            <p className="m-0 text-xs font-semibold text-slate-300">{g.badgeEmptyTitle}</p>
            <button
              type="button"
              onClick={() => onChangeFilters({ family: 'ALL', rank: 'ALL' })}
              className="min-h-[30px] rounded-lg border border-sky-400 bg-sky-500/20 px-3 text-xs font-bold text-sky-100 hover:bg-sky-500/30"
            >
              {g.badgeResetFiltersBtn}
            </button>
          </div>
        ) : (
          <div className="grid grid-cols-1 gap-2 sm:grid-cols-2 lg:grid-cols-3 xl:grid-cols-4">
            {filteredBadges.map((badge) => {
              const pct = computeBadgeProgressPct(badge);
              const title = badge.title[lang] || badge.title.en;
              const desc = badge.description[lang] || badge.description.en;
              const unlockedDate = badge.unlockedAt ? badge.unlockedAt.slice(0, 10) : null;
              return (
                <article
                  key={badge.badgeId}
                  data-badge-id={badge.badgeId}
                  data-badge-family={badge.family}
                  data-badge-rank={badge.tierRank}
                  data-unlocked={badge.unlocked ? 'true' : 'false'}
                  className={`flex min-w-0 flex-col justify-between gap-1.5 rounded-xl border p-2.5 transition-colors ${
                    badge.unlocked
                      ? 'border-emerald-400/70 bg-emerald-950/35'
                      : 'border-slate-800 bg-slate-900/80'
                  }`}
                >
                  <div className="flex items-start justify-between gap-2">
                    <div className="flex min-w-0 items-center gap-2">
                      <span
                        aria-hidden="true"
                        className={`inline-flex h-7 w-7 shrink-0 items-center justify-center rounded-lg border text-sm ${
                          badge.unlocked
                            ? 'border-emerald-400/60 bg-emerald-500/20'
                            : 'border-slate-700 bg-slate-800 opacity-75'
                        }`}
                      >
                        {getBadgeIconGlyph(badge.iconKey)}
                      </span>
                      <div className="min-w-0">
                        <h2 className="m-0 truncate text-xs font-extrabold text-slate-50">
                          {title}
                        </h2>
                        <div className="text-[9px] font-semibold text-slate-400">
                          {badge.badgeId} · {g.badgeFamilyShortLabels[badge.family]}
                        </div>
                      </div>
                    </div>
                    <span
                      className={`shrink-0 rounded-full border px-1.5 py-0.5 text-[9px] font-bold ${RANK_BADGE_CLASSES[badge.tierRank]}`}
                    >
                      {g.badgeRankShortLabels[badge.tierRank]}
                    </span>
                  </div>

                  <p className="m-0 text-[11px] leading-snug text-slate-300">{desc}</p>

                  <div className="flex flex-col gap-1">
                    <div className="flex items-center justify-between gap-1 text-[10px]">
                      <span
                        className={
                          badge.unlocked
                            ? 'font-bold text-emerald-300'
                            : 'font-semibold text-slate-400'
                        }
                      >
                        {badge.unlocked
                          ? `✓ ${g.badgeUnlockedLabel}${unlockedDate ? ` · ${unlockedDate}` : ''}`
                          : g.badgeLockedLabel}
                      </span>
                      <span className="font-mono text-[10px] text-slate-300">
                        {g.badgeProgressLabel(
                          formatBadgeMetric(badge.progressValue),
                          formatBadgeMetric(badge.targetThreshold),
                        )}
                      </span>
                    </div>
                    <div
                      role="progressbar"
                      aria-label={title}
                      aria-valuemin={0}
                      aria-valuemax={100}
                      aria-valuenow={pct}
                      className="h-1.5 w-full overflow-hidden rounded-full bg-slate-800"
                    >
                      <div
                        className={`h-full transition-[width] duration-200 ${
                          badge.unlocked ? 'bg-emerald-400' : 'bg-sky-400/70'
                        }`}
                        style={{ width: `${pct}%` }}
                      />
                    </div>
                    {!isReleasePlayable(badge.playableInRelease) && (
                      <span className="self-start rounded border border-indigo-500/40 bg-indigo-500/15 px-1.5 py-0.5 text-[9px] font-semibold text-indigo-200">
                        {g.badgeComingInRelease(badge.playableInRelease)}
                      </span>
                    )}
                  </div>
                </article>
              );
            })}
          </div>
        )}
      </section>
    </main>
  );
}
