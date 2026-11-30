import { describe, expect, it } from 'vitest';
import {
  buildPulseBreakdown,
  buildReactionBreakdown,
  filterFeedbackEventsByGame,
  findTranscriptByGameId,
  formatShortTimestamp,
  parsePgnMovePairs,
} from './adminAnalytics';
import type { AdminGameTranscript, FeedbackEventItem } from '../shared/types';

describe('adminAnalytics domain helpers', () => {
  it('builds reaction breakdown percentages and handles zero totals', () => {
    const empty = buildReactionBreakdown({
      helpful: 0,
      simpler: 0,
      arrows: 0,
      harder: 0,
      confusing: 0,
    });
    expect(empty.every((item) => item.count === 0 && item.percent === 0)).toBe(true);

    const populated = buildReactionBreakdown({
      helpful: 4,
      simpler: 2,
      arrows: 1,
      harder: 1,
      confusing: 2,
    });
    expect(populated).toEqual([
      { key: 'helpful', count: 4, percent: 40 },
      { key: 'simpler', count: 2, percent: 20 },
      { key: 'arrows', count: 1, percent: 10 },
      { key: 'harder', count: 1, percent: 10 },
      { key: 'confusing', count: 2, percent: 20 },
    ]);
  });

  it('builds 5s pulse distribution percentages and handles zero totals', () => {
    const empty = buildPulseBreakdown({ tooEasy: 0, justRight: 0, brainFried: 0 });
    expect(empty.every((item) => item.count === 0 && item.percent === 0)).toBe(true);

    const populated = buildPulseBreakdown({ tooEasy: 1, justRight: 3, brainFried: 1 });
    expect(populated).toEqual([
      { key: 'too_easy', count: 1, percent: 20 },
      { key: 'just_right', count: 3, percent: 60 },
      { key: 'brain_fried', count: 1, percent: 20 },
    ]);
  });

  it('parses standard PGN movetext, headers, comments, odd plies, and empty strings', () => {
    expect(parsePgnMovePairs('')).toEqual([]);
    expect(parsePgnMovePairs('1. Nxe5')).toEqual([{ moveNumber: 1, white: 'Nxe5', black: null }]);
    expect(
      parsePgnMovePairs(
        '[Event "Street Sparring"]\n[Result "1-0"]\n\n1. e4 e5 {opening} 2. Nf3 Nc6 3. Bb5 1-0',
      ),
    ).toEqual([
      { moveNumber: 1, white: 'e4', black: 'e5' },
      { moveNumber: 2, white: 'Nf3', black: 'Nc6' },
      { moveNumber: 3, white: 'Bb5', black: null },
    ]);
    expect(parsePgnMovePairs('1... e5 2. Nf3 Nc6 *')).toEqual([
      { moveNumber: 1, white: '…', black: 'e5' },
      { moveNumber: 2, white: 'Nf3', black: 'Nc6' },
    ]);
  });

  it('filters feedback events by gameId and selects matching game transcript', () => {
    const events: FeedbackEventItem[] = [
      {
        eventId: 'e1',
        kind: 'reaction',
        gameId: 'game-a',
        moveSan: 'e4',
        fen: 'fen-1',
        label: 'Helpful',
        reaction: 'helpful',
        lang: 'en',
        persona: 'academy',
      },
      {
        eventId: 'e2',
        kind: 'pulse',
        gameId: 'game-b',
        moveSan: 'Game End',
        fen: '—',
        label: 'Just right',
        pulseRating: 'just_right',
        lang: 'en',
        persona: 'academy',
      },
    ];
    expect(filterFeedbackEventsByGame(events, null)).toHaveLength(2);
    expect(filterFeedbackEventsByGame(events, 'game-b').map((e) => e.eventId)).toEqual(['e2']);

    const games: AdminGameTranscript[] = [
      {
        gameId: 'game-a',
        uid: 'u1',
        mode: 'sparring',
        etudeId: null,
        level: 1,
        pgn: '1. e4 e5',
        scores5d: { material: 80, tactics: 75, calculation: 60, kingSafety: 80, tempo: 70 },
        highlightMove: '1. e4',
        turningPoint: '1... e5',
        savedAt: '2026-11-30T18:00:00Z',
        reactionCount: 1,
        confusingCount: 0,
        pulseRating: null,
        pulseNote: '',
      },
      {
        gameId: 'game-b',
        uid: 'u1',
        mode: 'etude',
        etudeId: 'etude-1',
        level: 1,
        pgn: '1. Nxe5',
        scores5d: { material: 100, tactics: 100, calculation: 80, kingSafety: 80, tempo: 80 },
        highlightMove: '1. Nxe5',
        turningPoint: '1. Nxe5',
        savedAt: '2026-11-30T18:05:00Z',
        reactionCount: 0,
        confusingCount: 0,
        pulseRating: 'just_right',
        pulseNote: 'Clean!',
      },
    ];

    expect(findTranscriptByGameId([], 'game-a')).toBeNull();
    expect(findTranscriptByGameId(games, null)?.gameId).toBe('game-a');
    expect(findTranscriptByGameId(games, 'game-b')?.gameId).toBe('game-b');
    expect(findTranscriptByGameId(games, 'unknown')?.gameId).toBe('game-a');
  });

  it('formats ISO timestamps into compact UTC strings safely', () => {
    expect(formatShortTimestamp('2026-11-30T09:05:12Z')).toBe('09:05 UTC');
    expect(formatShortTimestamp('invalid-date')).toBe('');
    expect(formatShortTimestamp(undefined)).toBe('');
  });
});
