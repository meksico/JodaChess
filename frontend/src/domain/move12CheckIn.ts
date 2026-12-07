import type { CanonicalImbalanceCategory, Lang } from '../shared/types';
import { SILMAN_IMBALANCE_KEYS, type SilmanImbalanceKey } from './selfReview';

export type Move12TriggerMove = 10 | 11 | 12;

export const MOVE12_TRIGGER_MOVES: readonly Move12TriggerMove[] = [10, 11, 12] as const;
export const DEFAULT_MOVE12_TRIGGER_MOVE: Move12TriggerMove = 12;
export const MOVE12_CHECKIN_DURATION_SEC = 60;
export const MOVE12_MAX_IMBALANCES = 2;

export interface Move12CheckInCapture {
  imbalances: SilmanImbalanceKey[];
  plan: string;
  triggerMove: Move12TriggerMove;
  capturedAtMove: number;
  capturedFen: string;
  capturedAtIso: string;
  elapsedSec: number;
}

const CANONICAL_TO_SILMAN: Readonly<Record<CanonicalImbalanceCategory, SilmanImbalanceKey>> = {
  superior_minor_piece: 'minor_pieces',
  pawn_structure: 'pawn_structure',
  space: 'space',
  material: 'material',
  control_of_key_files_squares: 'files_squares',
  lead_in_development: 'development',
  initiative: 'initiative',
};

const SILMAN_SET: ReadonlySet<string> = new Set<string>(SILMAN_IMBALANCE_KEYS);

const STORAGE_KEY_PREFIX = 'jodachess:move12-draft:';

/**
 * Normalizes either a `SilmanImbalanceKey` (`minor_pieces`) or a Phase 4
 * `CanonicalImbalanceCategory` (`superior_minor_piece`) into the canonical
 * Self-Review `SilmanImbalanceKey` space so Move-12 tags always match UI chips.
 */
export function normalizeMove12ImbalanceKey(raw: string): SilmanImbalanceKey | null {
  const cleaned = raw.trim().toLowerCase();
  if (!cleaned) {
    return null;
  }
  if (SILMAN_SET.has(cleaned)) {
    return cleaned as SilmanImbalanceKey;
  }
  if (cleaned in CANONICAL_TO_SILMAN) {
    return CANONICAL_TO_SILMAN[cleaned as CanonicalImbalanceCategory];
  }
  return null;
}

/**
 * Deduplicates and normalizes an arbitrary imbalance list while preserving order.
 */
export function normalizeMove12ImbalanceList(rawList: readonly string[]): SilmanImbalanceKey[] {
  const seen = new Set<SilmanImbalanceKey>();
  const normalized: SilmanImbalanceKey[] = [];
  for (const item of rawList) {
    const mapped = normalizeMove12ImbalanceKey(item);
    if (mapped && !seen.has(mapped)) {
      seen.add(mapped);
      normalized.push(mapped);
    }
  }
  return normalized;
}

/**
 * Toggles a Silman imbalance chip with a cap of `maxCount` (default 2).
 * Selecting a 3rd imbalance slides the oldest selection out cleanly.
 */
export function toggleMove12Imbalance(
  current: readonly SilmanImbalanceKey[],
  key: SilmanImbalanceKey,
  maxCount: number = MOVE12_MAX_IMBALANCES,
): SilmanImbalanceKey[] {
  const unique = Array.from(new Set(current));
  if (unique.includes(key)) {
    return unique.filter((item) => item !== key);
  }
  const limit = Math.max(1, Math.floor(maxCount));
  if (unique.length >= limit) {
    return [...unique.slice(unique.length - limit + 1), key];
  }
  return [...unique, key];
}

/**
 * Returns the number of completed full moves (White + Black ply pairs).
 * Full move 12 is reached once 24 plies have been played (12. White 12... Black).
 */
export function getCompletedFullMoves(historyLength: number): number {
  if (!Number.isFinite(historyLength) || historyLength <= 0) {
    return 0;
  }
  return Math.floor(historyLength / 2);
}

/**
 * Determines whether the automatic Move-12 Rapid Check-In overlay should open
 * right now (once per game, when full move `triggerMove` is reached and board is idle).
 */
export function shouldTriggerMove12CheckIn(params: {
  enabled: boolean;
  triggerMove: Move12TriggerMove;
  historyLength: number;
  gameStatus: string;
  alreadyTriggered: boolean;
}): boolean {
  if (!params.enabled || params.alreadyTriggered) {
    return false;
  }
  if (params.gameStatus !== 'idle') {
    return false;
  }
  return getCompletedFullMoves(params.historyLength) >= params.triggerMove;
}

/**
 * Formats a captured Move-12 strategic plan into a bilingual starter line
 * for the Unassisted Self-Review notes textarea.
 */
export function formatMove12PlanForNotes(capture: Move12CheckInCapture, lang: Lang): string {
  const cleanedPlan = capture.plan.trim();
  if (!cleanedPlan) {
    return '';
  }
  if (lang === 'uk') {
    return `[План на ${capture.capturedAtMove}-му ході] ${cleanedPlan}`;
  }
  return `[Move ${capture.capturedAtMove} Check-In Plan] ${cleanedPlan}`;
}

function getSafeSessionStorage(): Storage | null {
  try {
    if (typeof window !== 'undefined' && window.sessionStorage) {
      return window.sessionStorage;
    }
  } catch {
    // Private browsing or non-browser test runtime
  }
  return null;
}

export function saveMove12Draft(gameId: string, capture: Move12CheckInCapture): void {
  const storage = getSafeSessionStorage();
  if (!storage || !gameId.trim()) {
    return;
  }
  try {
    storage.setItem(`${STORAGE_KEY_PREFIX}${gameId.trim()}`, JSON.stringify(capture));
  } catch {
    // Ignore quota errors
  }
}

export function loadMove12Draft(gameId: string): Move12CheckInCapture | null {
  const storage = getSafeSessionStorage();
  if (!storage || !gameId.trim()) {
    return null;
  }
  try {
    const raw = storage.getItem(`${STORAGE_KEY_PREFIX}${gameId.trim()}`);
    if (!raw) {
      return null;
    }
    const parsed = JSON.parse(raw) as Partial<Move12CheckInCapture> | null;
    if (!parsed || !Array.isArray(parsed.imbalances)) {
      return null;
    }
    const imbalances = normalizeMove12ImbalanceList(parsed.imbalances).slice(
      0,
      MOVE12_MAX_IMBALANCES,
    );
    const triggerMove: Move12TriggerMove =
      parsed.triggerMove === 10 || parsed.triggerMove === 11 || parsed.triggerMove === 12
        ? parsed.triggerMove
        : DEFAULT_MOVE12_TRIGGER_MOVE;
    return {
      imbalances,
      plan: typeof parsed.plan === 'string' ? parsed.plan : '',
      triggerMove,
      capturedAtMove:
        typeof parsed.capturedAtMove === 'number' && Number.isFinite(parsed.capturedAtMove)
          ? Math.max(1, Math.floor(parsed.capturedAtMove))
          : triggerMove,
      capturedFen: typeof parsed.capturedFen === 'string' ? parsed.capturedFen : '',
      capturedAtIso: typeof parsed.capturedAtIso === 'string' ? parsed.capturedAtIso : '',
      elapsedSec:
        typeof parsed.elapsedSec === 'number' && Number.isFinite(parsed.elapsedSec)
          ? Math.max(0, Math.min(MOVE12_CHECKIN_DURATION_SEC, Math.floor(parsed.elapsedSec)))
          : 0,
    };
  } catch {
    return null;
  }
}

export function clearMove12Draft(gameId: string): void {
  const storage = getSafeSessionStorage();
  if (!storage || !gameId.trim()) {
    return;
  }
  try {
    storage.removeItem(`${STORAGE_KEY_PREFIX}${gameId.trim()}`);
  } catch {
    // Ignore storage errors
  }
}
