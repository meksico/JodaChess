import type { EtudeId } from '../shared/routes';
import type { ArrowHint, PieceType, SquareCoord } from './chessTypes';
import { analyzePosition, validateAndApplyMove } from './tacticalFacts';

export type EtudeAttemptOutcome = 'solved' | 'trap' | 'try_again';

export type EtudeFeedbackKey =
  | 'solved_etude_1'
  | 'solved_etude_2'
  | 'solved_etude_3'
  | 'solved_etude_4'
  | 'solved_etude_5'
  | 'trap_etude_2_queen'
  | 'trap_etude_2_knight'
  | 'trap_etude_3_diagonal'
  | 'trap_etude_3_ignored'
  | 'trap_etude_4_missed_mate'
  | 'trap_etude_5_king_takes'
  | 'trap_etude_5_pawn_takes'
  | 'try_again_etude_1'
  | 'try_again_etude_2'
  | 'try_again_etude_5';

export interface EtudeDefinition {
  id: EtudeId;
  order: 1 | 2 | 3 | 4 | 5;
  fen: string;
  hintMoveUci: string;
  hintArrows: readonly ArrowHint[];
  nextEtudeId: EtudeId | null;
}

export interface EtudeEvaluationResult {
  etudeId: EtudeId;
  outcome: EtudeAttemptOutcome;
  feedbackKey: EtudeFeedbackKey;
  playedMoveUci: string;
  playedMoveSan: string;
  from: SquareCoord;
  to: SquareCoord;
  beforeFen: string;
  afterFen: string;
  captured: PieceType | null;
  arrows: ArrowHint[];
  isSolved: boolean;
  isTrap: boolean;
}

export const CURATED_ETUDES: Record<EtudeId, EtudeDefinition> = {
  'etude-1': {
    id: 'etude-1',
    order: 1,
    fen: '6k1/5ppp/8/4r3/2N5/8/5PPP/6K1 w - - 0 1',
    hintMoveUci: 'c4e5',
    hintArrows: [{ from: 'c4', to: 'e5', color: 'green' }],
    nextEtudeId: 'etude-2',
  },
  'etude-2': {
    id: 'etude-2',
    order: 2,
    fen: '6k1/5ppp/2p1p3/3r4/6b1/4N3/3Q1PPP/6K1 w - - 0 1',
    hintMoveUci: 'e3g4',
    hintArrows: [
      { from: 'c6', to: 'd5', color: 'red' },
      { from: 'e6', to: 'd5', color: 'red' },
      { from: 'e3', to: 'g4', color: 'green' },
    ],
    nextEtudeId: 'etude-3',
  },
  'etude-3': {
    id: 'etude-3',
    order: 3,
    fen: '6k1/5pbp/6p1/8/3Q4/8/5PPP/6K1 w - - 0 1',
    hintMoveUci: 'd4e3',
    hintArrows: [
      { from: 'g7', to: 'd4', color: 'red' },
      { from: 'd4', to: 'e3', color: 'green' },
    ],
    nextEtudeId: 'etude-4',
  },
  'etude-4': {
    id: 'etude-4',
    order: 4,
    fen: '6k1/r4ppp/8/8/8/8/5PPP/4R1K1 w - - 0 1',
    hintMoveUci: 'e1e8',
    hintArrows: [{ from: 'e1', to: 'e8', color: 'green' }],
    nextEtudeId: 'etude-5',
  },
  'etude-5': {
    id: 'etude-5',
    order: 5,
    fen: 'r3k3/5pp1/8/3N4/8/8/5PPP/6K1 w - - 0 1',
    hintMoveUci: 'd5c7',
    hintArrows: [
      { from: 'd5', to: 'c7', color: 'green' },
      { from: 'c7', to: 'e8', color: 'blue' },
      { from: 'c7', to: 'a8', color: 'blue' },
    ],
    nextEtudeId: null,
  },
};

export const CURATED_ETUDE_LIST: readonly EtudeDefinition[] = [
  CURATED_ETUDES['etude-1'],
  CURATED_ETUDES['etude-2'],
  CURATED_ETUDES['etude-3'],
  CURATED_ETUDES['etude-4'],
  CURATED_ETUDES['etude-5'],
];

export function getEtudeDefinition(id: EtudeId): EtudeDefinition {
  return CURATED_ETUDES[id];
}

export function getNextEtudeId(id: EtudeId): EtudeId | null {
  return CURATED_ETUDES[id].nextEtudeId;
}

function makeResult(
  etudeId: EtudeId,
  outcome: EtudeAttemptOutcome,
  feedbackKey: EtudeFeedbackKey,
  applied: NonNullable<ReturnType<typeof validateAndApplyMove>>,
  arrows: ArrowHint[],
): EtudeEvaluationResult {
  return {
    etudeId,
    outcome,
    feedbackKey,
    playedMoveUci: applied.moveUci,
    playedMoveSan: applied.moveSan,
    from: applied.from,
    to: applied.to,
    beforeFen: applied.beforeFen,
    afterFen: applied.afterFen,
    captured: applied.captured,
    arrows,
    isSolved: outcome === 'solved',
    isTrap: outcome === 'trap',
  };
}

export function evaluateEtudeMove(
  etudeId: EtudeId,
  moveUci: string,
): EtudeEvaluationResult | null {
  const etude = CURATED_ETUDES[etudeId];
  const applied = validateAndApplyMove(etude.fen, moveUci);
  if (!applied) {
    return null;
  }

  switch (etudeId) {
    case 'etude-1': {
      if (applied.moveUci === 'c4e5') {
        return makeResult(etudeId, 'solved', 'solved_etude_1', applied, [
          { from: 'c4', to: 'e5', color: 'green' },
        ]);
      }
      return makeResult(etudeId, 'try_again', 'try_again_etude_1', applied, []);
    }

    case 'etude-2': {
      if (applied.moveUci === 'e3g4') {
        return makeResult(etudeId, 'solved', 'solved_etude_2', applied, [
          { from: 'e3', to: 'g4', color: 'green' },
        ]);
      }
      if (applied.moveUci === 'd2d5') {
        return makeResult(etudeId, 'trap', 'trap_etude_2_queen', applied, [
          { from: 'c6', to: 'd5', color: 'red' },
          { from: 'e6', to: 'd5', color: 'red' },
        ]);
      }
      if (applied.moveUci === 'e3d5') {
        return makeResult(etudeId, 'trap', 'trap_etude_2_knight', applied, [
          { from: 'c6', to: 'd5', color: 'red' },
          { from: 'e6', to: 'd5', color: 'red' },
        ]);
      }
      return makeResult(etudeId, 'try_again', 'try_again_etude_2', applied, []);
    }

    case 'etude-3': {
      if (applied.from !== 'd4') {
        return makeResult(etudeId, 'trap', 'trap_etude_3_ignored', applied, [
          { from: 'g7', to: 'd4', color: 'red' },
        ]);
      }
      const afterSummary = analyzePosition(applied.afterFen);
      const queenControl = afterSummary.attackerDefenderMap[applied.to];
      if (queenControl && queenControl.attackers > 0) {
        const dangerArrows: ArrowHint[] = queenControl.attackerSquares.map((src) => ({
          from: src,
          to: applied.to,
          color: 'red',
        }));
        return makeResult(
          etudeId,
          'trap',
          'trap_etude_3_diagonal',
          applied,
          dangerArrows,
        );
      }
      return makeResult(etudeId, 'solved', 'solved_etude_3', applied, [
        { from: 'd4', to: applied.to, color: 'green' },
      ]);
    }

    case 'etude-4': {
      const afterSummary = analyzePosition(applied.afterFen);
      if (applied.moveUci === 'e1e8' && afterSummary.isCheckmate) {
        return makeResult(etudeId, 'solved', 'solved_etude_4', applied, [
          { from: 'e1', to: 'e8', color: 'green' },
        ]);
      }
      return makeResult(etudeId, 'try_again', 'trap_etude_4_missed_mate', applied, []);
    }

    case 'etude-5': {
      if (applied.moveUci === 'd5c7') {
        return makeResult(etudeId, 'solved', 'solved_etude_5', applied, [
          { from: 'c7', to: 'e8', color: 'green' },
          { from: 'c7', to: 'a8', color: 'green' },
        ]);
      }
      if (applied.moveUci === 'd5e7') {
        return makeResult(etudeId, 'trap', 'trap_etude_5_king_takes', applied, [
          { from: 'e8', to: 'e7', color: 'red' },
        ]);
      }
      if (applied.moveUci === 'd5f6') {
        return makeResult(etudeId, 'trap', 'trap_etude_5_pawn_takes', applied, [
          { from: 'g7', to: 'f6', color: 'red' },
        ]);
      }
      return makeResult(etudeId, 'try_again', 'try_again_etude_5', applied, []);
    }
  }
}
