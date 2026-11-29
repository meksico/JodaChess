import { useEffect, useMemo } from 'react';
import { BOARD_COORDS, PIECE_GLYPHS } from '../domain/boardGeometry';
import type {
  ArrowHint,
  PositionTacticalSummary,
  SquareCoord,
  TradeOutcome,
} from '../domain/chessTypes';
import { ANCHORS } from '../shared/anchors';
import type { CopyDictionary } from '../shared/i18n';
import type { VisualAidsState } from '../shared/types';
import type { PendingBlunderState } from '../state/gameStore';
import { BoardArrowsOverlay } from './BoardArrowsOverlay';

interface ChessBoardProps {
  t: CopyDictionary;
  tacticalSummary: PositionTacticalSummary;
  selectedSquare: SquareCoord | null;
  legalTargets: readonly SquareCoord[];
  lastMove: { from: SquareCoord; to: SquareCoord } | null;
  pendingBlunder: PendingBlunderState | null;
  arrows: readonly ArrowHint[];
  visualAids: VisualAidsState;
  onTapSquare: (square: SquareCoord) => void;
  onClearSelection: () => void;
  suppressEscape?: boolean;
}

const OUTCOME_PILL_CLASSES: Record<TradeOutcome, string> = {
  free_capture: 'border-emerald-400 text-emerald-100',
  winning_capture: 'border-emerald-400 text-emerald-100',
  even_trade: 'border-amber-400 text-amber-100',
  losing_capture: 'border-rose-400 text-rose-100',
  safe: 'border-sky-400 text-slate-100',
};

export function ChessBoard({
  t,
  tacticalSummary,
  selectedSquare,
  legalTargets,
  lastMove,
  pendingBlunder,
  arrows,
  visualAids,
  onTapSquare,
  onClearSelection,
  suppressEscape = false,
}: ChessBoardProps) {
  useEffect(() => {
    if (!selectedSquare || suppressEscape) {
      return undefined;
    }
    const handleKeyDown = (event: KeyboardEvent) => {
      if (event.key === 'Escape') {
        onClearSelection();
      }
    };
    document.addEventListener('keydown', handleKeyDown);
    return () => {
      document.removeEventListener('keydown', handleKeyDown);
    };
  }, [selectedSquare, suppressEscape, onClearSelection]);

  const legalTargetSet = useMemo(() => new Set(legalTargets), [legalTargets]);

  const hangingSquareSet = useMemo(() => {
    const set = new Set(tacticalSummary.hangingSquares);
    if (pendingBlunder) {
      for (const sq of pendingBlunder.hangingSquares) {
        set.add(sq);
      }
    }
    return set;
  }, [tacticalSummary.hangingSquares, pendingBlunder]);

  const selectedControl = selectedSquare
    ? tacticalSummary.attackerDefenderMap[selectedSquare] ?? null
    : null;

  const inspectedAttackerSet = useMemo(() => {
    if (!visualAids.ad || !selectedControl || !selectedControl.occupant) {
      return new Set<SquareCoord>();
    }
    return new Set(selectedControl.attackerSquares);
  }, [visualAids.ad, selectedControl]);

  const inspectedDefenderSet = useMemo(() => {
    if (!visualAids.ad || !selectedControl || !selectedControl.occupant) {
      return new Set<SquareCoord>();
    }
    return new Set(selectedControl.defenderSquares);
  }, [visualAids.ad, selectedControl]);

  const squares = useMemo(
    () =>
      BOARD_COORDS.map((coord, index) => {
        const row = Math.floor(index / 8);
        const col = index % 8;
        const control = tacticalSummary.attackerDefenderMap[coord];
        const occupant = control?.occupant ?? null;
        const glyphKey = occupant
          ? occupant.color === 'w'
            ? occupant.type.toUpperCase()
            : occupant.type
          : null;
        return {
          coord,
          row,
          col,
          fileLabel: coord[0],
          rankLabel: coord[1],
          isLight: (row + col) % 2 === 0,
          glyph: glyphKey ? PIECE_GLYPHS[glyphKey] ?? null : null,
          pieceCode: glyphKey,
          pieceColor: occupant?.color ?? null,
          value: occupant?.value ?? 0,
        };
      }),
    [tacticalSummary],
  );

  const showAdPill =
    visualAids.ad &&
    selectedControl !== null &&
    (selectedControl.occupant !== null ||
      selectedControl.attackers > 0 ||
      selectedControl.defenders > 0);

  return (
    <div className="relative flex min-h-0 min-w-0 flex-1 items-center justify-center">
      <div
        id={ANCHORS.playArenaBoard}
        role="grid"
        aria-label={t.chessboardAria}
        className="relative grid aspect-square h-full max-h-full max-w-full grid-cols-8 grid-rows-8 overflow-hidden rounded-md border-2 border-slate-700 select-none"
      >
        {squares.map((sq) => {
          const isSelected = selectedSquare === sq.coord;
          const isLegalTarget = legalTargetSet.has(sq.coord);
          const isLastMove =
            lastMove !== null &&
            (lastMove.from === sq.coord || lastMove.to === sq.coord);
          const showDangerHalo =
            visualAids.halos && hangingSquareSet.has(sq.coord);
          const adRole = inspectedAttackerSet.has(sq.coord)
            ? 'attacker'
            : inspectedDefenderSet.has(sq.coord)
              ? 'defender'
              : undefined;

          let ringClass = '';
          if (isSelected) {
            ringClass = 'ring-2 ring-inset ring-sky-400';
          } else if (showDangerHalo && pendingBlunder?.hangingSquares.includes(sq.coord)) {
            ringClass = 'ring-2 ring-inset ring-rose-500';
          } else if (adRole === 'attacker') {
            ringClass = 'ring-2 ring-inset ring-emerald-400/80';
          } else if (adRole === 'defender') {
            ringClass = 'ring-2 ring-inset ring-sky-400/80';
          } else if (isLastMove) {
            ringClass = 'square-last-move';
          }

          const coordTextColor = sq.isLight ? 'text-slate-700/75' : 'text-slate-950/70';

          return (
            <button
              key={sq.coord}
              type="button"
              aria-label={sq.coord}
              aria-pressed={isSelected}
              data-piece={sq.pieceCode ?? undefined}
              data-legal-target={isLegalTarget ? 'true' : undefined}
              data-last-move={isLastMove ? 'true' : undefined}
              data-hanging={showDangerHalo ? 'true' : undefined}
              data-hanging-side={
                showDangerHalo && sq.pieceColor
                  ? sq.pieceColor === 'w'
                    ? 'player'
                    : 'opponent'
                  : undefined
              }
              data-ad-role={adRole}
              onClick={() => onTapSquare(sq.coord)}
              className={`relative flex h-full w-full items-center justify-center overflow-hidden text-[clamp(14px,4.4vh,34px)] leading-none ${
                sq.isLight
                  ? 'bg-[#e8dcc4] text-slate-900'
                  : 'bg-[#7d9468] text-slate-950'
              } ${ringClass}`}
            >
              {sq.col === 0 && (
                <span
                  aria-hidden="true"
                  className={`pointer-events-none absolute top-0.5 left-0.5 z-0 text-[7px] leading-none font-bold ${coordTextColor}`}
                >
                  {sq.rankLabel}
                </span>
              )}
              {sq.row === 7 && (
                <span
                  aria-hidden="true"
                  className={`pointer-events-none absolute right-0.5 bottom-0.5 z-0 text-[7px] leading-none font-bold ${coordTextColor}`}
                >
                  {sq.fileLabel}
                </span>
              )}
              {showDangerHalo && (
                <span
                  aria-hidden="true"
                  data-danger-halo="true"
                  className="danger-halo-ring pointer-events-none absolute inset-0.5 z-10 rounded-full border-2 border-rose-500 shadow-[0_0_8px_rgba(239,68,68,0.85)]"
                />
              )}
              {sq.glyph && (
                <span
                  aria-hidden="true"
                  className={`relative z-10 ${
                    sq.pieceColor === 'w'
                      ? 'text-white drop-shadow-[0_1px_1px_rgba(15,23,42,0.95)]'
                      : 'text-slate-950'
                  }`}
                >
                  {sq.glyph}
                </span>
              )}
              {isLegalTarget && (
                <span
                  aria-hidden="true"
                  className={`pointer-events-none absolute z-10 rounded-full ${
                    sq.glyph
                      ? 'inset-1 border-2 border-sky-400/85'
                      : 'h-2.5 w-2.5 bg-sky-500/75'
                  }`}
                />
              )}
              {visualAids.values && sq.value > 0 && (
                <span
                  aria-hidden="true"
                  data-piece-value={sq.value}
                  className="pointer-events-none absolute top-0.5 right-0.5 z-10 rounded bg-slate-950/85 px-0.5 text-[8px] leading-tight font-extrabold text-slate-50 sm:text-[9px]"
                >
                  {sq.value}
                </span>
              )}
            </button>
          );
        })}

        {visualAids.arrows && <BoardArrowsOverlay arrows={arrows} />}
      </div>

      {showAdPill && selectedControl && (
        <div
          id={ANCHORS.playArenaAdPill}
          role="status"
          data-trade-outcome={selectedControl.tradeOutcome}
          data-square={selectedControl.square}
          className={`absolute bottom-1.5 left-1/2 z-30 flex max-w-[calc(100%-0.5rem)] -translate-x-1/2 items-center gap-1.5 rounded-full border bg-slate-950/95 px-2.5 py-0.5 text-[10px] font-bold shadow-lg ${OUTCOME_PILL_CLASSES[selectedControl.tradeOutcome]}`}
        >
          <span className="min-w-0 truncate whitespace-nowrap">
            {t.formatAdPill(
              selectedControl.square,
              selectedControl.attackers,
              selectedControl.defenders,
              selectedControl.tradeOutcome,
              selectedControl.netTradeValue,
            )}
          </span>
          <button
            type="button"
            onClick={onClearSelection}
            aria-label={t.dismissAdPillAria}
            className="inline-flex h-4 w-4 shrink-0 items-center justify-center rounded-full bg-slate-800 text-[9px] font-bold text-slate-200 hover:bg-slate-700"
          >
            ✕
          </button>
        </div>
      )}
    </div>
  );
}
