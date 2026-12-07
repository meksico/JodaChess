import { act, fireEvent, render, screen, waitFor } from '@testing-library/react';
import { Chess } from 'chess.js';
import { beforeEach, describe, expect, it, vi } from 'vitest';
import type { SoundFxPort } from '../audio/soundFx';
import type { EngineAnalysisResult } from '../domain/chessTypes';
import { loadMove12Draft, type Move12CheckInCapture } from '../domain/move12CheckIn';
import type { ApiPort } from '../ports/apiPort';
import type { ChessEnginePort } from '../ports/chessEnginePort';
import { ANCHORS } from '../shared/anchors';
import { COPY } from '../shared/i18n';
import { DEFAULT_VISUAL_AIDS, type GameSummary, type UserSession } from '../shared/types';
import { PlayArenaShell } from './PlayArenaShell';
import { ScorecardViewShell } from './ScorecardViewShell';

const TEST_USER: UserSession = {
  uid: 'move12-tester',
  email: 'move12@jodachess.local',
  displayName: 'Move12 Tester',
  isAdmin: false,
};

function createDeterministicLegalEngine(): ChessEnginePort {
  const blackScript: ReadonlyArray<string> = [
    'a7a6',
    'b7b6',
    'c7c6',
    'd7d6',
    'e7e6',
    'f7f6',
    'g7g6',
    'h7h6',
    'a6a5',
    'h6h5',
  ];
  let blackIdx = 0;

  return {
    init: vi.fn().mockResolvedValue(undefined),
    isReady: vi.fn(() => true),
    analyze: vi.fn(async ({ fen }): Promise<EngineAnalysisResult> => {
      const chess = new Chess(fen);
      const moves = chess.moves({ verbose: true });
      let uci: string | null = null;
      if (chess.turn() === 'b') {
        const scripted = blackScript[blackIdx];
        if (scripted && moves.some((m) => `${m.from}${m.to}` === scripted)) {
          uci = scripted;
          blackIdx += 1;
        }
      }
      if (!uci) {
        const chosen = moves.find((m) => !m.captured) ?? moves[0];
        uci = chosen ? `${chosen.from}${chosen.to}${chosen.promotion ?? ''}` : null;
      }
      return {
        fen,
        depth: 6,
        bestMove: uci,
        ponderMove: null,
        elapsedMs: 4,
        lines: uci
          ? [
              {
                multipv: 1,
                depth: 6,
                scoreCp: 15,
                whiteScoreCp: 15,
                mateIn: null,
                pv: [uci],
                bestMove: uci,
              },
            ]
          : [],
      };
    }),
    stop: vi.fn(),
    terminate: vi.fn(),
  };
}

function createSilentSoundFx(): SoundFxPort {
  return {
    play: vi.fn(),
    isEnabled: vi.fn(() => false),
    setEnabled: vi.fn(),
    dispose: vi.fn(),
  };
}

function createMockApi(): {
  api: ApiPort;
  savedPayloads: Array<Parameters<ApiPort['saveGame']>[0]>;
} {
  const savedPayloads: Array<Parameters<ApiPort['saveGame']>[0]> = [];
  const storedGames = new Map<string, GameSummary>();

  const api: ApiPort = {
    getMe: vi.fn().mockResolvedValue(TEST_USER),
    patchMe: vi.fn().mockResolvedValue(TEST_USER),
    createGameSession: vi.fn().mockResolvedValue({
      gameId: 'game-aabbccddeeff',
      uid: TEST_USER.uid,
    }),
    requestCoachComment: vi.fn().mockResolvedValue({
      triggered: false,
      mode: 'skipped',
      text: '',
      simplerText: '',
      arrows: [],
      persona: 'academy',
      lang: 'en',
    }),
    saveGame: vi.fn(async (payload) => {
      savedPayloads.push(payload);
      const gid = payload.gameId ?? 'game-aabbccddeeff';
      storedGames.set(gid, {
        gameId: gid,
        mode: payload.mode,
        etudeId: payload.etudeId,
        level: payload.level,
        timeControl: payload.timeControl ?? null,
        result: payload.result ?? null,
        movesCount: payload.movesCount ?? 0,
        resignedAtMove: payload.resignedAtMove ?? null,
        minClockRemainingSec: payload.minClockRemainingSec ?? null,
        voidDisconnect: payload.voidDisconnect ?? false,
        pgn: payload.pgn,
        scores5d: payload.scores5d,
        selfReview: payload.selfReview ?? null,
        highlightMove: payload.highlightMove,
        turningPoint: payload.turningPoint,
        savedAt: '2026-12-07T12:40:00Z',
      });
      return {
        gameId: gid,
        savedAt: '2026-12-07T12:40:00Z',
        streakDelta: null,
        newlyUnlockedBadges: [],
        unlockedPhaseIds: [],
      };
    }),
    getGame: vi.fn(async (gameId: string) => storedGames.get(gameId) ?? null),
    submitFeedbackReaction: vi.fn().mockResolvedValue({ eventId: 'ev-1' }),
    submitFeedbackPulse: vi.fn().mockResolvedValue({ pulseId: 'p-1' }),
    getAdminFeedback: vi.fn().mockResolvedValue({
      totalEvents: 0,
      confusingCount: 0,
      helpfulCount: 0,
      pulseCount: 0,
      pulseDistribution: { tooEasy: 0, justRight: 0, brainFried: 0 },
      reactionCounts: { helpful: 0, simpler: 0, arrows: 0, harder: 0, confusing: 0 },
      events: [],
      games: [],
      hasMore: false,
      nextCursor: null,
    }),
    getCurriculumPhases: vi.fn().mockResolvedValue({
      schemaVersion: 'v1',
      catalogRevision: 'test',
      etag: 'test',
      activeReleases: ['v0.2.0', 'v0.3.0'],
      phases: [],
    }),
    getCurriculumModule: vi.fn().mockResolvedValue(null),
    submitCurriculumSession: vi.fn().mockRejectedValue(new Error('unused')),
    getMistakeVault: vi.fn().mockResolvedValue({ total: 0, limit: 25, items: [] }),
    getGamificationSummary: vi.fn().mockResolvedValue(null),
  };

  return { api, savedPayloads };
}

describe('IM-4.4.5 Move-12 Rapid Check-In -> Self-Review linkage flow (#65)', () => {
  beforeEach(() => {
    window.sessionStorage.clear();
  });

  it('auto-pauses Rapid clock at configured Move 10, logs top-2 imbalances + plan, resumes clock, and pre-populates SelfReviewPanel', async () => {
    const { api, savedPayloads } = createMockApi();
    const engine = createDeterministicLegalEngine();
    const soundFx = createSilentSoundFx();
    const onNavigate = vi.fn();
    const onNotify = vi.fn();
    let capturedForScorecard: Move12CheckInCapture | null = null;
    let savedGameId = '';

    const { unmount } = render(
      <PlayArenaShell
        t={COPY.en}
        lang="en"
        persona="academy"
        visualAids={DEFAULT_VISUAL_AIDS}
        route={{ name: 'play', mode: 'rapid_training', tc: '15+10', level: 4, checkin: 'move12' }}
        user={TEST_USER}
        api={api}
        engine={engine}
        soundFx={soundFx}
        onNavigate={onNavigate}
        onToggleLang={vi.fn()}
        onTogglePersona={vi.fn()}
        onToggleVisualAid={vi.fn()}
        onSignOut={vi.fn()}
        onNotify={onNotify}
        onGameSaved={(gid, _scores, _notes, _toast, _tab, move12Capture) => {
          savedGameId = gid;
          capturedForScorecard = move12Capture ?? null;
        }}
      />,
    );

    // Configure Move-12 check-in trigger to Move 10 for fast deterministic playback
    const triggerSelect = screen.getByLabelText(COPY.en.move12.triggerMoveAria);
    expect(triggerSelect.id).toBe(ANCHORS.playArenaMove12Trigger);
    fireEvent.change(triggerSelect, { target: { value: '10' } });

    // Play 10 full moves cleanly (White Knight shuttle g1-f3-g1 repeated 5 cycles = 10 moves)
    const clockEl = document.getElementById(ANCHORS.playArenaClock);
    expect(clockEl).not.toBeNull();

    const whiteMoves: ReadonlyArray<[string, string]> = [
      ['e2', 'e4'],
      ['d2', 'd4'],
      ['g1', 'f3'],
      ['b1', 'c3'],
      ['f1', 'c4'],
      ['c1', 'f4'],
      ['d1', 'd2'],
      ['a2', 'a3'],
      ['h2', 'h3'],
      ['a3', 'a4'],
    ];

    for (let i = 0; i < whiteMoves.length; i += 1) {
      const [fromSq, toSq] = whiteMoves[i];
      await waitFor(() => {
        expect(clockEl).toHaveAttribute('data-active-turn', 'w');
        expect(screen.queryByText(COPY.en.statusAiThinking)).not.toBeInTheDocument();
        expect(screen.queryByText(COPY.en.statusEvaluating)).not.toBeInTheDocument();
      });
      await act(async () => {
        fireEvent.click(screen.getByRole('button', { name: new RegExp(`^${fromSq}\\b`, 'i') }));
      });
      await act(async () => {
        fireEvent.click(screen.getByRole('button', { name: new RegExp(`^${toSq}\\b`, 'i') }));
      });
      // Wait for Black's engine reply to complete and return the turn to White
      await waitFor(
        () => {
          expect(clockEl).toHaveAttribute('data-active-turn', 'w');
          expect(screen.getByText(new RegExp(`M${i + 1}/30`))).toBeInTheDocument();
        },
        { timeout: 3000 },
      );
    }

    // Move-12 modal MUST auto-open and Rapid clock MUST auto-pause
    const modal = await screen.findByRole('dialog', { name: COPY.en.move12.modalAria });
    expect(modal.id).toBe(ANCHORS.move12CheckinModal);

    expect(clockEl).toHaveAttribute('data-running', 'false');

    // Select top 2 imbalances and enter concrete strategic plan
    fireEvent.click(
      screen.getByRole('button', { name: COPY.en.selfReview.imbalanceLabels.minor_pieces }),
    );
    fireEvent.click(
      screen.getByRole('button', { name: COPY.en.selfReview.imbalanceLabels.files_squares }),
    );
    fireEvent.change(screen.getByLabelText(COPY.en.move12.planLabel), {
      target: { value: 'Control the d5 outpost and double rooks on the d-file.' },
    });

    fireEvent.click(screen.getByRole('button', { name: COPY.en.move12.submitBtn }));

    await waitFor(() => {
      expect(screen.queryByRole('dialog', { name: COPY.en.move12.modalAria })).not.toBeInTheDocument();
    });
    expect(clockEl).toHaveAttribute('data-running', 'true');

    // Resign & finish Rapid game -> passes move12Capture + saves sessionStorage draft
    fireEvent.click(screen.getByRole('button', { name: COPY.en.rapid.resignAria }));
    fireEvent.click(screen.getByRole('button', { name: COPY.en.viewScorecardBtn }));

    await waitFor(() => {
      expect(savedGameId).toBe('game-aabbccddeeff');
    });
    expect(capturedForScorecard).not.toBeNull();
    expect(capturedForScorecard!.imbalances).toEqual(['minor_pieces', 'files_squares']);
    expect(loadMove12Draft(savedGameId)?.imbalances).toEqual(['minor_pieces', 'files_squares']);

    unmount();

    // Now render ScorecardViewShell on ?tab=review -> Move-12 tags & plan pre-populate cleanly!
    render(
      <ScorecardViewShell
        t={COPY.en}
        lang="en"
        gameId={savedGameId}
        tab="review"
        api={api}
        initialMove12Capture={capturedForScorecard}
        onToggleLang={vi.fn()}
        onPlayAgain={vi.fn()}
        onMissingGame={vi.fn()}
        onPulseSaved={vi.fn()}
        onNotify={onNotify}
      />,
    );

    await screen.findByTestId('self-review-move12-linked-banner');
    expect(screen.getByTestId('self-review-move12-linked-banner')).toHaveTextContent(
      /Control the d5 outpost and double rooks on the d-file\./,
    );

    // Pre-selected imbalance chips in SelfReviewPanel
    expect(
      screen.getByRole('button', { name: COPY.en.selfReview.imbalanceLabels.minor_pieces }),
    ).toHaveAttribute('aria-pressed', 'true');
    expect(
      screen.getByRole('button', { name: COPY.en.selfReview.imbalanceLabels.files_squares }),
    ).toHaveAttribute('aria-pressed', 'true');

    // Notes textarea pre-populated with Move-10/12 Check-In Plan
    const notesEl = screen.getByLabelText(COPY.en.selfReview.notesLabel) as HTMLTextAreaElement;
    expect(notesEl.value).toContain('Control the d5 outpost and double rooks on the d-file.');

    // Add 3 candidate variations and save unassisted Self-Review
    fireEvent.change(screen.getByLabelText(COPY.en.selfReview.variationsLabel), {
      target: { value: '12. Nd5 Nxd5\n12. c4 e6\n12. Rac1 Rc8' },
    });
    fireEvent.click(screen.getByRole('button', { name: COPY.en.selfReview.saveBtn }));

    await waitFor(() => {
      expect(savedPayloads.length).toBe(2);
    });

    const reviewSavePayload = savedPayloads[1];
    expect(reviewSavePayload.gameId).toBe(savedGameId);
    expect(reviewSavePayload.selfReview).toMatchObject({
      completedBeforeEngine: true,
      variationCount: 3,
      move12Imbalances: ['minor_pieces', 'files_squares'],
    });
    expect(reviewSavePayload.selfReview?.unassistedNotes).toContain(
      'Control the d5 outpost and double rooks on the d-file.',
    );
    expect(loadMove12Draft(savedGameId)).toBeNull();
  }, 15_000);
});
