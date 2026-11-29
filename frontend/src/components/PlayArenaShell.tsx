import { useCallback, useMemo, useRef, useState } from 'react';
import { useDismissibleOverlay } from '../hooks/useDismissibleOverlay';
import { ANCHORS } from '../shared/anchors';
import type { CopyDictionary } from '../shared/i18n';
import { ETUDE_IDS, type AppRoute, type EtudeId, type SparringLevel } from '../shared/routes';
import type { Lang, Persona, UserSession, VisualAidsState } from '../shared/types';
import { APP_VERSION } from '../shared/version';

interface PlayArenaShellProps {
  t: CopyDictionary;
  lang: Lang;
  persona: Persona;
  visualAids: VisualAidsState;
  route: Extract<AppRoute, { name: 'play' }>;
  user: UserSession;
  onNavigate: (next: AppRoute) => void;
  onToggleLang: () => void;
  onTogglePersona: () => void;
  onToggleVisualAid: (key: keyof VisualAidsState) => void;
  onSignOut: () => void;
  onNotify: (message: string) => void;
}

interface BoardSquare {
  coord: string;
  isLight: boolean;
  glyph: string | null;
  pieceColor: 'w' | 'b' | null;
  value: number;
}

const FILES = ['a', 'b', 'c', 'd', 'e', 'f', 'g', 'h'] as const;
const PIECE_GLYPHS: Record<string, string> = {
  K: '♔',
  Q: '♕',
  R: '♖',
  B: '♗',
  N: '♘',
  P: '♙',
  k: '♚',
  q: '♛',
  r: '♜',
  b: '♝',
  n: '♞',
  p: '♟',
};
const PIECE_VALUES: Record<string, number> = {
  k: 0,
  q: 9,
  r: 5,
  b: 3,
  n: 3,
  p: 1,
};

const STANDARD_FEN = 'rnbqkbnr/pppppppp/8/8/8/8/PPPPPPPP/RNBQKBNR w KQkq - 0 1';

function parseFenBoard(fen: string): BoardSquare[] {
  const boardPart = fen.split(' ')[0] ?? STANDARD_FEN.split(' ')[0];
  const ranks = boardPart.split('/');
  const squares: BoardSquare[] = [];

  for (let rIdx = 0; rIdx < 8; rIdx += 1) {
    const rankStr = ranks[rIdx] ?? '8';
    const rankNum = 8 - rIdx;
    let fileIdx = 0;

    for (const ch of rankStr) {
      if (fileIdx >= 8) {
        break;
      }
      const emptyCount = Number(ch);
      if (Number.isInteger(emptyCount) && emptyCount >= 1 && emptyCount <= 8) {
        for (let k = 0; k < emptyCount && fileIdx < 8; k += 1) {
          const coord = `${FILES[fileIdx]}${rankNum}`;
          squares.push({
            coord,
            isLight: (rIdx + fileIdx) % 2 === 0,
            glyph: null,
            pieceColor: null,
            value: 0,
          });
          fileIdx += 1;
        }
      } else {
        const coord = `${FILES[fileIdx]}${rankNum}`;
        const isWhite = ch === ch.toUpperCase();
        squares.push({
          coord,
          isLight: (rIdx + fileIdx) % 2 === 0,
          glyph: PIECE_GLYPHS[ch] ?? null,
          pieceColor: isWhite ? 'w' : 'b',
          value: PIECE_VALUES[ch.toLowerCase()] ?? 0,
        });
        fileIdx += 1;
      }
    }
  }
  return squares;
}

export function PlayArenaShell({
  t,
  lang,
  persona,
  visualAids,
  route,
  user,
  onNavigate,
  onToggleLang,
  onTogglePersona,
  onToggleVisualAid,
  onSignOut,
  onNotify,
}: PlayArenaShellProps) {
  const [aidsOpen, setAidsOpen] = useState(false);
  const [accountOpen, setAccountOpen] = useState(false);
  const [selectedSquare, setSelectedSquare] = useState<string | null>(null);

  const aidsTriggerRef = useRef<HTMLButtonElement | null>(null);
  const aidsPopoverRef = useRef<HTMLDivElement | null>(null);
  const accountTriggerRef = useRef<HTMLButtonElement | null>(null);
  const accountPopoverRef = useRef<HTMLDivElement | null>(null);

  const closeAids = useCallback(() => setAidsOpen(false), []);
  const closeAccount = useCallback(() => setAccountOpen(false), []);

  useDismissibleOverlay({
    isOpen: aidsOpen,
    onClose: closeAids,
    containerRef: aidsPopoverRef,
    triggerRef: aidsTriggerRef,
  });

  useDismissibleOverlay({
    isOpen: accountOpen,
    onClose: closeAccount,
    containerRef: accountPopoverRef,
    triggerRef: accountTriggerRef,
  });

  const activeFen =
    route.mode === 'etude' ? t.etudes[route.id].fen : STANDARD_FEN;
  const squares = useMemo(() => parseFenBoard(activeFen), [activeFen]);

  const currentScenarioValue =
    route.mode === 'etude' ? route.id : 'sparring';

  const handleScenarioChange = (value: string) => {
    setSelectedSquare(null);
    if (value === 'sparring') {
      onNavigate({ name: 'play', mode: 'sparring', level: 1 });
      return;
    }
    if ((ETUDE_IDS as readonly string[]).includes(value)) {
      onNavigate({ name: 'play', mode: 'etude', id: value as EtudeId });
    }
  };

  const handleCycleLevel = () => {
    const currentLevel: SparringLevel =
      route.mode === 'sparring' ? route.level : 1;
    const nextLevel = ((currentLevel % 3) + 1) as SparringLevel;
    onNavigate({ name: 'play', mode: 'sparring', level: nextLevel });
    onNotify(t.toasts.levelChanged(nextLevel));
  };

  const displayLevel = route.mode === 'sparring' ? route.level : 1;
  const objectiveText =
    route.mode === 'etude'
      ? t.etudes[route.id].objective
      : t.sparringObjective;

  return (
    <main
      id={ANCHORS.playArena}
      aria-label={t.playArenaAria}
      className="flex h-dvh w-full min-w-0 min-h-0 flex-row overflow-hidden bg-slate-950"
    >
      <div className="relative flex h-full min-w-0 flex-[0_0_51%] flex-col gap-1 border-r border-slate-700/60 bg-slate-950 p-1">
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
            onChange={(event) => handleScenarioChange(event.target.value)}
            className="min-h-[30px] max-w-[44%] min-w-0 truncate rounded-lg border border-slate-700 bg-slate-800 px-1.5 text-[11px] font-semibold text-slate-100"
          >
            <option value="sparring">{t.sparringOption}</option>
            {ETUDE_IDS.map((etudeId) => (
              <option key={etudeId} value={etudeId}>
                {t.etudes[etudeId].title}
              </option>
            ))}
          </select>

          <div
            aria-label={t.materialLabel}
            className="flex min-w-0 items-center gap-1.5 rounded-full border border-slate-700 bg-slate-800 px-2 py-0.5 text-[10px] font-bold text-slate-100"
          >
            <span className="inline-block h-1.5 w-6 overflow-hidden rounded-full bg-slate-950">
              <span className="block h-full w-1/2 bg-emerald-500" />
            </span>
            <span className="truncate">{t.materialLabel}</span>
          </div>

          <button
            ref={aidsTriggerRef}
            type="button"
            onClick={() => setAidsOpen((prev) => !prev)}
            aria-expanded={aidsOpen}
            aria-controls={ANCHORS.visualAidsPopover}
            aria-label={t.visualAidsSettings}
            className="inline-flex min-h-[30px] shrink-0 items-center gap-1 rounded-lg border border-slate-700 bg-slate-800 px-2 text-[11px] font-bold text-slate-100 hover:bg-slate-700"
          >
            <span aria-hidden="true">👁</span>
            <span className="hidden sm:inline">{t.aidsBtn}</span>
          </button>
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
                onClick={closeAids}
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

        <div className="relative flex min-h-0 min-w-0 flex-1 items-center justify-center">
          <div
            id={ANCHORS.playArenaBoard}
            role="grid"
            aria-label={t.chessboardAria}
            className="grid aspect-square h-full max-h-full max-w-full grid-cols-8 grid-rows-8 overflow-hidden rounded-md border-2 border-slate-700 select-none"
          >
            {squares.map((sq) => {
              const isSelected = selectedSquare === sq.coord;
              return (
                <button
                  key={sq.coord}
                  type="button"
                  aria-label={sq.coord}
                  aria-pressed={isSelected}
                  onClick={() =>
                    setSelectedSquare((prev) => (prev === sq.coord ? null : sq.coord))
                  }
                  className={`relative flex h-full w-full items-center justify-center text-[clamp(14px,4.4vh,34px)] leading-none ${
                    sq.isLight
                      ? 'bg-[#e8dcc4] text-slate-900'
                      : 'bg-[#7d9468] text-slate-950'
                  } ${isSelected ? 'ring-2 ring-inset ring-sky-400' : ''}`}
                >
                  {sq.glyph && (
                    <span
                      aria-hidden="true"
                      className={
                        sq.pieceColor === 'w'
                          ? 'text-white drop-shadow-[0_1px_1px_rgba(15,23,42,0.95)]'
                          : 'text-slate-950'
                      }
                    >
                      {sq.glyph}
                    </span>
                  )}
                  {visualAids.values && sq.value > 0 && (
                    <span className="pointer-events-none absolute top-0.5 right-0.5 rounded bg-slate-950/85 px-0.5 text-[8px] leading-tight font-extrabold text-slate-50">
                      {sq.value}
                    </span>
                  )}
                </button>
              );
            })}
          </div>

          {visualAids.ad && selectedSquare && (
            <div
              id={ANCHORS.playArenaAdPill}
              role="status"
              className="absolute bottom-1.5 left-1/2 z-10 -translate-x-1/2 rounded-full border border-sky-400 bg-slate-950/95 px-2.5 py-1 text-[10px] font-bold whitespace-nowrap text-slate-100 shadow-lg"
            >
              {selectedSquare}: {t.adPillSample}
            </div>
          )}
        </div>
      </div>

      <aside
        id={ANCHORS.coachCorner}
        aria-label={t.coachCornerAria}
        className="relative flex h-full min-w-0 flex-1 flex-col bg-slate-900"
      >
        <div
          id={ANCHORS.coachCornerHeader}
          className="compact-coach-header flex h-[36px] shrink-0 items-center justify-between gap-1 border-b border-slate-700/60 bg-slate-800 px-2"
        >
          <div className="flex min-w-0 items-center gap-1.5 truncate text-[11px] font-bold text-slate-100">
            <span aria-hidden="true">{persona === 'academy' ? '🎓' : '🕶️'}</span>
            <span className="truncate">{t.coachNames[persona]}</span>
          </div>
          <div className="flex shrink-0 items-center gap-1">
            <button
              type="button"
              onClick={onTogglePersona}
              aria-pressed={persona === 'hustler'}
              aria-label={t.switchPersonaAria}
              className="min-h-[26px] rounded-md border border-slate-600 bg-slate-700 px-1.5 text-[10px] font-bold text-slate-100 hover:bg-slate-600"
            >
              🎓/🕶️
            </button>
            <button
              type="button"
              onClick={onToggleLang}
              aria-label={t.switchLangAria}
              className="min-h-[26px] rounded-md border border-slate-600 bg-slate-700 px-1.5 text-[10px] font-bold text-slate-100 hover:bg-slate-600"
            >
              {lang.toUpperCase()}
            </button>
            <button
              type="button"
              onClick={handleCycleLevel}
              aria-label={t.cycleDifficultyAria}
              className="min-h-[26px] rounded-md border border-slate-600 bg-slate-700 px-1.5 text-[10px] font-bold text-slate-100 hover:bg-slate-600"
            >
              Lv{displayLevel}
            </button>
            <button
              ref={accountTriggerRef}
              type="button"
              onClick={() => setAccountOpen((prev) => !prev)}
              aria-expanded={accountOpen}
              aria-controls={ANCHORS.accountMenuPopover}
              aria-label={t.accountMenuAria}
              className="min-h-[26px] rounded-md border border-slate-600 bg-slate-700 px-2 text-[10px] font-bold text-slate-100 hover:bg-slate-600"
            >
              ☰
            </button>
          </div>
        </div>

        {accountOpen && (
          <div
            ref={accountPopoverRef}
            id={ANCHORS.accountMenuPopover}
            role="dialog"
            aria-label={t.accountMenuAria}
            className="absolute top-10 right-2 z-30 flex w-56 max-w-[calc(100%-1rem)] flex-col gap-1.5 rounded-xl border border-sky-400 bg-slate-800 p-2.5 shadow-2xl"
          >
            <div className="flex items-center justify-between gap-2 text-[11px] font-bold text-slate-100">
              <span className="truncate">{user.email}</span>
              <button
                type="button"
                onClick={closeAccount}
                aria-label={t.closeAccountMenuAria}
                className="rounded-md border border-slate-600 bg-slate-700 px-2 py-0.5 text-[10px] font-bold hover:bg-slate-600"
              >
                ✕
              </button>
            </div>
            <div className="text-[10px] font-semibold text-slate-400">
              JodaChess v{APP_VERSION}
            </div>
            <button
              type="button"
              onClick={() => {
                closeAccount();
                onNavigate({ name: 'scorecard', gameId: 'demo-game' });
              }}
              className="rounded-lg bg-slate-700/80 px-2.5 py-1.5 text-left text-[11px] font-semibold text-slate-100 hover:bg-slate-700"
            >
              {t.navScorecard}
            </button>
            {user.isAdmin && (
              <button
                type="button"
                onClick={() => {
                  closeAccount();
                  onNavigate({ name: 'admin', filter: 'all' });
                }}
                className="rounded-lg bg-slate-700/80 px-2.5 py-1.5 text-left text-[11px] font-semibold text-slate-100 hover:bg-slate-700"
              >
                {t.navAdmin}
              </button>
            )}
            <button
              type="button"
              onClick={() => {
                closeAccount();
                onSignOut();
              }}
              className="rounded-lg bg-slate-700/80 px-2.5 py-1.5 text-left text-[11px] font-semibold text-rose-200 hover:bg-slate-700"
            >
              {t.navSignout}
            </button>
          </div>
        )}

        <div className="flex shrink-0 items-center justify-between gap-2 border-b border-sky-500/25 bg-sky-500/10 px-2 py-1 text-[11px] text-slate-100">
          <span className="min-w-0 truncate">{objectiveText}</span>
          <span className="shrink-0 rounded bg-slate-800 px-1.5 py-0.5 text-[10px] font-semibold text-sky-300">
            v{APP_VERSION}
          </span>
        </div>

        <div
          id={ANCHORS.coachCornerFeed}
          aria-live="polite"
          className="flex min-h-0 flex-1 flex-col gap-1.5 overflow-y-auto px-2 py-1.5"
        >
          <article className="rounded-xl border border-slate-700 border-l-4 border-l-sky-400 bg-slate-800 px-2.5 py-2 text-xs leading-snug text-slate-100">
            <div className="mb-1 flex items-center justify-between text-[10px] font-bold text-slate-400">
              <span>{t.coachNames[persona]}</span>
              <span>{route.mode === 'etude' ? route.id : `Lv${displayLevel}`}</span>
            </div>
            <p className="m-0">{t.coachWelcome[persona]}</p>
          </article>
        </div>

        <div
          id={ANCHORS.coachCornerFooter}
          className="compact-coach-footer grid shrink-0 grid-cols-4 gap-1 border-t border-slate-700/60 bg-slate-800 px-2 py-1.5"
        >
          <button
            type="button"
            onClick={() => onNotify(t.toasts.coachScaffoldHint)}
            className="flex min-h-[32px] items-center justify-center rounded-lg border border-slate-600 bg-slate-700 px-1 text-[10px] font-bold text-slate-100 hover:bg-slate-600"
          >
            {t.hintBtn}
          </button>
          <button
            type="button"
            onClick={() => onNotify(t.toasts.coachScaffoldHint)}
            className="flex min-h-[32px] items-center justify-center rounded-lg border border-slate-600 bg-slate-700 px-1 text-[10px] font-bold text-slate-100 hover:bg-slate-600"
          >
            {t.whyBtn}
          </button>
          <button
            type="button"
            onClick={() => onNotify(t.toasts.coachScaffoldHint)}
            className="flex min-h-[32px] items-center justify-center rounded-lg border border-slate-600 bg-slate-700 px-1 text-[10px] font-bold text-slate-100 hover:bg-slate-600"
          >
            {t.rewindBtn}
          </button>
          <button
            type="button"
            onClick={() => onNavigate({ name: 'scorecard', gameId: 'demo-game' })}
            className="flex min-h-[32px] items-center justify-center rounded-lg border border-sky-400 bg-sky-600 px-1 text-[10px] font-bold text-white hover:bg-sky-500"
          >
            {t.finishBtn}
          </button>
        </div>
      </aside>
    </main>
  );
}
