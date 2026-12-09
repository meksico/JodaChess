import { useCallback, useEffect, useId, useState } from 'react';
import {
  isPersistedSelfReviewQualified,
  PRESET_TURNING_POINT_KEYS,
  SILMAN_IMBALANCE_KEYS,
  type PresetTurningPointKey,
  type SilmanImbalanceKey,
} from '../domain/selfReview';
import type { ApiPort } from '../ports/apiPort';
import { ANCHORS } from '../shared/anchors';
import type { CopyDictionary } from '../shared/i18n';
import { DIARY_MODE_FILTERS, type DiaryModeFilter, type ScorecardTab } from '../shared/routes';
import type {
  AnnotatedDiaryResponse,
  GameResult,
  GameSummary,
  GamificationSummaryResponse,
  Lang,
} from '../shared/types';
import { FatigueBanner } from './FatigueBanner';

export interface AnnotatedDiaryViewProps {
  t: CopyDictionary;
  lang: Lang;
  mode: DiaryModeFilter;
  imbalance?: SilmanImbalanceKey;
  qualifiedOnly?: boolean;
  api: ApiPort;
  gamificationSummary?: GamificationSummaryResponse | null;
  settingsOpen?: boolean;
  onChangeFilters: (next: {
    mode: DiaryModeFilter;
    imbalance?: SilmanImbalanceKey;
    qualifiedOnly?: boolean;
  }) => void;
  onOpenScorecard: (gameId: string, tab?: ScorecardTab) => void;
  onStartRapidMove12: () => void;
  onOpenBadges: () => void;
  onOpenSettings: () => void;
  onToggleLang: () => void;
  onBackToBoard: () => void;
}

const DIARY_PAGE_LIMIT = 10;
const NOTES_PREVIEW_CHARS = 180;

const RESULT_BADGE_CLASSES: Record<GameResult, string> = {
  win: 'border-emerald-400/70 bg-emerald-500/20 text-emerald-200',
  draw: 'border-amber-400/70 bg-amber-500/20 text-amber-200',
  loss: 'border-rose-400/70 bg-rose-500/20 text-rose-200',
};

function isSilmanImbalanceKey(value: string): value is SilmanImbalanceKey {
  return (SILMAN_IMBALANCE_KEYS as readonly string[]).includes(value);
}

function isPresetTurningPointKey(value: string): value is PresetTurningPointKey {
  return (PRESET_TURNING_POINT_KEYS as readonly string[]).includes(value);
}

function formatSavedDate(raw?: string): string {
  if (!raw) {
    return '—';
  }
  return raw.slice(0, 10);
}

export function AnnotatedDiaryView({
  t,
  lang,
  mode,
  imbalance,
  qualifiedOnly = false,
  api,
  gamificationSummary = null,
  settingsOpen = false,
  onChangeFilters,
  onOpenScorecard,
  onStartRapidMove12,
  onOpenBadges,
  onOpenSettings,
  onToggleLang,
  onBackToBoard,
}: AnnotatedDiaryViewProps) {
  const imbalanceSelectId = useId();
  const [diaryData, setDiaryData] = useState<AnnotatedDiaryResponse | null>(null);
  const [items, setItems] = useState<GameSummary[]>([]);
  const [loading, setLoading] = useState<boolean>(true);
  const [loadingMore, setLoadingMore] = useState<boolean>(false);
  const [loadError, setLoadError] = useState<boolean>(false);
  const [expandedNotesById, setExpandedNotesById] = useState<Record<string, boolean>>({});
  const [reloadTick, setReloadTick] = useState<number>(0);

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

  useEffect(() => {
    let active = true;
    setLoading(true);
    setLoadError(false);

    const loader = api.getAnnotatedDiary
      ? api.getAnnotatedDiary({
          limit: DIARY_PAGE_LIMIT,
          mode,
          imbalance: imbalance ?? null,
          qualifiedOnly,
        })
      : Promise.resolve<AnnotatedDiaryResponse>({
          items: [],
          total: 0,
          qualifiedCount: 0,
          move12Count: 0,
          limit: DIARY_PAGE_LIMIT,
          nextCursor: null,
          hasMore: false,
        });

    void loader
      .then((res) => {
        if (!active) {
          return;
        }
        setDiaryData(res);
        setItems(res.items);
      })
      .catch(() => {
        if (active) {
          setLoadError(true);
        }
      })
      .finally(() => {
        if (active) {
          setLoading(false);
        }
      });

    return () => {
      active = false;
    };
  }, [api, imbalance, mode, qualifiedOnly, reloadTick]);

  const handleLoadMore = useCallback(async () => {
    if (!api.getAnnotatedDiary || !diaryData?.nextCursor || loadingMore) {
      return;
    }
    setLoadingMore(true);
    try {
      const nextPage = await api.getAnnotatedDiary({
        limit: DIARY_PAGE_LIMIT,
        cursor: diaryData.nextCursor,
        mode,
        imbalance: imbalance ?? null,
        qualifiedOnly,
      });
      setDiaryData(nextPage);
      setItems((prev) => {
        const seen = new Set(prev.map((g) => g.gameId));
        const merged = [...prev];
        for (const item of nextPage.items) {
          if (!seen.has(item.gameId)) {
            merged.push(item);
          }
        }
        return merged;
      });
    } catch {
      setLoadError(true);
    } finally {
      setLoadingMore(false);
    }
  }, [api, diaryData?.nextCursor, imbalance, loadingMore, mode, qualifiedOnly]);

  const d = t.diary;
  const srCopy = t.selfReview;
  const hasActiveFilter = mode !== 'all' || Boolean(imbalance) || qualifiedOnly;
  const totalMatches = diaryData?.total ?? items.length;
  const qualifiedCount = diaryData?.qualifiedCount ?? 0;
  const move12Count = diaryData?.move12Count ?? 0;

  return (
    <main
      id={ANCHORS.annotatedDiary}
      aria-label={d.viewAria}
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
            📓
          </span>
          <h1 className="m-0 truncate text-xs font-extrabold text-slate-50 sm:text-sm">
            {d.title}
          </h1>
          {diaryData && (
            <span className="hidden shrink-0 rounded-full border border-sky-400/50 bg-sky-500/15 px-2 py-0.5 text-[10px] font-bold text-sky-200 sm:inline-block">
              {d.subtitle(diaryData.total)}
            </span>
          )}
        </div>

        <div className="flex shrink-0 items-center gap-1.5">
          <button
            type="button"
            onClick={onOpenBadges}
            className="min-h-[26px] rounded-md border border-amber-500/50 bg-amber-500/15 px-2 text-[10px] font-bold text-amber-100 hover:bg-amber-500/25"
          >
            🏅 {d.openBadgesBtn}
          </button>
          <button
            type="button"
            onClick={onOpenSettings}
            className="hidden min-h-[26px] rounded-md border border-slate-600 bg-slate-800 px-2 text-[10px] font-bold text-slate-100 hover:bg-slate-700 sm:inline-flex sm:items-center"
          >
            ⚙️ {t.gamification.openSettingsBtn}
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

      <FatigueBanner t={t} summary={gamificationSummary} onOpenSettings={onOpenSettings} />

      <section
        id={ANCHORS.annotatedDiarySummary}
        aria-label={d.summaryAria}
        className="flex shrink-0 flex-wrap items-center justify-between gap-1.5 border-b border-slate-800 bg-slate-900/75 px-2.5 py-1.5 text-[10px]"
      >
        <div className="flex min-w-0 flex-wrap items-center gap-1.5">
          <span className="inline-flex items-center gap-1 rounded-full border border-emerald-500/40 bg-emerald-500/10 px-2 py-0.5 font-bold text-emerald-200">
            <span aria-hidden="true">✓</span>
            {d.kpiQualifiedLabel}: {d.kpiQualifiedProgress(qualifiedCount, 10)}
          </span>
          <span className="inline-flex items-center gap-1 rounded-full border border-indigo-400/40 bg-indigo-500/15 px-2 py-0.5 font-bold text-indigo-200">
            <span aria-hidden="true">🧭</span>
            {d.kpiMove12Label}: {d.kpiMove12Progress(move12Count, 10)}
          </span>
          <span className="inline-flex items-center gap-1 rounded-full border border-slate-700 bg-slate-800 px-2 py-0.5 font-semibold text-slate-300">
            {d.kpiTotalLabel}: {totalMatches}
          </span>
        </div>

        <button
          type="button"
          onClick={onStartRapidMove12}
          className="min-h-[26px] shrink-0 rounded-md border border-sky-400/70 bg-sky-600 px-2.5 text-[10px] font-bold text-white hover:bg-sky-500"
        >
          ⏱️ {d.startRapidCta}
        </button>
      </section>

      <section
        id={ANCHORS.annotatedDiaryFilters}
        aria-label={d.filtersAria}
        className="flex shrink-0 flex-col gap-1.5 border-b border-slate-800 bg-slate-900/40 px-2.5 py-1.5"
      >
        <div className="flex flex-wrap items-center justify-between gap-1.5">
          <div
            role="group"
            aria-label={d.modeFilterAria}
            className="flex flex-wrap items-center gap-1"
          >
            {DIARY_MODE_FILTERS.map((item) => {
              const active = mode === item;
              return (
                <button
                  key={item}
                  type="button"
                  aria-pressed={active}
                  onClick={() =>
                    onChangeFilters({
                      mode: item,
                      imbalance,
                      qualifiedOnly,
                    })
                  }
                  className={`min-h-[26px] rounded-full border px-2 py-0.5 text-[10px] font-bold transition-colors ${
                    active
                      ? 'border-sky-400 bg-sky-500/25 text-sky-100'
                      : 'border-slate-700 bg-slate-800 text-slate-300 hover:bg-slate-700'
                  }`}
                >
                  {d.modeLabels[item]}
                </button>
              );
            })}
            <button
              type="button"
              aria-pressed={qualifiedOnly}
              onClick={() =>
                onChangeFilters({
                  mode,
                  imbalance,
                  qualifiedOnly: !qualifiedOnly,
                })
              }
              className={`min-h-[26px] rounded-full border px-2 py-0.5 text-[10px] font-bold transition-colors ${
                qualifiedOnly
                  ? 'border-emerald-400 bg-emerald-500/25 text-emerald-100'
                  : 'border-slate-700 bg-slate-800 text-slate-300 hover:bg-slate-700'
              }`}
            >
              {d.qualifiedOnlyBtn}
            </button>
          </div>

          <div className="flex min-w-0 flex-wrap items-center gap-1.5">
            <label
              htmlFor={imbalanceSelectId}
              className="text-[10px] font-semibold text-slate-300"
            >
              {d.imbalanceFilterLabel}
            </label>
            <select
              id={imbalanceSelectId}
              value={imbalance ?? ''}
              onChange={(event) => {
                const raw = event.target.value;
                onChangeFilters({
                  mode,
                  imbalance: isSilmanImbalanceKey(raw) ? raw : undefined,
                  qualifiedOnly,
                });
              }}
              className="min-h-[26px] max-w-[180px] rounded-md border border-slate-700 bg-slate-800 px-2 text-[10px] font-semibold text-slate-100"
            >
              <option value="">{d.imbalanceAllOption}</option>
              {SILMAN_IMBALANCE_KEYS.map((key) => (
                <option key={key} value={key}>
                  {srCopy.imbalanceLabels[key]}
                </option>
              ))}
            </select>
          </div>
        </div>

        <div className="flex flex-wrap items-center justify-between gap-2 text-[10px] text-slate-400">
          <span>{d.matchesCount(items.length, totalMatches)}</span>
          {hasActiveFilter && (
            <button
              type="button"
              onClick={() => onChangeFilters({ mode: 'all' })}
              className="rounded border border-slate-600 bg-slate-800 px-2 py-0.5 text-[10px] font-bold text-slate-200 hover:bg-slate-700"
            >
              {d.resetFiltersBtn}
            </button>
          )}
        </div>
      </section>

      <section
        id={ANCHORS.annotatedDiaryList}
        aria-label={d.listAria}
        className="min-h-0 flex-1 overflow-y-auto px-2.5 py-2"
      >
        {loading ? (
          <div
            role="status"
            aria-busy="true"
            className="flex h-full items-center justify-center text-xs font-semibold text-slate-300"
          >
            {d.loading}
          </div>
        ) : loadError && items.length === 0 ? (
          <div className="flex h-full flex-col items-center justify-center gap-2 text-center">
            <p className="m-0 text-xs font-semibold text-rose-300">{d.loadError}</p>
            <button
              type="button"
              onClick={() => setReloadTick((prev) => prev + 1)}
              className="min-h-[32px] rounded-lg border border-sky-400 bg-sky-600 px-3 text-xs font-bold text-white hover:bg-sky-500"
            >
              {d.retryBtn}
            </button>
          </div>
        ) : items.length === 0 ? (
          <div className="flex flex-col items-center justify-center gap-2 rounded-xl border border-slate-800 bg-slate-900/70 p-4 text-center">
            <p className="m-0 text-xs font-extrabold text-slate-100">
              {hasActiveFilter ? d.emptyFilteredTitle : d.emptyTitle}
            </p>
            {!hasActiveFilter && (
              <p className="m-0 max-w-md text-[11px] leading-relaxed text-slate-300">
                {d.emptyDesc}
              </p>
            )}
            <div className="flex flex-wrap items-center justify-center gap-2">
              {hasActiveFilter && (
                <button
                  type="button"
                  onClick={() => onChangeFilters({ mode: 'all' })}
                  className="min-h-[30px] rounded-lg border border-slate-600 bg-slate-800 px-3 text-xs font-bold text-slate-100 hover:bg-slate-700"
                >
                  {d.resetFiltersBtn}
                </button>
              )}
              <button
                type="button"
                onClick={onStartRapidMove12}
                className="min-h-[30px] rounded-lg border border-sky-400 bg-sky-600 px-3 text-xs font-bold text-white hover:bg-sky-500"
              >
                ⏱️ {d.startRapidCta}
              </button>
            </div>
          </div>
        ) : (
          <>
            <div className="grid grid-cols-1 gap-2 sm:grid-cols-2 lg:grid-cols-3">
              {items.map((game) => {
                const review = game.selfReview;
                const qualified = isPersistedSelfReviewQualified(review);
                const notes = review?.unassistedNotes?.trim() ?? '';
                const isLongNotes = notes.length > NOTES_PREVIEW_CHARS;
                const isExpanded = Boolean(expandedNotesById[game.gameId]);
                const displayedNotes =
                  isLongNotes && !isExpanded
                    ? `${notes.slice(0, NOTES_PREVIEW_CHARS).trimEnd()}…`
                    : notes;
                const move12Tags = review?.move12Imbalances ?? [];
                const turningPoints = review?.turningPoints ?? [];
                const scores = game.scores5d;
                const overall5d = Math.round(
                  (scores.material +
                    scores.tactics +
                    scores.calculation +
                    scores.kingSafety +
                    scores.tempo) /
                    5,
                );

                return (
                  <article
                    key={game.gameId}
                    data-game-id={game.gameId}
                    data-qualified={qualified ? 'true' : 'false'}
                    className={`flex min-w-0 flex-col justify-between gap-2 rounded-xl border p-2.5 ${
                      qualified
                        ? 'border-emerald-500/50 bg-slate-900/90'
                        : 'border-slate-800 bg-slate-900/75'
                    }`}
                  >
                    <div className="flex min-w-0 flex-col gap-1.5">
                      <div className="flex flex-wrap items-center justify-between gap-1">
                        <div className="flex min-w-0 flex-wrap items-center gap-1">
                          {game.result && (
                            <span
                              className={`rounded-full border px-1.5 py-0.5 text-[9px] font-extrabold ${RESULT_BADGE_CLASSES[game.result]}`}
                            >
                              {d.resultLabels[game.result]}
                            </span>
                          )}
                          <span className="rounded-full border border-slate-700 bg-slate-800 px-1.5 py-0.5 text-[9px] font-bold text-slate-200">
                            {game.mode === 'rapid_training'
                              ? `${d.modeLabels.rapid_training}${game.timeControl ? ` · ${game.timeControl}` : ''}`
                              : d.modeLabels.sparring}
                          </span>
                          <span className="text-[9px] font-semibold text-slate-400">
                            Lv{game.level}
                            {game.movesCount ? ` · ${d.movesCountLabel(game.movesCount)}` : ''}
                          </span>
                        </div>
                        <span className="shrink-0 font-mono text-[9px] text-slate-400">
                          {formatSavedDate(game.savedAt)}
                        </span>
                      </div>

                      <div className="flex flex-wrap items-center gap-1 text-[9px]">
                        <span
                          className={`rounded-full border px-1.5 py-0.5 font-bold ${
                            qualified
                              ? 'border-emerald-400/60 bg-emerald-500/15 text-emerald-200'
                              : 'border-amber-500/50 bg-amber-500/15 text-amber-200'
                          }`}
                        >
                          {qualified ? `✓ ${d.qualifiedBadge}` : d.earlyRevealBadge}
                        </span>
                        {review && (
                          <span className="rounded-full border border-slate-700 bg-slate-800 px-1.5 py-0.5 font-mono text-slate-300">
                            {d.wordCountLabel(review.wordCount)} ·{' '}
                            {d.variationCountLabel(review.variationCount)}
                          </span>
                        )}
                        <span className="rounded-full border border-sky-500/40 bg-sky-500/10 px-1.5 py-0.5 font-mono font-bold text-sky-200">
                          5D {overall5d}
                        </span>
                      </div>

                      {move12Tags.length > 0 && (
                        <div className="flex flex-col gap-0.5">
                          <span className="text-[9px] font-bold tracking-wide text-indigo-300 uppercase">
                            {d.move12SectionLabel}
                          </span>
                          <div className="flex flex-wrap gap-1">
                            {move12Tags.map((tag) => {
                              const clean = tag.trim().toLowerCase();
                              const label = isSilmanImbalanceKey(clean)
                                ? srCopy.imbalanceLabels[clean]
                                : tag;
                              return (
                                <span
                                  key={tag}
                                  className="rounded-md border border-indigo-400/50 bg-indigo-500/15 px-1.5 py-0.5 text-[9px] font-bold text-indigo-100"
                                >
                                  {label}
                                </span>
                              );
                            })}
                          </div>
                        </div>
                      )}

                      {(turningPoints.length > 0 || game.turningPoint) && (
                        <div className="flex flex-col gap-0.5">
                          <span className="text-[9px] font-bold tracking-wide text-amber-300 uppercase">
                            {d.turningPointsSectionLabel}
                          </span>
                          <div className="flex flex-wrap gap-1">
                            {turningPoints.map((tp) => {
                              const label = isPresetTurningPointKey(tp)
                                ? srCopy.presetTurningPoints[tp]
                                : tp;
                              return (
                                <span
                                  key={tp}
                                  className="rounded-md border border-amber-400/40 bg-amber-500/10 px-1.5 py-0.5 text-[9px] font-semibold text-amber-100"
                                >
                                  {label}
                                </span>
                              );
                            })}
                            {game.turningPoint && !turningPoints.includes(game.turningPoint) && (
                              <span className="rounded-md border border-slate-700 bg-slate-800 px-1.5 py-0.5 text-[9px] font-semibold text-slate-200">
                                {game.turningPoint}
                              </span>
                            )}
                          </div>
                        </div>
                      )}

                      {notes && (
                        <div className="flex flex-col gap-0.5">
                          <span className="text-[9px] font-bold tracking-wide text-slate-400 uppercase">
                            {d.notesSectionLabel}
                          </span>
                          <p className="m-0 break-words text-[11px] leading-snug text-slate-200">
                            {displayedNotes}
                          </p>
                          {isLongNotes && (
                            <button
                              type="button"
                              onClick={() =>
                                setExpandedNotesById((prev) => ({
                                  ...prev,
                                  [game.gameId]: !prev[game.gameId],
                                }))
                              }
                              className="self-start text-[10px] font-bold text-sky-300 underline hover:text-sky-200"
                            >
                              {isExpanded ? d.collapseNotesBtn : d.expandNotesBtn}
                            </button>
                          )}
                        </div>
                      )}

                      {game.highlightMove && (
                        <div className="truncate text-[10px] text-slate-400">
                          <span className="font-bold text-slate-300">{d.highlightMoveLabel}:</span>{' '}
                          {game.highlightMove}
                        </div>
                      )}
                    </div>

                    <div className="flex flex-wrap items-center justify-between gap-1.5 border-t border-slate-800 pt-2">
                      <div className="flex flex-wrap items-center gap-1 font-mono text-[9px] text-slate-400">
                        <span>M:{scores.material}</span>
                        <span>T:{scores.tactics}</span>
                        <span>C:{scores.calculation}</span>
                        <span>K:{scores.kingSafety}</span>
                        <span>Tp:{scores.tempo}</span>
                      </div>
                      <div className="flex shrink-0 items-center gap-1">
                        <button
                          type="button"
                          onClick={() => onOpenScorecard(game.gameId, 'review')}
                          className="min-h-[26px] rounded-md border border-slate-600 bg-slate-800 px-2 text-[10px] font-bold text-slate-100 hover:bg-slate-700"
                        >
                          {d.editReviewBtn}
                        </button>
                        <button
                          type="button"
                          onClick={() => onOpenScorecard(game.gameId, 'radar')}
                          className="min-h-[26px] rounded-md border border-sky-400/70 bg-sky-500/20 px-2 text-[10px] font-bold text-sky-100 hover:bg-sky-500/30"
                        >
                          📊 {d.openScorecardBtn}
                        </button>
                      </div>
                    </div>
                  </article>
                );
              })}
            </div>

            {diaryData?.hasMore && diaryData.nextCursor && (
              <div
                id={ANCHORS.annotatedDiaryPagination}
                aria-label={d.paginationAria}
                className="mt-3 flex justify-center pb-2"
              >
                <button
                  type="button"
                  disabled={loadingMore}
                  onClick={() => void handleLoadMore()}
                  className="min-h-[32px] rounded-lg border border-sky-400/70 bg-sky-600 px-4 text-xs font-bold text-white hover:bg-sky-500 disabled:opacity-60"
                >
                  {loadingMore ? d.loadingMoreBtn : d.loadMoreBtn}
                </button>
              </div>
            )}
          </>
        )}
      </section>
    </main>
  );
}
