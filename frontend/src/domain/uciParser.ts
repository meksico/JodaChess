import type { EnginePvLine, PieceColor } from './chessTypes';

export const MATE_SCORE_BASE = 10000;

export function mateToCentipawns(mateIn: number): number {
  if (mateIn === 0) {
    return 0;
  }
  return mateIn > 0
    ? MATE_SCORE_BASE - mateIn * 10
    : -MATE_SCORE_BASE - mateIn * 10;
}

export function parseUciInfoLine(
  line: string,
  sideToMove: PieceColor,
): EnginePvLine | null {
  const trimmed = line.trim();
  if (!trimmed.startsWith('info ')) {
    return null;
  }

  const tokens = trimmed.split(/\s+/);
  if (tokens.includes('lowerbound') || tokens.includes('upperbound')) {
    return null;
  }

  let depth: number | null = null;
  let multipv = 1;
  let scoreCp: number | null = null;
  let mateIn: number | null = null;
  let pv: string[] = [];

  for (let i = 1; i < tokens.length; i += 1) {
    const token = tokens[i];
    if (token === 'depth' && i + 1 < tokens.length) {
      const parsed = Number.parseInt(tokens[i + 1], 10);
      if (Number.isFinite(parsed)) {
        depth = parsed;
      }
      i += 1;
    } else if (token === 'multipv' && i + 1 < tokens.length) {
      const parsed = Number.parseInt(tokens[i + 1], 10);
      if (Number.isFinite(parsed) && parsed >= 1) {
        multipv = parsed;
      }
      i += 1;
    } else if (token === 'score' && i + 2 < tokens.length) {
      const kind = tokens[i + 1];
      const rawVal = Number.parseInt(tokens[i + 2], 10);
      if (Number.isFinite(rawVal)) {
        if (kind === 'cp') {
          scoreCp = rawVal;
          mateIn = null;
        } else if (kind === 'mate') {
          mateIn = rawVal;
          scoreCp = mateToCentipawns(rawVal);
        }
      }
      i += 2;
    } else if (token === 'pv') {
      pv = tokens.slice(i + 1).filter(Boolean);
      break;
    }
  }

  if (depth === null || scoreCp === null || pv.length === 0) {
    return null;
  }

  const whiteScoreCp = sideToMove === 'w' ? scoreCp : -scoreCp;

  return {
    multipv,
    depth,
    scoreCp,
    whiteScoreCp,
    mateIn,
    pv,
    bestMove: pv[0],
  };
}

export function parseUciBestMoveLine(
  line: string,
): { bestMove: string | null; ponderMove: string | null } | null {
  const trimmed = line.trim();
  if (!trimmed.startsWith('bestmove ')) {
    return null;
  }

  const tokens = trimmed.split(/\s+/);
  const rawBest = tokens[1] ?? '';
  if (!rawBest || rawBest === '(none)') {
    return { bestMove: null, ponderMove: null };
  }

  let ponderMove: string | null = null;
  if (tokens[2] === 'ponder' && tokens[3] && tokens[3] !== '(none)') {
    ponderMove = tokens[3];
  }

  return {
    bestMove: rawBest,
    ponderMove,
  };
}
