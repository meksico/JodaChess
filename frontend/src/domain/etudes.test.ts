import { Chess } from 'chess.js';
import { describe, expect, it } from 'vitest';
import {
  CURATED_ETUDES,
  CURATED_ETUDE_LIST,
  evaluateEtudeMove,
  getEtudeDefinition,
  getNextEtudeId,
} from './etudes';

describe('curated academy etudes', () => {
  it('defines all 5 canonical etudes with valid chess.js FENs and sequential progression', () => {
    expect(CURATED_ETUDE_LIST).toHaveLength(5);

    expect(CURATED_ETUDES['etude-1'].fen).toBe('6k1/5ppp/8/4r3/2N5/8/5PPP/6K1 w - - 0 1');
    expect(CURATED_ETUDES['etude-2'].fen).toBe('6k1/5ppp/2p1p3/3r4/6b1/4N3/3Q1PPP/6K1 w - - 0 1');
    expect(CURATED_ETUDES['etude-3'].fen).toBe('6k1/5pbp/6p1/8/3Q4/8/5PPP/6K1 w - - 0 1');
    expect(CURATED_ETUDES['etude-4'].fen).toBe('6k1/r4ppp/8/8/8/8/5PPP/4R1K1 w - - 0 1');
    expect(CURATED_ETUDES['etude-5'].fen).toBe('r3k3/5pp1/8/3N4/8/8/5PPP/6K1 w - - 0 1');

    for (const etude of CURATED_ETUDE_LIST) {
      const chess = new Chess(etude.fen);
      expect(chess.turn()).toBe('w');
      expect(chess.isGameOver()).toBe(false);
    }

    expect(getNextEtudeId('etude-1')).toBe('etude-2');
    expect(getNextEtudeId('etude-2')).toBe('etude-3');
    expect(getNextEtudeId('etude-3')).toBe('etude-4');
    expect(getNextEtudeId('etude-4')).toBe('etude-5');
    expect(getNextEtudeId('etude-5')).toBeNull();
    expect(getEtudeDefinition('etude-4').hintMoveUci).toBe('e1e8');
  });

  it('evaluates Etude 1 (Free Lunch) win and passive retry', () => {
    const win = evaluateEtudeMove('etude-1', 'c4e5');
    expect(win).toMatchObject({
      etudeId: 'etude-1',
      outcome: 'solved',
      feedbackKey: 'solved_etude_1',
      playedMoveSan: 'Nxe5',
      captured: 'r',
      isSolved: true,
      isTrap: false,
      arrows: [{ from: 'c4', to: 'e5', color: 'green' }],
    });

    const retry = evaluateEtudeMove('etude-1', 'c4a5');
    expect(retry).toMatchObject({
      outcome: 'try_again',
      feedbackKey: 'try_again_etude_1',
      isSolved: false,
      isTrap: false,
      arrows: [],
    });
  });

  it('evaluates Etude 2 (Count Before You Bite) traps on d5 and winning capture on g4', () => {
    const queenTrap = evaluateEtudeMove('etude-2', 'd2d5');
    expect(queenTrap).toMatchObject({
      outcome: 'trap',
      feedbackKey: 'trap_etude_2_queen',
      playedMoveSan: 'Qxd5',
      isSolved: false,
      isTrap: true,
      arrows: [
        { from: 'c6', to: 'd5', color: 'red' },
        { from: 'e6', to: 'd5', color: 'red' },
      ],
    });

    const knightTrap = evaluateEtudeMove('etude-2', 'e3d5');
    expect(knightTrap).toMatchObject({
      outcome: 'trap',
      feedbackKey: 'trap_etude_2_knight',
      playedMoveSan: 'Nxd5',
      isTrap: true,
    });

    const win = evaluateEtudeMove('etude-2', 'e3g4');
    expect(win).toMatchObject({
      outcome: 'solved',
      feedbackKey: 'solved_etude_2',
      playedMoveSan: 'Nxg4',
      captured: 'b',
      isSolved: true,
      arrows: [{ from: 'e3', to: 'g4', color: 'green' }],
    });
  });

  it('evaluates Etude 3 (Save Your Queen) safe squares vs diagonal & defended traps', () => {
    for (const safeMove of ['d4e3', 'd4d2', 'd4c4']) {
      const res = evaluateEtudeMove('etude-3', safeMove);
      expect(res?.outcome).toBe('solved');
      expect(res?.feedbackKey).toBe('solved_etude_3');
    }

    for (const diagonalTrap of ['d4f6', 'd4c3', 'd4g7']) {
      const res = evaluateEtudeMove('etude-3', diagonalTrap);
      expect(res?.outcome).toBe('trap');
      expect(res?.feedbackKey).toBe('trap_etude_3_diagonal');
      expect(res?.arrows.length).toBeGreaterThan(0);
      expect(res?.arrows[0].color).toBe('red');
    }

    const ignored = evaluateEtudeMove('etude-3', 'h2h3');
    expect(ignored).toMatchObject({
      outcome: 'trap',
      feedbackKey: 'trap_etude_3_ignored',
      arrows: [{ from: 'g7', to: 'd4', color: 'red' }],
    });
  });

  it('evaluates Etude 4 (Back-Rank Rescue) mate Re8# and missed mate Re5', () => {
    const win = evaluateEtudeMove('etude-4', 'e1e8');
    expect(win).toMatchObject({
      outcome: 'solved',
      feedbackKey: 'solved_etude_4',
      playedMoveSan: 'Re8#',
      isSolved: true,
      arrows: [{ from: 'e1', to: 'e8', color: 'green' }],
    });

    const missed = evaluateEtudeMove('etude-4', 'e1e5');
    expect(missed).toMatchObject({
      outcome: 'try_again',
      feedbackKey: 'trap_etude_4_missed_mate',
      playedMoveSan: 'Re5',
      isSolved: false,
    });
  });

  it('evaluates Etude 5 (Your First Fork) fork Nc7+ and traps Ne7/Nf6+', () => {
    const win = evaluateEtudeMove('etude-5', 'd5c7');
    expect(win).toMatchObject({
      outcome: 'solved',
      feedbackKey: 'solved_etude_5',
      playedMoveSan: 'Nc7+',
      isSolved: true,
      arrows: [
        { from: 'c7', to: 'e8', color: 'green' },
        { from: 'c7', to: 'a8', color: 'green' },
      ],
    });

    const kingTrap = evaluateEtudeMove('etude-5', 'd5e7');
    expect(kingTrap).toMatchObject({
      outcome: 'trap',
      feedbackKey: 'trap_etude_5_king_takes',
      arrows: [{ from: 'e8', to: 'e7', color: 'red' }],
    });

    const pawnTrap = evaluateEtudeMove('etude-5', 'd5f6');
    expect(pawnTrap).toMatchObject({
      outcome: 'trap',
      feedbackKey: 'trap_etude_5_pawn_takes',
      arrows: [{ from: 'g7', to: 'f6', color: 'red' }],
    });

    const retry = evaluateEtudeMove('etude-5', 'd5b6');
    expect(retry?.outcome).toBe('try_again');
    expect(retry?.feedbackKey).toBe('try_again_etude_5');
  });

  it('returns null for illegal moves', () => {
    expect(evaluateEtudeMove('etude-1', 'e2e4')).toBeNull();
    expect(evaluateEtudeMove('etude-4', 'e1e9')).toBeNull();
  });
});
