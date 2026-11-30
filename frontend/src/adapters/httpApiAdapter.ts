import type { ApiPort } from '../ports/apiPort';
import type { AdminFilter } from '../shared/routes';
import type {
  AdminFeedbackData,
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
    moveSan: 'Nc4xe5',
    fen: '6k1/5ppp/8/4r3/2N5/8/5PPP/6K1 w - - 0 1',
    label: 'Helpful',
    lang: 'en',
    persona: 'academy',
  },
  {
    eventId: 'evt-2',
    kind: 'reaction',
    moveSan: 'Qd2xd5',
    fen: '6k1/5ppp/2p1p3/3r4/6b1/4N3/3Q1PPP/6K1 w - - 0 1',
    label: 'Confusing',
    lang: 'uk',
    persona: 'hustler',
  },
  {
    eventId: 'evt-3',
    kind: 'pulse',
    moveSan: 'Game End',
    fen: 'rnbqkbnr/pppppppp/8/8/8/8/PPPPPPPP/RNBQKBNR w KQkq - 0 1',
    label: 'Just right',
    note: 'Danger halos helped me avoid losing my rook.',
    lang: 'en',
    persona: 'academy',
  },
];

interface BackendFeedbackEventDto {
  eventId: string;
  fen: string;
  moveSan: string;
  persona: Persona;
  lang: Lang;
  coachText?: string;
  reaction: FeedbackReaction;
}

interface BackendPulseRecordDto {
  pulseId: string;
  rating: 'too_easy' | 'just_right' | 'brain_fried';
  note: string;
}

interface BackendAdminFeedbackDto {
  kpis: AdminFeedbackData['kpis'];
  events: BackendFeedbackEventDto[];
  pulses?: BackendPulseRecordDto[];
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
  private readonly localGames = new Map<string, GameSummary>();

  constructor(devEmail = 'player@jodachess.local') {
    this.devEmail = devEmail;
  }

  private buildHeaders(): HeadersInit {
    return {
      Authorization: `Bearer dev:${this.devEmail}`,
      'Content-Type': 'application/json',
    };
  }

  async getMe(): Promise<UserSession> {
    try {
      const response = await fetch('/api/me', { headers: this.buildHeaders() });
      if (response.ok) {
        return (await response.json()) as UserSession;
      }
    } catch {
      // Offline preview fallback below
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
      const response = await fetch('/api/games', {
        method: 'POST',
        headers: this.buildHeaders(),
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
      const response = await fetch(`/api/games/${encodeURIComponent(gameId)}`, {
        headers: this.buildHeaders(),
      });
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

  async getAdminFeedback(filter: AdminFilter): Promise<AdminFeedbackData> {
    try {
      const response = await fetch(`/api/admin/feedback?filter=${encodeURIComponent(filter)}`, {
        headers: this.buildHeaders(),
      });
      if (response.ok) {
        const raw = (await response.json()) as BackendAdminFeedbackDto;
        const mappedEvents: FeedbackEventItem[] = (raw.events ?? []).map((evt) => ({
          eventId: evt.eventId,
          kind: 'reaction',
          moveSan: evt.moveSan,
          fen: evt.fen,
          label: REACTION_LABEL_MAP[evt.reaction] ?? evt.reaction,
          note: evt.coachText,
          lang: evt.lang,
          persona: evt.persona,
        }));
        const mappedPulses: FeedbackEventItem[] = (raw.pulses ?? []).map((pulse) => ({
          eventId: pulse.pulseId,
          kind: 'pulse',
          moveSan: 'Game End',
          fen: '—',
          label: PULSE_LABEL_MAP[pulse.rating] ?? pulse.rating,
          note: pulse.note || undefined,
          lang: 'en',
          persona: 'academy',
        }));
        return {
          kpis: raw.kpis,
          events: filter === 'pulse' ? mappedPulses : [...mappedEvents, ...mappedPulses],
        };
      }
    } catch {
      // Offline preview fallback below
    }

    const filteredEvents = DEMO_FEEDBACK_EVENTS.filter((item) => {
      if (filter === 'confusing') {
        return item.label === 'Confusing';
      }
      if (filter === 'pulse') {
        return item.kind === 'pulse';
      }
      return true;
    });

    return {
      kpis: {
        totalEvents: DEMO_FEEDBACK_EVENTS.length,
        helpfulRate: 0.67,
        justRightCount: 1,
        confusingCount: 1,
      },
      events: filteredEvents,
    };
  }

  async requestCoachComment(payload: CoachCommentRequest): Promise<CoachCommentResponse> {
    try {
      const response = await fetch('/api/coach/comment', {
        method: 'POST',
        headers: this.buildHeaders(),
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
    const response = await fetch('/api/feedback/reaction', {
      method: 'POST',
      headers: this.buildHeaders(),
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
    const response = await fetch('/api/feedback/pulse', {
      method: 'POST',
      headers: this.buildHeaders(),
      body: JSON.stringify(payload),
    });
    if (!response.ok) {
      throw new Error(`Feedback pulse request failed (${response.status})`);
    }
    return (await response.json()) as FeedbackPulseResponse;
  }
}

export const defaultApiAdapter = new HttpApiAdapter();
