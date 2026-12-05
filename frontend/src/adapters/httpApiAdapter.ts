import {
  AdminForbiddenError,
  AuthForbiddenError,
  AuthUnauthorizedError,
  type ApiPort,
} from '../ports/apiPort';
import type { AuthPort } from '../ports/authPort';
import { defaultAuthAdapter } from './firebaseAuthAdapter';
import type { AdminFilter } from '../shared/routes';
import type {
  AdminFeedbackData,
  AdminFeedbackQueryOptions,
  AdminGameTranscript,
  CoachCommentRequest,
  CoachCommentResponse,
  FeedbackEventItem,
  FeedbackPulseRequest,
  FeedbackPulseResponse,
  FeedbackReaction,
  FeedbackReactionRequest,
  FeedbackReactionResponse,
  GameCreateRequest,
  GameCreateResponse,
  GameSummary,
  Lang,
  Persona,
  PulseDistribution,
  PulseRating,
  ReactionCounts,
  UserSession,
} from '../shared/types';

const DEMO_GAME: GameSummary = {
  gameId: 'demo-game',
  mode: 'sparring',
  etudeId: null,
  level: 1,
  scores5d: {
    material: 84,
    tactics: 76,
    calculation: 64,
    kingSafety: 80,
    tempo: 72,
  },
  highlightMove: '12. Nc4xe5 (+5)',
  turningPoint: '15. Qd1-d4 (Rescued Queen from g7 pin)',
};

const DEMO_FEEDBACK_EVENTS: AdminFeedbackData['events'] = [
  {
    eventId: 'evt-1',
    kind: 'reaction',
    gameId: 'demo-game',
    userEmail: 'tester@jodachess.local',
    moveSan: 'Nc4xe5',
    fen: '6k1/5ppp/8/4r3/2N5/8/5PPP/6K1 w - - 0 1',
    label: 'Helpful',
    reaction: 'helpful',
    note: 'Free 5-point Rook on e5 — clean capture!',
    lang: 'en',
    persona: 'academy',
  },
  {
    eventId: 'evt-2',
    kind: 'reaction',
    gameId: 'demo-game',
    userEmail: 'tester@jodachess.local',
    moveSan: 'Qd2xd5',
    fen: '6k1/5ppp/2p1p3/3r4/6b1/4N3/3Q1PPP/6K1 w - - 0 1',
    label: 'Confusing',
    reaction: 'confusing',
    note: 'Хотілося чіткішу стрілку на захист c6/e6.',
    lang: 'uk',
    persona: 'hustler',
  },
  {
    eventId: 'evt-3',
    kind: 'pulse',
    gameId: 'demo-game',
    userEmail: 'tester@jodachess.local',
    moveSan: 'Game End',
    fen: '—',
    label: 'Just right',
    pulseRating: 'just_right',
    note: 'Danger halos helped me avoid losing my rook.',
    lang: 'en',
    persona: 'academy',
  },
];

const DEMO_ADMIN_GAMES: AdminGameTranscript[] = [
  {
    gameId: 'demo-game',
    uid: 'dev-local-player',
    userEmail: 'tester@jodachess.local',
    mode: 'sparring',
    etudeId: null,
    level: 1,
    pgn: '1. e4 e5 2. Nf3 Nc6 3. Bc4 Nf6',
    scores5d: DEMO_GAME.scores5d,
    highlightMove: DEMO_GAME.highlightMove,
    turningPoint: DEMO_GAME.turningPoint,
    savedAt: '2026-11-30T12:00:00Z',
    reactionCount: 2,
    confusingCount: 1,
    pulseRating: 'just_right',
    pulseNote: 'Danger halos helped me avoid losing my rook.',
  },
];

interface BackendFeedbackEventDto {
  eventId: string;
  uid?: string;
  userEmail?: string | null;
  gameId?: string;
  fen: string;
  moveSan: string;
  persona: Persona;
  lang: Lang;
  coachText?: string;
  reaction: FeedbackReaction;
  createdAt?: string;
}

interface BackendPulseRecordDto {
  pulseId: string;
  uid?: string;
  userEmail?: string | null;
  gameId?: string;
  rating: PulseRating;
  note: string;
  createdAt?: string;
}

interface BackendAdminFeedbackDto {
  kpis: AdminFeedbackData['kpis'];
  reactionCounts?: ReactionCounts;
  pulseDistribution?: PulseDistribution;
  events: BackendFeedbackEventDto[];
  pulses?: BackendPulseRecordDto[];
  games?: AdminGameTranscript[];
  nextCursor?: string | null;
  limit?: number;
  fromDate?: string | null;
}

const REACTION_LABEL_MAP: Record<FeedbackReaction, string> = {
  helpful: 'Helpful',
  simpler: 'Simpler',
  arrows: 'Show arrows',
  harder: 'Harder',
  confusing: 'Confusing',
};

const PULSE_LABEL_MAP: Record<BackendPulseRecordDto['rating'], string> = {
  too_easy: 'Too easy',
  just_right: 'Just right',
  brain_fried: 'Brain fried',
};

function buildOfflineCoachFallback(payload: CoachCommentRequest): CoachCommentResponse {
  const { lang, persona, trigger, moveSan, tacticalFacts } = payload;
  const candidate = tacticalFacts.bestMoveSan ?? tacticalFacts.bestMove;
  const hangingText = tacticalFacts.hangingSquares.join(', ');

  let text = '';
  let simplerText = '';

  if (lang === 'uk') {
    if (trigger === 'blunder') {
      text =
        persona === 'academy'
          ? `Увага на хід ${moveSan} (${tacticalFacts.cpDelta} сп). Натисніть «Назад» і перевірте захисників.`
          : `Ой, після ${moveSan} матеріал під загрозою! Тисни «Назад» і прикрий фігуру.`;
      simplerText = `Обережно після ${moveSan}: поверніть хід і захистіть фігури.`;
    } else if (trigger === 'missed') {
      text =
        persona === 'academy'
          ? `Хід ${moveSan} безпечний, але поруч була сильніша тактика.`
          : `Спокійний хід ${moveSan}, але ти пропустив гострий удар!`;
      simplerText = `Після ${moveSan} зверніть увагу на сильнішу тактичну можливість.`;
    } else if (trigger === 'brilliant') {
      text =
        persona === 'academy'
          ? `Блискуче виконання ${moveSan}! Ви чисто знайшли активну тактику.`
          : `Оце рівень! Хід ${moveSan} б'є точно в ціль.`;
      simplerText = `Чудовий хід ${moveSan}! Ви здобули перевагу.`;
    } else if (trigger === 'hint') {
      text =
        persona === 'academy'
          ? 'Подивіться на зелену стрілку й порахуйте нападників проти захисників.'
          : 'Глянь на стрілку підказки та перевір, хто сильніший на цьому полі.';
      simplerText = 'Слідкуйте за стрілкою та рахуйте захисників.';
    } else if (trigger === 'simpler') {
      text = `Просто про ${moveSan}: захищайте свої фігури й забирайте незахищені.`;
      simplerText = `Щодо ${moveSan}: бережіть фігури і бийте беззахисні цілі.`;
    } else if (trigger === 'why') {
      text =
        persona === 'academy'
          ? `Хід ${moveSan} активізує фігури та створює тиск на ключові поля.`
          : `Хід ${moveSan} не випадковий — він тисне на слабке місце!`;
      simplerText = `${moveSan} посилює позицію та атакує слабкі поля.`;
    } else {
      text =
        persona === 'academy'
          ? `Я зіграв ${moveSan}. Перевірте захист фігур на дошці перед відповіддю.`
          : `Тримай ${moveSan}. Порахуй захисників перед наступним кроком!`;
      simplerText = `Хід ${moveSan}: спершу знайдіть незахищені фігури.`;
    }

    if (hangingText) {
      text = `${text} Під боєм без захисту: ${hangingText}.`;
    } else if (candidate) {
      text = `${text} Сильний хід: ${candidate}.`;
    }
  } else {
    if (trigger === 'blunder') {
      text =
        persona === 'academy'
          ? `Pause on ${moveSan} (${tacticalFacts.cpDelta} cp). Use Rewind and count defenders.`
          : `Whoa, ${moveSan} left material hanging! Hit Rewind before I grab it.`;
      simplerText = `Careful after ${moveSan}: take it back and guard your piece.`;
    } else if (trigger === 'missed') {
      text =
        persona === 'academy'
          ? `${moveSan} is safe, though a sharper tactical move was available.`
          : `Safe move ${moveSan}, champ, though you walked past a stronger strike.`;
      simplerText = `${moveSan} is safe, but a stronger capture was waiting.`;
    } else if (trigger === 'brilliant') {
      text =
        persona === 'academy'
          ? `Clean calculation on ${moveSan}! You spotted the tactical motif immediately.`
          : `Now we're talking! ${moveSan} is pure street-smart chess.`;
      simplerText = `Great move ${moveSan}! You gained a clean advantage.`;
    } else if (trigger === 'hint') {
      text =
        persona === 'academy'
          ? 'Follow the highlighted arrow and compare attackers against defenders first.'
          : 'Psst—follow the arrow on the board and check who outnumbers whom.';
      simplerText = 'Follow the green arrow and count attackers vs defenders.';
    } else if (trigger === 'simpler') {
      text = `Plain idea for ${moveSan}: keep your pieces guarded and attack loose targets.`;
      simplerText = `On ${moveSan}: protect your pieces and take free targets.`;
    } else if (trigger === 'why') {
      text =
        persona === 'academy'
          ? `Move ${moveSan} improves piece activity and puts pressure on key squares.`
          : `${moveSan} grabs space and eyes an unguarded target.`;
      simplerText = `${moveSan} boosts piece activity and targets weak squares.`;
    } else {
      text =
        persona === 'academy'
          ? `I played ${moveSan}. Check which squares changed protection before responding.`
          : `Alright, ${moveSan} hits the felt. Count your guards before swinging!`;
      simplerText = `I played ${moveSan}. Look for undefended pieces first.`;
    }

    if (hangingText) {
      text = `${text} Undefended target(s): ${hangingText}.`;
    } else if (candidate) {
      text = `${text} Strongest candidate: ${candidate}.`;
    }
  }

  return {
    text,
    simplerText,
    mode: 'fallback',
    arrows: tacticalFacts.arrows,
    latencyMs: 0,
    triggered: true,
    skipReason: null,
    fallbackReason: 'offline_client',
  };
}
export class HttpApiAdapter implements ApiPort {
  private readonly devEmail: string;
  private readonly auth?: AuthPort;
  private readonly localGames = new Map<string, GameSummary>();

  constructor(devEmail = 'player@jodachess.local', auth?: AuthPort) {
    this.devEmail = devEmail;
    this.auth = auth;
  }

  private async buildHeaders(forceRefresh = false): Promise<HeadersInit> {
    const headers: Record<string, string> = {
      'Content-Type': 'application/json',
    };
    if (this.auth) {
      const token = await this.auth.getAccessToken(forceRefresh);
      if (token) {
        headers.Authorization = `Bearer ${token}`;
      } else if (this.auth.provider === 'dev') {
        headers.Authorization = `Bearer dev:${this.devEmail}`;
      }
      return headers;
    }
    headers.Authorization = `Bearer dev:${this.devEmail}`;
    return headers;
  }

  private async authorizedFetch(input: string, init: RequestInit = {}): Promise<Response> {
    const firstHeaders = await this.buildHeaders(false);
    const firstResponse = await fetch(input, {
      ...init,
      headers: { ...firstHeaders, ...(init.headers ?? {}) },
    });
    if (firstResponse.status === 401 && this.auth?.provider === 'firebase') {
      const refreshedHeaders = await this.buildHeaders(true);
      return fetch(input, {
        ...init,
        headers: { ...refreshedHeaders, ...(init.headers ?? {}) },
      });
    }
    return firstResponse;
  }

  async getMe(): Promise<UserSession> {
    const isFirebaseMode = this.auth?.provider === 'firebase';
    try {
      const response = await this.authorizedFetch('/api/me');
      if (response.ok) {
        return (await response.json()) as UserSession;
      }
      if (response.status === 401) {
        throw new AuthUnauthorizedError();
      }
      if (response.status === 403) {
        let detail = 'Your account does not have access to JodaChess.';
        try {
          const body = (await response.json()) as { detail?: string };
          if (body.detail) {
            detail = body.detail;
          }
        } catch {
          // Use default detail
        }
        throw new AuthForbiddenError(detail);
      }
      if (isFirebaseMode) {
        throw new Error(`Profile request failed (${response.status})`);
      }
    } catch (err) {
      if (
        err instanceof AuthUnauthorizedError ||
        err instanceof AuthForbiddenError ||
        isFirebaseMode
      ) {
        throw err;
      }
      // Offline preview fallback below (dev mode only)
    }
    return {
      uid: 'dev-local-player',
      email: this.devEmail,
      displayName: 'Local Tester',
      isAdmin: true,
    };
  }

  async saveGame(payload: GameCreateRequest): Promise<GameCreateResponse> {
    try {
      const response = await this.authorizedFetch('/api/games', {
        method: 'POST',
        body: JSON.stringify(payload),
      });
      if (response.ok) {
        const created = (await response.json()) as GameCreateResponse;
        this.localGames.set(created.gameId, {
          gameId: created.gameId,
          mode: payload.mode,
          etudeId: payload.etudeId,
          level: payload.level,
          pgn: payload.pgn,
          scores5d: payload.scores5d,
          highlightMove: payload.highlightMove,
          turningPoint: payload.turningPoint,
          savedAt: created.savedAt,
        });
        return created;
      }
    } catch {
      // Offline preview fallback below
    }

    const fallbackId = `local-game-${Date.now()}-${Math.random().toString(36).slice(2, 6)}`;
    const savedAt = new Date().toISOString();
    this.localGames.set(fallbackId, {
      gameId: fallbackId,
      mode: payload.mode,
      etudeId: payload.etudeId,
      level: payload.level,
      pgn: payload.pgn,
      scores5d: payload.scores5d,
      highlightMove: payload.highlightMove,
      turningPoint: payload.turningPoint,
      savedAt,
    });
    return { gameId: fallbackId, savedAt };
  }

  async getGame(gameId: string): Promise<GameSummary | null> {
    if (gameId === 'demo-game') {
      return DEMO_GAME;
    }
    try {
      const response = await this.authorizedFetch(`/api/games/${encodeURIComponent(gameId)}`);
      if (response.ok) {
        return (await response.json()) as GameSummary;
      }
      if (response.status === 404) {
        return this.localGames.get(gameId) ?? null;
      }
    } catch {
      return this.localGames.get(gameId) ?? null;
    }
    return this.localGames.get(gameId) ?? null;
  }

  async getAdminFeedback(
    filter: AdminFilter,
    options?: AdminFeedbackQueryOptions,
  ): Promise<AdminFeedbackData> {
    const params = new URLSearchParams();
    params.set('filter', filter);
    if (options?.limit !== undefined) {
      params.set('limit', String(options.limit));
    }
    if (options?.cursor) {
      params.set('cursor', options.cursor);
    }
    if (options?.fromDate) {
      params.set('fromDate', options.fromDate);
    }

    let response: Response;
    try {
      response = await this.authorizedFetch(`/api/admin/feedback?${params.toString()}`);
    } catch {
      // Offline static preview fallback (network unreachable only)
      return this.buildDemoAdminFeedback(filter, options);
    }

    if (response.status === 401) {
      throw new AuthUnauthorizedError();
    }
    if (response.status === 403) {
      throw new AdminForbiddenError();
    }
    if (!response.ok) {
      throw new Error(`Admin feedback request failed (${response.status})`);
    }

    const raw = (await response.json()) as BackendAdminFeedbackDto;
    const mappedEvents: FeedbackEventItem[] = (raw.events ?? []).map((evt) => ({
      eventId: evt.eventId,
      kind: 'reaction',
      gameId: evt.gameId,
      userEmail: evt.userEmail,
      moveSan: evt.moveSan,
      fen: evt.fen,
      label: REACTION_LABEL_MAP[evt.reaction] ?? evt.reaction,
      reaction: evt.reaction,
      note: evt.coachText,
      lang: evt.lang,
      persona: evt.persona,
      createdAt: evt.createdAt,
    }));
    const mappedPulses: FeedbackEventItem[] = (raw.pulses ?? []).map((pulse) => ({
      eventId: pulse.pulseId,
      kind: 'pulse',
      gameId: pulse.gameId,
      userEmail: pulse.userEmail,
      moveSan: 'Game End',
      fen: '—',
      label: PULSE_LABEL_MAP[pulse.rating] ?? pulse.rating,
      pulseRating: pulse.rating,
      note: pulse.note || undefined,
      lang: 'en',
      persona: 'academy',
      createdAt: pulse.createdAt,
    }));

    const combinedEvents =
      filter === 'pulse'
        ? mappedPulses
        : [...mappedEvents, ...mappedPulses].sort((a, b) =>
            (b.createdAt ?? '').localeCompare(a.createdAt ?? ''),
          );

    const reactionCounts: ReactionCounts = raw.reactionCounts ?? {
      helpful: 0,
      simpler: 0,
      arrows: 0,
      harder: 0,
      confusing: raw.kpis.confusingCount ?? 0,
    };
    const pulseDistribution: PulseDistribution = raw.pulseDistribution ?? {
      tooEasy: 0,
      justRight: raw.kpis.justRightCount ?? 0,
      brainFried: 0,
    };

    return {
      kpis: {
        ...raw.kpis,
        totalGames: raw.kpis.totalGames ?? (raw.games?.length ?? 0),
      },
      reactionCounts,
      pulseDistribution,
      events: combinedEvents,
      games: raw.games ?? [],
      nextCursor: raw.nextCursor ?? null,
      limit: raw.limit ?? options?.limit ?? 25,
      fromDate: raw.fromDate ?? null,
    };
  }

  private buildDemoAdminFeedback(
    filter: AdminFilter,
    options?: AdminFeedbackQueryOptions,
  ): AdminFeedbackData {
    const resolvedLimit = options?.limit ?? 25;
    const filteredEvents = DEMO_FEEDBACK_EVENTS.filter((item) => {
      if (filter === 'confusing') {
        return item.reaction === 'confusing' || item.label === 'Confusing';
      }
      if (filter === 'pulse') {
        return item.kind === 'pulse';
      }
      return true;
    }).slice(0, resolvedLimit);

    return {
      kpis: {
        totalEvents: DEMO_FEEDBACK_EVENTS.length,
        helpfulRate: 0.5,
        justRightCount: 1,
        confusingCount: 1,
        totalGames: DEMO_ADMIN_GAMES.length,
      },
      reactionCounts: {
        helpful: 1,
        simpler: 0,
        arrows: 0,
        harder: 0,
        confusing: 1,
      },
      pulseDistribution: {
        tooEasy: 0,
        justRight: 1,
        brainFried: 0,
      },
      events: filteredEvents,
      games: DEMO_ADMIN_GAMES,
      nextCursor: null,
      limit: resolvedLimit,
      fromDate: options?.fromDate ?? null,
    };
  }

  async requestCoachComment(payload: CoachCommentRequest): Promise<CoachCommentResponse> {
    try {
      const response = await this.authorizedFetch('/api/coach/comment', {
        method: 'POST',
        body: JSON.stringify(payload),
      });
      if (response.ok) {
        return (await response.json()) as CoachCommentResponse;
      }
    } catch {
      // Offline fallback below
    }
    return buildOfflineCoachFallback(payload);
  }

  async submitFeedbackReaction(
    payload: FeedbackReactionRequest,
  ): Promise<FeedbackReactionResponse> {
    const response = await this.authorizedFetch('/api/feedback/reaction', {
      method: 'POST',
      body: JSON.stringify(payload),
    });
    if (!response.ok) {
      throw new Error(`Feedback reaction request failed (${response.status})`);
    }
    return (await response.json()) as FeedbackReactionResponse;
  }

  async submitFeedbackPulse(
    payload: FeedbackPulseRequest,
  ): Promise<FeedbackPulseResponse> {
    const response = await this.authorizedFetch('/api/feedback/pulse', {
      method: 'POST',
      body: JSON.stringify(payload),
    });
    if (!response.ok) {
      throw new Error(`Feedback pulse request failed (${response.status})`);
    }
    return (await response.json()) as FeedbackPulseResponse;
  }
}

export const defaultApiAdapter = new HttpApiAdapter('player@jodachess.local', defaultAuthAdapter);
