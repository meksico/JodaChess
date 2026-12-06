import { useCallback, useEffect, useMemo, useRef, useState } from 'react';
import { defaultApiAdapter } from '../adapters/httpApiAdapter';
import { createWebAudioSoundFx, type SoundFxPort } from '../audio/soundFx';
import {
  computeCapturedSinceStart,
  resolveActiveBoardArrows,
} from '../domain/boardGeometry';
import type { ArrowHint, BackendTacticalFactsPayload } from '../domain/chessTypes';
import { getEtudeDefinition, getNextEtudeId } from '../domain/etudes';
import { extractScorecardFromGame } from '../domain/scorecard5d';
import {
  analyzePosition,
  positionSummaryToBackendFacts,
  STANDARD_START_FEN,
  toBackendTacticalFacts,
  uciToSan,
} from '../domain/tacticalFacts';
import { createStockfishEngine } from '../engine/stockfishWorker';
import { useDismissibleOverlay } from '../hooks/useDismissibleOverlay';
import type { ApiPort } from '../ports/apiPort';
import type { ChessEnginePort } from '../ports/chessEnginePort';
import { ANCHORS } from '../shared/anchors';
import type { CopyDictionary } from '../shared/i18n';
import { ETUDE_IDS, type AppRoute, type EtudeId, type SparringLevel } from '../shared/routes';
import type {
  CoachCommentCard,
  CoachCommentRequest,
  CoachDeliveryMode,
  CoachTrigger,
  DebriefNote,
  FeedbackReaction,
  GamificationSummaryResponse,
  Lang,
  NewlyUnlockedBadge,
  Persona,
  Scores5D,
  ToastTone,
  UserSession,
  VisualAidsState,
} from '../shared/types';
import { useGameStore, type GameStoreEvent, type MoveHistoryRecord } from '../state/gameStore';
import { ArenaHudBar } from './ArenaHudBar';
import { ChessBoard } from './ChessBoard';
import { CoachCorner, type CoachTimelineEntry } from './CoachCorner';

interface PlayArenaShellProps {
  t: CopyDictionary;
  lang: Lang;
  persona: Persona;
  visualAids: VisualAidsState;
  route: Extract<AppRoute, { name: 'play' }>;
  user: UserSession;
  api?: ApiPort;
  engine?: ChessEnginePort;
  soundFx?: SoundFxPort;
  solvedEtudes?: readonly EtudeId[];
  lastSavedGameId?: string | null;
  onEtudeSolved?: (id: EtudeId) => void;
  onGameSaved?: (
    gameId: string,
    scores5d: Scores5D,
    debriefNotes: readonly DebriefNote[],
  ) => void;
  onNavigate: (next: AppRoute) => void;
  onToggleLang: () => void;
  onTogglePersona: () => void;
  onToggleVisualAid: (key: keyof VisualAidsState) => void;
  onSignOut: () => void;
  onNotify: (message: string, tone?: ToastTone) => void;
  gamificationSummary?: GamificationSummaryResponse | null;
  onOpenSettings?: () => void;
  onBadgesUnlocked?: (badges: readonly NewlyUnlockedBadge[]) => void;
  onRefreshGamification?: () => void;
}

interface CardReactionState {
  simplerExpanded: boolean;
  simplerTextOverride?: string;
  reactions: Partial<Record<FeedbackReaction, boolean>>;
}

interface LastCoachRequestContext {
  target: 'ai_move' | 'blunder' | 'card';
  id: string;
  request: CoachCommentRequest;
}

function buildGameSessionId(route: Extract<AppRoute, { name: 'play' }>): string {
  const rand = Math.random().toString(36).slice(2, 8);
  return route.mode === 'etude'
    ? `etude-${route.id}-${Date.now()}-${rand}`
    : `sparring-${Date.now()}-${rand}`;
}

function resolvePlayerMoveTrigger(record: MoveHistoryRecord): CoachTrigger | null {
  const { motif, capturedValue } = record.facts;
  if (motif === 'missed_opportunity') {
    return 'missed';
  }
  if (
    motif === 'fork' ||
    motif === 'checkmate' ||
    motif === 'back_rank_mate' ||
    capturedValue >= 3
  ) {
    return 'brilliant';
  }
  return null;
}

export function PlayArenaShell({
  t,
  lang,
  persona,
  visualAids,
  route,
  user,
  api = defaultApiAdapter,
  engine,
  soundFx,
  solvedEtudes = [],
  lastSavedGameId = null,
  onEtudeSolved,
  onGameSaved,
  onNavigate,
  onToggleLang,
  onTogglePersona,
  onToggleVisualAid,
  onSignOut,
  onNotify,
  gamificationSummary = null,
  onOpenSettings,
  onBadgesUnlocked,
  onRefreshGamification,
}: PlayArenaShellProps) {
  const [aidsOpen, setAidsOpen] = useState(false);
  const [accountOpen, setAccountOpen] = useState(false);
  const [isAnalyzingHint, setIsAnalyzingHint] = useState(false);
  const [isAskingWhy, setIsAskingWhy] = useState(false);
  const [isFinishingGame, setIsFinishingGame] = useState(false);
  const [hintArrows, setHintArrows] = useState<ArrowHint[]>([]);
  const [coachArrows, setCoachArrows] = useState<ArrowHint[]>([]);
  const [deliveryMode, setDeliveryMode] = useState<CoachDeliveryMode>('live');
  const [deferredDebriefCount, setDeferredDebriefCount] = useState(0);
  const [debriefNotes, setDebriefNotes] = useState<DebriefNote[]>([]);
  const [coachCards, setCoachCards] = useState<Array<{ seq: number; card: CoachCommentCard }>>([]);
  const [aiCommentByFeedId, setAiCommentByFeedId] = useState<Record<string, CoachCommentCard>>({});
  const [blunderCard, setBlunderCard] = useState<CoachCommentCard | null>(null);
  const [welcomeState, setWelcomeState] = useState<CardReactionState>({
    simplerExpanded: false,
    reactions: {},
  });
  const [etudeReactionState, setEtudeReactionState] = useState<CardReactionState>({
    simplerExpanded: false,
    reactions: {},
  });

  const accountTriggerRef = useRef<HTMLButtonElement | null>(null);
  const accountPopoverRef = useRef<HTMLDivElement | null>(null);
  const ownedEngineRef = useRef<ChessEnginePort | null>(null);
  const ownedSoundFxRef = useRef<SoundFxPort | null>(null);
  const hintRequestIdRef = useRef(0);
  const coachRequestCounterRef = useRef(0);
  const refreshRequestCounterRef = useRef(0);
  const mountedRef = useRef(true);
  const seqRef = useRef(0);
  const feedSeqMapRef = useRef<Record<string, number>>({});
  const gameIdRef = useRef<string>(buildGameSessionId(route));
  const lastCoachRequestRef = useRef<LastCoachRequestContext | null>(null);
  const langRef = useRef<Lang>(lang);
  const personaRef = useRef<Persona>(persona);
  const deliveryModeRef = useRef<CoachDeliveryMode>(deliveryMode);
  const prevScenarioKeyRef = useRef<string>(route.mode === 'etude' ? route.id : 'sparring');
  const prevLangPersonaRef = useRef<{ lang: Lang; persona: Persona }>({ lang, persona });

  langRef.current = lang;
  personaRef.current = persona;
  deliveryModeRef.current = deliveryMode;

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

  const resetCoachSessionState = useCallback(
    (nextRoute: Extract<AppRoute, { name: 'play' }>) => {
      coachRequestCounterRef.current += 1;
      refreshRequestCounterRef.current += 1;
      gameIdRef.current = buildGameSessionId(nextRoute);
      lastCoachRequestRef.current = null;
      feedSeqMapRef.current = {};
      setCoachArrows([]);
      setDeferredDebriefCount(0);
      setDebriefNotes([]);
      setCoachCards([]);
      setAiCommentByFeedId({});
      setBlunderCard(null);
      setWelcomeState({ simplerExpanded: false, reactions: {} });
      setEtudeReactionState({ simplerExpanded: false, reactions: {} });
    },
    [],
  );

  const scenarioKey = route.mode === 'etude' ? route.id : 'sparring';
  useEffect(() => {
    if (prevScenarioKeyRef.current !== scenarioKey) {
      prevScenarioKeyRef.current = scenarioKey;
      resetCoachSessionState(route);
    }
  }, [resetCoachSessionState, route, scenarioKey]);

  const requestAndAttachCoachCard = useCallback(
    async (params: {
      target: 'ai_move' | 'blunder' | 'card';
      id: string;
      kind: CoachCommentCard['kind'];
      request: CoachCommentRequest;
      headline?: string;
    }) => {
      const reqId = coachRequestCounterRef.current + 1;
      coachRequestCounterRef.current = reqId;
      lastCoachRequestRef.current = {
        target: params.target,
        id: params.id,
        request: params.request,
      };
      try {
        const res = await api.requestCoachComment(params.request);
        if (!mountedRef.current) {
          return;
        }
        if (!res.triggered || !res.text) {
          return;
        }
        const builtCard: CoachCommentCard = {
          id: params.id,
          kind: params.kind,
          moveSan: params.request.moveSan,
          fen: params.request.fen,
          level: params.request.level,
          actor: params.request.actor,
          trigger: params.request.trigger,
          persona: params.request.persona,
          lang: params.request.lang,
          mode: res.mode,
          text: res.text,
          simplerText: res.simplerText,
          arrows: res.arrows,
          tacticalFacts: params.request.tacticalFacts,
          simplerExpanded: false,
          reactions: {},
          headline: params.headline,
          fallbackReason: res.fallbackReason ?? null,
        };

        if (params.target === 'ai_move') {
          setAiCommentByFeedId((prev) => ({
            ...prev,
            [params.id]: builtCard,
          }));
        } else if (params.target === 'blunder') {
          setBlunderCard(builtCard);
        } else {
          seqRef.current += 1;
          const nextSeq = seqRef.current;
          setCoachCards((prev) => [{ seq: nextSeq, card: builtCard }, ...prev]);
        }
      } catch {
        if (mountedRef.current && coachRequestCounterRef.current === reqId) {
          onNotify(t.toasts.coachError, 'warning');
        }
      }
    },
    [api, onNotify, t.toasts.coachError],
  );

  const handleStoreEvent = useCallback(
    (event: GameStoreEvent) => {
      const currentLang = langRef.current;
      const currentPersona = personaRef.current;
      const currentDelivery = deliveryModeRef.current;

      switch (event.type) {
        case 'blunder_detected': {
          activeSoundFx.play('blunder');
          onNotify(t.toasts.blunderDetected(event.blunder.playedMoveSan), 'warning');
          if (currentDelivery === 'debrief') {
            setDeferredDebriefCount((count) => count + 1);
            setDebriefNotes((prev) => [
              ...prev,
              {
                id: `debrief-blunder-${event.record.ply}-${Date.now()}`,
                moveSan: event.blunder.playedMoveSan,
                kind: 'blunder',
                summary: t.formatBlunderSummary(
                  event.blunder.playedMoveSan,
                  event.blunder.cpDelta,
                  event.blunder.reasons,
                  event.blunder.hangingSquares,
                ),
              },
            ]);
            break;
          }
          const blunderRequest: CoachCommentRequest = {
            fen: event.blunder.blunderFen,
            moveSan: event.blunder.playedMoveSan,
            actor: 'player',
            trigger: 'blunder',
            persona: currentPersona,
            lang: currentLang,
            level: event.level,
            tacticalFacts: toBackendTacticalFacts(event.record.facts),
          };
          void requestAndAttachCoachCard({
            target: 'blunder',
            id: `blunder-${event.record.ply}`,
            kind: 'blunder',
            request: blunderRequest,
          });
          break;
        }
        case 'engine_error':
          onNotify(t.toasts.aiError, 'error');
          break;
        case 'move_played': {
          activeSoundFx.play(
            event.isCheckmate ? 'win' : event.captured ? 'capture' : 'move',
          );
          if (event.playedBy === 'ai') {
            if (currentDelivery === 'debrief') {
              setDeferredDebriefCount((count) => count + 1);
              setDebriefNotes((prev) => [
                ...prev,
                {
                  id: `debrief-ai-${event.record.ply}-${Date.now()}`,
                  moveSan: event.record.moveSan,
                  kind: 'ai_move',
                  summary: t.formatAiMoveFeed(event.record.moveSan, event.level),
                },
              ]);
              break;
            }
            if (event.feedEntryId) {
              const aiRequest: CoachCommentRequest = {
                fen: event.record.afterFen,
                moveSan: event.record.moveSan,
                actor: 'ai',
                trigger: 'ai_move',
                persona: currentPersona,
                lang: currentLang,
                level: event.level,
                tacticalFacts: toBackendTacticalFacts(event.record.facts),
              };
              void requestAndAttachCoachCard({
                target: 'ai_move',
                id: event.feedEntryId,
                kind: 'ai_move',
                request: aiRequest,
              });
            }
            break;
          }

          const selectiveTrigger = resolvePlayerMoveTrigger(event.record);
          if (selectiveTrigger) {
            if (currentDelivery === 'debrief') {
              setDeferredDebriefCount((count) => count + 1);
              setDebriefNotes((prev) => [
                ...prev,
                {
                  id: `debrief-${selectiveTrigger}-${event.record.ply}-${Date.now()}`,
                  moveSan: event.record.moveSan,
                  kind: selectiveTrigger === 'missed' ? 'missed' : 'brilliant',
                  summary:
                    selectiveTrigger === 'missed'
                      ? t.coachCardTitles.missed
                      : t.coachCardTitles.brilliant,
                },
              ]);
              break;
            }
            if (selectiveTrigger === 'missed' && event.record.facts.arrows.length > 0) {
              setCoachArrows(event.record.facts.arrows);
            }
            const playerRequest: CoachCommentRequest = {
              fen: event.record.afterFen,
              moveSan: event.record.moveSan,
              actor: 'player',
              trigger: selectiveTrigger,
              persona: currentPersona,
              lang: currentLang,
              level: event.level,
              tacticalFacts: toBackendTacticalFacts(event.record.facts),
            };
            void requestAndAttachCoachCard({
              target: 'card',
              id: `player-${selectiveTrigger}-${event.record.ply}`,
              kind: selectiveTrigger === 'missed' ? 'missed' : 'brilliant',
              request: playerRequest,
            });
          }
          break;
        }
        case 'etude_solved':
          activeSoundFx.play('win');
          setEtudeReactionState({ simplerExpanded: false, reactions: {} });
          onEtudeSolved?.(event.etudeId);
          onNotify(t.toasts.etudeSolved(event.moveSan), 'success');
          break;
        case 'etude_trap':
          activeSoundFx.play('blunder');
          setEtudeReactionState({ simplerExpanded: false, reactions: {} });
          onNotify(t.toasts.etudeTrap(event.moveSan), 'warning');
          break;
        case 'etude_try_again':
          activeSoundFx.play(event.captured ? 'capture' : 'move');
          setEtudeReactionState({ simplerExpanded: false, reactions: {} });
          onNotify(t.toasts.etudeTryAgain(event.moveSan), 'info');
          break;
      }
    },
    [activeSoundFx, onEtudeSolved, onNotify, requestAndAttachCoachCard, t],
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
    setCoachArrows([]);
  }, [activeFen]);

  useEffect(() => {
    const prev = prevLangPersonaRef.current;
    if (prev.lang === lang && prev.persona === persona) {
      return;
    }
    prevLangPersonaRef.current = { lang, persona };

    const lastCtx = lastCoachRequestRef.current;
    if (!lastCtx) {
      return;
    }
    const updatedReq: CoachCommentRequest = {
      ...lastCtx.request,
      lang,
      persona,
    };
    lastCoachRequestRef.current = {
      ...lastCtx,
      request: updatedReq,
    };
    const refreshId = refreshRequestCounterRef.current + 1;
    refreshRequestCounterRef.current = refreshId;

    void api
      .requestCoachComment(updatedReq)
      .then((res) => {
        if (!mountedRef.current || refreshRequestCounterRef.current !== refreshId) {
          return;
        }
        if (!res.triggered || !res.text) {
          return;
        }
        if (lastCtx.target === 'ai_move') {
          setAiCommentByFeedId((current) => {
            const existing = current[lastCtx.id];
            if (!existing) {
              return current;
            }
            return {
              ...current,
              [lastCtx.id]: {
                ...existing,
                lang,
                persona,
                mode: res.mode,
                text: res.text,
                simplerText: res.simplerText,
                arrows: res.arrows,
                fallbackReason: res.fallbackReason ?? null,
              },
            };
          });
        } else if (lastCtx.target === 'blunder') {
          setBlunderCard((current) =>
            current
              ? {
                  ...current,
                  lang,
                  persona,
                  mode: res.mode,
                  text: res.text,
                  simplerText: res.simplerText,
                  arrows: res.arrows,
                  fallbackReason: res.fallbackReason ?? null,
                }
              : current,
          );
        } else {
          setCoachCards((current) =>
            current.map((item) =>
              item.card.id === lastCtx.id
                ? {
                    ...item,
                    card: {
                      ...item.card,
                      lang,
                      persona,
                      mode: res.mode,
                      text: res.text,
                      simplerText: res.simplerText,
                      arrows: res.arrows,
                      fallbackReason: res.fallbackReason ?? null,
                    },
                  }
                : item,
            ),
          );
        }
      })
      .catch(() => {
        // Keep prior card text if refresh fails
      });
  }, [api, lang, persona]);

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
        coachArrows,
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
      coachArrows,
      hintArrows,
      tacticalSummary,
      lastAiMove,
      inspectedControl,
      visualAids.ad,
    ],
  );

  const displayLevel: SparringLevel = route.mode === 'sparring' ? route.level : 1;

  const handleHintClick = async () => {
    if (route.mode === 'etude') {
      const etude = getEtudeDefinition(route.id);
      if (gameState.status === 'etude_retry') {
        store.resetEtude();
      }
      setHintArrows([...etude.hintArrows]);
      const bestSan = uciToSan(etude.fen, etude.hintMoveUci);
      onNotify(t.toasts.engineHint(bestSan, etude.hintMoveUci), 'info');
      const facts = positionSummaryToBackendFacts(
        analyzePosition(etude.fen),
        gameState.selectedSquare,
        etude.hintArrows,
      );
      facts.bestMove = etude.hintMoveUci;
      facts.bestMoveSan = bestSan;
      void requestAndAttachCoachCard({
        target: 'card',
        id: `hint-etude-${Date.now()}`,
        kind: 'hint',
        request: {
          fen: etude.fen,
          moveSan: bestSan ?? etude.hintMoveUci,
          actor: 'player',
          trigger: 'hint',
          persona,
          lang,
          level: 1,
          tacticalFacts: facts,
        },
      });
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
      const nextHintArrows: ArrowHint[] =
        result.bestMove.length >= 4
          ? [
              {
                from: result.bestMove.slice(0, 2),
                to: result.bestMove.slice(2, 4),
                color: 'green',
              },
            ]
          : [];
      setHintArrows(nextHintArrows);
      const bestSan = uciToSan(activeFen, result.bestMove);
      onNotify(t.toasts.engineHint(bestSan, result.bestMove), 'info');
      const summary = analyzePosition(activeFen, result);
      const facts = positionSummaryToBackendFacts(
        summary,
        gameState.selectedSquare,
        nextHintArrows,
      );
      void requestAndAttachCoachCard({
        target: 'card',
        id: `hint-${Date.now()}`,
        kind: 'hint',
        request: {
          fen: activeFen,
          moveSan: bestSan ?? result.bestMove,
          actor: 'player',
          trigger: 'hint',
          persona,
          lang,
          level: displayLevel,
          tacticalFacts: facts,
        },
      });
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

  const handleWhyClick = async () => {
    if (isAskingWhy) {
      return;
    }
    setIsAskingWhy(true);
    try {
      const targetFen = latestHistoryEntry ? latestHistoryEntry.afterFen : activeFen;
      const targetMoveSan = latestHistoryEntry ? latestHistoryEntry.moveSan : 'Start';
      const targetActor = latestHistoryEntry ? latestHistoryEntry.playedBy : 'player';
      const targetFacts: BackendTacticalFactsPayload = latestHistoryEntry
        ? toBackendTacticalFacts(latestHistoryEntry.facts)
        : positionSummaryToBackendFacts(tacticalSummary, gameState.selectedSquare);

      await requestAndAttachCoachCard({
        target: 'card',
        id: `why-${Date.now()}`,
        kind: 'why',
        request: {
          fen: targetFen,
          moveSan: targetMoveSan,
          actor: targetActor,
          trigger: 'why',
          persona,
          lang,
          level: displayLevel,
          tacticalFacts: targetFacts,
        },
      });
      onNotify(t.toasts.coachExplained, 'info');
    } finally {
      if (mountedRef.current) {
        setIsAskingWhy(false);
      }
    }
  };

  const updateCardById = useCallback(
    (cardId: string, updater: (prev: CoachCommentCard) => CoachCommentCard) => {
      if (cardId === 'welcome') {
        setWelcomeState((prev) => {
          const base: CoachCommentCard = {
            id: 'welcome',
            kind: 'welcome',
            moveSan: 'Start',
            fen: activeFen,
            level: displayLevel,
            actor: 'ai',
            trigger: 'why',
            persona,
            lang,
            mode: 'fallback',
            text:
              route.mode === 'etude'
                ? t.etudes[route.id].intro[persona]
                : t.coachWelcome[persona],
            simplerText: prev.simplerTextOverride ?? t.coachWelcomeSimpler[persona],
            arrows: tacticalSummary.arrows,
            simplerExpanded: prev.simplerExpanded,
            reactions: prev.reactions,
          };
          const updated = updater(base);
          return {
            simplerExpanded: updated.simplerExpanded,
            simplerTextOverride: updated.simplerText,
            reactions: updated.reactions,
          };
        });
        return;
      }

      if (cardId === 'etude-result' && gameState.etudeAttempt) {
        setEtudeReactionState((prev) => {
          const base: CoachCommentCard = {
            id: 'etude-result',
            kind: 'etude',
            moveSan: gameState.etudeAttempt!.playedMoveSan,
            fen: activeFen,
            level: 1,
            actor: 'player',
            trigger: 'why',
            persona,
            lang,
            mode: 'fallback',
            text: t.etudeFeedback[gameState.etudeAttempt!.feedbackKey][persona],
            simplerText:
              prev.simplerTextOverride ??
              (route.mode === 'etude' ? t.etudes[route.id].objective : ''),
            arrows: gameState.etudeAttempt!.arrows,
            simplerExpanded: prev.simplerExpanded,
            reactions: prev.reactions,
          };
          const updated = updater(base);
          return {
            simplerExpanded: updated.simplerExpanded,
            simplerTextOverride: updated.simplerText,
            reactions: updated.reactions,
          };
        });
        return;
      }

      if (blunderCard && blunderCard.id === cardId) {
        setBlunderCard((prev) => (prev ? updater(prev) : prev));
        return;
      }

      if (aiCommentByFeedId[cardId]) {
        setAiCommentByFeedId((prev) => {
          const existing = prev[cardId];
          if (!existing) {
            return prev;
          }
          return { ...prev, [cardId]: updater(existing) };
        });
        return;
      }

      setCoachCards((prev) =>
        prev.map((item) =>
          item.card.id === cardId ? { ...item, card: updater(item.card) } : item,
        ),
      );
    },
    [
      activeFen,
      aiCommentByFeedId,
      blunderCard,
      displayLevel,
      gameState.etudeAttempt,
      lang,
      persona,
      route,
      t,
      tacticalSummary.arrows,
    ],
  );

  const handleReact = async (card: CoachCommentCard, reaction: FeedbackReaction) => {
    updateCardById(card.id, (current) => ({
      ...current,
      simplerExpanded: reaction === 'simpler' ? true : current.simplerExpanded,
      reactions: {
        ...current.reactions,
        [reaction]: true,
      },
    }));

    if (reaction === 'simpler' && !card.simplerText && card.tacticalFacts) {
      try {
        const res = await api.requestCoachComment({
          fen: card.fen,
          moveSan: card.moveSan,
          actor: card.actor,
          trigger: 'simpler',
          persona,
          lang,
          level: card.level,
          tacticalFacts: card.tacticalFacts,
        });
        if (mountedRef.current && res.simplerText) {
          updateCardById(card.id, (current) => ({
            ...current,
            simplerExpanded: true,
            simplerText: res.simplerText,
          }));
        }
      } catch {
        // Keep optimistic expansion
      }
    }

    if (reaction === 'arrows') {
      const arrowsToShow = card.arrows.length > 0 ? card.arrows : tacticalSummary.arrows;
      if (arrowsToShow.length > 0) {
        setCoachArrows([...arrowsToShow]);
        if (!visualAids.arrows) {
          onToggleVisualAid('arrows');
        }
        onNotify(t.toasts.coachArrowsShown, 'info');
      } else {
        onNotify(t.toasts.coachArrowsNone, 'info');
      }
    }

    try {
      await api.submitFeedbackReaction({
        gameId: gameIdRef.current,
        fen: card.fen,
        moveSan: card.moveSan,
        persona,
        lang,
        coachText: card.text,
        reaction,
      });
      if (mountedRef.current) {
        onNotify(t.toasts.reactionSaved(t.reactionLabels[reaction]), 'success');
      }
    } catch {
      if (mountedRef.current) {
        onNotify(t.toasts.reactionError, 'error');
      }
    }
  };

  const handleToggleDeliveryMode = () => {
    const nextMode: CoachDeliveryMode = deliveryMode === 'live' ? 'debrief' : 'live';
    setDeliveryMode(nextMode);
    if (nextMode === 'live') {
      setDeferredDebriefCount(0);
    }
    onNotify(t.toasts.deliveryModeChanged(nextMode), 'info');
  };

  const handleRewind = () => {
    const rewoundSan =
      gameState.pendingBlunder?.playedMoveSan ??
      gameState.etudeAttempt?.playedMoveSan ??
      gameState.history[gameState.history.length - 1]?.moveSan ??
      null;
    const ok = store.rewind();
    if (ok) {
      setBlunderCard(null);
      setCoachArrows([]);
      activeSoundFx.play('move');
      onNotify(t.toasts.rewindSuccess(rewoundSan), 'info');
    } else {
      onNotify(t.toasts.rewindUnavailable, 'info');
    }
  };

  const handleRetryEtude = () => {
    setHintArrows([]);
    setCoachArrows([]);
    setEtudeReactionState({ simplerExpanded: false, reactions: {} });
    store.resetEtude();
    onNotify(t.toasts.etudeReset, 'info');
  };

  const handleNewGame = () => {
    setHintArrows([]);
    resetCoachSessionState(route);
    store.resetGame();
    onNotify(t.toasts.newGameStarted, 'info');
  };

  const handleFinishGame = async () => {
    if (isFinishingGame) {
      return;
    }
    setIsFinishingGame(true);
    try {
      const computed = extractScorecardFromGame({
        mode: gameState.mode,
        level: displayLevel,
        etudeId: gameState.etudeId,
        history: gameState.history,
        blundersRewound: gameState.blundersRewound,
        blundersNotRewound: gameState.blundersNotRewound,
        etudeAttempt: gameState.etudeAttempt,
        feed: gameState.feed,
        lang,
      });
      const saved = await api.saveGame({
        mode: gameState.mode,
        etudeId: gameState.etudeId,
        level: displayLevel,
        pgn: computed.pgn,
        scores5d: computed.scores5d,
        highlightMove: computed.highlightMove,
        turningPoint: computed.turningPoint,
      });
      if (!mountedRef.current) {
        return;
      }
      if (saved.newlyUnlockedBadges && saved.newlyUnlockedBadges.length > 0) {
        onBadgesUnlocked?.(saved.newlyUnlockedBadges);
      } else {
        onRefreshGamification?.();
      }
      if (onGameSaved) {
        onGameSaved(saved.gameId, computed.scores5d, debriefNotes);
      } else {
        onNotify(t.toasts.gameSaved, 'success');
        onNavigate({ name: 'scorecard', gameId: saved.gameId });
      }
    } catch {
      if (mountedRef.current) {
        onNotify(t.toasts.gameSaveError, 'error');
      }
    } finally {
      if (mountedRef.current) {
        setIsFinishingGame(false);
      }
    }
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

  const nextEtudeId = route.mode === 'etude' ? getNextEtudeId(route.id) : null;
  const objectiveText =
    route.mode === 'etude'
      ? t.etudes[route.id].objective
      : t.sparringObjective;
  const isBusy =
    gameState.status === 'evaluating_player' ||
    gameState.status === 'ai_thinking';

  // Ensure every feed entry has a deterministic sequence number for newest-first interleaving
  const unseenIds: string[] = [];
  for (const entry of gameState.feed) {
    if (feedSeqMapRef.current[entry.id] === undefined) {
      unseenIds.push(entry.id);
    }
  }
  for (let i = unseenIds.length - 1; i >= 0; i -= 1) {
    seqRef.current += 1;
    feedSeqMapRef.current[unseenIds[i]] = seqRef.current;
  }

  const timeline: CoachTimelineEntry[] = [
    ...gameState.feed.map((entry) => ({
      seq: feedSeqMapRef.current[entry.id] ?? 0,
      kind: 'store' as const,
      storeEntry: entry,
    })),
    ...coachCards.map((item) => ({
      seq: item.seq,
      kind: 'coach' as const,
      coachCard: item.card,
    })),
  ].sort((a, b) => b.seq - a.seq);

  const welcomeCard: CoachCommentCard = {
    id: 'welcome',
    kind: 'welcome',
    moveSan: 'Start',
    fen: activeFen,
    level: displayLevel,
    actor: 'ai',
    trigger: 'why',
    persona,
    lang,
    mode: 'fallback',
    text:
      route.mode === 'etude'
        ? t.etudes[route.id].intro[persona]
        : t.coachWelcome[persona],
    simplerText: welcomeState.simplerTextOverride ?? t.coachWelcomeSimpler[persona],
    arrows: tacticalSummary.arrows,
    simplerExpanded: welcomeState.simplerExpanded,
    reactions: welcomeState.reactions,
  };

  const etudeCard: CoachCommentCard | null =
    route.mode === 'etude' && gameState.etudeAttempt
      ? {
          id: 'etude-result',
          kind: 'etude',
          moveSan: gameState.etudeAttempt.playedMoveSan,
          fen: activeFen,
          level: 1,
          actor: 'player',
          trigger: 'why',
          persona,
          lang,
          mode: 'fallback',
          text: t.etudeFeedback[gameState.etudeAttempt.feedbackKey][persona],
          simplerText:
            etudeReactionState.simplerTextOverride ?? t.etudes[route.id].objective,
          arrows: gameState.etudeAttempt.arrows,
          simplerExpanded: etudeReactionState.simplerExpanded,
          reactions: etudeReactionState.reactions,
        }
      : null;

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
          onOpenRoadmap={() => onNavigate({ name: 'roadmap', phase: 'phase_1' })}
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

      <CoachCorner
        t={t}
        lang={lang}
        persona={persona}
        route={route}
        user={user}
        gameState={gameState}
        solvedEtudes={solvedEtudes}
        displayLevel={displayLevel}
        nextEtudeId={nextEtudeId}
        objectiveText={objectiveText}
        isBusy={isBusy}
        isAnalyzingHint={isAnalyzingHint}
        isAskingWhy={isAskingWhy}
        isFinishingGame={isFinishingGame}
        lastSavedGameId={lastSavedGameId}
        accountOpen={accountOpen}
        accountTriggerRef={accountTriggerRef}
        accountPopoverRef={accountPopoverRef}
        deliveryMode={deliveryMode}
        deferredDebriefCount={deferredDebriefCount}
        timeline={timeline}
        aiCommentByFeedId={aiCommentByFeedId}
        blunderCard={blunderCard}
        etudeCard={etudeCard}
        welcomeCard={welcomeCard}
        onToggleAccount={() => setAccountOpen((prev) => !prev)}
        onCloseAccount={closeAccount}
        onTogglePersona={onTogglePersona}
        onToggleLang={onToggleLang}
        onCycleLevel={handleCycleLevel}
        onToggleDeliveryMode={handleToggleDeliveryMode}
        onNavigate={onNavigate}
        onSignOut={onSignOut}
        onRetryEtude={handleRetryEtude}
        onHint={() => {
          void handleHintClick();
        }}
        onWhy={() => {
          void handleWhyClick();
        }}
        onRewind={handleRewind}
        onKeepBlunder={() => {
          void store.keepBlunderAndContinue();
        }}
        onNewGame={handleNewGame}
        onFinishGame={() => {
          void handleFinishGame();
        }}
        onReact={(card, reaction) => {
          void handleReact(card, reaction);
        }}
        gamificationSummary={gamificationSummary}
        onOpenSettings={onOpenSettings}
      />
    </main>
  );
}
