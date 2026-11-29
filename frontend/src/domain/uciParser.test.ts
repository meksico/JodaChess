import { describe, expect, it } from 'vitest';
import {
  MATE_SCORE_BASE,
  mateToCentipawns,
  parseUciBestMoveLine,
  parseUciInfoLine,
} from './uciParser';

describe('uciParser', () => {
  it('converts mate scores symmetrically around MATE_SCORE_BASE', () => {
    expect(mateToCentipawns(1)).toBe(MATE_SCORE_BASE - 10);
    expect(mateToCentipawns(3)).toBe(MATE_SCORE_BASE - 30);
    expect(mateToCentipawns(-1)).toBe(-MATE_SCORE_BASE + 10);
    expect(mateToCentipawns(-2)).toBe(-MATE_SCORE_BASE + 20);
    expect(mateToCentipawns(0)).toBe(0);
  });

  it('parses cp info lines and flips whiteScoreCp when Black is to move', () => {
    const whiteLine = parseUciInfoLine(
      'info depth 6 seldepth 8 multipv 1 score cp 512 nodes 1200 nps 120000 time 10 pv c4e5 g8f8',
      'w',
    );
    expect(whiteLine).toEqual({
      multipv: 1,
      depth: 6,
      scoreCp: 512,
      whiteScoreCp: 512,
      mateIn: null,
      pv: ['c4e5', 'g8f8'],
      bestMove: 'c4e5',
    });

    const blackLine = parseUciInfoLine(
      'info depth 5 multipv 2 score cp -145 pv e7e5 g1f3',
      'b',
    );
    expect(blackLine).toEqual({
      multipv: 2,
      depth: 5,
      scoreCp: -145,
      whiteScoreCp: 145,
      mateIn: null,
      pv: ['e7e5', 'g1f3'],
      bestMove: 'e7e5',
    });
  });

  it('parses mate info lines and defaults multipv to 1', () => {
    const line = parseUciInfoLine(
      'info depth 4 score mate 1 pv e1e8',
      'w',
    );
    expect(line).toEqual({
      multipv: 1,
      depth: 4,
      scoreCp: MATE_SCORE_BASE - 10,
      whiteScoreCp: MATE_SCORE_BASE - 10,
      mateIn: 1,
      pv: ['e1e8'],
      bestMove: 'e1e8',
    });

    const blackMated = parseUciInfoLine(
      'info depth 4 score mate -2 pv g8h8 e1e8',
      'b',
    );
    expect(blackMated?.whiteScoreCp).toBe(MATE_SCORE_BASE - 20);
  });

  it('ignores bound, currmove, string, and incomplete info lines', () => {
    expect(
      parseUciInfoLine(
        'info depth 8 multipv 1 score cp 120 lowerbound pv e2e4',
        'w',
      ),
    ).toBeNull();
    expect(
      parseUciInfoLine(
        'info depth 8 multipv 1 score cp 120 upperbound pv e2e4',
        'w',
      ),
    ).toBeNull();
    expect(parseUciInfoLine('info depth 8 currmove e2e4 currmovenumber 1', 'w')).toBeNull();
    expect(parseUciInfoLine('info string NNUE evaluation using nn-lite.nnue', 'w')).toBeNull();
    expect(parseUciInfoLine('readyok', 'w')).toBeNull();
  });

  it('parses bestmove lines with and without ponder, and handles (none)', () => {
    expect(parseUciBestMoveLine('bestmove e2e4 ponder e7e5')).toEqual({
      bestMove: 'e2e4',
      ponderMove: 'e7e5',
    });
    expect(parseUciBestMoveLine('bestmove c4e5')).toEqual({
      bestMove: 'c4e5',
      ponderMove: null,
    });
    expect(parseUciBestMoveLine('bestmove (none)')).toEqual({
      bestMove: null,
      ponderMove: null,
    });
    expect(parseUciBestMoveLine('info depth 1')).toBeNull();
  });
});
