import { type FormEvent, useEffect, useState } from 'react';
import {
  formatMove12PlanForNotes,
  normalizeMove12ImbalanceKey,
  normalizeMove12ImbalanceList,
  type Move12CheckInCapture,
} from '../domain/move12CheckIn';
import {
  buildSelfReviewPayload,
  evaluateLocalSelfReview,
  isPersistedSelfReviewQualified,
  parseVariationLines,
  PRESET_TURNING_POINT_KEYS,
  SELF_REVIEW_MIN_VARIATIONS,
  SELF_REVIEW_MIN_WORDS,
  SILMAN_IMBALANCE_KEYS,
  type SilmanImbalanceKey,
} from '../domain/selfReview';
import { ANCHORS } from '../shared/anchors';
import type { CopyDictionary } from '../shared/i18n';
import type {
  DebriefNote,
  GameSummary,
  Lang,
  SelfReviewPayload,
  ToastTone,
} from '../shared/types';

interface SelfReviewPanelProps {
  t: CopyDictionary;
  lang?: Lang;
  summary: GameSummary;
  debriefNotes: readonly DebriefNote[];
  move12Capture?: Move12CheckInCapture | null;
  isSaving: boolean;
  onSaveReview: (payload: SelfReviewPayload) => Promise<boolean>;
  onOpenRadar: () => void;
  onNotify?: (message: string, tone?: ToastTone) => void;
}

export function SelfReviewPanel({
  t,
  lang = 'en',
  summary,
  debriefNotes,
  move12Capture = null,
  isSaving,
  onSaveReview,
  onOpenRadar,
  onNotify,
}: SelfReviewPanelProps) {
  const persistedReview = summary.selfReview ?? null;

  const [notes, setNotes] = useState<string>(() => {
    if (persistedReview) {
      return persistedReview.unassistedNotes;
    }
    return move12Capture ? formatMove12PlanForNotes(move12Capture, lang) : '';
  });
  const [variationsText, setVariationsText] = useState<string>('');
  const [turningPoints, setTurningPoints] = useState<string[]>(
    persistedReview?.turningPoints ?? [],
  );
  const [turningPointInput, setTurningPointInput] = useState<string>('');
  const [move12Imbalances, setMove12Imbalances] = useState<string[]>(() => {
    if (persistedReview) {
      return normalizeMove12ImbalanceList(persistedReview.move12Imbalances);
    }
    return move12Capture ? normalizeMove12ImbalanceList(move12Capture.imbalances) : [];
  });
  const [engineRevealed, setEngineRevealed] = useState<boolean>(persistedReview !== null);
  const [revealedBeforeSave, setRevealedBeforeSave] = useState<boolean>(
    persistedReview !== null && !persistedReview.completedBeforeEngine,
  );
  const [isEditing, setIsEditing] = useState<boolean>(persistedReview === null);

  useEffect(() => {
    const nextReview = summary.selfReview ?? null;
    if (nextReview) {
      setNotes(nextReview.unassistedNotes);
      setVariationsText('');
      setTurningPoints(nextReview.turningPoints);
      setTurningPointInput('');
      setMove12Imbalances(normalizeMove12ImbalanceList(nextReview.move12Imbalances));
      setEngineRevealed(true);
      setRevealedBeforeSave(!nextReview.completedBeforeEngine);
      setIsEditing(false);
      return;
    }
    setNotes(move12Capture ? formatMove12PlanForNotes(move12Capture, lang) : '');
    setVariationsText('');
    setTurningPoints([]);
    setTurningPointInput('');
    setMove12Imbalances(
      move12Capture ? normalizeMove12ImbalanceList(move12Capture.imbalances) : [],
    );
    setEngineRevealed(false);
    setRevealedBeforeSave(false);
    setIsEditing(true);
  }, [lang, move12Capture, summary.gameId, summary.selfReview]);

  const variationLines = parseVariationLines(variationsText);
  const effectiveVariationCount =
    variationLines.length > 0
      ? variationLines.length
      : isEditing && persistedReview && variationsText.trim().length === 0
        ? persistedReview.variationCount
        : 0;

  const completedBeforeEngineFlag =
    persistedReview !== null
      ? persistedReview.completedBeforeEngine
      : !revealedBeforeSave;

  const liveEval = evaluateLocalSelfReview({
    notes,
    variationCount: effectiveVariationCount,
    completedBeforeEngine: completedBeforeEngineFlag,
  });

  const persistedQualified = isPersistedSelfReviewQualified(persistedReview);
  const hasAnyContent =
    notes.trim().length > 0 ||
    effectiveVariationCount > 0 ||
    turningPoints.length > 0 ||
    move12Imbalances.length > 0;

  const handleAddTurningPoint = (rawTag?: string) => {
    const tag = (rawTag ?? turningPointInput).trim();
    if (!tag) {
      return;
    }
    setTurningPoints((prev) => (prev.includes(tag) ? prev : [...prev, tag]));
    if (rawTag === undefined) {
      setTurningPointInput('');
    }
  };

  const handleToggleTurningPoint = (tag: string) => {
    setTurningPoints((prev) =>
      prev.includes(tag) ? prev.filter((item) => item !== tag) : [...prev, tag],
    );
  };

  const handleToggleImbalance = (key: SilmanImbalanceKey) => {
    setMove12Imbalances((prev) =>
      prev.includes(key) ? prev.filter((item) => item !== key) : [...prev, key],
    );
  };

  const handleRevealEngineBeforeSave = () => {
    setEngineRevealed(true);
    if (!persistedReview) {
      setRevealedBeforeSave(true);
      onNotify?.(t.toasts.engineDebriefUnlockedEarly, 'warning');
    }
  };

  const handleSubmit = async (event: FormEvent<HTMLFormElement>) => {
    event.preventDefault();
    if (isSaving || !hasAnyContent) {
      return;
    }
    const payload = buildSelfReviewPayload({
      notes,
      variationLines,
      turningPoints,
      move12Imbalances,
      completedBeforeEngine: completedBeforeEngineFlag,
      preservedVariationCount:
        persistedReview && variationsText.trim().length === 0
          ? persistedReview.variationCount
          : 0,
    });
    const ok = await onSaveReview(payload);
    if (ok) {
      setEngineRevealed(true);
      setIsEditing(false);
    }
  };

  return (
    <div
      id={ANCHORS.scorecardViewSelfReview}
      role="tabpanel"
      aria-label={t.selfReview.panelAria}
      data-engine-locked={String(!engineRevealed)}
      className="flex min-w-0 flex-col gap-2"
    >
      {/* Status & Unassisted Discipline Lock Banner */}
      <div
        data-testid="self-review-lock-banner"
        className={`flex flex-wrap items-center justify-between gap-1.5 rounded-lg border px-2.5 py-1.5 text-[11px] ${
          persistedReview
            ? persistedQualified
              ? 'border-emerald-500/40 bg-emerald-500/10 text-emerald-200'
              : 'border-amber-500/40 bg-amber-500/10 text-amber-200'
            : completedBeforeEngineFlag
              ? 'border-sky-400/40 bg-sky-500/10 text-sky-100'
              : 'border-amber-500/40 bg-amber-500/10 text-amber-200'
        }`}
      >
        <div className="min-w-0 flex-1">
          <div className="flex flex-wrap items-center gap-1.5 font-bold">
            <span>
              {persistedReview
                ? persistedQualified
                  ? t.selfReview.savedVerifiedBadge
                  : persistedReview.completedBeforeEngine
                    ? t.selfReview.savedDraftBadge
                    : t.selfReview.savedAfterEngineBadge
                : completedBeforeEngineFlag
                  ? t.selfReview.lockActiveBadge
                  : t.selfReview.lockBypassedBadge}
            </span>
          </div>
          <p className="m-0 mt-0.5 text-[10px] leading-snug opacity-90">
            {persistedReview
              ? t.selfReview.savedSummaryMeta(
                  persistedReview.wordCount,
                  persistedReview.variationCount,
                )
              : completedBeforeEngineFlag
                ? t.selfReview.lockActiveHint
                : t.selfReview.lockBypassedHint}
          </p>
        </div>

        {persistedReview && !isEditing && (
          <button
            type="button"
            onClick={() => setIsEditing(true)}
            className="min-h-8 shrink-0 rounded-lg border border-slate-600 bg-slate-800 px-2.5 text-[11px] font-bold text-slate-100 hover:bg-slate-700"
          >
            {t.selfReview.editBtn}
          </button>
        )}
      </div>

      {/* Linked IM-4.4.5 Move-12 Check-In Pre-Population Banner */}
      {move12Capture && (
        <div
          data-testid="self-review-move12-linked-banner"
          className="flex min-w-0 flex-col gap-1 rounded-lg border border-amber-400/50 bg-amber-500/10 px-2.5 py-1.5 text-[11px] text-amber-100"
        >
          <div className="flex flex-wrap items-center justify-between gap-1 font-bold">
            <span>🧭 {t.move12.loggedBannerTitle(move12Capture.capturedAtMove)}</span>
            <div className="flex flex-wrap items-center gap-1">
              {move12Capture.imbalances.map((key) => (
                <span
                  key={key}
                  className="rounded border border-sky-400/50 bg-sky-500/20 px-1.5 py-0.5 text-[10px] font-bold text-sky-100"
                >
                  {t.selfReview.imbalanceLabels[key]}
                </span>
              ))}
            </div>
          </div>
          {move12Capture.plan.trim().length > 0 && (
            <p className="m-0 break-words text-[10px] text-amber-100/90">
              <strong>{t.move12.loggedBannerPlanPrefix}</strong> {move12Capture.plan}
            </p>
          )}
        </div>
      )}

      {/* Persisted Self-Review Readout OR Active Form */}
      {persistedReview && !isEditing ? (
        <div
          data-testid="self-review-saved-card"
          className="flex min-w-0 flex-col gap-2 rounded-lg border border-slate-700 bg-slate-950/60 p-2.5 text-[11px]"
        >
          <p className="m-0 whitespace-pre-wrap break-words text-slate-100">
            {persistedReview.unassistedNotes.trim()
              ? persistedReview.unassistedNotes
              : t.selfReview.savedNotesEmpty}
          </p>

          {persistedReview.turningPoints.length > 0 && (
            <div className="flex flex-wrap items-center gap-1">
              {persistedReview.turningPoints.map((tag) => (
                <span
                  key={tag}
                  className="rounded-md border border-amber-500/40 bg-amber-500/15 px-1.5 py-0.5 text-[10px] font-semibold text-amber-200"
                >
                  {tag}
                </span>
              ))}
            </div>
          )}

          {persistedReview.move12Imbalances.length > 0 && (
            <div className="flex flex-wrap items-center gap-1">
              {persistedReview.move12Imbalances.map((item) => {
                const normalized = normalizeMove12ImbalanceKey(item);
                const label = normalized
                  ? t.selfReview.imbalanceLabels[normalized]
                  : item;
                return (
                  <span
                    key={item}
                    className="rounded-md border border-sky-400/40 bg-sky-500/15 px-1.5 py-0.5 text-[10px] font-semibold text-sky-200"
                  >
                    {label}
                  </span>
                );
              })}
            </div>
          )}
        </div>
      ) : (
        <form
          onSubmit={(event) => {
            void handleSubmit(event);
          }}
          className="flex min-w-0 flex-col gap-2"
        >
          {/* Live STRK-08 Counters Bar */}
          <div className="flex flex-wrap items-center gap-1.5 text-[10px] font-bold">
            <span
              data-testid="self-review-word-counter"
              className={`rounded-md border px-2 py-0.5 tabular-nums ${
                liveEval.meetsWordThreshold
                  ? 'border-emerald-400/50 bg-emerald-500/20 text-emerald-200'
                  : 'border-slate-600 bg-slate-900 text-slate-300'
              }`}
            >
              {t.selfReview.wordCounter(liveEval.wordCount, SELF_REVIEW_MIN_WORDS)}
            </span>
            <span
              data-testid="self-review-variation-counter"
              className={`rounded-md border px-2 py-0.5 tabular-nums ${
                liveEval.meetsVariationThreshold
                  ? 'border-emerald-400/50 bg-emerald-500/20 text-emerald-200'
                  : 'border-slate-600 bg-slate-900 text-slate-300'
              }`}
            >
              {t.selfReview.variationCounter(
                liveEval.variationCount,
                SELF_REVIEW_MIN_VARIATIONS,
              )}
            </span>
            <span
              data-testid="self-review-strk08-status"
              className={`rounded-md border px-2 py-0.5 ${
                liveEval.qualified
                  ? 'border-emerald-400/60 bg-emerald-500/20 text-emerald-200'
                  : 'border-slate-700 bg-slate-900/80 text-slate-400'
              }`}
            >
              {liveEval.qualified ? t.selfReview.strk08ReadyPill : t.selfReview.strk08NeededPill}
            </span>
          </div>

          {/* Unassisted Notes Textarea */}
          <div className="flex min-w-0 flex-col gap-1">
            <label
              htmlFor={ANCHORS.scorecardViewSelfReviewNotes}
              className="text-[11px] font-semibold text-slate-200"
            >
              {t.selfReview.notesLabel}
            </label>
            <textarea
              id={ANCHORS.scorecardViewSelfReviewNotes}
              rows={3}
              value={notes}
              onChange={(event) => setNotes(event.target.value)}
              placeholder={t.selfReview.notesPlaceholder}
              className="w-full min-w-0 resize-y rounded-lg border border-slate-600 bg-slate-950 px-2.5 py-1.5 text-xs text-slate-100 placeholder:text-slate-500"
            />
          </div>

          {/* Candidate Variation Lines Textarea */}
          <div className="flex min-w-0 flex-col gap-1">
            <label
              htmlFor={ANCHORS.scorecardViewSelfReviewVariations}
              className="text-[11px] font-semibold text-slate-200"
            >
              {t.selfReview.variationsLabel}
            </label>
            <textarea
              id={ANCHORS.scorecardViewSelfReviewVariations}
              rows={3}
              value={variationsText}
              onChange={(event) => setVariationsText(event.target.value)}
              placeholder={t.selfReview.variationsPlaceholder}
              className="w-full min-w-0 resize-y rounded-lg border border-slate-600 bg-slate-950 px-2.5 py-1.5 font-mono text-[11px] text-slate-100 placeholder:text-slate-500"
            />
          </div>

          {/* Turning-Point Tags */}
          <div className="flex min-w-0 flex-col gap-1">
            <label
              htmlFor={ANCHORS.scorecardViewSelfReviewTurningPoint}
              className="text-[11px] font-semibold text-slate-200"
            >
              {t.selfReview.turningPointsLabel}
            </label>
            <div className="flex min-w-0 items-center gap-1.5">
              <input
                id={ANCHORS.scorecardViewSelfReviewTurningPoint}
                type="text"
                maxLength={60}
                value={turningPointInput}
                onChange={(event) => setTurningPointInput(event.target.value)}
                onKeyDown={(event) => {
                  if (event.key === 'Enter') {
                    event.preventDefault();
                    handleAddTurningPoint();
                  }
                }}
                placeholder={t.selfReview.turningPointsPlaceholder}
                className="min-h-8 min-w-0 flex-1 rounded-lg border border-slate-600 bg-slate-950 px-2 text-xs text-slate-100 placeholder:text-slate-500"
              />
              <button
                type="button"
                onClick={() => handleAddTurningPoint()}
                disabled={!turningPointInput.trim()}
                className="min-h-8 shrink-0 rounded-lg border border-slate-600 bg-slate-700 px-2.5 text-[11px] font-bold text-slate-100 hover:bg-slate-600 disabled:opacity-50"
              >
                {t.selfReview.addTurningPointBtn}
              </button>
            </div>

            <div
              role="group"
              aria-label={t.selfReview.turningPointsPresetsAria}
              className="flex flex-wrap gap-1"
            >
              {PRESET_TURNING_POINT_KEYS.map((key) => {
                const label = t.selfReview.presetTurningPoints[key];
                const selected = turningPoints.includes(label);
                return (
                  <button
                    key={key}
                    type="button"
                    aria-pressed={selected}
                    onClick={() => handleToggleTurningPoint(label)}
                    className={`min-h-7 rounded-md border px-2 text-[10px] font-semibold ${
                      selected
                        ? 'border-amber-400 bg-amber-500/25 text-amber-100'
                        : 'border-slate-700 bg-slate-900 text-slate-300 hover:bg-slate-800'
                    }`}
                  >
                    {label}
                  </button>
                );
              })}
            </div>

            {turningPoints.length > 0 && (
              <div className="flex flex-wrap gap-1 pt-0.5">
                {turningPoints.map((tag) => (
                  <button
                    key={tag}
                    type="button"
                    aria-label={t.selfReview.removeTurningPointAria(tag)}
                    onClick={() => handleToggleTurningPoint(tag)}
                    className="min-h-7 rounded-md border border-amber-400/50 bg-amber-500/15 px-2 text-[10px] font-bold text-amber-100 hover:bg-amber-500/25"
                  >
                    {tag} ×
                  </button>
                ))}
              </div>
            )}
          </div>

          {/* Optional Move-12 Silman Imbalances */}
          <div className="flex min-w-0 flex-col gap-1">
            <span className="text-[11px] font-semibold text-slate-300">
              {t.selfReview.imbalancesLabel}
            </span>
            <div
              role="group"
              aria-label={t.selfReview.imbalancesLabel}
              className="flex flex-wrap gap-1"
            >
              {SILMAN_IMBALANCE_KEYS.map((key) => {
                const selected = move12Imbalances.includes(key);
                return (
                  <button
                    key={key}
                    type="button"
                    aria-pressed={selected}
                    onClick={() => handleToggleImbalance(key)}
                    className={`min-h-7 rounded-md border px-2 text-[10px] font-semibold ${
                      selected
                        ? 'border-sky-400 bg-sky-500/25 text-sky-100'
                        : 'border-slate-700 bg-slate-900 text-slate-300 hover:bg-slate-800'
                    }`}
                  >
                    {t.selfReview.imbalanceLabels[key]}
                  </button>
                );
              })}
            </div>
          </div>

          {/* Submit & Cancel Actions */}
          <div className="flex flex-wrap items-center gap-1.5 pt-0.5">
            <button
              type="submit"
              disabled={!hasAnyContent || isSaving}
              aria-busy={isSaving}
              className="min-h-9 flex-1 rounded-xl border border-emerald-400 bg-emerald-600 px-3 text-xs font-bold text-white hover:bg-emerald-500 disabled:opacity-50"
            >
              {isSaving ? t.selfReview.savingBtn : t.selfReview.saveBtn}
            </button>
            {persistedReview && (
              <button
                type="button"
                onClick={() => {
                  setNotes(persistedReview.unassistedNotes);
                  setVariationsText('');
                  setTurningPoints(persistedReview.turningPoints);
                  setMove12Imbalances(persistedReview.move12Imbalances);
                  setIsEditing(false);
                }}
                className="min-h-9 shrink-0 rounded-xl border border-slate-600 bg-slate-700 px-3 text-xs font-bold text-slate-100 hover:bg-slate-600"
              >
                {t.selfReview.cancelEditBtn}
              </button>
            )}
          </div>
        </form>
      )}

      {/* Engine Debrief Gate (Locked prior to save/reveal; Unlocked afterward) */}
      <div
        data-testid="self-review-engine-gate"
        data-engine-locked={String(!engineRevealed)}
        className={`flex min-w-0 flex-col gap-1.5 rounded-lg border p-2.5 text-[11px] ${
          engineRevealed
            ? 'border-sky-500/40 bg-slate-950/80'
            : 'border-slate-700 bg-slate-900/90'
        }`}
      >
        <div className="flex flex-wrap items-center justify-between gap-1.5">
          <strong className={engineRevealed ? 'text-sky-300' : 'text-slate-200'}>
            {engineRevealed
              ? t.selfReview.engineUnlockedTitle
              : t.selfReview.engineLockedTitle}
          </strong>

          {!engineRevealed ? (
            <button
              type="button"
              onClick={handleRevealEngineBeforeSave}
              className="min-h-7 shrink-0 rounded-lg border border-amber-500/50 bg-amber-500/15 px-2 text-[10px] font-bold text-amber-200 hover:bg-amber-500/25"
            >
              {t.selfReview.revealEngineBeforeSaveBtn}
            </button>
          ) : (
            <button
              type="button"
              onClick={onOpenRadar}
              className="min-h-7 shrink-0 rounded-lg border border-sky-400/50 bg-sky-500/15 px-2 text-[10px] font-bold text-sky-200 hover:bg-sky-500/25"
            >
              {t.selfReview.openRadarBtn}
            </button>
          )}
        </div>

        {!engineRevealed ? (
          <p className="m-0 text-[10px] text-slate-400">{t.selfReview.engineLockedHint}</p>
        ) : (
          <div className="flex min-w-0 flex-col gap-1.5">
            <div className="grid grid-cols-1 gap-1.5 sm:grid-cols-2">
              <div className="min-w-0 rounded-md border border-emerald-500/30 bg-emerald-500/10 p-1.5">
                <strong className="block text-[10px] text-emerald-300">{t.bestMoveLbl}</strong>
                <div className="mt-0.5 break-words text-slate-100">{summary.highlightMove}</div>
              </div>
              <div className="min-w-0 rounded-md border border-amber-500/30 bg-amber-500/10 p-1.5">
                <strong className="block text-[10px] text-amber-300">{t.turningPtLbl}</strong>
                <div className="mt-0.5 break-words text-slate-100">{summary.turningPoint}</div>
              </div>
            </div>

            {debriefNotes.length > 0 ? (
              <ul className="m-0 space-y-0.5 pl-4 text-slate-200">
                {debriefNotes.map((item) => (
                  <li key={item.id}>
                    <span className="font-bold text-slate-100">{item.moveSan}</span>:{' '}
                    {item.summary}
                  </li>
                ))}
              </ul>
            ) : (
              <p className="m-0 text-[10px] text-slate-400">{t.selfReview.noDebriefNotes}</p>
            )}
          </div>
        )}
      </div>
    </div>
  );
}
