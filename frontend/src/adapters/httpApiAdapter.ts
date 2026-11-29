import type { ApiPort } from '../ports/apiPort';
import type { AdminFilter } from '../shared/routes';
import type { AdminFeedbackData, GameSummary, UserSession } from '../shared/types';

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

export class HttpApiAdapter implements ApiPort {
  private readonly devEmail: string;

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
        return null;
      }
    } catch {
      return null;
    }
    return null;
  }

  async getAdminFeedback(filter: AdminFilter): Promise<AdminFeedbackData> {
    try {
      const response = await fetch(`/api/admin/feedback?filter=${encodeURIComponent(filter)}`, {
        headers: this.buildHeaders(),
      });
      if (response.ok) {
        return (await response.json()) as AdminFeedbackData;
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
}

export const defaultApiAdapter = new HttpApiAdapter();
