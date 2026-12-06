import { describe, expect, it, vi } from 'vitest';
import type { EngineAnalysisResult, EnginePvLine } from './chessTypes';
import {
  allowsImmediateOpponentMateIn1,
  BLUNDER_CP_THRESHOLD,
  CALIBRATOR_PROFILES,
  evaluatePlayerBlunder,
  getCalibratorProfile,
  pickCalibratedCandidate,
  selectCalibratedEngineMove,
} from './calibrator';
import { analyzeMoveTacticalFacts, STANDARD_START_FEN } from './tacticalFacts';
import type { ChessEnginePort } from '../ports/chessEnginePort';

function makePvLine(
  multipv: number,
  bestMove: string,
  scoreCp = 0,
  mateIn: number | null = null,
): EnginePvLine {
  return {
    multipv,
    depth: 6,
    scoreCp,
    whiteScoreCp: scoreCp,
    mateIn,
    pv: [bestMove],
    bestMove,
  };
}

describe('Beginner Move Calibrator (REQ-CORE-002)', () => {
  it('defines exact SRS Section 2.9 calibrator profiles for Lv1, Lv2, and Lv3', () => {
    expect(CALIBRATOR_PROFILES[1]).toEqual({
      level: 1,
      skillLevel: 0,
      depth: 4,
      multiPv: 4,
      weights: [0.4, 0.3, 0.2, 0.1],
      filterSelfMateIn1: true,
    });
    expect(CALIBRATOR_PROFILES[2]).toEqual({
      level: 2,
      skillLevel: 3,
      depth: 6,
      multiPv: 3,
      weights: [0.55, 0.3, 0.15],
      filterSelfMateIn1: false,
    });
    expect(CALIBRATOR_PROFILES[3]).toEqual({
      level: 3,
      skillLevel: 6,
      depth: 8,
      multiPv: 2,
      weights: [0.8, 0.2],
      filterSelfMateIn1: false,
    });
    expect(getCalibratorProfile(2)).toBe(CALIBRATOR_PROFILES[2]);
  });

  it('extends calibrator profiles across Stockfish Lv4, Lv5, and Lv6 (600-2200 Elo) (#39)', async () => {
    expect(CALIBRATOR_PROFILES[4]).toEqual({
      level: 4,
      skillLevel: 9,
      depth: 8,
      multiPv: 2,
      weights: [0.88, 0.12],
      filterSelfMateIn1: false,
    });
    expect(CALIBRATOR_PROFILES[5]).toEqual({
      level: 5,
      skillLevel: 12,
      depth: 10,
      multiPv: 1,
      weights: [1.0],
      filterSelfMateIn1: false,
    });
    expect(CALIBRATOR_PROFILES[6]).toEqual({
      level: 6,
      skillLevel: 16,
      depth: 12,
      multiPv: 1,
      weights: [1.0],
      filterSelfMateIn1: false,
    });

    const analyzeMock = vi.fn<ChessEnginePort['analyze']>().mockResolvedValue({
      fen: STANDARD_START_FEN,
      depth: 12,
      bestMove: 'd2d4',
      ponderMove: null,
      lines: [makePvLine(1, 'd2d4', 35)],
      elapsedMs: 18,
    });
    const fakeEngine: ChessEnginePort = {
      init: vi.fn().mockResolvedValue(undefined),
      analyze: analyzeMock,
      stop: vi.fn(),
      terminate: vi.fn(),
      isReady: vi.fn().mockReturnValue(true),
    };

    const selection = await selectCalibratedEngineMove(
      fakeEngine,
      STANDARD_START_FEN,
      6,
      () => 0.5,
    );
    expect(analyzeMock).toHaveBeenCalledWith({
      fen: STANDARD_START_FEN,
      depth: 12,
      multiPv: 1,
      skillLevel: 16,
    });
    expect(selection?.moveUci).toBe('d2d4');
  });

  it('samples weighted MultiPV candidates deterministically across Lv1, Lv2, and Lv3', () => {
    const lines: EnginePvLine[] = [
      makePvLine(1, 'e7e5', 10),
      makePvLine(2, 'c7c5', 5),
      makePvLine(3, 'e7e6', -10),
      makePvLine(4, 'd7d5', -20),
    ];
    const afterE4Fen =
      'rnbqkbnr/pppppppp/8/8/4P3/8/PPPP1PPP/RNBQKBNR b KQkq - 0 1';

    expect(pickCalibratedCandidate(afterE4Fen, lines, 1, () => 0.1)?.moveUci).toBe('e7e5');
    expect(pickCalibratedCandidate(afterE4Fen, lines, 1, () => 0.45)?.moveUci).toBe('c7c5');
    expect(pickCalibratedCandidate(afterE4Fen, lines, 1, () => 0.75)?.moveUci).toBe('e7e6');
    expect(pickCalibratedCandidate(afterE4Fen, lines, 1, () => 0.95)?.moveUci).toBe('d7d5');

    expect(pickCalibratedCandidate(afterE4Fen, lines, 2, () => 0.54)?.moveUci).toBe('e7e5');
    expect(pickCalibratedCandidate(afterE4Fen, lines, 2, () => 0.56)?.moveUci).toBe('c7c5');
    expect(pickCalibratedCandidate(afterE4Fen, lines, 2, () => 0.9)?.moveUci).toBe('e7e6');

    expect(pickCalibratedCandidate(afterE4Fen, lines, 3, () => 0.79)?.moveUci).toBe('e7e5');
    expect(pickCalibratedCandidate(afterE4Fen, lines, 3, () => 0.85)?.moveUci).toBe('c7c5');
  });

  it('filters out self-mate-in-1 candidates on Lv1 and re-normalizes remaining weights', () => {
    const backRankGuardFen = '3r2k1/5ppp/8/8/8/8/5PPP/4Q1K1 b - - 0 1';

    expect(allowsImmediateOpponentMateIn1(backRankGuardFen, 'd8d3')).toBe(true);
    expect(allowsImmediateOpponentMateIn1(backRankGuardFen, 'h7h6')).toBe(false);

    const lines: EnginePvLine[] = [
      makePvLine(1, 'd8d3', -9990, -1),
      makePvLine(2, 'h7h6', -50),
      makePvLine(3, 'g7g6', -60),
      makePvLine(4, 'd8d4', -9990, -1),
    ];

    const firstSafe = pickCalibratedCandidate(backRankGuardFen, lines, 1, () => 0.01);
    expect(firstSafe?.moveUci).toBe('h7h6');
    expect(firstSafe?.filteredSelfMateCount).toBe(2);

    const secondSafe = pickCalibratedCandidate(backRankGuardFen, lines, 1, () => 0.99);
    expect(secondSafe?.moveUci).toBe('g7g6');
    expect(secondSafe?.filteredSelfMateCount).toBe(2);
  });

  it('falls back gracefully if every MultiPV candidate allows mate-in-1', () => {
    const backRankGuardFen = '3r2k1/5ppp/8/8/8/8/5PPP/4Q1K1 b - - 0 1';
    const allMateLines: EnginePvLine[] = [
      makePvLine(1, 'd8d3', -9990, -1),
      makePvLine(2, 'd8d4', -9990, -1),
    ];

    const fallback = pickCalibratedCandidate(backRankGuardFen, allMateLines, 1, () => 0.1);
    expect(fallback?.moveUci).toBe('d8d3');
    expect(fallback?.filteredSelfMateCount).toBe(2);
  });

  it('forwards exact depth, multiPv, and skillLevel to ChessEnginePort', async () => {
    const analyzeMock = vi.fn<ChessEnginePort['analyze']>().mockResolvedValue({
      fen: STANDARD_START_FEN,
      depth: 8,
      bestMove: 'e2e4',
      ponderMove: null,
      lines: [makePvLine(1, 'e2e4', 25), makePvLine(2, 'd2d4', 20)],
      elapsedMs: 12,
    });
    const fakeEngine: ChessEnginePort = {
      init: vi.fn().mockResolvedValue(undefined),
      analyze: analyzeMock,
      stop: vi.fn(),
      terminate: vi.fn(),
      isReady: vi.fn().mockReturnValue(true),
    };

    const selection = await selectCalibratedEngineMove(
      fakeEngine,
      STANDARD_START_FEN,
      3,
      () => 0.9,
    );

    expect(analyzeMock).toHaveBeenCalledWith({
      fen: STANDARD_START_FEN,
      depth: 8,
      multiPv: 2,
      skillLevel: 6,
    });
    expect(selection?.moveUci).toBe('d2d4');
    expect(selection?.moveSan).toBe('d4');
  });
});

describe('Blunder Evaluator (REQ-CORE-004)', () => {
  it('flags cpDelta <= -200 as cp_drop blunder', () => {
    const engineBefore: EngineAnalysisResult = {
      fen: STANDARD_START_FEN,
      depth: 5,
      bestMove: 'e2e4',
      ponderMove: null,
      lines: [makePvLine(1, 'e2e4', 25)],
      elapsedMs: 10,
    };
    const engineAfter: EngineAnalysisResult = {
      fen: 'rnbqkbnr/pppppppp/8/8/8/P7/1PPPPPPP/RNBQKBNR b KQkq - 0 1',
      depth: 5,
      bestMove: 'e7e5',
      ponderMove: null,
      lines: [makePvLine(1, 'e7e5', 220)],
      elapsedMs: 10,
    };

    const facts = analyzeMoveTacticalFacts({
      beforeFen: STANDARD_START_FEN,
      move: 'a2a3',
      engineBefore,
      engineAfter,
    });
    const blunder = evaluatePlayerBlunder({ facts, engineBefore, engineAfter });

    expect(facts.cpDelta).toBeLessThanOrEqual(BLUNDER_CP_THRESHOLD);
    expect(blunder.isBlunder).toBe(true);
    expect(blunder.reasons).toContain('cp_drop');
    expect(blunder.bestMoveUci).toBe('e2e4');
    expect(blunder.bestMoveSan).toBe('e4');
  });

  it('flags leaving a valuable piece (>= 3 pts) hanging as hanging_piece blunder', () => {
    const beforeFen =
      'rnbqkbnr/pppp1ppp/8/4p3/4P3/8/PPPP1PPP/RNBQKBNR w KQkq - 0 2';
    const engineBefore: EngineAnalysisResult = {
      fen: beforeFen,
      depth: 5,
      bestMove: 'g1f3',
      ponderMove: null,
      lines: [makePvLine(1, 'g1f3', 30)],
      elapsedMs: 8,
    };

    const facts = analyzeMoveTacticalFacts({
      beforeFen,
      move: 'f1a6',
      engineBefore,
    });
    const blunder = evaluatePlayerBlunder({ facts, engineBefore });

    expect(blunder.isBlunder).toBe(true);
    expect(blunder.reasons).toContain('hanging_piece');
    expect(blunder.hangingValuableSquares).toContain('a6');
    expect(blunder.bestMoveUci).toBe('g1f3');
    expect(blunder.arrows.some((a) => a.color === 'red' && a.to === 'a6')).toBe(true);
    expect(blunder.arrows.some((a) => a.color === 'green' && a.to === 'f3')).toBe(true);
  });

  it('flags allowing opponent mate-in-1 (Fools Mate setup)', () => {
    const foolsBeforeFen =
      'rnbqkbnr/pppp1ppp/8/4p3/6P1/8/PPPPPP1P/RNBQKBNR w KQkq - 0 2';
    const facts = analyzeMoveTacticalFacts({
      beforeFen: foolsBeforeFen,
      move: 'f2f3',
    });
    const blunder = evaluatePlayerBlunder({ facts });

    expect(blunder.isBlunder).toBe(true);
    expect(blunder.allowsMateIn1).toBe(true);
    expect(blunder.reasons).toContain('allows_mate_in_1');
  });

  it('does not flag quiet safe moves or player checkmate as blunders', () => {
    const engineBefore: EngineAnalysisResult = {
      fen: STANDARD_START_FEN,
      depth: 5,
      bestMove: 'e2e4',
      ponderMove: null,
      lines: [makePvLine(1, 'e2e4', 20)],
      elapsedMs: 5,
    };
    const engineAfter: EngineAnalysisResult = {
      fen: 'rnbqkbnr/pppppppp/8/8/4P3/8/PPPP1PPP/RNBQKBNR b KQkq - 0 1',
      depth: 5,
      bestMove: 'e7e5',
      ponderMove: null,
      lines: [makePvLine(1, 'e7e5', -18)],
      elapsedMs: 5,
    };

    const safeFacts = analyzeMoveTacticalFacts({
      beforeFen: STANDARD_START_FEN,
      move: 'e2e4',
      engineBefore,
      engineAfter,
    });
    expect(
      evaluatePlayerBlunder({ facts: safeFacts, engineBefore, engineAfter }).isBlunder,
    ).toBe(false);

    const mateFen = '6k1/r4ppp/8/8/8/8/5PPP/4R1K1 w - - 0 1';
    const mateFacts = analyzeMoveTacticalFacts({
      beforeFen: mateFen,
      move: 'e1e8',
    });
    const mateBlunder = evaluatePlayerBlunder({ facts: mateFacts });
    expect(mateBlunder.isBlunder).toBe(false);
    expect(mateBlunder.reasons).toEqual([]);
  });
});
