import type { SelfReviewPayload } from '../shared/types';

export const SELF_REVIEW_MIN_WORDS = 200;
export const SELF_REVIEW_MIN_VARIATIONS = 3;

export const SILMAN_IMBALANCE_KEYS = [
  'minor_pieces',
  'pawn_structure',
  'space',
  'material',
  'files_squares',
  'development',
  'initiative',
] as const;

export type SilmanImbalanceKey = (typeof SILMAN_IMBALANCE_KEYS)[number];

export const PRESET_TURNING_POINT_KEYS = [
  'opening_deviation',
  'missed_tactic',
  'critical_blunder',
  'endgame_transition',
  'time_trouble',
] as const;

export type PresetTurningPointKey = (typeof PRESET_TURNING_POINT_KEYS)[number];

export interface LocalSelfReviewEvaluation {
  wordCount: number;
  variationCount: number;
  meetsWordThreshold: boolean;
  meetsVariationThreshold: boolean;
  qualified: boolean;
}

export function countReviewWords(notes: string): number {
  const trimmed = notes.trim();
  if (!trimmed) {
    return 0;
  }
  return trimmed.split(/\s+/).filter(Boolean).length;
}

export function parseVariationLines(raw: string): string[] {
  return raw
    .split(/\r?\n/)
    .map((line) => line.replace(/^\s*(?:[-*•]+|\d+[.)])\s*/, '').trim())
    .filter((line) => line.length > 0);
}

export function evaluateLocalSelfReview(params: {
  notes: string;
  variationCount: number;
  completedBeforeEngine: boolean;
  explicitWordCount?: number;
}): LocalSelfReviewEvaluation {
  const derivedWords = countReviewWords(params.notes);
  const wordCount = Math.max(params.explicitWordCount ?? 0, derivedWords);
  const variationCount = Math.max(0, Math.floor(params.variationCount));
  const meetsWordThreshold = wordCount >= SELF_REVIEW_MIN_WORDS;
  const meetsVariationThreshold = variationCount >= SELF_REVIEW_MIN_VARIATIONS;
  const qualified =
    params.completedBeforeEngine && (meetsWordThreshold || meetsVariationThreshold);

  return {
    wordCount,
    variationCount,
    meetsWordThreshold,
    meetsVariationThreshold,
    qualified,
  };
}

export function isPersistedSelfReviewQualified(
  review: SelfReviewPayload | null | undefined,
): boolean {
  if (!review) {
    return false;
  }
  return evaluateLocalSelfReview({
    notes: review.unassistedNotes,
    variationCount: review.variationCount,
    completedBeforeEngine: review.completedBeforeEngine,
    explicitWordCount: review.wordCount,
  }).qualified;
}

export function buildSelfReviewPayload(params: {
  notes: string;
  variationLines: readonly string[];
  turningPoints: readonly string[];
  move12Imbalances: readonly string[];
  completedBeforeEngine: boolean;
  preservedVariationCount?: number;
}): SelfReviewPayload {
  const cleanedNotes = params.notes.trim();
  const wordCount = countReviewWords(cleanedNotes);
  const variationCount =
    params.variationLines.length > 0
      ? params.variationLines.length
      : Math.max(0, params.preservedVariationCount ?? 0);
  const turningPoints = Array.from(
    new Set(params.turningPoints.map((tag) => tag.trim()).filter((tag) => tag.length > 0)),
  );
  const move12Imbalances = Array.from(
    new Set(params.move12Imbalances.map((item) => item.trim()).filter((item) => item.length > 0)),
  );

  return {
    unassistedNotes: cleanedNotes,
    turningPoints,
    move12Imbalances,
    wordCount,
    variationCount,
    completedBeforeEngine: params.completedBeforeEngine,
  };
}
