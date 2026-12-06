import { useRef } from 'react';
import { CAPTURE_GLYPHS_BLACK } from '../domain/boardGeometry';
import type { PieceType } from '../domain/chessTypes';
import {
  formatClockMs,
  isClockTrouble,
  type RapidClockState,
} from '../domain/rapidClock';
import { useDismissibleOverlay } from '../hooks/useDismissibleOverlay';
import { ANCHORS } from '../shared/anchors';
import type { CopyDictionary } from '../shared/i18n';
import {
  ETUDE_IDS,
  RAPID_TIME_CONTROLS,
  type EtudeId,
} from '../shared/routes';
import type { VisualAidsState } from '../shared/types';

interface ArenaHudBarProps {
  t: CopyDictionary;
  currentScenarioValue: string;
  materialBalance: number;
  capturedByWhite: readonly Exclude<PieceType, 'k'>[];
  visualAids: VisualAidsState;
  solvedEtudes?: readonly EtudeId[];
  rapidClock?: RapidClockState | null;
  aidsOpen: boolean;
  onToggleAids: () => void;
  onCloseAids: () => void;
  onScenarioChange: (value: string) => void;
  onToggleVisualAid: (key: keyof VisualAidsState) => void;
  onOpenRoadmap?: () => void;
}

export function ArenaHudBar({
  t,
  currentScenarioValue,
  materialBalance,
  capturedByWhite,
  visualAids,
  solvedEtudes = [],
  rapidClock = null,
  aidsOpen,
  onToggleAids,
  onCloseAids,
  onScenarioChange,
  onToggleVisualAid,
  onOpenRoadmap,
}: ArenaHudBarProps) {
  const aidsTriggerRef = useRef<HTMLButtonElement | null>(null);
  const aidsPopoverRef = useRef<HTMLDivElement | null>(null);

  useDismissibleOverlay({
    isOpen: aidsOpen,
    onClose: onCloseAids,
    containerRef: aidsPopoverRef,
    triggerRef: aidsTriggerRef,
  });

  const materialText = t.formatMaterialBalance(materialBalance);
  const materialRatioPct = Math.max(
    8,
    Math.min(92, 50 + materialBalance * 5),
  );

  return (
    <>
      <header
        id={ANCHORS.playArenaHud}
        className="compact-arena-hud flex h-[34px] shrink-0 min-w-0 items-center justify-between gap-1"
      >
        <label htmlFor={ANCHORS.playArenaScenarioSelect} className="sr-only">
          {t.scenarioAria}
        </label>
        <select
          id={ANCHORS.playArenaScenarioSelect}
          aria-label={t.scenarioAria}
          value={currentScenarioValue}
          onChange={(event) => onScenarioChange(event.target.value)}
          className="min-h-[30px] max-w-[33%] sm:max-w-[38%] min-w-0 truncate rounded-lg border border-slate-700 bg-slate-800 px-1.5 text-[11px] font-semibold text-slate-100"
        >
          <option value="sparring">{t.sparringOption}</option>
          {RAPID_TIME_CONTROLS.map((tc) => (
            <option key={tc} value={`rapid:${tc}`}>
              {t.rapidOption(tc)}
            </option>
          ))}
          {ETUDE_IDS.map((etudeId) => (
            <option key={etudeId} value={etudeId}>
              {t.etudes[etudeId].title}
              {solvedEtudes.includes(etudeId) ? ' ✓' : ''}
            </option>
          ))}
        </select>

        {rapidClock ? (
          <div
            id={ANCHORS.playArenaClock}
            role="timer"
            aria-label={t.rapid.clockAria(
              formatClockMs(rapidClock.whiteRemainingMs),
              formatClockMs(rapidClock.blackRemainingMs),
              rapidClock.timeControl,
            )}
            data-time-control={rapidClock.timeControl}
            data-active-turn={rapidClock.activeTurn}
            data-running={String(rapidClock.running)}
            data-flagged={rapidClock.flaggedSide ?? 'none'}
            data-clock-trouble={String(isClockTrouble(rapidClock.whiteRemainingMs))}
            className="flex min-w-0 items-center gap-1 rounded-full border border-slate-700 bg-slate-800 px-1.5 py-0.5 text-[10px] font-bold tabular-nums text-slate-100"
          >
            <span
              data-clock-side="w"
              className={`rounded-full px-1.5 py-0.2 ${
                rapidClock.flaggedSide === 'w'
                  ? 'bg-rose-600 text-white'
                  : isClockTrouble(rapidClock.whiteRemainingMs)
                    ? 'bg-amber-500/25 text-amber-200 ring-1 ring-amber-400/70'
                    : rapidClock.activeTurn === 'w' && rapidClock.running
                      ? 'bg-emerald-500/25 text-emerald-200 ring-1 ring-emerald-400/70'
                      : 'text-slate-200'
              }`}
            >
              <span aria-hidden="true">♔</span> {formatClockMs(rapidClock.whiteRemainingMs)}
            </span>
            <span aria-hidden="true" className="text-slate-500">
              |
            </span>
            <span
              data-clock-side="b"
              className={`rounded-full px-1.5 py-0.2 ${
                rapidClock.flaggedSide === 'b'
                  ? 'bg-rose-600 text-white'
                  : rapidClock.activeTurn === 'b' && rapidClock.running
                    ? 'bg-sky-500/25 text-sky-200 ring-1 ring-sky-400/70'
                    : 'text-slate-300'
              }`}
            >
              <span aria-hidden="true">♚</span> {formatClockMs(rapidClock.blackRemainingMs)}
            </span>
          </div>
        ) : (
          <div
            id={ANCHORS.playArenaMaterialBar}
            aria-label={materialText}
            className="flex min-w-0 items-center gap-1.5 rounded-full border border-slate-700 bg-slate-800 px-2 py-0.5 text-[10px] font-bold text-slate-100"
          >
            <span
              aria-hidden="true"
              className="inline-block h-1.5 w-6 shrink-0 overflow-hidden rounded-full bg-slate-950"
            >
              <span
                className="block h-full bg-emerald-500 transition-[width] duration-200"
                style={{ width: `${materialRatioPct}%` }}
              />
            </span>
            <span className="truncate">{materialText}</span>
            {capturedByWhite.length > 0 && (
              <span
                id={ANCHORS.playArenaCapturedStrip}
                aria-label={t.capturedPiecesAria}
                className="max-w-[36px] sm:max-w-[54px] truncate text-[10px] tracking-tighter text-slate-300"
              >
                {capturedByWhite.map((piece) => CAPTURE_GLYPHS_BLACK[piece]).join('')}
              </span>
            )}
          </div>
        )}

        <div className="flex shrink-0 items-center gap-1">
          {onOpenRoadmap && (
            <button
              type="button"
              onClick={onOpenRoadmap}
              aria-label={t.openRoadmapAria}
              className="inline-flex min-h-[30px] shrink-0 items-center gap-1 rounded-lg border border-sky-500/50 bg-sky-500/15 px-1.5 text-[11px] font-bold text-sky-100 hover:bg-sky-500/25"
            >
              <span aria-hidden="true">🗺️</span>
              <span className="hidden md:inline">{t.roadmapBtnShort}</span>
            </button>
          )}
          <button
            ref={aidsTriggerRef}
            type="button"
            onClick={onToggleAids}
            aria-expanded={aidsOpen}
            aria-controls={ANCHORS.visualAidsPopover}
            aria-label={t.visualAidsSettings}
            className="inline-flex min-h-[30px] shrink-0 items-center gap-1 rounded-lg border border-slate-700 bg-slate-800 px-2 text-[11px] font-bold text-slate-100 hover:bg-slate-700"
          >
            <span aria-hidden="true">👁</span>
            <span className="hidden sm:inline">{t.aidsBtn}</span>
          </button>
        </div>
      </header>

      {aidsOpen && (
        <div
          ref={aidsPopoverRef}
          id={ANCHORS.visualAidsPopover}
          role="dialog"
          aria-label={t.aidsTitle}
          className="absolute top-10 right-2 z-30 flex w-56 max-w-[calc(100%-1rem)] flex-col gap-1.5 rounded-xl border border-sky-400 bg-slate-800 p-2.5 shadow-2xl"
        >
          <div className="flex items-center justify-between text-xs font-bold text-slate-100">
            <span>{t.aidsTitle}</span>
            <button
              type="button"
              onClick={onCloseAids}
              aria-label={t.closeVisualAids}
              className="rounded-md border border-slate-600 bg-slate-700 px-2 py-0.5 text-[10px] font-bold hover:bg-slate-600"
            >
              ✕
            </button>
          </div>
          {(Object.keys(visualAids) as Array<keyof VisualAidsState>).map((key) => (
            <button
              key={key}
              type="button"
              aria-pressed={visualAids[key]}
              onClick={() => onToggleVisualAid(key)}
              className="flex items-center justify-between rounded-lg bg-slate-700/70 px-2 py-1.5 text-left text-[11px] text-slate-100 hover:bg-slate-700"
            >
              <span>{t.aidLabels[key]}</span>
              <span
                className={`rounded-full px-2 py-0.5 text-[10px] font-bold ${
                  visualAids[key]
                    ? 'bg-emerald-500 text-emerald-950'
                    : 'bg-slate-600 text-slate-200'
                }`}
              >
                {visualAids[key] ? 'ON' : 'OFF'}
              </span>
            </button>
          ))}
        </div>
      )}
    </>
  );
}
