import type {
  AdminGameTranscript,
  FeedbackEventItem,
  FeedbackReaction,
  PulseDistribution,
  PulseRating,
  ReactionCounts,
} from '../shared/types';

export interface PgnMovePair {
  moveNumber: number;
  white: string;
  black: string | null;
}

export interface DistributionBarItem<K extends string> {
  key: K;
  count: number;
  percent: number;
}

export const REACTION_ORDER: readonly FeedbackReaction[] = [
  'helpful',
  'simpler',
  'arrows',
  'harder',
  'confusing',
] as const;

export const PULSE_ORDER: readonly PulseRating[] = [
  'too_easy',
  'just_right',
  'brain_fried',
] as const;

export function buildReactionBreakdown(
  counts: ReactionCounts,
): DistributionBarItem<FeedbackReaction>[] {
  const total =
    counts.helpful + counts.simpler + counts.arrows + counts.harder + counts.confusing;
  return REACTION_ORDER.map((key) => {
    const count = counts[key];
    return {
      key,
      count,
      percent: total > 0 ? Math.round((count / total) * 100) : 0,
    };
  });
}

export function buildPulseBreakdown(
  distribution: PulseDistribution,
): DistributionBarItem<PulseRating>[] {
  const total = distribution.tooEasy + distribution.justRight + distribution.brainFried;
  const map: Record<PulseRating, number> = {
    too_easy: distribution.tooEasy,
    just_right: distribution.justRight,
    brain_fried: distribution.brainFried,
  };
  return PULSE_ORDER.map((key) => {
    const count = map[key];
    return {
      key,
      count,
      percent: total > 0 ? Math.round((count / total) * 100) : 0,
    };
  });
}

/**
 * Parses a PGN movetext string (with optional header tags or result markers)
 * into structured numbered move pairs for readable admin transcript inspection.
 */
export function parsePgnMovePairs(pgn: string): PgnMovePair[] {
  const withoutHeaders = pgn.replace(/\[[^\]]*\]/g, ' ');
  const withoutComments = withoutHeaders.replace(/\{[^}]*\}/g, ' ');
  const tokens = withoutComments
    .trim()
    .split(/\s+/)
    .filter(
      (token) =>
        token.length > 0 &&
        token !== '*' &&
        token !== '1-0' &&
        token !== '0-1' &&
        token !== '1/2-1/2',
    );

  const pairs: PgnMovePair[] = [];
  let currentMoveNumber = 1;
  let pendingWhite: string | null = null;
  let pendingBlackOnly = false;

  for (const raw of tokens) {
    const numMatch = /^(\d+)\.(\.\.)?(.*)$/.exec(raw);
    if (numMatch) {
      const parsedNum = Number.parseInt(numMatch[1], 10);
      const isBlackContinuation = Boolean(numMatch[2]);
      const remainder = numMatch[3].trim();

      if (pendingWhite !== null && !isBlackContinuation) {
        pairs.push({ moveNumber: currentMoveNumber, white: pendingWhite, black: null });
        pendingWhite = null;
      }

      if (!Number.isNaN(parsedNum)) {
        currentMoveNumber = parsedNum;
      }

      if (remainder) {
        if (isBlackContinuation) {
          pairs.push({ moveNumber: currentMoveNumber, white: '…', black: remainder });
          currentMoveNumber += 1;
          pendingBlackOnly = false;
        } else {
          pendingWhite = remainder;
          pendingBlackOnly = false;
        }
      } else {
        pendingBlackOnly = isBlackContinuation;
      }
      continue;
    }

    if (pendingBlackOnly) {
      pairs.push({ moveNumber: currentMoveNumber, white: '…', black: raw });
      currentMoveNumber += 1;
      pendingBlackOnly = false;
    } else if (pendingWhite === null) {
      pendingWhite = raw;
    } else {
      pairs.push({ moveNumber: currentMoveNumber, white: pendingWhite, black: raw });
      pendingWhite = null;
      currentMoveNumber += 1;
    }
  }

  if (pendingWhite !== null) {
    pairs.push({ moveNumber: currentMoveNumber, white: pendingWhite, black: null });
  }

  return pairs;
}

export function filterFeedbackEventsByGame(
  events: readonly FeedbackEventItem[],
  gameId: string | null,
): FeedbackEventItem[] {
  if (!gameId) {
    return [...events];
  }
  return events.filter((evt) => evt.gameId === gameId);
}

export function findTranscriptByGameId(
  games: readonly AdminGameTranscript[],
  gameId: string | null,
): AdminGameTranscript | null {
  if (games.length === 0) {
    return null;
  }
  if (!gameId) {
    return games[0];
  }
  return games.find((game) => game.gameId === gameId) ?? games[0];
}

export function formatShortTimestamp(isoString?: string): string {
  if (!isoString) {
    return '';
  }
  const date = new Date(isoString);
  if (Number.isNaN(date.getTime())) {
    return '';
  }
  const hh = String(date.getUTCHours()).padStart(2, '0');
  const mm = String(date.getUTCMinutes()).padStart(2, '0');
  return `${hh}:${mm} UTC`;
}
