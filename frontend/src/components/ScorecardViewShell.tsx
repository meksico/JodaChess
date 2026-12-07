import { type FormEvent, useEffect, useMemo, useState } from 'react';
import {
  clearMove12Draft,
  loadMove12Draft,
  type Move12CheckInCapture,
} from '../domain/move12CheckIn';
import {
  computeOverallScore,
  findStrongestAndFocusDimensions,
  type ScorecardDimensionKey,
} from '../domain/scorecard5d';
import { isPersistedSelfReviewQualified } from '../domain/selfReview';
import type { ApiPort } from '../ports/apiPort';
import { ANCHORS } from '../shared/anchors';
import type { CopyDictionary } from '../shared/i18n';
import type { ScorecardTab } from '../shared/routes';
import type {
  DebriefNote,
  GameSummary,
  Lang,
  NewlyUnlockedBadge,
  PulseRating,
  SelfReviewPayload,
  ToastTone,
} from '../shared/types';
import { RadarChart5D } from './RadarChart5D';
import { SelfReviewPanel } from './SelfReviewPanel';

interface ScorecardViewShellProps {
  t: CopyDictionary;
  lang: Lang;
  gameId: string;
  tab?: ScorecardTab;
  api: ApiPort;
  debriefNotes?: readonly DebriefNote[];
  initialMove12Capture?: Move12CheckInCapture | null;
  onChangeTab?: (tab: ScorecardTab) => void;
  onToggleLang: () => void;
  onPlayAgain: () => void;
  onMissingGame: () => void;
  onPulseSaved: () => void;
  onPulseError?: () => void;
  onBadgesUnlocked?: (badges: readonly NewlyUnlockedBadge[]) => void;
  onRefreshGamification?: () => void;
  onNotify?: (message: string, tone?: ToastTone) => void;
}

export function ScorecardViewShell({
  t,
  lang,
  gameId,
  tab,
  api,
  debriefNotes = [],
  initialMove12Capture = null,
  onChangeTab,
  onToggleLang,
  onPlayAgain,
  onMissingGame,
  onPulseSaved,
  onPulseError,
  onBadgesUnlocked,
  onRefreshGamification,
  onNotify,
}: ScorecardViewShellProps) {
  const [summary, setSummary] = useState<GameSummary | null>(null);
  const [localTab, setLocalTab] = useState<ScorecardTab>(tab ?? 'radar');
  const [pulseRating, setPulseRating] = useState<PulseRating>('just_right');
  const [pulseNote, setPulseNote] = useState('');
  const [isSubmittingPulse, setIsSubmittingPulse] = useState(false);
  const [isSavingSelfReview, setIsSavingSelfReview] = useState(false);

  const activeTab: ScorecardTab = onChangeTab ? (tab ?? 'radar') : localTab;
  const effectiveMove12Capture = useMemo<Move12CheckInCapture | null>(
    () => initialMove12Capture ?? loadMove12Draft(gameId),
    [gameId, initialMove12Capture],
  );

  useEffect(() => {
    if (tab !== undefined) {
      setLocalTab(tab);
    }
  }, [tab]);

  useEffect(() => {
    let active = true;
    setSummary(null);
    void api.getGame(gameId).then((loaded) => {
      if (!active) {
        return;
      }
      if (!loaded) {
        onMissingGame();
        return;
      }
      setSummary(loaded);
    });
    return () => {
      active = false;
    };
  }, [api, gameId, onMissingGame]);

  const handleSelectTab = (nextTab: ScorecardTab) => {
    if (onChangeTab) {
      onChangeTab(nextTab);
    } else {
      setLocalTab(nextTab);
    }
  };

  const dims: Array<{ key: ScorecardDimensionKey; label: string; value: number }> = summary
    ? [
        { key: 'material', label: t.dimLabels.material, value: summary.scores5d.material },
        { key: 'tactics', label: t.dimLabels.tactics, value: summary.scores5d.tactics },
        {
          key: 'calculation',
          label: t.dimLabels.calculation,
          value: summary.scores5d.calculation,
        },
        { key: 'kingSafety', label: t.dimLabels.kingSafety, value: summary.scores5d.kingSafety },
        { key: 'tempo', label: t.dimLabels.tempo, value: summary.scores5d.tempo },
      ]
    : [];

  const overallScore = summary ? computeOverallScore(summary.scores5d) : null;
  const highlights = summary ? findStrongestAndFocusDimensions(summary.scores5d) : null;
  const selfReviewQualified = isPersistedSelfReviewQualified(summary?.selfReview);

  const scenarioBadge = summary
    ? summary.mode === 'etude' && summary.etudeId
      ? t.etudes[summary.etudeId].title
      : summary.mode === 'rapid_training'
        ? t.rapid.scorecardRapidBadge(summary.timeControl ?? '15+10', summary.level)
        : t.scorecardSparringBadge(summary.level)
    : null;

  const handleSaveSelfReview = async (payload: SelfReviewPayload): Promise<boolean> => {
    if (!summary || isSavingSelfReview) {
      return false;
    }
    setIsSavingSelfReview(true);
    try {
      const saved = await api.saveGame({
        gameId: summary.gameId,
        mode: summary.mode,
        moduleId: summary.moduleId ?? null,
        etudeId: summary.etudeId,
        level: summary.level,
        timeControl: summary.timeControl ?? null,
        result: summary.result ?? null,
        movesCount: summary.movesCount ?? 0,
        resignedAtMove: summary.resignedAtMove ?? null,
        minClockRemainingSec: summary.minClockRemainingSec ?? null,
        voidDisconnect: summary.voidDisconnect ?? false,
        pgn: summary.pgn ?? '',
        scores5d: summary.scores5d,
        selfReview: payload,
        highlightMove: summary.highlightMove,
        turningPoint: summary.turningPoint,
      });

      setSummary((prev) =>
        prev
          ? {
              ...prev,
              selfReview: payload,
              savedAt: saved.savedAt,
            }
          : prev,
      );
      clearMove12Draft(summary.gameId);

      if (saved.unlockedPhaseIds && saved.unlockedPhaseIds.includes('phase_5')) {
        if (saved.newlyUnlockedBadges && saved.newlyUnlockedBadges.length > 0) {
          onBadgesUnlocked?.(saved.newlyUnlockedBadges);
        } else {
          onRefreshGamification?.();
        }
        onNotify?.(t.toasts.phase5Unlocked, 'success');
      } else if (saved.newlyUnlockedBadges && saved.newlyUnlockedBadges.length > 0) {
        onBadgesUnlocked?.(saved.newlyUnlockedBadges);
      } else {
        onRefreshGamification?.();
        const serverQualified =
          saved.streakDelta?.selfReviewValid ?? isPersistedSelfReviewQualified(payload);
        if (serverQualified) {
          onNotify?.(t.toasts.selfReviewSavedQualified, 'success');
        } else if (!payload.completedBeforeEngine) {
          onNotify?.(t.toasts.selfReviewSavedAfterEngine, 'info');
        } else {
          onNotify?.(t.toasts.selfReviewSavedDraft, 'info');
        }
      }
      return true;
    } catch {
      onNotify?.(t.toasts.selfReviewSaveError, 'error');
      return false;
    } finally {
      setIsSavingSelfReview(false);
    }
  };

  const handleSubmitPulse = async (event: FormEvent<HTMLFormElement>) => {
    event.preventDefault();
    if (!summary || isSubmittingPulse) {
      return;
    }
    setIsSubmittingPulse(true);
    try {
      await api.submitFeedbackPulse({
        gameId: summary.gameId,
        rating: pulseRating,
        note: pulseNote.trim(),
      });
      onPulseSaved();
    } catch {
      onPulseError?.();
    } finally {
      setIsSubmittingPulse(false);
    }
  };

  return (
    <main
      id={ANCHORS.scorecardView}
      aria-label={t.scorecardAria}
      className="h-dvh w-full overflow-hidden bg-slate-900 p-2 sm:p-3"
    >
      <div className="mx-auto grid h-full min-h-0 max-w-5xl grid-cols-1 gap-2 min-[520px]:grid-cols-[1.32fr_0.68fr] sm:gap-3">
        <div className="flex min-h-0 min-w-0 flex-col gap-2 overflow-y-auto rounded-xl border border-slate-700/70 bg-slate-800 p-2.5 sm:p-3">
          <div className="flex flex-wrap items-center justify-between gap-1.5">
            <div className="flex min-w-0 flex-wrap items-center gap-1.5">
              <h1 className="m-0 text-xs font-bold text-slate-50 sm:text-sm">
                {t.scorecardTitle}
              </h1>
              {scenarioBadge && (
                <span className="rounded-md border border-slate-600 bg-slate-900/80 px-1.5 py-0.5 text-[10px] font-semibold text-slate-300">
                  {scenarioBadge}
                </span>
              )}
              {overallScore !== null && (
                <span
                  data-testid="scorecard-overall-badge"
                  className="rounded-md border border-sky-400/50 bg-sky-500/15 px-1.5 py-0.5 text-[10px] font-bold text-sky-200"
                >
                  {t.scorecardOverallLbl}: {overallScore}/100
                </span>
              )}
            </div>

            <div className="flex shrink-0 items-center gap-1.5">
              <button
                type="button"
                onClick={onToggleLang}
                aria-label={t.switchLangAria}
                className="min-h-7 rounded-lg border border-slate-600 bg-slate-700 px-2 text-[10px] font-bold text-slate-100 hover:bg-slate-600"
              >
                {lang.toUpperCase()}
              </button>
              <button
                type="button"
                onClick={onPlayAgain}
                className="min-h-7 shrink-0 rounded-lg border border-slate-600 bg-slate-700 px-2.5 text-[11px] font-bold text-slate-100 hover:bg-slate-600"
              >
                {t.playAgainBtn}
              </button>
            </div>
          </div>

          {/* View-scoped Scorecard Tablist (?tab=radar | ?tab=review) */}
          <div
            role="tablist"
            aria-label={t.selfReview.tablistAria}
            className="flex flex-wrap items-center gap-1.5 border-b border-slate-700/70 pb-1.5"
          >
            <button
              type="button"
              role="tab"
              aria-selected={activeTab === 'radar'}
              aria-controls={ANCHORS.scorecardViewRadar}
              onClick={() => handleSelectTab('radar')}
              className={`min-h-8 rounded-lg border px-2.5 text-[11px] font-bold ${
                activeTab === 'radar'
                  ? 'border-sky-400 bg-sky-600 text-white'
                  : 'border-slate-600 bg-slate-900/70 text-slate-300 hover:bg-slate-700'
              }`}
            >
              {t.selfReview.tabRadar}
            </button>
            <button
              type="button"
              role="tab"
              aria-selected={activeTab === 'review'}
              aria-controls={ANCHORS.scorecardViewSelfReview}
              onClick={() => handleSelectTab('review')}
              className={`flex min-h-8 items-center gap-1 rounded-lg border px-2.5 text-[11px] font-bold ${
                activeTab === 'review'
                  ? 'border-emerald-400 bg-emerald-600 text-white'
                  : 'border-slate-600 bg-slate-900/70 text-slate-300 hover:bg-slate-700'
              }`}
            >
              <span>{t.selfReview.tabReview}</span>
              {selfReviewQualified && (
                <span
                  aria-hidden="true"
                  className="rounded bg-emerald-400/25 px-1 text-[9px] font-extrabold text-emerald-100"
                >
                  ✓
                </span>
              )}
            </button>
          </div>

          {!summary ? (
            <div className="flex flex-1 items-center justify-center text-xs text-slate-400">
              {t.scorecardLoading}
            </div>
          ) : activeTab === 'review' ? (
            <SelfReviewPanel
              t={t}
              lang={lang}
              summary={summary}
              debriefNotes={debriefNotes}
              move12Capture={effectiveMove12Capture}
              isSaving={isSavingSelfReview}
              onSaveReview={handleSaveSelfReview}
              onOpenRadar={() => handleSelectTab('radar')}
              onNotify={onNotify}
            />
          ) : (
            <section
              id={ANCHORS.scorecardViewRadar}
              role="tabpanel"
              aria-label={t.scorecardTitle}
              className="flex min-w-0 flex-col gap-2"
            >
              <div className="grid grid-cols-[112px_1fr] items-center gap-2 sm:grid-cols-[132px_1fr] sm:gap-3">
                <RadarChart5D scores={summary.scores5d} t={t} />

                <div className="grid min-w-0 gap-1.5">
                  {dims.map((dim) => {
                    const isStrongest =
                      highlights !== null &&
                      highlights.strongestDimension === dim.key &&
                      highlights.strongestDimension !== highlights.focusDimension;
                    const isFocus =
                      highlights !== null &&
                      highlights.focusDimension === dim.key &&
                      highlights.strongestDimension !== highlights.focusDimension;
                    return (
                      <div key={dim.key} className="space-y-0.5 text-[11px]">
                        <div className="flex items-center justify-between gap-1 font-bold text-slate-200">
                          <span className="flex min-w-0 items-center gap-1 truncate">
                            <span className="truncate">{dim.label}</span>
                            {isStrongest && (
                              <span className="shrink-0 rounded bg-emerald-500/20 px-1 text-[9px] font-bold text-emerald-300">
                                {t.scorecardStrongestLbl}
                              </span>
                            )}
                            {isFocus && (
                              <span className="shrink-0 rounded bg-amber-500/20 px-1 text-[9px] font-bold text-amber-300">
                                {t.scorecardFocusLbl}
                              </span>
                            )}
                          </span>
                          <span className="shrink-0 tabular-nums">{dim.value}/100</span>
                        </div>
                        <div className="h-1.5 w-full overflow-hidden rounded-full bg-slate-950">
                          <div
                            className={`h-full rounded-full ${
                              isStrongest
                                ? 'bg-gradient-to-r from-emerald-400 to-teal-400'
                                : isFocus
                                  ? 'bg-gradient-to-r from-amber-400 to-sky-400'
                                  : 'bg-gradient-to-r from-sky-500 to-emerald-500'
                            }`}
                            style={{ width: `${dim.value}%` }}
                          />
                        </div>
                      </div>
                    );
                  })}
                </div>
              </div>

              <div className="grid grid-cols-2 gap-2 text-[11px]">
                <div
                  data-testid="scorecard-best-move"
                  className="min-w-0 rounded-lg border border-emerald-500/30 bg-emerald-500/10 p-2"
                >
                  <strong className="block text-emerald-300">{t.bestMoveLbl}</strong>
                  <div className="mt-0.5 break-words text-slate-100">{summary.highlightMove}</div>
                </div>
                <div
                  data-testid="scorecard-turning-point"
                  className="min-w-0 rounded-lg border border-amber-500/30 bg-amber-500/10 p-2"
                >
                  <strong className="block text-amber-300">{t.turningPtLbl}</strong>
                  <div className="mt-0.5 break-words text-slate-100">{summary.turningPoint}</div>
                </div>
              </div>

              {debriefNotes.length > 0 && (
                <div
                  data-testid="scorecard-debrief-recap"
                  className="rounded-lg border border-slate-700 bg-slate-950/70 p-2 text-[11px]"
                >
                  <strong className="block text-sky-300">{t.scorecardDebriefTitle}</strong>
                  <ul className="mt-1 space-y-0.5 pl-4 text-slate-200">
                    {debriefNotes.map((item) => (
                      <li key={item.id}>
                        <span className="font-bold text-slate-100">{item.moveSan}</span>:{' '}
                        {item.summary}
                      </li>
                    ))}
                  </ul>
                </div>
              )}

              <div className="flex flex-wrap items-center justify-between gap-1.5 rounded-lg border border-slate-700/80 bg-slate-900/70 px-2.5 py-1.5 text-[11px]">
                <span className="min-w-0 flex-1 text-slate-300">
                  {summary.selfReview
                    ? t.selfReview.savedSummaryMeta(
                        summary.selfReview.wordCount,
                        summary.selfReview.variationCount,
                      )
                    : t.selfReview.subtitle}
                </span>
                <button
                  type="button"
                  onClick={() => handleSelectTab('review')}
                  className="min-h-8 shrink-0 rounded-lg border border-emerald-500/50 bg-emerald-500/15 px-2.5 text-[11px] font-bold text-emerald-200 hover:bg-emerald-500/25"
                >
                  {summary.selfReview
                    ? t.selfReview.viewSavedReviewCtaBtn
                    : t.selfReview.openReviewCtaBtn}
                </button>
              </div>
            </section>
          )}
        </div>

        <section
          id={ANCHORS.scorecardViewPulse}
          aria-label={t.pulseTitle}
          className="flex min-h-0 min-w-0 flex-col gap-2 overflow-y-auto rounded-xl border border-slate-700/70 bg-slate-800 p-2.5 sm:p-3"
        >
          <h2 className="m-0 text-xs font-bold text-slate-50 sm:text-sm">{t.pulseTitle}</h2>
          <p className="m-0 text-[11px] text-slate-300">{t.pulseSub}</p>

          <form
            onSubmit={(event) => {
              void handleSubmitPulse(event);
            }}
            className="flex flex-1 flex-col gap-2"
          >
            <div role="group" aria-label={t.pulseTitle} className="grid grid-cols-3 gap-1.5">
              {(
                [
                  ['too_easy', t.pulseEasy],
                  ['just_right', t.pulseRight],
                  ['brain_fried', t.pulseHard],
                ] as const
              ).map(([key, label]) => (
                <button
                  key={key}
                  type="button"
                  aria-pressed={pulseRating === key}
                  onClick={() => setPulseRating(key)}
                  className={`min-h-10 rounded-xl border px-1.5 py-1.5 text-[10px] font-bold leading-tight sm:text-[11px] ${
                    pulseRating === key
                      ? 'border-sky-400 bg-sky-600 text-white'
                      : 'border-slate-600 bg-slate-700/70 text-slate-200 hover:bg-slate-700'
                  }`}
                >
                  {label}
                </button>
              ))}
            </div>

            <div className="flex flex-col gap-1">
              <label
                htmlFor={ANCHORS.scorecardViewPulseNote}
                className="text-[11px] font-semibold text-slate-300"
              >
                {t.pulseNoteLabel}
              </label>
              <input
                id={ANCHORS.scorecardViewPulseNote}
                type="text"
                maxLength={200}
                value={pulseNote}
                onChange={(event) => setPulseNote(event.target.value)}
                placeholder={t.pulseNotePlaceholder}
                className="min-h-9 w-full rounded-lg border border-slate-600 bg-slate-950 px-2.5 text-xs text-slate-100 placeholder:text-slate-500"
              />
            </div>

            <button
              type="submit"
              disabled={!summary || isSubmittingPulse}
              aria-busy={isSubmittingPulse}
              className="mt-auto min-h-10 rounded-xl border border-sky-400 bg-sky-600 px-3 text-xs font-bold text-white hover:bg-sky-500 disabled:opacity-60"
            >
              {isSubmittingPulse ? t.submittingPulseBtn : t.submitPulseBtn}
            </button>
          </form>
        </section>
      </div>
    </main>
  );
}
