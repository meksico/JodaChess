import { Chess } from 'chess.js';
import type { ChessEnginePort } from '../ports/chessEnginePort';
import type { BotLevel } from '../shared/types';
import type {
  ArrowHint,
  EngineAnalysisResult,
  EnginePvLine,
  MoveTacticalFacts,
  SquareCoord,
} from './chessTypes';
import {
  analyzePosition,
  uciToSan,
  validateAndApplyMove,
} from './tacticalFacts';

export const BLUNDER_CP_THRESHOLD = -200;
export const VALUABLE_HANGING_MIN_VALUE = 3;

export type BlunderReason = 'cp_drop' | 'hanging_piece' | 'allows_mate_in_1';

export interface CalibratorProfile {
  level: BotLevel;
  skillLevel: number;
  depth: number;
  multiPv: number;
  weights: readonly number[];
  filterSelfMateIn1: boolean;
}

export const BOT_LEVEL_ELO_LABELS: Record<BotLevel, string> = {
  1: '~600',
  2: '~800',
  3: '~1000',
  4: '~1200',
  5: '~1500',
  6: '~2000',
  7: '~1650',
  8: '~2400+',
};

export const CALIBRATOR_PROFILES: Record<BotLevel, CalibratorProfile> = {
  1: {
    level: 1,
    skillLevel: 0,
    depth: 4,
    multiPv: 4,
    weights: [0.4, 0.3, 0.2, 0.1],
    filterSelfMateIn1: true,
  },
  2: {
    level: 2,
    skillLevel: 3,
    depth: 6,
    multiPv: 3,
    weights: [0.55, 0.3, 0.15],
    filterSelfMateIn1: false,
  },
  3: {
    level: 3,
    skillLevel: 6,
    depth: 8,
    multiPv: 2,
    weights: [0.8, 0.2],
    filterSelfMateIn1: false,
  },
  4: {
    level: 4,
    skillLevel: 9,
    depth: 8,
    multiPv: 2,
    weights: [0.88, 0.12],
    filterSelfMateIn1: false,
  },
  5: {
    level: 5,
    skillLevel: 12,
    depth: 10,
    multiPv: 1,
    weights: [1.0],
    filterSelfMateIn1: false,
  },
  6: {
    level: 6,
    skillLevel: 16,
    depth: 12,
    multiPv: 1,
    weights: [1.0],
    filterSelfMateIn1: false,
  },
  7: {
    level: 7,
    skillLevel: 14,
    depth: 10,
    multiPv: 1,
    weights: [1.0],
    filterSelfMateIn1: false,
  },
  8: {
    level: 8,
    skillLevel: 20,
    depth: 14,
    multiPv: 1,
    weights: [1.0],
    filterSelfMateIn1: false,
  },
};

export interface CalibratedMoveSelection {
  moveUci: string;
  moveSan: string;
  selectedLine: EnginePvLine | null;
  selectedIndex: number;
  filteredSelfMateCount: number;
  level: BotLevel;
  profile: CalibratorProfile;
}

export interface EvaluateBlunderInput {
  facts: MoveTacticalFacts;
  engineBefore?: EngineAnalysisResult;
  engineAfter?: EngineAnalysisResult;
}

export interface BlunderEvaluation {
  isBlunder: boolean;
  reasons: BlunderReason[];
  cpDelta: number;
  hangingValuableSquares: SquareCoord[];
  allowsMateIn1: boolean;
  bestMoveUci: string | null;
  bestMoveSan: string | null;
  arrows: ArrowHint[];
}

export function getCalibratorProfile(level: BotLevel): CalibratorProfile {
  return CALIBRATOR_PROFILES[level];
}

function hasImmediateMateIn1Reply(chess: Chess): boolean {
  if (chess.isGameOver()) {
    return false;
  }
  const replies = chess.moves({ verbose: true });
  for (const reply of replies) {
    chess.move(reply);
    const isMate = chess.isCheckmate();
    chess.undo();
    if (isMate) {
      return true;
    }
  }
  return false;
}

/**
 * Checks whether playing `candidateUci` from `fen` allows the opponent
 * an immediate checkmate-in-1 reply.
 */
export function allowsImmediateOpponentMateIn1(
  fen: string,
  candidateUci: string,
): boolean {
  const applied = validateAndApplyMove(fen, candidateUci);
  if (!applied) {
    return true;
  }
  const afterChess = new Chess(applied.afterFen);
  return hasImmediateMateIn1Reply(afterChess);
}

/**
 * Selects a calibrated move from Stockfish MultiPV lines according to SRS Section 2.9.
 */
export function pickCalibratedCandidate(
  fen: string,
  lines: readonly EnginePvLine[],
  level: BotLevel,
  rng: () => number = Math.random,
): CalibratedMoveSelection | null {
  const profile = getCalibratorProfile(level);
  const sorted = [...lines].sort((a, b) => a.multipv - b.multipv);

  const seenMoves = new Set<string>();
  const legalCandidates: Array<{
    line: EnginePvLine;
    moveUci: string;
    moveSan: string;
    weight: number;
  }> = [];

  for (const line of sorted) {
    if (legalCandidates.length >= profile.multiPv) {
      break;
    }
    const rawUci = line.bestMove.trim().toLowerCase();
    if (!rawUci || seenMoves.has(rawUci)) {
      continue;
    }
    const applied = validateAndApplyMove(fen, rawUci);
    if (!applied) {
      continue;
    }
    seenMoves.add(applied.moveUci);
    const weight = profile.weights[legalCandidates.length] ?? 0;
    if (weight <= 0) {
      continue;
    }
    legalCandidates.push({
      line,
      moveUci: applied.moveUci,
      moveSan: applied.moveSan,
      weight,
    });
  }

  if (legalCandidates.length === 0) {
    return null;
  }

  let pool = legalCandidates;
  let filteredSelfMateCount = 0;

  if (profile.filterSelfMateIn1) {
    const safePool = legalCandidates.filter((candidate) => {
      const isSelfMate =
        candidate.line.mateIn === -1 ||
        allowsImmediateOpponentMateIn1(fen, candidate.moveUci);
      if (isSelfMate) {
        filteredSelfMateCount += 1;
      }
      return !isSelfMate;
    });
    if (safePool.length > 0) {
      pool = safePool;
    }
  }

  const totalWeight = pool.reduce((sum, item) => sum + item.weight, 0);
  const rawRoll = rng();
  const normalizedRoll = Number.isFinite(rawRoll)
    ? Math.max(0, Math.min(1 - 1e-12, rawRoll))
    : 0;
  const target = normalizedRoll * totalWeight;

  let cumulative = 0;
  let chosenIndex = pool.length - 1;
  for (let i = 0; i < pool.length; i += 1) {
    cumulative += pool[i].weight;
    if (target < cumulative) {
      chosenIndex = i;
      break;
    }
  }

  const chosen = pool[chosenIndex];
  return {
    moveUci: chosen.moveUci,
    moveSan: chosen.moveSan,
    selectedLine: chosen.line,
    selectedIndex: chosenIndex,
    filteredSelfMateCount,
    level,
    profile,
  };
}

/**
 * Runs Stockfish MultiPV analysis for `level` and samples a beginner-calibrated move.
 */
export async function selectCalibratedEngineMove(
  engine: ChessEnginePort,
  fen: string,
  level: BotLevel,
  rng: () => number = Math.random,
): Promise<CalibratedMoveSelection | null> {
  const chess = new Chess(fen);
  if (chess.moves().length === 0) {
    return null;
  }

  const profile = getCalibratorProfile(level);
  const analysis = await engine.analyze({
    fen,
    depth: profile.depth,
    multiPv: profile.multiPv,
    skillLevel: profile.skillLevel,
  });

  const picked = pickCalibratedCandidate(fen, analysis.lines, level, rng);
  if (picked) {
    return picked;
  }

  if (analysis.bestMove) {
    const applied = validateAndApplyMove(fen, analysis.bestMove);
    if (applied) {
      return {
        moveUci: applied.moveUci,
        moveSan: applied.moveSan,
        selectedLine: null,
        selectedIndex: 0,
        filteredSelfMateCount: 0,
        level,
        profile,
      };
    }
  }

  return null;
}

function dedupeArrows(arrows: readonly ArrowHint[]): ArrowHint[] {
  const seen = new Set<string>();
  const unique: ArrowHint[] = [];
  for (const arrow of arrows) {
    const key = `${arrow.from}->${arrow.to}:${arrow.color}`;
    if (!seen.has(key)) {
      seen.add(key);
      unique.push(arrow);
    }
  }
  return unique;
}

/**
 * Evaluates whether a player move is a blunder per SRS Section 2.9 thresholds.
 */
export function evaluatePlayerBlunder(
  input: EvaluateBlunderInput,
): BlunderEvaluation {
  const { facts, engineBefore, engineAfter } = input;
  const afterChess = new Chess(facts.afterFen);

  const rawBestBefore =
    engineBefore?.lines[0]?.bestMove ?? engineBefore?.bestMove ?? null;
  const bestApplied =
    rawBestBefore && rawBestBefore !== facts.moveUci
      ? validateAndApplyMove(facts.beforeFen, rawBestBefore)
      : null;
  const bestMoveUci = bestApplied ? bestApplied.moveUci : null;
  const bestMoveSan = bestApplied
    ? bestApplied.moveSan
    : uciToSan(facts.beforeFen, bestMoveUci);

  if (afterChess.isCheckmate()) {
    return {
      isBlunder: false,
      reasons: [],
      cpDelta: facts.cpDelta,
      hangingValuableSquares: [],
      allowsMateIn1: false,
      bestMoveUci: null,
      bestMoveSan: null,
      arrows: [],
    };
  }

  const beforeSummary = analyzePosition(facts.beforeFen, engineBefore);
  const afterSummary = analyzePosition(facts.afterFen, engineAfter);

  const allowsMateIn1 =
    engineAfter?.lines[0]?.mateIn === 1 || hasImmediateMateIn1Reply(afterChess);

  const moverHangingSquares = afterSummary.hangingSquares.filter(
    (sq) => afterSummary.attackerDefenderMap[sq]?.occupant?.color === facts.moverColor,
  );
  const hangingValuableSquares = moverHangingSquares.filter((sq) => {
    const occupant = afterSummary.attackerDefenderMap[sq]?.occupant;
    if (!occupant || occupant.value < VALUABLE_HANGING_MIN_VALUE) {
      return false;
    }
    return sq === facts.to || !beforeSummary.hangingSquares.includes(sq);
  });

  const reasons: BlunderReason[] = [];
  if (allowsMateIn1) {
    reasons.push('allows_mate_in_1');
  }
  if (facts.cpDelta <= BLUNDER_CP_THRESHOLD) {
    reasons.push('cp_drop');
  }
  if (hangingValuableSquares.length > 0) {
    reasons.push('hanging_piece');
  }

  const isBlunder = reasons.length > 0;
  const rawArrows: ArrowHint[] = [];

  if (isBlunder) {
    for (const sq of hangingValuableSquares) {
      const info = afterSummary.attackerDefenderMap[sq];
      if (info && info.attackerSquares.length > 0) {
        rawArrows.push({
          from: info.attackerSquares[0],
          to: sq,
          color: 'red',
        });
      }
    }
    if (bestMoveUci && bestMoveUci.length >= 4) {
      rawArrows.push({
        from: bestMoveUci.slice(0, 2),
        to: bestMoveUci.slice(2, 4),
        color: 'green',
      });
    }
  }

  return {
    isBlunder,
    reasons,
    cpDelta: facts.cpDelta,
    hangingValuableSquares,
    allowsMateIn1,
    bestMoveUci,
    bestMoveSan,
    arrows: dedupeArrows(rawArrows),
  };
}
