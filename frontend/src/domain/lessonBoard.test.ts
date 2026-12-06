import { describe, expect, it } from 'vitest';
import {
  applyLessonMove,
  getLessonLegalTargets,
  isMicroCheckMoveValid,
  parseLessonFen,
} from './lessonBoard';
import { parseLessonMarkdown } from './lessonMarkdown';

describe('lessonBoard domain engine (standard FIDE + kingless Phase 1 FENs)', () => {
  it('parses standard FEN and validates FIDE micro-check moves', () => {
    const fen = '4k3/ppp5/8/8/8/8/PPP5/4K3 w - - 0 1';
    const board = parseLessonFen(fen);
    expect(board.hasBothKings).toBe(true);
    expect(board.turn).toBe('w');
    expect(board.pieces.b2).toEqual({ color: 'w', type: 'p' });

    const targets = getLessonLegalTargets(fen, 'b2');
    expect(targets).toContain('b3');
    expect(targets).toContain('b4');

    const ok = applyLessonMove(fen, 'b2', 'b4', ['b2b4']);
    expect(ok).not.toBeNull();
    expect(ok?.uci).toBe('b2b4');
    expect(ok?.matchedValidMove).toBe(true);

    const wrong = applyLessonMove(fen, 'b2', 'b3', ['b2b4']);
    expect(wrong?.matchedValidMove).toBe(false);
  });

  it('supports kingless Phase 1 pawn race & rook gem-maze FENs without throwing', () => {
    const pawnRaceFen = '8/pppppppp/8/8/8/8/PPPPPPPP/8 w - - 0 1';
    const parsedPawn = parseLessonFen(pawnRaceFen);
    expect(parsedPawn.hasBothKings).toBe(false);
    expect(getLessonLegalTargets(pawnRaceFen, 'e2')).toEqual(['e3', 'e4']);

    const pawnOutcome = applyLessonMove(pawnRaceFen, 'e2', 'e4', ['e2e4']);
    expect(pawnOutcome).not.toBeNull();
    expect(pawnOutcome?.matchedValidMove).toBe(true);
    expect(parseLessonFen(pawnOutcome!.nextFen).pieces.e4).toEqual({ color: 'w', type: 'p' });
    expect(parseLessonFen(pawnOutcome!.nextFen).pieces.e2).toBeNull();

    const rookMazeFen = '8/8/8/8/8/8/8/R7 w - - 0 1';
    const rookTargets = getLessonLegalTargets(rookMazeFen, 'a1');
    expect(rookTargets).toContain('a8');
    expect(rookTargets).toContain('h1');

    const rookOutcome = applyLessonMove(rookMazeFen, 'a1', 'a8', ['a1a8']);
    expect(rookOutcome?.matchedValidMove).toBe(true);
    expect(rookOutcome?.san).toBe('Ra8');
  });

  it('matches promotion UCI moves cleanly', () => {
    expect(isMicroCheckMoveValid('e7e8q', ['e7e8q'])).toBe(true);
    expect(isMicroCheckMoveValid('e7e8q', ['e7e8'])).toBe(true);
    expect(isMicroCheckMoveValid('e7e8n', ['e7e8q'])).toBe(false);
  });
});

describe('lessonMarkdown parser', () => {
  it('parses headings, paragraphs, bold, italic, inline code, and bullet lists', () => {
    const md = [
      '## Key Concept',
      '',
      '**Goal:** Guard *every* piece on `e5`.',
      '',
      '- Count **attackers**',
      '- Count `defenders`',
    ].join('\n');

    const blocks = parseLessonMarkdown(md);
    expect(blocks).toHaveLength(3);
    expect(blocks[0].type).toBe('heading');
    expect(blocks[1]).toEqual({
      type: 'paragraph',
      runs: [
        { type: 'bold', text: 'Goal:' },
        { type: 'text', text: ' Guard ' },
        { type: 'italic', text: 'every' },
        { type: 'text', text: ' piece on ' },
        { type: 'code', text: 'e5' },
        { type: 'text', text: '.' },
      ],
    });
    expect(blocks[2].type).toBe('list');
  });
});
