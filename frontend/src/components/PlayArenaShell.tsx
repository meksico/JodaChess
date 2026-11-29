import { useCallback, useEffect, useMemo, useRef, useState } from 'react';
import { createWebAudioSoundFx, type SoundFxPort } from '../audio/soundFx';
import {
  computeCapturedSinceStart,
  resolveActiveBoardArrows,
} from '../domain/boardGeometry';
import type { ArrowHint } from '../domain/chessTypes';
import { getEtudeDefinition, getNextEtudeId } from '../domain/etudes';
import {
  analyzePosition,
  STANDARD_START_FEN,
  uciToSan,
} from '../domain/tacticalFacts';
import { createStockfishEngine } from '../engine/stockfishWorker';
import { useDismissibleOverlay } from '../hooks/useDismissibleOverlay';
import type { ChessEnginePort } from '../ports/chessEnginePort';
import { ANCHORS } from '../shared/anchors';
import type { CopyDictionary } from '../shared/i18n';
import { ETUDE_IDS, type AppRoute, type EtudeId, type SparringLevel } from '../shared/routes';
import type { Lang, Persona, ToastTone, UserSession, VisualAidsState } from '../shared/types';
import { APP_VERSION } from '../shared/version';
import { useGameStore, type GameStoreEvent } from '../state/gameStore';
import { ArenaHudBar } from './ArenaHudBar';
import { ChessBoard } from './ChessBoard';

interface PlayArenaShellProps {
  t: CopyDictionary;
  lang: Lang;
  persona: Persona;
  visualAids: VisualAidsState;
  route: Extract<AppRoute, { name: 'play' }>;
  user: UserSession;
  engine?: ChessEnginePort;
  soundFx?: SoundFxPort;
  solvedEtudes?: readonly EtudeId[];
  onEtudeSolved?: (id: EtudeId) => void;
  onNavigate: (next: AppRoute) => void;
  onToggleLang: () => void;
  onTogglePersona: () => void;
  onToggleVisualAid: (key: keyof VisualAidsState) => void;
  onSignOut: () => void;
  onNotify: (message: string, tone?: ToastTone) => void;
}

export function PlayArenaShell({
  t,
  lang,
  persona,
  visualAids,
  route,
  user,
  engine,
  soundFx,
  solvedEtudes = [],
  onEtudeSolved,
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
  const [hintArrows, setHintArrows] = useState<ArrowHint[]>([]);

  const accountTriggerRef = useRef<HTMLButtonElement | null>(null);
  const accountPopoverRef = useRef<HTMLDivElement | null>(null);
  const ownedEngineRef = useRef<ChessEnginePort | null>(null);
  const ownedSoundFxRef = useRef<SoundFxPort | null>(null);
  const hintRequestIdRef = useRef(0);
  const mountedRef = useRef(true);

  if (!engine && !ownedEngineRef.current) {
    ownedEngineRef.current = createStockfishEngine();
  }
  const activeEngine = engine ?? ownedEngineRef.current!;

  if (!soundFx && !ownedSoundFxRef.current) {
    ownedSoundFxRef.current = createWebAudioSoundFx({
      enabled: visualAids.sound,
    });
  }
  const activeSoundFx = soundFx ?? ownedSoundFxRef.current!;

  useEffect(() => {
    activeSoundFx.setEnabled(visualAids.sound);
  }, [activeSoundFx, visualAids.sound]);

  useEffect(() => {
    mountedRef.current = true;
    return () => {
      mountedRef.current = false;
      ownedEngineRef.current?.terminate();
      ownedEngineRef.current = null;
      ownedSoundFxRef.current?.dispose();
      ownedSoundFxRef.current = null;
    };
  }, []);

  const handleStoreEvent = useCallback(
    (event: GameStoreEvent) => {
      switch (event.type) {
        case 'blunder_detected':
          activeSoundFx.play('blunder');
          onNotify(t.toasts.blunderDetected(event.blunder.playedMoveSan), 'warning');
          break;
        case 'engine_error':
          onNotify(t.toasts.aiError, 'error');
          break;
        case 'move_played':
          activeSoundFx.play(
            event.isCheckmate ? 'win' : event.captured ? 'capture' : 'move',
          );
          break;
        case 'etude_solved':
          activeSoundFx.play('win');
          onEtudeSolved?.(event.etudeId);
          onNotify(t.toasts.etudeSolved(event.moveSan), 'success');
          break;
        case 'etude_trap':
          activeSoundFx.play('blunder');
          onNotify(t.toasts.etudeTrap(event.moveSan), 'warning');
          break;
        case 'etude_try_again':
          activeSoundFx.play(event.captured ? 'capture' : 'move');
          onNotify(t.toasts.etudeTryAgain(event.moveSan), 'info');
          break;
      }
    },
    [activeSoundFx, onEtudeSolved, onNotify, t],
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
    isOpen: accountOpen,
    onClose: closeAccount,
    containerRef: accountPopoverRef,
    triggerRef: accountTriggerRef,
  });

  const activeFen = gameState.fen;
  useEffect(() => {
    setHintArrows([]);
  }, [activeFen]);

  const tacticalSummary = useMemo(() => analyzePosition(activeFen), [activeFen]);
  const initialScenarioFen =
    route.mode === 'etude' ? t.etudes[route.id].fen : STANDARD_START_FEN;
  const captured = useMemo(
    () => computeCapturedSinceStart(initialScenarioFen, activeFen),
    [initialScenarioFen, activeFen],
  );

  const inspectedControl = gameState.selectedSquare
    ? tacticalSummary.attackerDefenderMap[gameState.selectedSquare] ?? null
    : null;

  const latestHistoryEntry = gameState.history[gameState.history.length - 1] ?? null;
  const lastAiMove = useMemo(
    () =>
      latestHistoryEntry && latestHistoryEntry.playedBy === 'ai'
        ? { from: latestHistoryEntry.from, to: latestHistoryEntry.to }
        : null,
    [latestHistoryEntry],
  );

  const activeArrows = useMemo(
    () =>
      resolveActiveBoardArrows({
        pendingBlunder: gameState.pendingBlunder,
        hintArrows,
        etudeArrows: gameState.etudeAttempt?.arrows,
        tacticalSummary,
        lastAiMove,
        inspectedControl,
        showInspectionArrows: visualAids.ad,
      }),
    [
      gameState.pendingBlunder,
      gameState.etudeAttempt,
      hintArrows,
      tacticalSummary,
      lastAiMove,
      inspectedControl,
      visualAids.ad,
    ],
  );

  const handleHintClick = async () => {
    if (route.mode === 'etude') {
      const etude = getEtudeDefinition(route.id);
      if (gameState.status === 'etude_retry') {
        store.resetEtude();
      }
      setHintArrows([...etude.hintArrows]);
      const bestSan = uciToSan(etude.fen, etude.hintMoveUci);
      onNotify(t.toasts.engineHint(bestSan, etude.hintMoveUci), 'info');
      return;
    }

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
        setHintArrows([]);
        onNotify(t.toasts.engineNoMoves, 'info');
        return;
      }
      if (result.bestMove.length >= 4) {
        setHintArrows([
          {
            from: result.bestMove.slice(0, 2),
            to: result.bestMove.slice(2, 4),
            color: 'green',
          },
        ]);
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
      gameState.etudeAttempt?.playedMoveSan ??
      gameState.history[gameState.history.length - 1]?.moveSan ??
      null;
    const ok = store.rewind();
    if (ok) {
      activeSoundFx.play('move');
      onNotify(t.toasts.rewindSuccess(rewoundSan), 'info');
    } else {
      onNotify(t.toasts.rewindUnavailable, 'info');
    }
  };

  const handleRetryEtude = () => {
    setHintArrows([]);
    store.resetEtude();
    onNotify(t.toasts.etudeReset, 'info');
  };

  const handleNewGame = () => {
    setHintArrows([]);
    store.resetGame();
    onNotify(t.toasts.newGameStarted, 'info');
  };

  const currentScenarioValue =
    route.mode === 'etude' ? route.id : 'sparring';

  const handleScenarioChange = (value: string) => {
    setHintArrows([]);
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
  const nextEtudeId = route.mode === 'etude' ? getNextEtudeId(route.id) : null;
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
        <ArenaHudBar
          t={t}
          currentScenarioValue={currentScenarioValue}
          materialBalance={tacticalSummary.materialBalance}
          capturedByWhite={captured.capturedByWhite}
          visualAids={visualAids}
          solvedEtudes={solvedEtudes}
          aidsOpen={aidsOpen}
          onToggleAids={() => setAidsOpen((prev) => !prev)}
          onCloseAids={closeAids}
          onScenarioChange={handleScenarioChange}
          onToggleVisualAid={onToggleVisualAid}
        />

        <ChessBoard
          t={t}
          tacticalSummary={tacticalSummary}
          selectedSquare={gameState.selectedSquare}
          legalTargets={gameState.legalTargets}
          lastMove={gameState.lastMove}
          pendingBlunder={gameState.pendingBlunder}
          arrows={activeArrows}
          visualAids={visualAids}
          onTapSquare={(sq) => store.tapSquare(sq)}
          onClearSelection={() => store.clearSelection()}
          suppressEscape={aidsOpen || accountOpen}
        />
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

        <div
          id={ANCHORS.coachCornerEtudeBar}
          className="flex shrink-0 items-center justify-between gap-1.5 border-b border-sky-500/25 bg-sky-500/10 px-2 py-1 text-[11px] text-slate-100"
        >
          <span className="min-w-0 truncate">{objectiveText}</span>
          {route.mode === 'etude' ? (
            <div className="flex shrink-0 items-center gap-1">
              <span
                aria-label={t.etudeProgressAria(solvedEtudes.length, 5)}
                className="rounded bg-slate-800 px-1.5 py-0.5 text-[10px] font-bold text-emerald-300"
              >
                {solvedEtudes.length}/5 ✓
              </span>
              {gameState.etudeAttempt !== null && (
                <button
                  type="button"
                  onClick={handleRetryEtude}
                  className="rounded border border-slate-600 bg-slate-800 px-1.5 py-0.5 text-[10px] font-bold text-slate-100 hover:bg-slate-700"
                >
                  {t.retryEtudeBtn}
                </button>
              )}
              {gameState.status === 'etude_solved' && nextEtudeId !== null && (
                <button
                  type="button"
                  onClick={() =>
                    onNavigate({ name: 'play', mode: 'etude', id: nextEtudeId })
                  }
                  className="rounded border border-emerald-400 bg-emerald-500 px-1.5 py-0.5 text-[10px] font-bold text-slate-950 hover:bg-emerald-400"
                >
                  {t.nextEtudeBtn}
                </button>
              )}
            </div>
          ) : (
            <span className="shrink-0 rounded bg-slate-800 px-1.5 py-0.5 text-[10px] font-semibold text-sky-300">
              v{APP_VERSION}
            </span>
          )}
        </div>

        <div
          id={ANCHORS.coachCornerFeed}
          aria-live="polite"
          className="flex min-h-0 flex-1 flex-col gap-1.5 overflow-y-auto px-2 py-1.5"
        >
          {route.mode === 'etude' && gameState.etudeAttempt && (
            <article
              id={ANCHORS.coachCornerEtudeResult}
              role="status"
              data-outcome={gameState.etudeAttempt.outcome}
              className={`rounded-xl border border-l-4 px-2.5 py-2 text-xs leading-snug text-slate-100 ${
                gameState.etudeAttempt.outcome === 'solved'
                  ? 'border-emerald-400/80 border-l-emerald-500 bg-emerald-950/60'
                  : gameState.etudeAttempt.outcome === 'trap'
                    ? 'border-rose-400/80 border-l-rose-500 bg-rose-950/70'
                    : 'border-amber-400/80 border-l-amber-500 bg-amber-950/55'
              }`}
            >
              <div className="mb-1 flex items-center justify-between gap-2 text-[10px] font-bold">
                <span>
                  {gameState.etudeAttempt.outcome === 'solved'
                    ? t.etudeSolvedTitle
                    : gameState.etudeAttempt.outcome === 'trap'
                      ? t.etudeTrapTitle
                      : t.etudeTryAgainTitle}
                </span>
                <span>{gameState.etudeAttempt.playedMoveSan}</span>
              </div>
              <p className="m-0">
                {t.etudeFeedback[gameState.etudeAttempt.feedbackKey][persona]}
              </p>
              {gameState.etudeAttempt.outcome === 'solved' &&
                solvedEtudes.length >= 5 && (
                  <p className="mt-1 mb-0 text-[11px] font-semibold text-emerald-300">
                    {t.allEtudesCompletedBanner}
                  </p>
                )}
              <div className="mt-2 flex flex-wrap gap-1.5">
                {gameState.etudeAttempt.outcome === 'solved' &&
                  (nextEtudeId !== null ? (
                    <button
                      type="button"
                      onClick={() =>
                        onNavigate({
                          name: 'play',
                          mode: 'etude',
                          id: nextEtudeId,
                        })
                      }
                      className="min-h-[28px] rounded-lg border border-emerald-400 bg-emerald-500 px-2.5 py-1 text-[11px] font-bold text-slate-950 hover:bg-emerald-400"
                    >
                      {t.nextEtudeBtn}
                    </button>
                  ) : (
                    <button
                      type="button"
                      onClick={() =>
                        onNavigate({
                          name: 'play',
                          mode: 'sparring',
                          level: 1,
                        })
                      }
                      className="min-h-[28px] rounded-lg border border-sky-400 bg-sky-500 px-2.5 py-1 text-[11px] font-bold text-slate-950 hover:bg-sky-400"
                    >
                      {t.startSparringBtn}
                    </button>
                  ))}
                <button
                  type="button"
                  onClick={handleRetryEtude}
                  className="min-h-[28px] rounded-lg border border-slate-500 bg-slate-800 px-2.5 py-1 text-[11px] font-semibold text-slate-100 hover:bg-slate-700"
                >
                  {t.retryEtudeBtn}
                </button>
                {gameState.etudeAttempt.outcome !== 'solved' && (
                  <button
                    type="button"
                    onClick={() => {
                      void handleHintClick();
                    }}
                    className="min-h-[28px] rounded-lg border border-emerald-400/70 bg-emerald-950/70 px-2.5 py-1 text-[11px] font-semibold text-emerald-200 hover:bg-emerald-900"
                  >
                    {t.hintBtn}
                  </button>
                )}
              </div>
            </article>
          )}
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

            if (entry.kind === 'etude_feedback') {
              return null;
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
            <p className="m-0">
              {route.mode === 'etude'
                ? t.etudes[route.id].intro[persona]
                : t.coachWelcome[persona]}
            </p>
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
