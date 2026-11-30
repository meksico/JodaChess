import { Chess, SQUARES, type Color, type Move, type PieceSymbol, type Square } from 'chess.js';
import type {
  ArrowHint,
  BackendTacticalFactsPayload,
  EngineAnalysisResult,
  MoveTacticalFacts,
  PieceColor,
  PieceType,
  PositionTacticalSummary,
  SquareControlInfo,
  SquareCoord,
  TacticalMotif,
  TradeOutcome,
} from './chessTypes';
import { MATE_SCORE_BASE } from './uciParser';

export const PIECE_VALUES: Record<PieceType, number> = {
  p: 1,
  n: 3,
  b: 3,
  r: 5,
  q: 9,
  k: 0,
};

export const STANDARD_START_FEN =
  'rnbqkbnr/pppppppp/8/8/8/8/PPPPPPPP/RNBQKBNR w KQkq - 0 1';

const STARTING_PIECE_COUNTS: Record<Exclude<PieceType, 'k'>, number> = {
  q: 1,
  r: 2,
  b: 2,
  n: 2,
  p: 8,
};

const CAPTURE_DISPLAY_ORDER: readonly Exclude<PieceType, 'k'>[] = [
  'q',
  'r',
  'b',
  'n',
  'p',
];

const UCI_MOVE_RE = /^([a-h][1-8])([a-h][1-8])([qrbn])?$/i;

export interface AppliedMoveResult {
  beforeFen: string;
  afterFen: string;
  moveUci: string;
  moveSan: string;
  from: SquareCoord;
  to: SquareCoord;
  color: PieceColor;
  piece: PieceType;
  captured: PieceType | null;
  promotion: PieceType | null;
}

export interface LegalSquareMove {
  from: SquareCoord;
  to: SquareCoord;
  uci: string;
  san: string;
  promotion?: PieceType;
}

export interface AnalyzeMoveInput {
  beforeFen: string;
  move: string;
  engineBefore?: EngineAnalysisResult;
  engineAfter?: EngineAnalysisResult;
}

function toUci(move: Move): string {
  return `${move.from}${move.to}${move.promotion ?? ''}`;
}

export function validateAndApplyMove(
  fen: string,
  move: string,
): AppliedMoveResult | null {
  try {
    const chess = new Chess(fen);
    const trimmed = move.trim();
    const uciMatch = UCI_MOVE_RE.exec(trimmed);
    const applied = uciMatch
      ? chess.move({
          from: uciMatch[1].toLowerCase() as Square,
          to: uciMatch[2].toLowerCase() as Square,
          promotion: uciMatch[3]?.toLowerCase() as
            | 'q'
            | 'r'
            | 'b'
            | 'n'
            | undefined,
        })
      : chess.move(trimmed);

    if (!applied) {
      return null;
    }

    return {
      beforeFen: fen,
      afterFen: chess.fen(),
      moveUci: toUci(applied),
      moveSan: applied.san,
      from: applied.from,
      to: applied.to,
      color: applied.color,
      piece: applied.piece,
      captured: applied.captured ?? null,
      promotion: (applied.promotion as PieceType | undefined) ?? null,
    };
  } catch {
    return null;
  }
}

export function getLegalMovesForSquare(
  fen: string,
  square: SquareCoord,
): LegalSquareMove[] {
  try {
    const chess = new Chess(fen);
    const moves = chess.moves({ square: square as Square, verbose: true });
    return moves.map((m) => ({
      from: m.from,
      to: m.to,
      uci: toUci(m),
      san: m.san,
      promotion: m.promotion as PieceType | undefined,
    }));
  } catch {
    return [];
  }
}

export function uciToSan(fen: string, uciMove: string | null): string | null {
  if (!uciMove) {
    return null;
  }
  const applied = validateAndApplyMove(fen, uciMove);
  return applied ? applied.moveSan : null;
}

export function computeMaterial(chess: Chess): {
  whiteMaterial: number;
  blackMaterial: number;
  materialBalance: number;
  capturedByWhite: PieceType[];
  capturedByBlack: PieceType[];
} {
  const whiteCounts: Record<PieceType, number> = {
    p: 0,
    n: 0,
    b: 0,
    r: 0,
    q: 0,
    k: 0,
  };
  const blackCounts: Record<PieceType, number> = {
    p: 0,
    n: 0,
    b: 0,
    r: 0,
    q: 0,
    k: 0,
  };

  let whiteMaterial = 0;
  let blackMaterial = 0;

  for (const sq of SQUARES) {
    const piece = chess.get(sq);
    if (!piece) {
      continue;
    }
    const value = PIECE_VALUES[piece.type];
    if (piece.color === 'w') {
      whiteMaterial += value;
      whiteCounts[piece.type] += 1;
    } else {
      blackMaterial += value;
      blackCounts[piece.type] += 1;
    }
  }

  const capturedByWhite: PieceType[] = [];
  const capturedByBlack: PieceType[] = [];

  for (const pieceType of CAPTURE_DISPLAY_ORDER) {
    const missingBlack = Math.max(
      0,
      STARTING_PIECE_COUNTS[pieceType] - blackCounts[pieceType],
    );
    for (let i = 0; i < missingBlack; i += 1) {
      capturedByWhite.push(pieceType);
    }

    const missingWhite = Math.max(
      0,
      STARTING_PIECE_COUNTS[pieceType] - whiteCounts[pieceType],
    );
    for (let i = 0; i < missingWhite; i += 1) {
      capturedByBlack.push(pieceType);
    }
  }

  return {
    whiteMaterial,
    blackMaterial,
    materialBalance: whiteMaterial - blackMaterial,
    capturedByWhite,
    capturedByBlack,
  };
}

/**
 * Static Exchange Evaluation (SEE) from the initiating attacker's perspective.
 * Returns net material gain/loss for the first capture on a defended square.
 */
export function computeSeeGain(
  occupantValue: number,
  attackerValuesAsc: readonly number[],
  defenderValuesAsc: readonly number[],
): number {
  if (attackerValuesAsc.length === 0) {
    return 0;
  }
  if (defenderValuesAsc.length === 0) {
    return occupantValue;
  }

  const gain: number[] = [occupantValue];
  let pieceOnSquare = attackerValuesAsc[0];
  let aIdx = 1;
  let dIdx = 0;
  let attackerTurn = false;

  while (true) {
    if (attackerTurn) {
      if (aIdx >= attackerValuesAsc.length) {
        break;
      }
      gain.push(pieceOnSquare - gain[gain.length - 1]);
      pieceOnSquare = attackerValuesAsc[aIdx];
      aIdx += 1;
    } else {
      if (dIdx >= defenderValuesAsc.length) {
        break;
      }
      gain.push(pieceOnSquare - gain[gain.length - 1]);
      pieceOnSquare = defenderValuesAsc[dIdx];
      dIdx += 1;
    }
    attackerTurn = !attackerTurn;
  }

  for (let d = gain.length - 1; d >= 1; d -= 1) {
    gain[d - 1] = -Math.max(-gain[d - 1], gain[d]);
  }

  return gain[0] === 0 ? 0 : gain[0];
}

function getAttackerValueForSort(chess: Chess, sq: SquareCoord): number {
  const piece = chess.get(sq as Square);
  if (!piece) {
    return 0;
  }
  return piece.type === 'k' ? 100 : PIECE_VALUES[piece.type];
}

function sortSquaresByLeastValuable(
  chess: Chess,
  squares: readonly SquareCoord[],
): SquareCoord[] {
  return [...squares].sort((a, b) => {
    const diff = getAttackerValueForSort(chess, a) - getAttackerValueForSort(chess, b);
    return diff !== 0 ? diff : a.localeCompare(b);
  });
}

export function computeSquareControl(
  chess: Chess,
  square: SquareCoord,
): SquareControlInfo {
  const sq = square as Square;
  const piece = chess.get(sq);
  const turn = chess.turn() as PieceColor;

  const whiteAttackers = sortSquaresByLeastValuable(
    chess,
    chess.attackers(sq, 'w').filter((src) => src !== sq),
  );
  const blackAttackers = sortSquaresByLeastValuable(
    chess,
    chess.attackers(sq, 'b').filter((src) => src !== sq),
  );

  if (!piece) {
    const attackerSquares = turn === 'w' ? whiteAttackers : blackAttackers;
    const defenderSquares = turn === 'w' ? blackAttackers : whiteAttackers;
    return {
      square,
      occupant: null,
      whiteAttackers,
      blackAttackers,
      attackers: attackerSquares.length,
      defenders: defenderSquares.length,
      attackerSquares,
      defenderSquares,
      isHanging: false,
      isEnPrise: false,
      netTradeValue: 0,
      tradeOutcome: 'safe',
    };
  }

  const occupantValue = PIECE_VALUES[piece.type];
  const attackerSquares = piece.color === 'w' ? blackAttackers : whiteAttackers;
  const defenderSquares = piece.color === 'w' ? whiteAttackers : blackAttackers;
  const attackers = attackerSquares.length;
  const defenders = defenderSquares.length;
  const isHanging = piece.type !== 'k' && attackers > 0 && defenders === 0;

  let netTradeValue = 0;
  let tradeOutcome: TradeOutcome = 'safe';

  if (attackers > 0) {
    if (defenders === 0) {
      netTradeValue = occupantValue;
      tradeOutcome = 'free_capture';
    } else if (piece.type === 'k') {
      netTradeValue = 0;
      tradeOutcome = 'safe';
    } else {
      const attackerValues = attackerSquares.map((s) =>
        getAttackerValueForSort(chess, s),
      );
      const defenderValues = defenderSquares.map((s) =>
        getAttackerValueForSort(chess, s),
      );
      netTradeValue = computeSeeGain(occupantValue, attackerValues, defenderValues);
      if (netTradeValue > 0) {
        tradeOutcome = 'winning_capture';
      } else if (netTradeValue === 0) {
        tradeOutcome = 'even_trade';
      } else {
        tradeOutcome = 'losing_capture';
      }
    }
  }

  const isEnPrise =
    piece.type !== 'k' && attackers > 0 && (defenders === 0 || netTradeValue > 0);

  return {
    square,
    occupant: {
      color: piece.color,
      type: piece.type,
      value: occupantValue,
    },
    whiteAttackers,
    blackAttackers,
    attackers,
    defenders,
    attackerSquares,
    defenderSquares,
    isHanging,
    isEnPrise,
    netTradeValue,
    tradeOutcome,
  };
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

export function analyzePosition(
  fen: string,
  engineResult?: EngineAnalysisResult,
): PositionTacticalSummary {
  const chess = new Chess(fen);
  const turn = chess.turn() as PieceColor;
  const material = computeMaterial(chess);

  const attackerDefenderMap: Record<SquareCoord, SquareControlInfo> = {};
  const hangingSquares: SquareCoord[] = [];

  for (const sq of SQUARES) {
    const info = computeSquareControl(chess, sq);
    attackerDefenderMap[sq] = info;
    if (info.isHanging) {
      hangingSquares.push(sq);
    }
  }

  const topLines = engineResult?.lines ?? [];
  const bestMove = engineResult?.bestMove ?? topLines[0]?.bestMove ?? null;
  const bestMoveSan = uciToSan(fen, bestMove);

  const rawArrows: ArrowHint[] = [];
  if (bestMove && bestMove.length >= 4) {
    rawArrows.push({
      from: bestMove.slice(0, 2),
      to: bestMove.slice(2, 4),
      color: 'green',
    });
  }

  for (const sq of hangingSquares) {
    const info = attackerDefenderMap[sq];
    if (info.occupant?.color === turn && info.attackerSquares.length > 0) {
      rawArrows.push({
        from: info.attackerSquares[0],
        to: sq,
        color: 'red',
      });
    }
  }

  return {
    fen: chess.fen(),
    turn,
    inCheck: chess.inCheck(),
    isCheckmate: chess.isCheckmate(),
    isStalemate: chess.isStalemate(),
    isDraw: chess.isDraw(),
    isGameOver: chess.isGameOver(),
    materialBalance: material.materialBalance,
    whiteMaterial: material.whiteMaterial,
    blackMaterial: material.blackMaterial,
    capturedByWhite: material.capturedByWhite,
    capturedByBlack: material.capturedByBlack,
    hangingSquares,
    attackerDefenderMap,
    bestMove,
    bestMoveSan,
    topLines,
    arrows: dedupeArrows(rawArrows),
  };
}

function findEnemyKingSquare(chess: Chess, enemyColor: Color): SquareCoord | null {
  for (const sq of SQUARES) {
    const piece = chess.get(sq);
    if (piece && piece.type === 'k' && piece.color === enemyColor) {
      return sq;
    }
  }
  return null;
}

function isBackRankMate(
  afterChess: Chess,
  toSquare: SquareCoord,
  piece: PieceType,
  moverColor: PieceColor,
): boolean {
  if (!afterChess.isCheckmate()) {
    return false;
  }
  if (piece !== 'r' && piece !== 'q') {
    return false;
  }
  const enemyBackRank = moverColor === 'w' ? '8' : '1';
  if (toSquare[1] !== enemyBackRank) {
    return false;
  }
  const enemyColor: Color = moverColor === 'w' ? 'b' : 'w';
  const enemyKingSq = findEnemyKingSquare(afterChess, enemyColor);
  return enemyKingSq !== null && enemyKingSq[1] === enemyBackRank;
}

function detectForkTargets(
  afterChess: Chess,
  toSquare: SquareCoord,
  moverColor: PieceColor,
  movedPiece: PieceType,
  attackerDefenderMap: Record<SquareCoord, SquareControlInfo>,
): SquareCoord[] {
  const enemyColor: Color = moverColor === 'w' ? 'b' : 'w';
  const moverValue = PIECE_VALUES[movedPiece];
  const targets: SquareCoord[] = [];

  for (const sq of SQUARES) {
    const piece = afterChess.get(sq);
    if (!piece || piece.color !== enemyColor) {
      continue;
    }
    const attackers = afterChess.attackers(sq, moverColor);
    if (!attackers.includes(toSquare as Square)) {
      continue;
    }
    const targetValue = PIECE_VALUES[piece.type];
    const info = attackerDefenderMap[sq];
    const isValuableTarget =
      piece.type === 'k' ||
      targetValue > moverValue ||
      (targetValue >= 3 && info.defenders === 0);

    if (isValuableTarget) {
      targets.push(sq);
    }
  }

  return targets.length >= 2 ? targets : [];
}

export function analyzeMoveTacticalFacts(
  input: AnalyzeMoveInput,
): MoveTacticalFacts {
  const applied = validateAndApplyMove(input.beforeFen, input.move);
  if (!applied) {
    throw new Error(`Illegal chess move "${input.move}" for FEN: ${input.beforeFen}`);
  }

  const beforeSummary = analyzePosition(input.beforeFen, input.engineBefore);
  const afterSummary = analyzePosition(applied.afterFen, input.engineAfter);
  const afterChess = new Chess(applied.afterFen);

  const moverColor = applied.color;
  const capturedValue = applied.captured ? PIECE_VALUES[applied.captured] : 0;

  const beforeTargetInfo = beforeSummary.attackerDefenderMap[applied.to];
  const afterTargetInfo = afterSummary.attackerDefenderMap[applied.to];

  const beforeLine = input.engineBefore?.lines[0];
  const afterLine = input.engineAfter?.lines[0];

  let cpDelta: number;
  let afterMoverCp: number | null = null;

  if (beforeLine && (afterSummary.isCheckmate || afterSummary.isStalemate || afterSummary.isDraw || afterLine)) {
    const beforeMoverCp = beforeLine.scoreCp;
    if (afterSummary.isCheckmate) {
      afterMoverCp = MATE_SCORE_BASE;
    } else if (afterSummary.isStalemate || afterSummary.isDraw) {
      afterMoverCp = 0;
    } else if (afterLine) {
      afterMoverCp = -afterLine.scoreCp;
    }
    cpDelta =
      afterMoverCp !== null
        ? afterMoverCp - beforeMoverCp
        : 0;
  } else {
    const moverSign = moverColor === 'w' ? 1 : -1;
    cpDelta =
      (afterSummary.materialBalance - beforeSummary.materialBalance) *
      100 *
      moverSign;
  }

  const moverHangingSquares = afterSummary.hangingSquares.filter(
    (sq) => afterSummary.attackerDefenderMap[sq]?.occupant?.color === moverColor,
  );
  const newlyHangingMoverSquares = moverHangingSquares.filter(
    (sq) =>
      sq === applied.to || !beforeSummary.hangingSquares.includes(sq),
  );
  const hasValuableMoverHanging = newlyHangingMoverSquares.some((sq) => {
    const val = afterSummary.attackerDefenderMap[sq]?.occupant?.value ?? 0;
    return val >= 3;
  });

  const forkTargets = detectForkTargets(
    afterChess,
    applied.to,
    moverColor,
    applied.piece,
    afterSummary.attackerDefenderMap,
  );

  const bestBeforeUci = beforeLine?.bestMove ?? input.engineBefore?.bestMove ?? null;
  const bestMoveCpGap =
    beforeLine !== undefined &&
    afterMoverCp !== null &&
    bestBeforeUci !== applied.moveUci
      ? Math.max(0, beforeLine.scoreCp - afterMoverCp)
      : 0;
  const isMissedOpportunity =
    cpDelta > -100 &&
    bestBeforeUci !== null &&
    bestMoveCpGap >= 250;

  const hangingPieceMaxValue = moverHangingSquares.reduce(
    (maxVal, sq) => Math.max(maxVal, afterSummary.attackerDefenderMap[sq]?.occupant?.value ?? 0),
    0,
  );

  const allowsMateIn1 = afterLine?.mateIn === 1 && !afterSummary.isCheckmate;

  let motif: TacticalMotif = 'quiet';
  if (isBackRankMate(afterChess, applied.to, applied.piece, moverColor)) {
    motif = 'back_rank_mate';
  } else if (afterSummary.isCheckmate) {
    motif = 'checkmate';
  } else if (forkTargets.length >= 2) {
    motif = 'fork';
  } else if (cpDelta <= -200 || hasValuableMoverHanging || allowsMateIn1) {
    motif = 'blunder';
  } else if (isMissedOpportunity) {
    motif = 'missed_opportunity';
  } else if (capturedValue > 0 && beforeTargetInfo.defenders === 0) {
    motif = 'free_capture';
  } else if (capturedValue > 0 && cpDelta > -100) {
    motif = 'safe_capture';
  } else if (moverHangingSquares.length > 0) {
    motif = 'hanging_piece';
  }

  const arrows: ArrowHint[] = [];
  if (motif === 'blunder' || motif === 'hanging_piece') {
    for (const sq of moverHangingSquares) {
      const info = afterSummary.attackerDefenderMap[sq];
      if (info.attackerSquares.length > 0) {
        arrows.push({
          from: info.attackerSquares[0],
          to: sq,
          color: 'red',
        });
      }
    }
    if (bestBeforeUci && bestBeforeUci.length >= 4) {
      arrows.push({
        from: bestBeforeUci.slice(0, 2),
        to: bestBeforeUci.slice(2, 4),
        color: 'green',
      });
    }
  } else if (motif === 'missed_opportunity' && bestBeforeUci && bestBeforeUci.length >= 4) {
    arrows.push({
      from: bestBeforeUci.slice(0, 2),
      to: bestBeforeUci.slice(2, 4),
      color: 'amber',
    });
  } else if (motif === 'fork') {
    for (const targetSq of forkTargets) {
      arrows.push({
        from: applied.to,
        to: targetSq,
        color: 'green',
      });
    }
  } else if (
    motif === 'free_capture' ||
    motif === 'safe_capture' ||
    motif === 'back_rank_mate' ||
    motif === 'checkmate'
  ) {
    arrows.push({
      from: applied.from,
      to: applied.to,
      color: 'green',
    });
  }

  const bestMove = afterSummary.bestMove ?? beforeSummary.bestMove;
  const bestMoveSan = afterSummary.bestMoveSan ?? beforeSummary.bestMoveSan;

  return {
    beforeFen: input.beforeFen,
    afterFen: applied.afterFen,
    moveUci: applied.moveUci,
    moveSan: applied.moveSan,
    moverColor,
    from: applied.from,
    to: applied.to,
    piece: applied.piece,
    capturedPiece: applied.captured,
    capturedValue,
    materialBalance: afterSummary.materialBalance,
    cpDelta,
    hangingSquares: afterSummary.hangingSquares,
    attackerDefender: {
      square: applied.to,
      attackers: afterTargetInfo.attackers,
      defenders: afterTargetInfo.defenders,
    },
    attackerDefenderDetail: afterTargetInfo,
    bestMove,
    bestMoveSan,
    bestMoveCpGap,
    allowsMateIn1,
    motif,
    forkTargets,
    hangingPieceMaxValue,
    arrows: dedupeArrows(arrows),
  };
}

export function toBackendTacticalFacts(
  facts: MoveTacticalFacts,
): BackendTacticalFactsPayload {
  return {
    materialBalance: facts.materialBalance,
    cpDelta: facts.cpDelta,
    hangingSquares: facts.hangingSquares,
    attackerDefender: facts.attackerDefender,
    bestMove: facts.bestMove,
    arrows: facts.arrows,
    motif: facts.motif,
    capturedValue: facts.capturedValue,
    bestMoveSan: facts.bestMoveSan,
    bestMoveCpGap: facts.bestMoveCpGap,
    allowsMateIn1: facts.allowsMateIn1,
    forkTargets: facts.forkTargets,
    hangingPieceMaxValue: facts.hangingPieceMaxValue,
  };
}

export function positionSummaryToBackendFacts(
  summary: PositionTacticalSummary,
  inspectedSquare?: SquareCoord | null,
  extraArrows: readonly ArrowHint[] = [],
): BackendTacticalFactsPayload {
  const targetSquare =
    inspectedSquare ?? summary.hangingSquares[0] ?? null;
  const detail = targetSquare ? summary.attackerDefenderMap[targetSquare] : undefined;
  const attackerDefender = detail
    ? {
        square: detail.square,
        attackers: detail.attackers,
        defenders: detail.defenders,
      }
    : null;
  const hangingPieceMaxValue = summary.hangingSquares.reduce((maxVal, sq) => {
    const info = summary.attackerDefenderMap[sq];
    if (info?.occupant?.color === summary.turn) {
      return Math.max(maxVal, info.occupant.value);
    }
    return maxVal;
  }, 0);

  return {
    materialBalance: summary.materialBalance,
    cpDelta: 0,
    hangingSquares: summary.hangingSquares,
    attackerDefender,
    bestMove: summary.bestMove,
    arrows: dedupeArrows([...extraArrows, ...summary.arrows]),
    motif: null,
    capturedValue: 0,
    bestMoveSan: summary.bestMoveSan,
    bestMoveCpGap: 0,
    allowsMateIn1: false,
    forkTargets: [],
    hangingPieceMaxValue,
  };
}

export function isValidPieceSymbol(ch: string): ch is PieceSymbol {
  return ['p', 'n', 'b', 'r', 'q', 'k'].includes(ch.toLowerCase());
}
