import { useEffect, useState } from 'react';
import type { ApiPort } from '../ports/apiPort';
import { ANCHORS } from '../shared/anchors';
import type { CopyDictionary } from '../shared/i18n';
import type { AdminFilter } from '../shared/routes';
import type { AdminFeedbackData } from '../shared/types';

interface AdminFeedbackShellProps {
  t: CopyDictionary;
  filter: AdminFilter;
  api: ApiPort;
  onChangeFilter: (nextFilter: AdminFilter) => void;
  onBackToBoard: () => void;
}

export function AdminFeedbackShell({
  t,
  filter,
  api,
  onChangeFilter,
  onBackToBoard,
}: AdminFeedbackShellProps) {
  const [data, setData] = useState<AdminFeedbackData | null>(null);

  useEffect(() => {
    let active = true;
    void api.getAdminFeedback(filter).then((loaded) => {
      if (active) {
        setData(loaded);
      }
    });
    return () => {
      active = false;
    };
  }, [api, filter]);

  const filterButtons: Array<{ value: AdminFilter; label: string }> = [
    { value: 'all', label: t.fltAll },
    { value: 'confusing', label: t.fltConfusing },
    { value: 'pulse', label: t.fltPulses },
  ];

  return (
    <main
      id={ANCHORS.adminFeedback}
      aria-label={t.adminAria}
      className="flex h-dvh w-full flex-col gap-2.5 overflow-y-auto bg-slate-900 p-3 sm:p-4"
    >
      <div className="flex flex-wrap items-center justify-between gap-2">
        <h1 className="text-sm font-bold text-slate-50">{t.adminTitle}</h1>
        <div className="flex flex-wrap items-center gap-1.5">
          {filterButtons.map((btn) => (
            <button
              key={btn.value}
              type="button"
              aria-pressed={filter === btn.value}
              onClick={() => onChangeFilter(btn.value)}
              className={`min-h-8 rounded-lg border px-2.5 text-[11px] font-bold ${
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
            onClick={onBackToBoard}
            className="min-h-8 rounded-lg border border-slate-600 bg-slate-800 px-3 text-[11px] font-bold text-slate-100 hover:bg-slate-700"
          >
            {t.backBoard}
          </button>
        </div>
      </div>

      <section
        id={ANCHORS.adminFeedbackKpis}
        aria-label={t.adminTitle}
        className="grid grid-cols-2 gap-2 sm:grid-cols-4"
      >
        <div className="rounded-xl border border-slate-700 bg-slate-800 p-2.5">
          <div className="text-base font-extrabold text-sky-400">
            {data?.kpis.totalEvents ?? 0}
          </div>
          <div className="text-[11px] text-slate-400">{t.kpiSessions}</div>
        </div>
        <div className="rounded-xl border border-slate-700 bg-slate-800 p-2.5">
          <div className="text-base font-extrabold text-sky-400">
            {Math.round((data?.kpis.helpfulRate ?? 0) * 100)}%
          </div>
          <div className="text-[11px] text-slate-400">{t.kpiHelpful}</div>
        </div>
        <div className="rounded-xl border border-slate-700 bg-slate-800 p-2.5">
          <div className="text-base font-extrabold text-sky-400">
            {data?.kpis.justRightCount ?? 0}
          </div>
          <div className="text-[11px] text-slate-400">{t.kpiRight}</div>
        </div>
        <div className="rounded-xl border border-slate-700 bg-slate-800 p-2.5">
          <div className="text-base font-extrabold text-sky-400">
            {data?.kpis.confusingCount ?? 0}
          </div>
          <div className="text-[11px] text-slate-400">{t.kpiConfused}</div>
        </div>
      </section>

      <section
        id={ANCHORS.adminFeedbackList}
        aria-label={t.kpiSessions}
        className="grid min-h-0 flex-1 gap-2 overflow-y-auto"
      >
        {(data?.events ?? []).map((evt) => (
          <article
            key={evt.eventId}
            className="flex flex-wrap items-center justify-between gap-2 rounded-xl border border-slate-700 bg-slate-800 px-3 py-2 text-xs"
          >
            <div className="min-w-0 space-y-0.5">
              <div className="font-bold text-slate-100">
                {evt.label} · {evt.moveSan} ({evt.lang.toUpperCase()} / {evt.persona})
              </div>
              {evt.note && <div className="text-slate-300">{evt.note}</div>}
            </div>
            <code className="max-w-full truncate rounded bg-slate-950 px-2 py-0.5 text-[10px] text-slate-300">
              {evt.fen}
            </code>
          </article>
        ))}
      </section>
    </main>
  );
}
