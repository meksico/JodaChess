import { useCallback, useEffect, useMemo, useState } from 'react';
import {
  buildPulseBreakdown,
  buildReactionBreakdown,
  filterFeedbackEventsByGame,
  findTranscriptByGameId,
  formatShortTimestamp,
  parsePgnMovePairs,
} from '../domain/adminAnalytics';
import { computeOverallScore } from '../domain/scorecard5d';
import { AdminForbiddenError, type ApiPort } from '../ports/apiPort';
import { ANCHORS } from '../shared/anchors';
import type { CopyDictionary } from '../shared/i18n';
import type { AdminFilter } from '../shared/routes';
import type {
  AdminFeedbackData,
  AdminGameTranscript,
  FeedbackEventItem,
  FeedbackReaction,
  Lang,
  PulseRating,
  ToastTone,
} from '../shared/types';

interface AdminFeedbackShellProps {
  t: CopyDictionary;
  lang: Lang;
  filter: AdminFilter;
  api: ApiPort;
  onChangeFilter: (nextFilter: AdminFilter) => void;
  onToggleLang: () => void;
  onBackToBoard: () => void;
  onOpenScorecard: (gameId: string) => void;
  onNotify?: (message: string, tone?: ToastTone) => void;
}

type LoadState = 'loading' | 'ready' | 'forbidden' | 'error';

function getReactionBadgeStyle(reaction?: FeedbackReaction): string {
  switch (reaction) {
    case 'helpful':
      return 'border-emerald-400/40 bg-emerald-500/15 text-emerald-200';
    case 'confusing':
      return 'border-rose-400/40 bg-rose-500/15 text-rose-200';
    case 'arrows':
      return 'border-sky-400/40 bg-sky-500/15 text-sky-200';
    case 'simpler':
    case 'harder':
      return 'border-amber-400/40 bg-amber-500/15 text-amber-200';
    default:
      return 'border-slate-600 bg-slate-700/70 text-slate-200';
  }
}

function getPulseBadgeStyle(rating?: PulseRating | null): string {
  switch (rating) {
    case 'just_right':
      return 'border-emerald-400/40 bg-emerald-500/15 text-emerald-200';
    case 'brain_fried':
      return 'border-rose-400/40 bg-rose-500/15 text-rose-200';
    case 'too_easy':
      return 'border-amber-400/40 bg-amber-500/15 text-amber-200';
    default:
      return 'border-slate-600 bg-slate-700/70 text-slate-200';
  }
}

function getPulseBarColor(rating: PulseRating): string {
  switch (rating) {
    case 'too_easy':
      return 'bg-amber-400';
    case 'just_right':
      return 'bg-emerald-400';
    case 'brain_fried':
      return 'bg-rose-400';
  }
}

function getReactionBarColor(reaction: FeedbackReaction): string {
  switch (reaction) {
    case 'helpful':
      return 'bg-emerald-400';
    case 'simpler':
      return 'bg-amber-400';
    case 'arrows':
      return 'bg-sky-400';
    case 'harder':
      return 'bg-indigo-400';
    case 'confusing':
      return 'bg-rose-400';
  }
}

function getPulseLabel(rating: PulseRating, t: CopyDictionary): string {
  switch (rating) {
    case 'too_easy':
      return t.pulseEasy;
    case 'just_right':
      return t.pulseRight;
    case 'brain_fried':
      return t.pulseHard;
  }
}

function getEventLocalizedLabel(evt: FeedbackEventItem, t: CopyDictionary): string {
  if (evt.kind === 'pulse' && evt.pulseRating) {
    return getPulseLabel(evt.pulseRating, t);
  }
  if (evt.kind === 'reaction' && evt.reaction) {
    return t.reactionAriaLabels[evt.reaction];
  }
  return evt.label;
}

function getGameScenarioLabel(game: AdminGameTranscript, t: CopyDictionary): string {
  if (game.mode === 'etude' && game.etudeId) {
    return t.etudes[game.etudeId].title;
  }
  return t.scorecardSparringBadge(game.level);
}

export function AdminFeedbackShell({
  t,
  lang,
  filter,
  api,
  onChangeFilter,
  onToggleLang,
  onBackToBoard,
  onOpenScorecard,
  onNotify,
}: AdminFeedbackShellProps) {
  const [data, setData] = useState<AdminFeedbackData | null>(null);
  const [loadState, setLoadState] = useState<LoadState>('loading');
  const [refreshTick, setRefreshTick] = useState(0);
  const [selectedGameId, setSelectedGameId] = useState<string | null>(null);
  const [gameFilterId, setGameFilterId] = useState<string | null>(null);

  useEffect(() => {
    let active = true;
    setLoadState((prev) => (prev === 'ready' && data !== null ? prev : 'loading'));

    void api
      .getAdminFeedback(filter)
      .then((loaded) => {
        if (!active) {
          return;
        }
        setData(loaded);
        setLoadState('ready');
      })
      .catch((err: unknown) => {
        if (!active) {
          return;
        }
        if (err instanceof AdminForbiddenError) {
          setLoadState('forbidden');
        } else {
          setLoadState('error');
        }
      });

    return () => {
      active = false;
    };
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [api, filter, refreshTick]);

  const handleRefresh = useCallback(() => {
    setRefreshTick((tick) => tick + 1);
    onNotify?.(t.toasts.adminRefreshed, 'info');
  }, [onNotify, t.toasts.adminRefreshed]);

  const handleCopyText = useCallback(
    async (value: string, successMessage: string) => {
      try {
        if (typeof navigator !== 'undefined' && navigator.clipboard?.writeText) {
          await navigator.clipboard.writeText(value);
          onNotify?.(successMessage, 'success');
          return;
        }
      } catch {
        // Fallback notice below
      }
      onNotify?.(t.toasts.copyFailed, 'warning');
    },
    [onNotify, t.toasts.copyFailed],
  );

  const filterButtons: Array<{ value: AdminFilter; label: string }> = [
    { value: 'all', label: t.fltAll },
    { value: 'confusing', label: t.fltConfusing },
    { value: 'pulse', label: t.fltPulses },
  ];

  const games = useMemo(() => data?.games ?? [], [data?.games]);
  const gameIdSet = useMemo(() => new Set(games.map((g) => g.gameId)), [games]);

  const selectedGame = useMemo(
    () => findTranscriptByGameId(games, selectedGameId),
    [games, selectedGameId],
  );

  const visibleEvents = useMemo(
    () => filterFeedbackEventsByGame(data?.events ?? [], gameFilterId),
    [data?.events, gameFilterId],
  );

  const pulseBars = useMemo(
    () =>
      buildPulseBreakdown(
        data?.pulseDistribution ?? { tooEasy: 0, justRight: 0, brainFried: 0 },
      ),
    [data?.pulseDistribution],
  );

  const reactionBars = useMemo(
    () =>
      buildReactionBreakdown(
        data?.reactionCounts ?? {
          helpful: 0,
          simpler: 0,
          arrows: 0,
          harder: 0,
          confusing: 0,
        },
      ),
    [data?.reactionCounts],
  );

  const selectedPgnPairs = useMemo(
    () => (selectedGame ? parsePgnMovePairs(selectedGame.pgn) : []),
    [selectedGame],
  );

  return (
    <main
      id={ANCHORS.adminFeedback}
      aria-label={t.adminAria}
      className="flex h-dvh w-full flex-col gap-2 overflow-x-hidden overflow-y-auto bg-slate-900 p-2 sm:p-3"
    >
      <div className="mx-auto flex w-full max-w-6xl min-w-0 flex-1 flex-col gap-2">
        <header className="flex flex-wrap items-center justify-between gap-1.5">
          <div className="flex min-w-0 items-center gap-2">
            <h1 className="m-0 truncate text-xs font-bold text-slate-50 sm:text-sm">
              {t.adminTitle}
            </h1>
            {loadState === 'ready' && (
              <span className="shrink-0 rounded-md border border-slate-700 bg-slate-800 px-1.5 py-0.5 text-[10px] font-semibold text-slate-300">
                {t.adminSavedGamesCount(data?.kpis.totalGames ?? games.length)}
              </span>
            )}
          </div>

          <div className="flex flex-wrap items-center gap-1">
            {filterButtons.map((btn) => (
              <button
                key={btn.value}
                type="button"
                aria-pressed={filter === btn.value}
                onClick={() => onChangeFilter(btn.value)}
                className={`min-h-7 rounded-lg border px-2 text-[11px] font-bold ${
                  filter === btn.value
                    ? 'border-sky-400 bg-sky-600 text-white'
                    : 'border-slate-600 bg-slate-800 text-slate-200 hover:bg-slate-700'
                }`}
              >
                {btn.label}
              </button>
            ))}
            <button
              type="button"
              onClick={handleRefresh}
              aria-label={t.adminRefreshAria}
              className="min-h-7 rounded-lg border border-slate-600 bg-slate-800 px-2 text-[11px] font-bold text-slate-200 hover:bg-slate-700"
            >
              ↻ {t.adminRefreshBtn}
            </button>
            <button
              type="button"
              onClick={onToggleLang}
              aria-label={t.switchLangAria}
              className="min-h-7 rounded-lg border border-slate-600 bg-slate-800 px-2 text-[10px] font-bold text-slate-100 hover:bg-slate-700"
            >
              {lang.toUpperCase()}
            </button>
            <button
              type="button"
              onClick={onBackToBoard}
              className="min-h-7 rounded-lg border border-slate-600 bg-slate-800 px-2.5 text-[11px] font-bold text-slate-100 hover:bg-slate-700"
            >
              {t.backBoard}
            </button>
          </div>
        </header>

        {loadState === 'forbidden' ? (
          <section
            role="alert"
            data-testid="admin-forbidden-alert"
            className="mx-auto my-auto flex max-w-md flex-col items-start gap-2 rounded-xl border border-rose-500/40 bg-rose-950/40 p-4 text-xs text-rose-100"
          >
            <h2 className="m-0 text-sm font-bold text-rose-200">{t.adminForbiddenTitle}</h2>
            <p className="m-0 leading-relaxed text-rose-100/90">{t.adminForbiddenDesc}</p>
            <button
              type="button"
              onClick={onBackToBoard}
              className="mt-1 min-h-8 rounded-lg border border-rose-400/50 bg-rose-600 px-3 text-xs font-bold text-white hover:bg-rose-500"
            >
              {t.backBoard}
            </button>
          </section>
        ) : loadState === 'error' ? (
          <section
            role="alert"
            data-testid="admin-error-alert"
            className="mx-auto my-auto flex max-w-md flex-col items-start gap-2 rounded-xl border border-amber-500/40 bg-slate-800 p-4 text-xs text-slate-100"
          >
            <p className="m-0 font-semibold text-amber-200">{t.adminLoadError}</p>
            <button
              type="button"
              onClick={handleRefresh}
              className="min-h-8 rounded-lg border border-sky-400 bg-sky-600 px-3 text-xs font-bold text-white hover:bg-sky-500"
            >
              {t.adminRetryBtn}
            </button>
          </section>
        ) : loadState === 'loading' && data === null ? (
          <div className="flex flex-1 items-center justify-center text-xs text-slate-400">
            {t.adminLoading}
          </div>
        ) : (
          <>
            <section
              id={ANCHORS.adminFeedbackKpis}
              aria-label={t.adminTitle}
              className="grid shrink-0 grid-cols-2 gap-1.5 sm:grid-cols-4 sm:gap-2"
            >
              <div className="min-w-0 rounded-xl border border-slate-700 bg-slate-800 p-2">
                <div
                  data-testid="kpi-total-events"
                  className="text-base font-extrabold tabular-nums text-sky-400"
                >
                  {data?.kpis.totalEvents ?? 0}
                </div>
                <div className="truncate text-[10px] text-slate-400">{t.kpiSessions}</div>
              </div>
              <div className="min-w-0 rounded-xl border border-slate-700 bg-slate-800 p-2">
                <div
                  data-testid="kpi-helpful-rate"
                  className="text-base font-extrabold tabular-nums text-emerald-400"
                >
                  {Math.round((data?.kpis.helpfulRate ?? 0) * 100)}%
                </div>
                <div className="truncate text-[10px] text-slate-400">{t.kpiHelpful}</div>
              </div>
              <div className="min-w-0 rounded-xl border border-slate-700 bg-slate-800 p-2">
                <div
                  data-testid="kpi-just-right"
                  className="text-base font-extrabold tabular-nums text-emerald-300"
                >
                  {data?.kpis.justRightCount ?? 0}
                </div>
                <div className="truncate text-[10px] text-slate-400">{t.kpiRight}</div>
              </div>
              <div className="min-w-0 rounded-xl border border-slate-700 bg-slate-800 p-2">
                <div
                  data-testid="kpi-confusing-count"
                  className="text-base font-extrabold tabular-nums text-rose-400"
                >
                  {data?.kpis.confusingCount ?? 0}
                </div>
                <div className="truncate text-[10px] text-slate-400">{t.kpiConfused}</div>
              </div>
            </section>

            <section
              id={ANCHORS.adminFeedbackDistributions}
              aria-label={t.adminDistributionsAria}
              className="grid shrink-0 grid-cols-1 gap-2 min-[540px]:grid-cols-2"
            >
              <div
                data-testid="admin-pulse-distribution"
                className="min-w-0 rounded-xl border border-slate-700 bg-slate-800 p-2.5"
              >
                <h2 className="m-0 mb-1.5 text-[11px] font-bold text-slate-200">
                  {t.adminPulseDistTitle}
                </h2>
                <div className="grid gap-1.5">
                  {pulseBars.map((item) => (
                    <div key={item.key} className="space-y-0.5 text-[10px]">
                      <div className="flex items-center justify-between gap-2 text-slate-300">
                        <span className="truncate font-semibold">
                          {getPulseLabel(item.key, t)}
                        </span>
                        <span className="shrink-0 tabular-nums text-slate-400">
                          {item.count} ({item.percent}%)
                        </span>
                      </div>
                      <div className="h-1.5 w-full overflow-hidden rounded-full bg-slate-950">
                        <div
                          className={`h-full rounded-full ${getPulseBarColor(item.key)}`}
                          style={{ width: `${item.percent}%` }}
                        />
                      </div>
                    </div>
                  ))}
                </div>
              </div>

              <div
                data-testid="admin-reaction-breakdown"
                className="min-w-0 rounded-xl border border-slate-700 bg-slate-800 p-2.5"
              >
                <h2 className="m-0 mb-1.5 text-[11px] font-bold text-slate-200">
                  {t.adminReactionBreakdownTitle}
                </h2>
                <div className="grid grid-cols-1 gap-1 sm:grid-cols-2">
                  {reactionBars.map((item) => (
                    <div key={item.key} className="min-w-0 space-y-0.5 text-[10px]">
                      <div className="flex items-center justify-between gap-1 text-slate-300">
                        <span className="truncate font-semibold">
                          {t.reactionAriaLabels[item.key]}
                        </span>
                        <span className="shrink-0 tabular-nums text-slate-400">
                          {item.count} ({item.percent}%)
                        </span>
                      </div>
                      <div className="h-1.5 w-full overflow-hidden rounded-full bg-slate-950">
                        <div
                          className={`h-full rounded-full ${getReactionBarColor(item.key)}`}
                          style={{ width: `${item.percent}%` }}
                        />
                      </div>
                    </div>
                  ))}
                </div>
              </div>
            </section>

            <div className="grid min-h-0 flex-1 grid-cols-1 gap-2 min-[640px]:grid-cols-[1.15fr_0.85fr]">
              <section
                id={ANCHORS.adminFeedbackList}
                aria-label={t.kpiSessions}
                className="flex min-h-0 min-w-0 flex-col gap-1.5 rounded-xl border border-slate-700/70 bg-slate-800/50 p-2"
              >
                <div className="flex flex-wrap items-center justify-between gap-1.5">
                  <h2 className="m-0 text-[11px] font-bold text-slate-200">
                    {t.kpiSessions} ({visibleEvents.length})
                  </h2>
                  {gameFilterId && (
                    <div className="flex items-center gap-1 rounded-md border border-sky-400/40 bg-sky-500/15 px-1.5 py-0.5 text-[10px] font-semibold text-sky-200">
                      <span className="max-w-36 truncate">
                        {t.adminFilteringGameLabel(gameFilterId)}
                      </span>
                      <button
                        type="button"
                        onClick={() => setGameFilterId(null)}
                        className="rounded px-1 text-[10px] font-bold text-sky-100 hover:bg-sky-500/30"
                      >
                        ✕ {t.adminClearGameFilterBtn}
                      </button>
                    </div>
                  )}
                </div>

                {visibleEvents.length === 0 ? (
                  <div className="flex flex-1 items-center justify-center rounded-lg border border-dashed border-slate-700 p-4 text-center text-xs text-slate-400">
                    {t.adminNoEvents}
                  </div>
                ) : (
                  <div className="grid min-h-0 flex-1 content-start gap-1.5 overflow-y-auto pr-0.5">
                    {visibleEvents.map((evt) => {
                      const localizedLabel = getEventLocalizedLabel(evt, t);
                      const badgeStyle =
                        evt.kind === 'pulse'
                          ? getPulseBadgeStyle(evt.pulseRating)
                          : getReactionBadgeStyle(evt.reaction);
                      const hasMatchingGame = Boolean(evt.gameId && gameIdSet.has(evt.gameId));
                      const shortTime = formatShortTimestamp(evt.createdAt);
                      const displayMove =
                        evt.kind === 'pulse' ? t.adminGameEndLabel : evt.moveSan;

                      return (
                        <article
                          key={evt.eventId}
                          data-testid="admin-feedback-item"
                          className="flex min-w-0 flex-col gap-1 rounded-xl border border-slate-700 bg-slate-800 p-2 text-[11px]"
                        >
                          <div className="flex flex-wrap items-center justify-between gap-1.5">
                            <div className="flex min-w-0 flex-wrap items-center gap-1.5">
                              <span
                                className={`shrink-0 rounded-md border px-1.5 py-0.5 text-[10px] font-bold ${badgeStyle}`}
                              >
                                {localizedLabel}
                              </span>
                              <span className="font-bold text-slate-100">{displayMove}</span>
                              {evt.kind === 'reaction' && (
                                <span className="text-[10px] text-slate-400">
                                  {evt.lang.toUpperCase()} · {t.coachNames[evt.persona]}
                                </span>
                              )}
                            </div>
                            <div className="flex shrink-0 items-center gap-1.5 text-[10px] text-slate-400">
                              {evt.userEmail && (
                                <span className="max-w-36 truncate">{evt.userEmail}</span>
                              )}
                              {shortTime && <span className="tabular-nums">{shortTime}</span>}
                            </div>
                          </div>

                          {evt.note && (
                            <p className="m-0 break-words text-[11px] leading-snug text-slate-200">
                              {evt.note}
                            </p>
                          )}

                          <div className="flex flex-wrap items-center justify-between gap-1.5">
                            {evt.fen && evt.fen !== '—' ? (
                              <code className="min-w-0 max-w-full flex-1 truncate rounded bg-slate-950 px-1.5 py-0.5 text-[10px] text-slate-300">
                                {evt.fen}
                              </code>
                            ) : (
                              <span className="text-[10px] text-slate-500">
                                {evt.gameId ?? '—'}
                              </span>
                            )}

                            <div className="flex shrink-0 items-center gap-1">
                              {evt.fen && evt.fen !== '—' && (
                                <button
                                  type="button"
                                  onClick={() =>
                                    void handleCopyText(evt.fen, t.toasts.copiedFen)
                                  }
                                  className="min-h-6 rounded border border-slate-600 bg-slate-700/80 px-1.5 text-[10px] font-semibold text-slate-200 hover:bg-slate-700"
                                >
                                  {t.adminCopyFenBtn}
                                </button>
                              )}
                              {hasMatchingGame && evt.gameId && (
                                <button
                                  type="button"
                                  onClick={() => {
                                    setSelectedGameId(evt.gameId ?? null);
                                  }}
                                  className="min-h-6 rounded border border-sky-400/40 bg-sky-500/15 px-1.5 text-[10px] font-semibold text-sky-200 hover:bg-sky-500/25"
                                >
                                  {t.adminInspectGameBtn}
                                </button>
                              )}
                            </div>
                          </div>
                        </article>
                      );
                    })}
                  </div>
                )}
              </section>

              <section
                id={ANCHORS.adminFeedbackTranscript}
                aria-label={t.adminTranscriptAria}
                className="flex min-h-0 min-w-0 flex-col gap-2 rounded-xl border border-slate-700/70 bg-slate-800/50 p-2"
              >
                <div className="flex items-center justify-between gap-1.5">
                  <h2 className="m-0 text-[11px] font-bold text-slate-200">
                    {t.adminTranscriptTitle} ({games.length})
                  </h2>
                </div>

                {games.length === 0 || !selectedGame ? (
                  <div className="flex flex-1 items-center justify-center rounded-lg border border-dashed border-slate-700 p-4 text-center text-xs text-slate-400">
                    {t.adminNoGames}
                  </div>
                ) : (
                  <div className="flex min-h-0 flex-1 flex-col gap-2 overflow-y-auto pr-0.5">
                    <div
                      role="group"
                      aria-label={t.adminTranscriptTitle}
                      className="flex flex-wrap gap-1"
                    >
                      {games.map((game) => {
                        const isSelected = selectedGame.gameId === game.gameId;
                        const overall = computeOverallScore(game.scores5d);
                        return (
                          <button
                            key={game.gameId}
                            type="button"
                            aria-pressed={isSelected}
                            onClick={() => setSelectedGameId(game.gameId)}
                            className={`flex min-w-0 max-w-full items-center gap-1.5 rounded-lg border px-2 py-1 text-left text-[10px] font-semibold ${
                              isSelected
                                ? 'border-sky-400 bg-sky-600/25 text-sky-100'
                                : 'border-slate-700 bg-slate-800 text-slate-300 hover:bg-slate-700'
                            }`}
                          >
                            <span className="truncate">{getGameScenarioLabel(game, t)}</span>
                            <span className="shrink-0 tabular-nums text-sky-300">
                              {overall}
                            </span>
                            {game.confusingCount > 0 && (
                              <span className="shrink-0 rounded bg-rose-500/25 px-1 text-[9px] text-rose-200">
                                {t.adminConfusingCountBadge(game.confusingCount)}
                              </span>
                            )}
                          </button>
                        );
                      })}
                    </div>

                    <div
                      data-testid="admin-transcript-detail"
                      className="flex min-w-0 flex-col gap-2 rounded-xl border border-slate-700 bg-slate-800 p-2.5 text-[11px]"
                    >
                      <div className="flex flex-wrap items-center justify-between gap-1.5">
                        <div className="min-w-0">
                          <div className="truncate font-bold text-slate-100">
                            {getGameScenarioLabel(selectedGame, t)}
                          </div>
                          <div className="flex flex-wrap items-center gap-1.5 text-[10px] text-slate-400">
                            {selectedGame.userEmail && (
                              <span className="truncate">{selectedGame.userEmail}</span>
                            )}
                            <span>{t.adminReactionCountBadge(selectedGame.reactionCount)}</span>
                            {formatShortTimestamp(selectedGame.savedAt) && (
                              <span className="tabular-nums">
                                {formatShortTimestamp(selectedGame.savedAt)}
                              </span>
                            )}
                          </div>
                        </div>
                        <span className="shrink-0 rounded-md border border-sky-400/50 bg-sky-500/15 px-1.5 py-0.5 text-[10px] font-bold tabular-nums text-sky-200">
                          {t.scorecardOverallLbl}: {computeOverallScore(selectedGame.scores5d)}/100
                        </span>
                      </div>

                      <div className="grid grid-cols-5 gap-1 text-center text-[10px]">
                        {(
                          [
                            ['material', t.dimShortLabels.material, selectedGame.scores5d.material],
                            ['tactics', t.dimShortLabels.tactics, selectedGame.scores5d.tactics],
                            [
                              'calculation',
                              t.dimShortLabels.calculation,
                              selectedGame.scores5d.calculation,
                            ],
                            [
                              'kingSafety',
                              t.dimShortLabels.kingSafety,
                              selectedGame.scores5d.kingSafety,
                            ],
                            ['tempo', t.dimShortLabels.tempo, selectedGame.scores5d.tempo],
                          ] as const
                        ).map(([dimKey, shortLabel, val]) => (
                          <div
                            key={dimKey}
                            className="min-w-0 rounded-lg border border-slate-700 bg-slate-900/80 px-1 py-1"
                          >
                            <div className="truncate text-[9px] text-slate-400">{shortLabel}</div>
                            <div className="font-extrabold tabular-nums text-slate-100">{val}</div>
                          </div>
                        ))}
                      </div>

                      <div className="grid grid-cols-2 gap-1.5 text-[10px]">
                        <div className="min-w-0 rounded-lg border border-emerald-500/30 bg-emerald-500/10 p-1.5">
                          <strong className="block text-emerald-300">{t.bestMoveLbl}</strong>
                          <div className="break-words text-slate-100">
                            {selectedGame.highlightMove || '—'}
                          </div>
                        </div>
                        <div className="min-w-0 rounded-lg border border-amber-500/30 bg-amber-500/10 p-1.5">
                          <strong className="block text-amber-300">{t.turningPtLbl}</strong>
                          <div className="break-words text-slate-100">
                            {selectedGame.turningPoint || '—'}
                          </div>
                        </div>
                      </div>

                      {selectedGame.pulseRating && (
                        <div className="rounded-lg border border-slate-700 bg-slate-900/70 p-1.5 text-[10px]">
                          <div className="flex flex-wrap items-center gap-1.5">
                            <strong className="text-slate-300">{t.adminPulseSummaryTitle}:</strong>
                            <span
                              className={`rounded border px-1.5 py-0.5 text-[9px] font-bold ${getPulseBadgeStyle(
                                selectedGame.pulseRating,
                              )}`}
                            >
                              {getPulseLabel(selectedGame.pulseRating, t)}
                            </span>
                          </div>
                          {selectedGame.pulseNote && (
                            <p className="m-0 mt-1 break-words text-slate-200">
                              {selectedGame.pulseNote}
                            </p>
                          )}
                        </div>
                      )}

                      <div className="rounded-lg border border-slate-700 bg-slate-950 p-2">
                        <div className="mb-1 flex items-center justify-between gap-1.5">
                          <strong className="text-[10px] text-slate-300">
                            {t.adminPgnMovesTitle}
                          </strong>
                          {selectedGame.pgn && (
                            <button
                              type="button"
                              onClick={() =>
                                void handleCopyText(selectedGame.pgn, t.toasts.copiedPgn)
                              }
                              className="min-h-6 rounded border border-slate-700 bg-slate-800 px-1.5 text-[10px] font-semibold text-slate-200 hover:bg-slate-700"
                            >
                              {t.adminCopyPgnBtn}
                            </button>
                          )}
                        </div>
                        {selectedPgnPairs.length === 0 ? (
                          <div className="text-[10px] text-slate-500">{t.adminNoPgnMoves}</div>
                        ) : (
                          <ol
                            data-testid="admin-pgn-move-list"
                            className="m-0 flex max-h-24 flex-wrap gap-x-2.5 gap-y-1 overflow-y-auto p-0 font-mono text-[10px] text-slate-200 list-none"
                          >
                            {selectedPgnPairs.map((pair) => (
                              <li key={pair.moveNumber} className="whitespace-nowrap">
                                <span className="text-slate-500">{pair.moveNumber}.</span>{' '}
                                <span>{pair.white}</span>
                                {pair.black ? ` ${pair.black}` : ''}
                              </li>
                            ))}
                          </ol>
                        )}
                      </div>

                      <div className="flex flex-wrap items-center justify-between gap-1.5">
                        <button
                          type="button"
                          onClick={() =>
                            setGameFilterId((prev) =>
                              prev === selectedGame.gameId ? null : selectedGame.gameId,
                            )
                          }
                          aria-pressed={gameFilterId === selectedGame.gameId}
                          className={`min-h-7 rounded-lg border px-2 text-[10px] font-bold ${
                            gameFilterId === selectedGame.gameId
                              ? 'border-sky-400 bg-sky-600 text-white'
                              : 'border-slate-600 bg-slate-700 text-slate-100 hover:bg-slate-600'
                          }`}
                        >
                          {gameFilterId === selectedGame.gameId
                            ? t.adminClearGameFilterBtn
                            : t.adminFilterByGameBtn}
                        </button>
                        <button
                          type="button"
                          onClick={() => onOpenScorecard(selectedGame.gameId)}
                          className="min-h-7 rounded-lg border border-sky-400/60 bg-sky-600/20 px-2.5 text-[10px] font-bold text-sky-200 hover:bg-sky-600/30"
                        >
                          {t.adminOpenScorecardBtn}
                        </button>
                      </div>
                    </div>
                  </div>
                )}
              </section>
            </div>
          </>
        )}
      </div>
    </main>
  );
}
