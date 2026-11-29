import { useCallback, useEffect, useMemo, useRef, useState } from 'react';
import { analyzePosition, uciToSan } from '../domain/tacticalFacts';
import { createStockfishEngine } from '../engine/stockfishWorker';
import { useDismissibleOverlay } from '../hooks/useDismissibleOverlay';
import type { ChessEnginePort } from '../ports/chessEnginePort';
import { ANCHORS } from '../shared/anchors';
import type { CopyDictionary } from '../shared/i18n';
import { ETUDE_IDS, type AppRoute, type EtudeId, type SparringLevel } from '../shared/routes';
import type { Lang, Persona, ToastTone, UserSession, VisualAidsState } from '../shared/types';
import { APP_VERSION } from '../shared/version';
import { useGameStore, type GameStoreEvent } from '../state/gameStore';

interface PlayArenaShellProps {
  t: CopyDictionary;
  lang: Lang;
  persona: Persona;
  visualAids: VisualAidsState;
  route: Extract<AppRoute, { name: 'play' }>;
  user: UserSession;
  engine?: ChessEnginePort;
  onNavigate: (next: AppRoute) => void;
  onToggleLang: () => void;
  onTogglePersona: () => void;
  onToggleVisualAid: (key: keyof VisualAidsState) => void;
  onSignOut: () => void;
  onNotify: (message: string, tone?: ToastTone) => void;
}

const FILES = ['a', 'b', 'c', 'd', 'e', 'f', 'g', 'h'] as const;
const RANKS = [8, 7, 6, 5, 4, 3, 2, 1] as const;
const BOARD_COORDS: readonly string[] = RANKS.flatMap((rank) =>
  FILES.map((file) => `${file}${rank}`),
);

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

export function PlayArenaShell({
  t,
  lang,
  persona,
  visualAids,
  route,
  user,
  engine,
  onNavigate,
  onToggleLang,
  onTogglePersona,
  onToggleVisualAid,
  onSignOut,
  onNotify,
}: PlayArenaShellProps) {
  const [aidsOpen, setAidsOpen] = useState(false);
  const [accountOpen, setAccountOpen] = useState(false);
  const [isAnalyzingHint, setIsAnalyzingHint] = useState(false);

  const aidsTriggerRef = useRef<HTMLButtonElement | null>(null);
  const aidsPopoverRef = useRef<HTMLDivElement | null>(null);
  const accountTriggerRef = useRef<HTMLButtonElement | null>(null);
  const accountPopoverRef = useRef<HTMLDivElement | null>(null);
  const ownedEngineRef = useRef<ChessEnginePort | null>(null);
  const hintRequestIdRef = useRef(0);
  const mountedRef = useRef(true);

  if (!engine && !ownedEngineRef.current) {
    ownedEngineRef.current = createStockfishEngine();
  }
  const activeEngine = engine ?? ownedEngineRef.current!;

  useEffect(() => {
    mountedRef.current = true;
    return () => {
      mountedRef.current = false;
      ownedEngineRef.current?.terminate();
      ownedEngineRef.current = null;
    };
  }, []);

  const handleStoreEvent = useCallback(
    (event: GameStoreEvent) => {
      if (event.type === 'blunder_detected') {
        onNotify(t.toasts.blunderDetected(event.blunder.playedMoveSan), 'warning');
      } else if (event.type === 'engine_error') {
        onNotify(t.toasts.aiError, 'error');
      }
    },
    [onNotify, t],
  );

  const etudeFen = route.mode === 'etude' ? t.etudes[route.id].fen : undefined;
  const { state: gameState, store } = useGameStore(
    activeEngine,
    route,
    etudeFen,
    handleStoreEvent,
  );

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

  const activeFen = gameState.fen;
  const tacticalSummary = useMemo(() => analyzePosition(activeFen), [activeFen]);
  const legalTargetSet = useMemo(
    () => new Set(gameState.legalTargets),
    [gameState.legalTargets],
  );
  const dangerSquareSet = useMemo(
    () => new Set(gameState.pendingBlunder?.hangingSquares ?? []),
    [gameState.pendingBlunder],
  );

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
          isLight: (row + col) % 2 === 0,
          glyph: glyphKey ? PIECE_GLYPHS[glyphKey] ?? null : null,
          pieceCode: glyphKey,
          pieceColor: occupant?.color ?? null,
          value: occupant?.value ?? 0,
        };
      }),
    [tacticalSummary],
  );

  const selectedControl = gameState.selectedSquare
    ? tacticalSummary.attackerDefenderMap[gameState.selectedSquare] ?? null
    : null;
  const materialText = t.formatMaterialBalance(tacticalSummary.materialBalance);
  const materialRatioPct = Math.max(
    8,
    Math.min(92, 50 + tacticalSummary.materialBalance * 5),
  );

  const handleHintClick = async () => {
    if (isAnalyzingHint) {
      return;
    }
    const reqId = hintRequestIdRef.current + 1;
    hintRequestIdRef.current = reqId;
    setIsAnalyzingHint(true);
    try {
      const result = await activeEngine.analyze({
        fen: activeFen,
        depth: 6,
        multiPv: 2,
        skillLevel: 20,
      });
      if (!mountedRef.current || hintRequestIdRef.current !== reqId) {
        return;
      }
      if (!result.bestMove) {
        onNotify(t.toasts.engineNoMoves, 'info');
        return;
      }
      const bestSan = uciToSan(activeFen, result.bestMove);
      onNotify(t.toasts.engineHint(bestSan, result.bestMove), 'info');
    } catch {
      if (mountedRef.current && hintRequestIdRef.current === reqId) {
        onNotify(t.toasts.engineError, 'error');
      }
    } finally {
      if (mountedRef.current && hintRequestIdRef.current === reqId) {
        setIsAnalyzingHint(false);
      }
    }
  };

  const handleRewind = () => {
    const rewoundSan =
      gameState.pendingBlunder?.playedMoveSan ??
      gameState.history[gameState.history.length - 1]?.moveSan ??
      null;
    const ok = store.rewind();
    if (ok) {
      onNotify(t.toasts.rewindSuccess(rewoundSan), 'info');
    } else {
      onNotify(t.toasts.rewindUnavailable, 'info');
    }
  };

  const handleNewGame = () => {
    store.resetGame();
    onNotify(t.toasts.newGameStarted, 'info');
  };

  const currentScenarioValue =
    route.mode === 'etude' ? route.id : 'sparring';

  const handleScenarioChange = (value: string) => {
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
    onNotify(t.toasts.levelChanged(nextLevel), 'info');
  };

  const displayLevel = route.mode === 'sparring' ? route.level : 1;
  const objectiveText =
    route.mode === 'etude'
      ? t.etudes[route.id].objective
      : t.sparringObjective;
  const isBusy =
    gameState.status === 'evaluating_player' ||
    gameState.status === 'ai_thinking';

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
            aria-label={materialText}
            className="flex min-w-0 items-center gap-1.5 rounded-full border border-slate-700 bg-slate-800 px-2 py-0.5 text-[10px] font-bold text-slate-100"
          >
            <span className="inline-block h-1.5 w-6 overflow-hidden rounded-full bg-slate-950">
              <span
                className="block h-full bg-emerald-500 transition-[width] duration-200"
                style={{ width: `${materialRatioPct}%` }}
              />
            </span>
            <span className="truncate">{materialText}</span>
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
              const isSelected = gameState.selectedSquare === sq.coord;
              const isLegalTarget = legalTargetSet.has(sq.coord);
              const isLastMove =
                gameState.lastMove !== null &&
                (gameState.lastMove.from === sq.coord ||
                  gameState.lastMove.to === sq.coord);
              const isBlunderDanger =
                visualAids.halos && dangerSquareSet.has(sq.coord);

              let ringClass = '';
              if (isSelected) {
                ringClass = 'ring-2 ring-inset ring-sky-400';
              } else if (isBlunderDanger) {
                ringClass = 'ring-2 ring-inset ring-rose-500';
              } else if (isLastMove) {
                ringClass = 'ring-2 ring-inset ring-amber-400/80';
              }

              return (
                <button
                  key={sq.coord}
                  type="button"
                  aria-label={sq.coord}
                  aria-pressed={isSelected}
                  data-piece={sq.pieceCode ?? undefined}
                  data-legal-target={isLegalTarget ? 'true' : undefined}
                  data-last-move={isLastMove ? 'true' : undefined}
                  onClick={() => store.tapSquare(sq.coord)}
                  className={`relative flex h-full w-full items-center justify-center text-[clamp(14px,4.4vh,34px)] leading-none ${
                    sq.isLight
                      ? 'bg-[#e8dcc4] text-slate-900'
                      : 'bg-[#7d9468] text-slate-950'
                  } ${ringClass}`}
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
                  {isLegalTarget && (
                    <span
                      aria-hidden="true"
                      className={`pointer-events-none absolute rounded-full ${
                        sq.glyph
                          ? 'inset-1 border-2 border-sky-400/85'
                          : 'h-2.5 w-2.5 bg-sky-500/75'
                      }`}
                    />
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

          {visualAids.ad && selectedControl && (
            <div
              id={ANCHORS.playArenaAdPill}
              role="status"
              className="absolute bottom-1.5 left-1/2 z-10 max-w-[calc(100%-0.5rem)] -translate-x-1/2 truncate rounded-full border border-sky-400 bg-slate-950/95 px-2.5 py-1 text-[10px] font-bold whitespace-nowrap text-slate-100 shadow-lg"
            >
              {t.formatAdPill(
                selectedControl.square,
                selectedControl.attackers,
                selectedControl.defenders,
                selectedControl.tradeOutcome,
                selectedControl.netTradeValue,
              )}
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
          {gameState.pendingBlunder && (
            <article
              id={ANCHORS.coachCornerBlunderAlert}
              role="alert"
              className="rounded-xl border border-rose-400/80 border-l-4 border-l-rose-500 bg-rose-950/75 px-2.5 py-2 text-xs leading-snug text-slate-100"
            >
              <div className="mb-1 flex items-center justify-between gap-2 text-[10px] font-bold text-rose-200">
                <span>{t.blunderTitle}</span>
                <span>{gameState.pendingBlunder.playedMoveSan}</span>
              </div>
              <p className="m-0">
                {t.formatBlunderSummary(
                  gameState.pendingBlunder.playedMoveSan,
                  gameState.pendingBlunder.cpDelta,
                  gameState.pendingBlunder.reasons,
                  gameState.pendingBlunder.hangingSquares,
                )}
              </p>
              {gameState.pendingBlunder.bestMoveUci && (
                <p className="mt-1 mb-0 text-[11px] font-semibold text-emerald-300">
                  {t.formatBlunderSuggestion(
                    gameState.pendingBlunder.bestMoveSan,
                    gameState.pendingBlunder.bestMoveUci,
                  )}
                </p>
              )}
              <div className="mt-2 flex flex-wrap gap-1.5">
                <button
                  type="button"
                  onClick={handleRewind}
                  className="min-h-[28px] rounded-lg border border-amber-300 bg-amber-400 px-2.5 py-1 text-[11px] font-bold text-slate-950 hover:bg-amber-300"
                >
                  {t.rewindMoveBtn}
                </button>
                <button
                  type="button"
                  onClick={() => {
                    void store.keepBlunderAndContinue();
                  }}
                  className="min-h-[28px] rounded-lg border border-slate-500 bg-slate-800 px-2.5 py-1 text-[11px] font-semibold text-slate-100 hover:bg-slate-700"
                >
                  {t.keepMoveBtn}
                </button>
              </div>
            </article>
          )}

          {isBusy && (
            <div
              role="status"
              aria-busy="true"
              className="rounded-lg border border-sky-500/40 bg-sky-950/60 px-2.5 py-1.5 text-[11px] font-semibold text-sky-200"
            >
              {gameState.status === 'evaluating_player'
                ? t.statusEvaluating
                : t.statusAiThinking}
            </div>
          )}

          {gameState.feed.map((entry) => {
            if (entry.kind === 'game_over') {
              return (
                <article
                  key={entry.id}
                  className="rounded-xl border border-emerald-500/60 bg-emerald-950/50 px-2.5 py-2 text-xs leading-snug text-slate-100"
                >
                  <p className="m-0 font-semibold">
                    {t.gameOverOutcomes[entry.outcome]}
                  </p>
                  <div className="mt-1.5">
                    <button
                      type="button"
                      onClick={handleNewGame}
                      className="min-h-[28px] rounded-lg border border-emerald-400 bg-emerald-500 px-2.5 py-1 text-[11px] font-bold text-slate-950 hover:bg-emerald-400"
                    >
                      {t.newGameBtn}
                    </button>
                  </div>
                </article>
              );
            }

            if (entry.kind === 'ai_move') {
              return (
                <article
                  key={entry.id}
                  className="rounded-xl border border-slate-700 border-l-4 border-l-sky-400 bg-slate-800 px-2.5 py-2 text-xs leading-snug text-slate-100"
                >
                  <div className="mb-0.5 flex items-center justify-between text-[10px] font-bold text-slate-400">
                    <span>{t.coachNames[persona]}</span>
                    <span>Lv{entry.level}</span>
                  </div>
                  <p className="m-0">{t.formatAiMoveFeed(entry.moveSan, entry.level)}</p>
                </article>
              );
            }

            if (entry.kind === 'rewind') {
              return (
                <article
                  key={entry.id}
                  className="rounded-xl border border-amber-500/40 bg-amber-950/40 px-2.5 py-1.5 text-[11px] leading-snug text-amber-100"
                >
                  <p className="m-0">{t.formatRewindFeed(entry.moveSan)}</p>
                </article>
              );
            }

            return (
              <article
                key={entry.id}
                className="rounded-xl border border-rose-500/50 bg-rose-950/40 px-2.5 py-1.5 text-[11px] leading-snug text-rose-100"
              >
                <p className="m-0">{entry.message}</p>
              </article>
            );
          })}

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
            aria-busy={isAnalyzingHint}
            disabled={isAnalyzingHint || isBusy}
            onClick={() => {
              void handleHintClick();
            }}
            className="flex min-h-[32px] items-center justify-center rounded-lg border border-slate-600 bg-slate-700 px-1 text-[10px] font-bold text-slate-100 hover:bg-slate-600 disabled:opacity-60"
          >
            {t.hintBtn}
          </button>
          <button
            type="button"
            onClick={() => onNotify(t.toasts.coachScaffoldHint, 'info')}
            className="flex min-h-[32px] items-center justify-center rounded-lg border border-slate-600 bg-slate-700 px-1 text-[10px] font-bold text-slate-100 hover:bg-slate-600"
          >
            {t.whyBtn}
          </button>
          <button
            type="button"
            disabled={!gameState.canRewind}
            onClick={handleRewind}
            className={`flex min-h-[32px] items-center justify-center rounded-lg border px-1 text-[10px] font-bold disabled:opacity-50 ${
              gameState.pendingBlunder
                ? 'border-amber-300 bg-amber-400 text-slate-950 hover:bg-amber-300'
                : 'border-slate-600 bg-slate-700 text-slate-100 hover:bg-slate-600'
            }`}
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
