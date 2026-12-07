import { beforeEach, describe, expect, it } from 'vitest';
import {
  clearMove12Draft,
  formatMove12PlanForNotes,
  getCompletedFullMoves,
  loadMove12Draft,
  normalizeMove12ImbalanceKey,
  normalizeMove12ImbalanceList,
  saveMove12Draft,
  shouldTriggerMove12CheckIn,
  toggleMove12Imbalance,
  type Move12CheckInCapture,
} from './move12CheckIn';

describe('move12CheckIn domain helpers (IM-4.4.5, REQ-IMB-003)', () => {
  beforeEach(() => {
    window.sessionStorage.clear();
  });

  it('normalizes both SilmanImbalanceKey and CanonicalImbalanceCategory keys cleanly', () => {
    expect(normalizeMove12ImbalanceKey('minor_pieces')).toBe('minor_pieces');
    expect(normalizeMove12ImbalanceKey('superior_minor_piece')).toBe('minor_pieces');
    expect(normalizeMove12ImbalanceKey('control_of_key_files_squares')).toBe('files_squares');
    expect(normalizeMove12ImbalanceKey('lead_in_development')).toBe('development');
    expect(normalizeMove12ImbalanceKey('  PAWN_STRUCTURE  ')).toBe('pawn_structure');
    expect(normalizeMove12ImbalanceKey('unknown_tag')).toBeNull();

    expect(
      normalizeMove12ImbalanceList([
        'superior_minor_piece',
        'minor_pieces',
        'space',
        'bogus',
        'control_of_key_files_squares',
      ]),
    ).toEqual(['minor_pieces', 'space', 'files_squares']);
  });

  it('caps imbalance selection at 2 by sliding out the oldest tag', () => {
    let selected = toggleMove12Imbalance([], 'minor_pieces');
    expect(selected).toEqual(['minor_pieces']);

    selected = toggleMove12Imbalance(selected, 'pawn_structure');
    expect(selected).toEqual(['minor_pieces', 'pawn_structure']);

    selected = toggleMove12Imbalance(selected, 'space');
    expect(selected).toEqual(['pawn_structure', 'space']);

    selected = toggleMove12Imbalance(selected, 'pawn_structure');
    expect(selected).toEqual(['space']);
  });

  it('computes completed full moves and gates Move-12 auto-trigger accurately for moves 10–12', () => {
    expect(getCompletedFullMoves(0)).toBe(0);
    expect(getCompletedFullMoves(19)).toBe(9);
    expect(getCompletedFullMoves(20)).toBe(10);
    expect(getCompletedFullMoves(23)).toBe(11);
    expect(getCompletedFullMoves(24)).toBe(12);

    // Move 12 trigger fires only at >= 24 plies when enabled, idle, and not yet triggered
    expect(
      shouldTriggerMove12CheckIn({
        enabled: true,
        triggerMove: 12,
        historyLength: 23,
        gameStatus: 'idle',
        alreadyTriggered: false,
      }),
    ).toBe(false);

    expect(
      shouldTriggerMove12CheckIn({
        enabled: true,
        triggerMove: 12,
        historyLength: 24,
        gameStatus: 'idle',
        alreadyTriggered: false,
      }),
    ).toBe(true);

    // Configurable move 10 triggers at 20 plies
    expect(
      shouldTriggerMove12CheckIn({
        enabled: true,
        triggerMove: 10,
        historyLength: 20,
        gameStatus: 'idle',
        alreadyTriggered: false,
      }),
    ).toBe(true);

    // Never triggers when disabled, already triggered, AI thinking, or game over
    expect(
      shouldTriggerMove12CheckIn({
        enabled: false,
        triggerMove: 10,
        historyLength: 24,
        gameStatus: 'idle',
        alreadyTriggered: false,
      }),
    ).toBe(false);
    expect(
      shouldTriggerMove12CheckIn({
        enabled: true,
        triggerMove: 10,
        historyLength: 24,
        gameStatus: 'idle',
        alreadyTriggered: true,
      }),
    ).toBe(false);
    expect(
      shouldTriggerMove12CheckIn({
        enabled: true,
        triggerMove: 10,
        historyLength: 24,
        gameStatus: 'ai_thinking',
        alreadyTriggered: false,
      }),
    ).toBe(false);
  });

  it('formats bilingual plan notes and persists/clears sessionStorage drafts safely', () => {
    const capture: Move12CheckInCapture = {
      imbalances: ['minor_pieces', 'files_squares'],
      plan: 'Anchor knight on d5 and double rooks on the c-file.',
      triggerMove: 12,
      capturedAtMove: 12,
      capturedFen: 'rnbqkbnr/pppppppp/8/8/4P3/8/PPPP1PPP/RNBQKBNR b KQkq - 0 1',
      capturedAtIso: '2026-12-07T12:30:00Z',
      elapsedSec: 18,
    };

    expect(formatMove12PlanForNotes(capture, 'en')).toBe(
      '[Move 12 Check-In Plan] Anchor knight on d5 and double rooks on the c-file.',
    );
    expect(formatMove12PlanForNotes(capture, 'uk')).toBe(
      '[План на 12-му ході] Anchor knight on d5 and double rooks on the c-file.',
    );
    expect(formatMove12PlanForNotes({ ...capture, plan: '   ' }, 'en')).toBe('');

    saveMove12Draft('game-abcdef123456', capture);
    expect(loadMove12Draft('game-abcdef123456')).toEqual(capture);

    clearMove12Draft('game-abcdef123456');
    expect(loadMove12Draft('game-abcdef123456')).toBeNull();
  });
});
