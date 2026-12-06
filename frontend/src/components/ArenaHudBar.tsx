import { useRef } from 'react';
import { CAPTURE_GLYPHS_BLACK } from '../domain/boardGeometry';
import type { PieceType } from '../domain/chessTypes';
import { useDismissibleOverlay } from '../hooks/useDismissibleOverlay';
import { ANCHORS } from '../shared/anchors';
import type { CopyDictionary } from '../shared/i18n';
import { ETUDE_IDS, type EtudeId } from '../shared/routes';
import type { VisualAidsState } from '../shared/types';

interface ArenaHudBarProps {
  t: CopyDictionary;
  currentScenarioValue: string;
  materialBalance: number;
  capturedByWhite: readonly Exclude<PieceType, 'k'>[];
  visualAids: VisualAidsState;
  solvedEtudes?: readonly EtudeId[];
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
          className="min-h-[30px] max-w-[35%] sm:max-w-[40%] min-w-0 truncate rounded-lg border border-slate-700 bg-slate-800 px-1.5 text-[11px] font-semibold text-slate-100"
        >
          <option value="sparring">{t.sparringOption}</option>
          {ETUDE_IDS.map((etudeId) => (
            <option key={etudeId} value={etudeId}>
              {t.etudes[etudeId].title}
              {solvedEtudes.includes(etudeId) ? ' ✓' : ''}
            </option>
          ))}
        </select>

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
