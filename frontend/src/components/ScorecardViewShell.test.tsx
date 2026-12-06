import { act, render, screen, waitFor } from '@testing-library/react';
import userEvent from '@testing-library/user-event';
import { beforeEach, describe, expect, it, vi } from 'vitest';
import App from '../App';
import type { ApiPort } from '../ports/apiPort';
import type { ChessEnginePort } from '../ports/chessEnginePort';
import { COPY } from '../shared/i18n';
import type {
  FeedbackPulseRequest,
  GameCreateRequest,
  GameSummary,
} from '../shared/types';
import { ScorecardViewShell } from './ScorecardViewShell';

function setLandscapeViewport() {
  act(() => {
    Object.defineProperty(window, 'innerWidth', {
      writable: true,
      configurable: true,
      value: 844,
    });
    Object.defineProperty(window, 'innerHeight', {
      writable: true,
      configurable: true,
      value: 390,
    });
    window.dispatchEvent(new Event('resize'));
  });
}

const SAMPLE_GAME: GameSummary = {
  gameId: 'game-test-42',
  mode: 'sparring',
  etudeId: null,
  level: 2,
  pgn: '1. e4 e5 2. Nf3 Nc6',
  scores5d: {
    material: 92,
    tactics: 80,
    calculation: 60,
    kingSafety: 95,
    tempo: 70,
  },
  highlightMove: '4. Nxe5 (+5)',
  turningPoint: '5. Qh5 (-260 cp · try d4)',
};

function createMockApi(overrides?: Partial<ApiPort>): ApiPort {
  const savedGames = new Map<string, GameSummary>([[SAMPLE_GAME.gameId, SAMPLE_GAME]]);
  return {
    getMe: vi.fn(async () => ({
      uid: 'dev-local-player',
      email: 'player@jodachess.local',
      displayName: 'Local Tester',
      isAdmin: true,
    })),
    patchMe: vi.fn(),
    getGamificationSummary: vi.fn(),
    saveGame: vi.fn(async (payload: GameCreateRequest) => {
      const gameId = 'game-persisted-1';
      const savedAt = '2026-11-30T18:00:00Z';
      savedGames.set(gameId, {
        gameId,
        mode: payload.mode,
        etudeId: payload.etudeId,
        level: payload.level,
        pgn: payload.pgn,
        scores5d: payload.scores5d,
        highlightMove: payload.highlightMove,
        turningPoint: payload.turningPoint,
        savedAt,
      });
      return { gameId, savedAt };
    }),
    getGame: vi.fn(async (gameId: string) => savedGames.get(gameId) ?? null),
    getAdminFeedback: vi.fn(async () => ({
      kpis: { totalEvents: 0, helpfulRate: 0, justRightCount: 0, confusingCount: 0, totalGames: 0 },
      reactionCounts: { helpful: 0, simpler: 0, arrows: 0, harder: 0, confusing: 0 },
      pulseDistribution: { tooEasy: 0, justRight: 0, brainFried: 0 },
      events: [],
      games: [],
    })),
    requestCoachComment: vi.fn(async () => ({
      text: 'Coach note.',
      simplerText: 'Simple note.',
      mode: 'fallback' as const,
      arrows: [],
      latencyMs: 2,
      triggered: true,
      skipReason: null,
      fallbackReason: 'provider_deterministic',
    })),
    submitFeedbackReaction: vi.fn(async () => ({ eventId: 'evt-1' })),
    submitFeedbackPulse: vi.fn(async () => ({ pulseId: 'pls-1' })),
    getCurriculumPhases: vi.fn(async () => ({
      schemaVersion: 'v1',
      catalogRevision: 'test',
      etag: '"test"',
      phases: [],
    })),
    getCurriculumModule: vi.fn(async () => null),
    getMistakeVault: vi.fn(),
    submitCurriculumSession: vi.fn(),
    ...overrides,
  };
}

function createMockEngine(): ChessEnginePort {
  return {
    init: vi.fn(async () => undefined),
    isReady: vi.fn(() => true),
    analyze: vi.fn(async ({ fen }) => ({
      fen,
      depth: 5,
      bestMove: 'e7e5',
      ponderMove: null,
      elapsedMs: 4,
      lines: [
        {
          multipv: 1,
          depth: 5,
          scoreCp: 20,
          whiteScoreCp: 20,
          mateIn: null,
          pv: ['e7e5'],
          bestMove: 'e7e5',
        },
      ],
    })),
    stop: vi.fn(),
    terminate: vi.fn(),
  };
}

describe('ScorecardViewShell & 5s Pulse (REQ-SCORE-001..003, REQ-FDBK-002)', () => {
  beforeEach(() => {
    setLandscapeViewport();
  });

  it('renders 5D SVG radar, dimension bars, highlight move, turning point, and debrief recap', async () => {
    const api = createMockApi();
    render(
      <ScorecardViewShell
        t={COPY.en}
        lang="en"
        gameId={SAMPLE_GAME.gameId}
        api={api}
        debriefNotes={[
          {
            id: 'd-1',
            moveSan: 'e5',
            kind: 'ai_move',
            summary: 'Coach played e5 (Lv2).',
          },
        ]}
        onToggleLang={vi.fn()}
        onPlayAgain={vi.fn()}
        onMissingGame={vi.fn()}
        onPulseSaved={vi.fn()}
      />,
    );

    const radar = await screen.findByTestId('scorecard-radar-svg');
    expect(radar).toBeInTheDocument();
    expect(screen.getByTestId('scorecard-radar-polygon')).toHaveAttribute('points');
    expect(screen.getByTestId('scorecard-overall-badge')).toHaveTextContent('79/100');

    expect(screen.getByText('92/100')).toBeInTheDocument();
    expect(screen.getByText('80/100')).toBeInTheDocument();
    expect(screen.getByText('60/100')).toBeInTheDocument();
    expect(screen.getByText('95/100')).toBeInTheDocument();
    expect(screen.getByText('70/100')).toBeInTheDocument();

    expect(screen.getByTestId('scorecard-best-move')).toHaveTextContent('4. Nxe5 (+5)');
    expect(screen.getByTestId('scorecard-turning-point')).toHaveTextContent('5. Qh5');
    expect(screen.getByTestId('scorecard-debrief-recap')).toHaveTextContent(
      'Coach played e5 (Lv2).',
    );
  });

  it('submits the 5-second session pulse rating and trimmed note to storage', async () => {
    const user = userEvent.setup();
    const api = createMockApi();
    const onPulseSaved = vi.fn();

    render(
      <ScorecardViewShell
        t={COPY.en}
        lang="en"
        gameId={SAMPLE_GAME.gameId}
        api={api}
        onToggleLang={vi.fn()}
        onPlayAgain={vi.fn()}
        onMissingGame={vi.fn()}
        onPulseSaved={onPulseSaved}
      />,
    );

    await screen.findByTestId('scorecard-radar-svg');

    const brainFriedBtn = screen.getByRole('button', { name: /brain fried/i });
    await user.click(brainFriedBtn);
    expect(brainFriedBtn).toHaveAttribute('aria-pressed', 'true');

    const noteInput = screen.getByLabelText(/optional 1-line note/i);
    await user.type(noteInput, '  Knight forks were tricky!  ');

    await user.click(screen.getByRole('button', { name: /save pulse & continue/i }));

    await waitFor(() => {
      expect(api.submitFeedbackPulse).toHaveBeenCalledTimes(1);
    });
    const payload = (api.submitFeedbackPulse as ReturnType<typeof vi.fn>).mock
      .calls[0][0] as FeedbackPulseRequest;
    expect(payload).toEqual({
      gameId: SAMPLE_GAME.gameId,
      rating: 'brain_fried',
      note: 'Knight forks were tricky!',
    });
    expect(onPulseSaved).toHaveBeenCalledTimes(1);
  });

  it('triggers onPulseError without navigating when pulse submission fails', async () => {
    const user = userEvent.setup();
    const onPulseSaved = vi.fn();
    const onPulseError = vi.fn();
    const api = createMockApi({
      submitFeedbackPulse: vi.fn(async () => {
        throw new Error('Network down');
      }),
    });

    render(
      <ScorecardViewShell
        t={COPY.en}
        lang="en"
        gameId={SAMPLE_GAME.gameId}
        api={api}
        onToggleLang={vi.fn()}
        onPlayAgain={vi.fn()}
        onMissingGame={vi.fn()}
        onPulseSaved={onPulseSaved}
        onPulseError={onPulseError}
      />,
    );

    await screen.findByTestId('scorecard-radar-svg');
    await user.click(screen.getByRole('button', { name: /save pulse & continue/i }));

    await waitFor(() => {
      expect(onPulseError).toHaveBeenCalledTimes(1);
    });
    expect(onPulseSaved).not.toHaveBeenCalled();
  });

  it('invokes onMissingGame when game lookup returns null', async () => {
    const api = createMockApi();
    const onMissingGame = vi.fn();

    render(
      <ScorecardViewShell
        t={COPY.uk}
        lang="uk"
        gameId="missing-999"
        api={api}
        onToggleLang={vi.fn()}
        onPlayAgain={vi.fn()}
        onMissingGame={onMissingGame}
        onPulseSaved={vi.fn()}
      />,
    );

    await waitFor(() => {
      expect(onMissingGame).toHaveBeenCalledTimes(1);
    });
  });

  it('finishes an etude from PlayArena, persists via saveGame, and opens the deep-linked scorecard', async () => {
    const user = userEvent.setup();
    const api = createMockApi();
    const engine = createMockEngine();
    window.history.replaceState(null, '', '/play?mode=etude&id=etude-1');

    render(<App api={api} engine={engine} />);

    // Solve Etude 1: Nc4xe5
    await user.click(screen.getByRole('button', { name: /c4/i }));
    await user.click(screen.getByRole('button', { name: /e5/i }));

    await user.click(screen.getByRole('button', { name: /^finish$/i }));

    await waitFor(() => {
      expect(api.saveGame).toHaveBeenCalledTimes(1);
      expect(window.location.pathname).toBe('/scorecard/game-persisted-1');
    });

    const savedPayload = (api.saveGame as ReturnType<typeof vi.fn>).mock
      .calls[0][0] as GameCreateRequest;
    expect(savedPayload.mode).toBe('etude');
    expect(savedPayload.etudeId).toBe('etude-1');
    expect(savedPayload.scores5d.tactics).toBe(100);
    expect(savedPayload.highlightMove).toContain('Nxe5');

    await screen.findByTestId('scorecard-radar-svg');
    expect(screen.getByTestId('scorecard-best-move')).toHaveTextContent('Nxe5');

    // Toggle language to UK directly on Scorecard view
    await user.click(screen.getByRole('button', { name: /switch language/i }));
    expect(
      screen.getByRole('heading', { name: /післяматчева 5d-картка навичок/i }),
    ).toBeInTheDocument();
  });
});
