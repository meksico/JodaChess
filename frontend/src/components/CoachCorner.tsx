import type { RefObject } from 'react';
import { BOT_LEVEL_ELO_LABELS } from '../domain/calibrator';
import {
  MOVE12_TRIGGER_MOVES,
  type Move12CheckInCapture,
  type Move12TriggerMove,
} from '../domain/move12CheckIn';
import type { RapidClockState } from '../domain/rapidClock';
import { ANCHORS } from '../shared/anchors';
import type { CopyDictionary } from '../shared/i18n';
import type { AppRoute, EtudeId, RapidTimeControl } from '../shared/routes';
import type {
  BotLevel,
  CoachCommentCard,
  CoachDeliveryMode,
  FeedbackReaction,
  GamificationSummaryResponse,
  Lang,
  Persona,
  UserSession,
} from '../shared/types';
import { APP_VERSION } from '../shared/version';
import type { GameFeedEntry, GameState } from '../state/gameStore';
import { FatigueBanner } from './FatigueBanner';
import { StreakHudPill } from './StreakHudPill';

const REACTION_ORDER: readonly FeedbackReaction[] = [
  'helpful',
  'simpler',
  'arrows',
  'harder',
  'confusing',
];

export interface CoachTimelineEntry {
  seq: number;
  kind: 'store' | 'coach';
  storeEntry?: GameFeedEntry;
  coachCard?: CoachCommentCard;
}

export interface CoachCornerProps {
  t: CopyDictionary;
  lang: Lang;
  persona: Persona;
  route: Extract<AppRoute, { name: 'play' }>;
  user: UserSession;
  gameState: GameState;
  solvedEtudes: readonly EtudeId[];
  displayLevel: BotLevel;
  rapidClock?: RapidClockState | null;
  nextEtudeId: EtudeId | null;
  objectiveText: string;
  isBusy: boolean;
  isAnalyzingHint: boolean;
  isAskingWhy: boolean;
  isFinishingGame?: boolean;
  lastSavedGameId?: string | null;
  accountOpen: boolean;
  accountTriggerRef: RefObject<HTMLButtonElement | null>;
  accountPopoverRef: RefObject<HTMLDivElement | null>;
  deliveryMode: CoachDeliveryMode;
  deferredDebriefCount: number;
  timeline: readonly CoachTimelineEntry[];
  aiCommentByFeedId: Readonly<Record<string, CoachCommentCard>>;
  blunderCard: CoachCommentCard | null;
  etudeCard: CoachCommentCard | null;
  welcomeCard: CoachCommentCard;
  onToggleAccount: () => void;
  onCloseAccount: () => void;
  onTogglePersona: () => void;
  onToggleLang: () => void;
  onCycleLevel: () => void;
  onToggleDeliveryMode: () => void;
  onNavigate: (next: AppRoute) => void;
  onSignOut: () => void;
  onRetryEtude: () => void;
  onHint: () => void;
  onWhy: () => void;
  onRewind: () => void;
  onKeepBlunder: () => void;
  onNewGame: () => void;
  onFinishGame: () => void;
  onToggleRapidTc?: () => void;
  onToggleRapidPause?: () => void;
  onResignRapid?: () => void;
  move12Enabled?: boolean;
  move12TriggerMove?: Move12TriggerMove;
  move12Capture?: Move12CheckInCapture | null;
  move12Triggered?: boolean;
  onToggleMove12?: () => void;
  onChangeMove12TriggerMove?: (moveNum: Move12TriggerMove) => void;
  onOpenMove12Modal?: () => void;
  onReact: (card: CoachCommentCard, reaction: FeedbackReaction) => void;
  gamificationSummary?: GamificationSummaryResponse | null;
  onOpenSettings?: () => void;
}

interface ReactionChipsBarProps {
  t: CopyDictionary;
  card: CoachCommentCard;
  onReact: (card: CoachCommentCard, reaction: FeedbackReaction) => void;
}

function ReactionChipsBar({ t, card, onReact }: ReactionChipsBarProps) {
  return (
    <div
      role="group"
      aria-label={t.reactionBarAria}
      className="mt-1.5 flex flex-wrap gap-1"
    >
      {REACTION_ORDER.map((reaction) => {
        const active = Boolean(card.reactions[reaction]);
        return (
          <button
            key={reaction}
            type="button"
            aria-pressed={active}
            aria-label={t.reactionAriaLabels[reaction]}
            onClick={() => onReact(card, reaction)}
            className={`min-h-[22px] rounded-full border px-1.5 py-0.5 text-[10px] leading-tight font-semibold transition-colors ${
              active
                ? 'border-emerald-400 bg-emerald-500/20 text-emerald-200'
                : 'border-slate-600/80 bg-slate-900/70 text-slate-300 hover:bg-slate-700 hover:text-slate-100'
            }`}
          >
            {t.reactionLabels[reaction]}
          </button>
        );
      })}
    </div>
  );
}

function ModeBadge({ t, mode }: { t: CopyDictionary; mode: CoachCommentCard['mode'] }) {
  if (mode === 'skipped') {
    return null;
  }
  const label = mode === 'gemini' ? t.coachModeBadges.gemini : t.coachModeBadges.fallback;
  return (
    <span
      className={`rounded px-1 py-0.2 text-[9px] font-semibold ${
        mode === 'gemini'
          ? 'bg-sky-500/20 text-sky-300'
          : 'bg-slate-700 text-slate-300'
      }`}
    >
      {label}
    </span>
  );
}

export function CoachCorner({
  t,
  lang,
  persona,
  route,
  user,
  gameState,
  solvedEtudes,
  displayLevel,
  rapidClock = null,
  nextEtudeId,
  objectiveText,
  isBusy,
  isAnalyzingHint,
  isAskingWhy,
  isFinishingGame = false,
  lastSavedGameId = null,
  accountOpen,
  accountTriggerRef,
  accountPopoverRef,
  deliveryMode,
  deferredDebriefCount,
  timeline,
  aiCommentByFeedId,
  blunderCard,
  etudeCard,
  welcomeCard,
  onToggleAccount,
  onCloseAccount,
  onTogglePersona,
  onToggleLang,
  onCycleLevel,
  onToggleDeliveryMode,
  onNavigate,
  onSignOut,
  onRetryEtude,
  onHint,
  onWhy,
  onRewind,
  onKeepBlunder,
  onNewGame,
  onFinishGame,
  onToggleRapidTc,
  onToggleRapidPause,
  onResignRapid,
  move12Enabled = false,
  move12TriggerMove = 12,
  move12Capture = null,
  move12Triggered = false,
  onToggleMove12,
  onChangeMove12TriggerMove,
  onOpenMove12Modal,
  onReact,
  gamificationSummary = null,
  onOpenSettings,
}: CoachCornerProps) {
  return (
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
          <StreakHudPill
            t={t}
            summary={gamificationSummary}
            onOpenBadges={() => onNavigate({ name: 'badges', family: 'ALL', rank: 'ALL' })}
            onOpenSettings={() => onOpenSettings?.()}
          />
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
            onClick={onCycleLevel}
            aria-label={
              route.mode === 'rapid_training'
                ? t.rapid.cycleRapidLevelAria(displayLevel, BOT_LEVEL_ELO_LABELS[displayLevel])
                : t.cycleDifficultyAria
            }
            className="min-h-[26px] rounded-md border border-slate-600 bg-slate-700 px-1.5 text-[10px] font-bold text-slate-100 hover:bg-slate-600"
          >
            Lv{displayLevel}
          </button>
          <button
            ref={accountTriggerRef}
            type="button"
            onClick={onToggleAccount}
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
              onClick={onCloseAccount}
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
              onCloseAccount();
              onNavigate({ name: 'roadmap', phase: 'phase_1' });
            }}
            className="rounded-lg bg-sky-500/20 px-2.5 py-1.5 text-left text-[11px] font-bold text-sky-100 hover:bg-sky-500/30"
          >
            🗺️ {t.navRoadmap}
          </button>
          <button
            type="button"
            onClick={() => {
              onCloseAccount();
              onNavigate({ name: 'woodpecker' });
            }}
            className="rounded-lg bg-emerald-500/15 px-2.5 py-1.5 text-left text-[11px] font-bold text-emerald-100 hover:bg-emerald-500/25"
          >
            {t.woodpecker.navWoodpecker}
          </button>
          <button
            type="button"
            onClick={() => {
              onCloseAccount();
              onNavigate({ name: 'badges', family: 'ALL', rank: 'ALL' });
            }}
            className="rounded-lg bg-amber-500/15 px-2.5 py-1.5 text-left text-[11px] font-bold text-amber-100 hover:bg-amber-500/25"
          >
            {t.gamification.navBadges}
          </button>
          <button
            type="button"
            onClick={() => {
              onCloseAccount();
              onNavigate({ name: 'diary', mode: 'all' });
            }}
            className="rounded-lg bg-indigo-500/15 px-2.5 py-1.5 text-left text-[11px] font-bold text-indigo-100 hover:bg-indigo-500/25"
          >
            {t.diary.navDiary}
          </button>
          {onOpenSettings && (
            <button
              type="button"
              onClick={() => {
                onCloseAccount();
                onOpenSettings();
              }}
              className="rounded-lg bg-slate-700/80 px-2.5 py-1.5 text-left text-[11px] font-semibold text-slate-100 hover:bg-slate-700"
            >
              {t.gamification.navSettings}
            </button>
          )}
          <button
            type="button"
            onClick={() => {
              onCloseAccount();
              if (lastSavedGameId) {
                onNavigate({ name: 'scorecard', gameId: lastSavedGameId });
              } else if (gameState.history.length > 0 || gameState.etudeAttempt !== null) {
                onFinishGame();
              } else {
                onNavigate({ name: 'scorecard', gameId: 'demo-game' });
              }
            }}
            className="rounded-lg bg-slate-700/80 px-2.5 py-1.5 text-left text-[11px] font-semibold text-slate-100 hover:bg-slate-700"
          >
            {t.navScorecard}
          </button>
          {user.isAdmin && (
            <button
              type="button"
              onClick={() => {
                onCloseAccount();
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
              onCloseAccount();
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
        <span className="min-w-0 flex-1 truncate">{objectiveText}</span>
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
                onClick={onRetryEtude}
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
        ) : route.mode === 'rapid_training' ? (
          <div className="flex shrink-0 items-center gap-1">
            {(() => {
              const nextTc: RapidTimeControl = route.tc === '15+10' ? '10+5' : '15+10';
              return (
                <button
                  type="button"
                  onClick={onToggleRapidTc}
                  aria-label={t.rapid.toggleTimeControlAria(nextTc)}
                  className="rounded border border-emerald-500/60 bg-emerald-950/60 px-1.5 py-0.5 text-[10px] font-bold text-emerald-200 hover:bg-emerald-900/70"
                >
                  {route.tc}
                </button>
              );
            })()}
            {onToggleMove12 && (
              <button
                type="button"
                aria-pressed={move12Enabled}
                aria-label={t.move12.toggleAria(move12Enabled)}
                onClick={onToggleMove12}
                data-testid="rapid-move12-toggle"
                className={`rounded border px-1.5 py-0.5 text-[10px] font-bold ${
                  move12Enabled
                    ? 'border-amber-400 bg-amber-500/25 text-amber-100'
                    : 'border-slate-600 bg-slate-800 text-slate-300 hover:bg-slate-700'
                }`}
              >
                {move12Capture
                  ? t.move12.loggedBadge(move12Capture.capturedAtMove)
                  : t.move12.toggleBtnShort}
              </button>
            )}
            {move12Enabled && onChangeMove12TriggerMove && !move12Capture && (
              <>
                <label htmlFor={ANCHORS.playArenaMove12Trigger} className="sr-only">
                  {t.move12.triggerMoveLabel}
                </label>
                <select
                  id={ANCHORS.playArenaMove12Trigger}
                  aria-label={t.move12.triggerMoveAria}
                  value={move12TriggerMove}
                  onChange={(event) => {
                    const parsed = Number.parseInt(event.target.value, 10);
                    if (parsed === 10 || parsed === 11 || parsed === 12) {
                      onChangeMove12TriggerMove(parsed);
                    }
                  }}
                  className="rounded border border-amber-400/60 bg-slate-900 px-1 py-0.5 text-[10px] font-bold text-amber-200"
                >
                  {MOVE12_TRIGGER_MOVES.map((mNum) => (
                    <option key={mNum} value={mNum}>
                      {t.move12.triggerOption(mNum)}
                    </option>
                  ))}
                </select>
              </>
            )}
            {move12Enabled && (move12Capture || move12Triggered) && onOpenMove12Modal && (
              <button
                type="button"
                onClick={onOpenMove12Modal}
                aria-label={t.move12.modalAria}
                data-testid="rapid-move12-reopen"
                className="rounded border border-emerald-400/60 bg-emerald-500/20 px-1.5 py-0.5 text-[10px] font-bold text-emerald-100 hover:bg-emerald-500/30"
              >
                🧭
              </button>
            )}
            <button
              type="button"
              aria-pressed={deliveryMode === 'debrief'}
              aria-label={t.toggleDeliveryModeAria}
              onClick={onToggleDeliveryMode}
              className={`rounded border px-1.5 py-0.5 text-[10px] font-bold ${
                deliveryMode === 'debrief'
                  ? 'border-amber-400 bg-amber-500/20 text-amber-200'
                  : 'border-slate-600 bg-slate-800 text-sky-300 hover:bg-slate-700'
              }`}
            >
              {t.deliveryModeLabels[deliveryMode]}
            </button>
          </div>
        ) : (
          <div className="flex shrink-0 items-center gap-1">
            <button
              type="button"
              aria-pressed={deliveryMode === 'debrief'}
              aria-label={t.toggleDeliveryModeAria}
              onClick={onToggleDeliveryMode}
              className={`rounded border px-1.5 py-0.5 text-[10px] font-bold ${
                deliveryMode === 'debrief'
                  ? 'border-amber-400 bg-amber-500/20 text-amber-200'
                  : 'border-slate-600 bg-slate-800 text-sky-300 hover:bg-slate-700'
              }`}
            >
              {t.deliveryModeLabels[deliveryMode]}
            </button>
            <span className="hidden rounded bg-slate-800 px-1.5 py-0.5 text-[10px] font-semibold text-sky-300 sm:inline">
              v{APP_VERSION}
            </span>
          </div>
        )}
      </div>

      <FatigueBanner t={t} summary={gamificationSummary} onOpenSettings={onOpenSettings} />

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
            {etudeCard?.simplerExpanded && etudeCard.simplerText && (
              <p className="mt-1 mb-0 rounded-md bg-slate-950/70 px-2 py-1 text-[11px] text-sky-200">
                <strong>{t.simplerPrefix}</strong> {etudeCard.simplerText}
              </p>
            )}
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
                onClick={onRetryEtude}
                className="min-h-[28px] rounded-lg border border-slate-500 bg-slate-800 px-2.5 py-1 text-[11px] font-semibold text-slate-100 hover:bg-slate-700"
              >
                {t.retryEtudeBtn}
              </button>
              {gameState.etudeAttempt.outcome !== 'solved' && (
                <button
                  type="button"
                  onClick={onHint}
                  className="min-h-[28px] rounded-lg border border-emerald-400/70 bg-emerald-950/70 px-2.5 py-1 text-[11px] font-semibold text-emerald-200 hover:bg-emerald-900"
                >
                  {t.hintBtn}
                </button>
              )}
            </div>
            {etudeCard && (
              <ReactionChipsBar t={t} card={etudeCard} onReact={onReact} />
            )}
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
              <span className="flex items-center gap-1">
                {blunderCard && <ModeBadge t={t} mode={blunderCard.mode} />}
                <span>{gameState.pendingBlunder.playedMoveSan}</span>
              </span>
            </div>
            <p className="m-0">
              {blunderCard?.text ||
                t.formatBlunderSummary(
                  gameState.pendingBlunder.playedMoveSan,
                  gameState.pendingBlunder.cpDelta,
                  gameState.pendingBlunder.reasons,
                  gameState.pendingBlunder.hangingSquares,
                )}
            </p>
            {blunderCard?.simplerExpanded && blunderCard.simplerText && (
              <p className="mt-1 mb-0 rounded-md bg-slate-950/70 px-2 py-1 text-[11px] text-sky-200">
                <strong>{t.simplerPrefix}</strong> {blunderCard.simplerText}
              </p>
            )}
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
                onClick={onRewind}
                className="min-h-[28px] rounded-lg border border-amber-300 bg-amber-400 px-2.5 py-1 text-[11px] font-bold text-slate-950 hover:bg-amber-300"
              >
                {t.rewindMoveBtn}
              </button>
              <button
                type="button"
                onClick={onKeepBlunder}
                className="min-h-[28px] rounded-lg border border-slate-500 bg-slate-800 px-2.5 py-1 text-[11px] font-semibold text-slate-100 hover:bg-slate-700"
              >
                {t.keepMoveBtn}
              </button>
            </div>
            {blunderCard && (
              <ReactionChipsBar t={t} card={blunderCard} onReact={onReact} />
            )}
          </article>
        )}

        {(isBusy || isAskingWhy || isAnalyzingHint) && (
          <div
            role="status"
            aria-busy="true"
            className="rounded-lg border border-sky-500/40 bg-sky-950/60 px-2.5 py-1.5 text-[11px] font-semibold text-sky-200"
          >
            {gameState.status === 'evaluating_player'
              ? t.statusEvaluating
              : gameState.status === 'ai_thinking'
                ? t.statusAiThinking
                : t.statusAskingCoach}
          </div>
        )}

        {(route.mode === 'sparring' || route.mode === 'rapid_training') &&
          deliveryMode === 'debrief' && (
          <div
            role="status"
            className="rounded-lg border border-amber-500/40 bg-amber-950/40 px-2.5 py-1.5 text-[11px] text-amber-100"
          >
            {t.formatDebriefBanner(deferredDebriefCount)}
          </div>
        )}

        {timeline.map((item) => {
          if (item.kind === 'coach' && item.coachCard) {
            const card = item.coachCard;
            const borderClass =
              card.kind === 'brilliant'
                ? 'border-emerald-400/70 border-l-emerald-500 bg-emerald-950/40'
                : card.kind === 'missed'
                  ? 'border-purple-400/70 border-l-purple-500 bg-purple-950/40'
                  : 'border-slate-700 border-l-sky-400 bg-slate-800';
            const titleKey =
              card.kind === 'brilliant' ||
              card.kind === 'missed' ||
              card.kind === 'hint' ||
              card.kind === 'why'
                ? card.kind
                : 'why';
            return (
              <article
                key={card.id}
                data-coach-kind={card.kind}
                className={`rounded-xl border border-l-4 px-2.5 py-2 text-xs leading-snug text-slate-100 ${borderClass}`}
              >
                <div className="mb-0.5 flex items-center justify-between gap-2 text-[10px] font-bold text-slate-300">
                  <span>{card.headline ?? t.coachCardTitles[titleKey]}</span>
                  <span className="flex items-center gap-1">
                    <ModeBadge t={t} mode={card.mode} />
                    <span>{card.moveSan}</span>
                  </span>
                </div>
                <p className="m-0">{card.text}</p>
                {card.simplerExpanded && card.simplerText && (
                  <p className="mt-1 mb-0 rounded-md bg-slate-950/70 px-2 py-1 text-[11px] text-sky-200">
                    <strong>{t.simplerPrefix}</strong> {card.simplerText}
                  </p>
                )}
                <ReactionChipsBar t={t} card={card} onReact={onReact} />
              </article>
            );
          }

          const entry = item.storeEntry;
          if (!entry) {
            return null;
          }

          if (entry.kind === 'game_over') {
            const outcomeText =
              entry.reason === 'timeout'
                ? entry.outcome === 'white_win'
                  ? t.rapid.timeoutWhiteWin
                  : t.rapid.timeoutWhiteLoss
                : entry.reason === 'resignation'
                  ? t.rapid.resignedOutcome(gameState.resignedAtMove ?? 1)
                  : t.gameOverOutcomes[entry.outcome];
            return (
              <article
                key={entry.id}
                className="rounded-xl border border-emerald-500/60 bg-emerald-950/50 px-2.5 py-2 text-xs leading-snug text-slate-100"
              >
                <p className="m-0 font-semibold">
                  {outcomeText}
                </p>
                <div className="mt-1.5 flex flex-wrap gap-1.5">
                  <button
                    type="button"
                    disabled={isFinishingGame}
                    aria-busy={isFinishingGame}
                    onClick={onFinishGame}
                    className="min-h-[28px] rounded-lg border border-sky-400 bg-sky-600 px-2.5 py-1 text-[11px] font-bold text-white hover:bg-sky-500 disabled:opacity-60"
                  >
                    {t.viewScorecardBtn}
                  </button>
                  <button
                    type="button"
                    onClick={onNewGame}
                    className="min-h-[28px] rounded-lg border border-emerald-400 bg-emerald-500 px-2.5 py-1 text-[11px] font-bold text-slate-950 hover:bg-emerald-400"
                  >
                    {t.newGameBtn}
                  </button>
                </div>
              </article>
            );
          }

          if (entry.kind === 'ai_move') {
            const aiCard = aiCommentByFeedId[entry.id];
            return (
              <article
                key={entry.id}
                data-coach-kind="ai_move"
                className="rounded-xl border border-slate-700 border-l-4 border-l-sky-400 bg-slate-800 px-2.5 py-2 text-xs leading-snug text-slate-100"
              >
                <div className="mb-0.5 flex items-center justify-between gap-2 text-[10px] font-bold text-slate-400">
                  <span>{t.coachNames[persona]}</span>
                  <span className="flex items-center gap-1">
                    {aiCard && <ModeBadge t={t} mode={aiCard.mode} />}
                    <span>Lv{entry.level}</span>
                  </span>
                </div>
                <p className="m-0 font-semibold text-sky-200">
                  {t.formatAiMoveFeed(entry.moveSan, entry.level)}
                </p>
                {aiCard && aiCard.text && (
                  <p className="mt-1 mb-0 text-slate-100">{aiCard.text}</p>
                )}
                {aiCard?.simplerExpanded && aiCard.simplerText && (
                  <p className="mt-1 mb-0 rounded-md bg-slate-950/70 px-2 py-1 text-[11px] text-sky-200">
                    <strong>{t.simplerPrefix}</strong> {aiCard.simplerText}
                  </p>
                )}
                {aiCard && (
                  <ReactionChipsBar t={t} card={aiCard} onReact={onReact} />
                )}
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

        <article
          data-coach-kind="welcome"
          className="rounded-xl border border-slate-700 border-l-4 border-l-sky-400 bg-slate-800 px-2.5 py-2 text-xs leading-snug text-slate-100"
        >
          <div className="mb-1 flex items-center justify-between text-[10px] font-bold text-slate-400">
            <span>{t.coachNames[persona]}</span>
            <span>
              {route.mode === 'etude'
                ? route.id
                : route.mode === 'rapid_training'
                  ? `${route.tc} · Lv${displayLevel}`
                  : `Lv${displayLevel}`}
            </span>
          </div>
          <p className="m-0">{welcomeCard.text}</p>
          {welcomeCard.simplerExpanded && welcomeCard.simplerText && (
            <p className="mt-1 mb-0 rounded-md bg-slate-950/70 px-2 py-1 text-[11px] text-sky-200">
              <strong>{t.simplerPrefix}</strong> {welcomeCard.simplerText}
            </p>
          )}
          <ReactionChipsBar t={t} card={welcomeCard} onReact={onReact} />
        </article>
      </div>

      <div
        id={ANCHORS.coachCornerFooter}
        className="compact-coach-footer grid shrink-0 grid-cols-4 gap-1 border-t border-slate-700/60 bg-slate-800 px-2 py-1.5"
      >
        {route.mode === 'rapid_training' ? (
          <>
            <button
              type="button"
              aria-pressed={rapidClock ? !rapidClock.running : false}
              disabled={gameState.status === 'game_over' || !rapidClock || rapidClock.flaggedSide !== null}
              onClick={onToggleRapidPause}
              className="flex min-h-[32px] items-center justify-center rounded-lg border border-slate-600 bg-slate-700 px-1 text-[10px] font-bold text-slate-100 hover:bg-slate-600 disabled:opacity-50"
            >
              {rapidClock?.running ? t.rapid.pauseBtn : t.rapid.resumeBtn}
            </button>
            <button
              type="button"
              aria-busy={isAskingWhy}
              disabled={isAskingWhy || isBusy}
              onClick={onWhy}
              className="flex min-h-[32px] items-center justify-center rounded-lg border border-slate-600 bg-slate-700 px-1 text-[10px] font-bold text-slate-100 hover:bg-slate-600 disabled:opacity-60"
            >
              {t.whyBtn}
            </button>
            <button
              type="button"
              aria-label={t.rapid.resignAria}
              disabled={gameState.status === 'game_over' || isFinishingGame}
              onClick={onResignRapid}
              className="flex min-h-[32px] items-center justify-center rounded-lg border border-rose-500/60 bg-rose-950/70 px-1 text-[10px] font-bold text-rose-100 hover:bg-rose-900/80 disabled:opacity-50"
            >
              {t.rapid.resignBtn}
            </button>
            <button
              type="button"
              disabled={isFinishingGame}
              aria-busy={isFinishingGame}
              onClick={onFinishGame}
              className="flex min-h-[32px] items-center justify-center rounded-lg border border-sky-400 bg-sky-600 px-1 text-[10px] font-bold text-white hover:bg-sky-500 disabled:opacity-60"
            >
              {t.finishBtn}
            </button>
          </>
        ) : (
          <>
            <button
              type="button"
              aria-busy={isAnalyzingHint}
              disabled={isAnalyzingHint || isBusy}
              onClick={onHint}
              className="flex min-h-[32px] items-center justify-center rounded-lg border border-slate-600 bg-slate-700 px-1 text-[10px] font-bold text-slate-100 hover:bg-slate-600 disabled:opacity-60"
            >
              {t.hintBtn}
            </button>
            <button
              type="button"
              aria-busy={isAskingWhy}
              disabled={isAskingWhy || isBusy}
              onClick={onWhy}
              className="flex min-h-[32px] items-center justify-center rounded-lg border border-slate-600 bg-slate-700 px-1 text-[10px] font-bold text-slate-100 hover:bg-slate-600 disabled:opacity-60"
            >
              {t.whyBtn}
            </button>
            <button
              type="button"
              disabled={!gameState.canRewind}
              onClick={onRewind}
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
              disabled={isFinishingGame}
              aria-busy={isFinishingGame}
              onClick={onFinishGame}
              className="flex min-h-[32px] items-center justify-center rounded-lg border border-sky-400 bg-sky-600 px-1 text-[10px] font-bold text-white hover:bg-sky-500 disabled:opacity-60"
            >
              {t.finishBtn}
            </button>
          </>
        )}
      </div>
    </aside>
  );
}
