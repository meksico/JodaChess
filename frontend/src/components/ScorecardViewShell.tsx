import { useEffect, useState } from 'react';
import type { ApiPort } from '../ports/apiPort';
import { ANCHORS } from '../shared/anchors';
import type { CopyDictionary } from '../shared/i18n';
import type { GameSummary } from '../shared/types';

interface ScorecardViewShellProps {
  t: CopyDictionary;
  gameId: string;
  api: ApiPort;
  onPlayAgain: () => void;
  onMissingGame: () => void;
  onPulseSaved: () => void;
}

type PulseRating = 'too_easy' | 'just_right' | 'brain_fried';

export function ScorecardViewShell({
  t,
  gameId,
  api,
  onPlayAgain,
  onMissingGame,
  onPulseSaved,
}: ScorecardViewShellProps) {
  const [summary, setSummary] = useState<GameSummary | null>(null);
  const [pulseRating, setPulseRating] = useState<PulseRating>('just_right');
  const [pulseNote, setPulseNote] = useState('');

  useEffect(() => {
    let active = true;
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

  const dims: Array<{ key: keyof GameSummary['scores5d']; label: string; value: number }> = summary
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

  return (
    <main
      id={ANCHORS.scorecardView}
      aria-label={t.scorecardAria}
      className="h-dvh w-full overflow-y-auto bg-slate-900 p-2.5 sm:p-4"
    >
      <div className="mx-auto grid h-full min-h-0 max-w-5xl grid-cols-1 gap-3 sm:grid-cols-[1.3fr_0.7fr]">
        <section
          id={ANCHORS.scorecardViewRadar}
          aria-label={t.scorecardTitle}
          className="flex min-h-0 min-w-0 flex-col gap-2.5 overflow-y-auto rounded-xl border border-slate-700/70 bg-slate-800 p-3"
        >
          <div className="flex items-center justify-between gap-2">
            <h1 className="text-sm font-bold text-slate-50">{t.scorecardTitle}</h1>
            <button
              type="button"
              onClick={onPlayAgain}
              className="min-h-8 shrink-0 rounded-lg border border-slate-600 bg-slate-700 px-3 text-xs font-bold text-slate-100 hover:bg-slate-600"
            >
              {t.playAgainBtn}
            </button>
          </div>

          <div className="grid gap-2">
            {dims.map((dim) => (
              <div key={dim.key} className="space-y-1 text-xs">
                <div className="flex justify-between font-bold text-slate-200">
                  <span>{dim.label}</span>
                  <span>{dim.value}/100</span>
                </div>
                <div className="h-1.5 w-full overflow-hidden rounded-full bg-slate-950">
                  <div
                    className="h-full rounded-full bg-gradient-to-r from-sky-500 to-emerald-500"
                    style={{ width: `${dim.value}%` }}
                  />
                </div>
              </div>
            ))}
          </div>

          {summary && (
            <div className="grid grid-cols-2 gap-2 text-[11px]">
              <div className="rounded-lg border border-emerald-500/30 bg-emerald-500/10 p-2">
                <strong className="text-emerald-300">{t.bestMoveLbl}</strong>
                <div className="mt-0.5 text-slate-100">{summary.highlightMove}</div>
              </div>
              <div className="rounded-lg border border-amber-500/30 bg-amber-500/10 p-2">
                <strong className="text-amber-300">{t.turningPtLbl}</strong>
                <div className="mt-0.5 text-slate-100">{summary.turningPoint}</div>
              </div>
            </div>
          )}
        </section>

        <section
          id={ANCHORS.scorecardViewPulse}
          aria-label={t.pulseTitle}
          className="flex min-h-0 min-w-0 flex-col gap-2.5 overflow-y-auto rounded-xl border border-slate-700/70 bg-slate-800 p-3"
        >
          <h2 className="text-sm font-bold text-slate-50">{t.pulseTitle}</h2>
          <p className="text-xs text-slate-300">{t.pulseSub}</p>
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
                className={`min-h-11 rounded-xl border px-1.5 py-2 text-[11px] font-bold ${
                  pulseRating === key
                    ? 'border-sky-400 bg-sky-600 text-white'
                    : 'border-slate-600 bg-slate-700/70 text-slate-200 hover:bg-slate-700'
                }`}
              >
                {label}
              </button>
            ))}
          </div>

          <label
            htmlFor={ANCHORS.scorecardViewPulseNote}
            className="text-xs font-semibold text-slate-300"
          >
            {t.pulseNoteLabel}
          </label>
          <input
            id={ANCHORS.scorecardViewPulseNote}
            type="text"
            value={pulseNote}
            onChange={(event) => setPulseNote(event.target.value)}
            placeholder={t.pulseNotePlaceholder}
            className="min-h-10 w-full rounded-lg border border-slate-600 bg-slate-950 px-3 text-xs text-slate-100 placeholder:text-slate-500"
          />

          <button
            type="button"
            onClick={onPulseSaved}
            className="min-h-11 rounded-xl border border-sky-400 bg-sky-600 px-3 text-xs font-bold text-white hover:bg-sky-500"
          >
            {t.submitPulseBtn}
          </button>
        </section>
      </div>
    </main>
  );
}
