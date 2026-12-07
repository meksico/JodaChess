import { describe, expect, it } from 'vitest';
import {
  buildSelfReviewPayload,
  countReviewWords,
  evaluateLocalSelfReview,
  isPersistedSelfReviewQualified,
  parseVariationLines,
} from './selfReview';

describe('selfReview domain helpers (REQ-REVIEW-001, STRK-08)', () => {
  it('counts words cleanly across whitespace and newlines', () => {
    expect(countReviewWords('')).toBe(0);
    expect(countReviewWords('   \n\t  ')).toBe(0);
    expect(countReviewWords('One two   three\nfour')).toBe(4);
  });

  it('parses candidate variation lines ignoring blanks and list prefixes', () => {
    const raw = `
      1. 12. Nd5 Nxd5 13. exd5
      - 15. Bxf6 gxf6 16. Qh5

      * 19. Re1+ Kf8 20. Qh6+
    `;
    expect(parseVariationLines(raw)).toEqual([
      '12. Nd5 Nxd5 13. exd5',
      '15. Bxf6 gxf6 16. Qh5',
      '19. Re1+ Kf8 20. Qh6+',
    ]);
  });

  it('evaluates STRK-08 qualification strictly requiring completedBeforeEngine and >=200 words OR >=3 variations', () => {
    const twoHundredWords = Array.from({ length: 200 }, (_, i) => `w${i}`).join(' ');

    expect(
      evaluateLocalSelfReview({
        notes: twoHundredWords,
        variationCount: 0,
        completedBeforeEngine: true,
      }).qualified,
    ).toBe(true);

    expect(
      evaluateLocalSelfReview({
        notes: 'Short note',
        variationCount: 3,
        completedBeforeEngine: true,
      }).qualified,
    ).toBe(true);

    // Below both thresholds
    expect(
      evaluateLocalSelfReview({
        notes: 'Short note',
        variationCount: 2,
        completedBeforeEngine: true,
      }).qualified,
    ).toBe(false);

    // Anti-gaming: completed AFTER engine reveal never qualifies
    expect(
      evaluateLocalSelfReview({
        notes: twoHundredWords,
        variationCount: 5,
        completedBeforeEngine: false,
      }).qualified,
    ).toBe(false);
  });

  it('builds deduplicated SelfReviewPayload and evaluates persisted records', () => {
    const payload = buildSelfReviewPayload({
      notes: '  Key central break on d5  ',
      variationLines: ['12. Nd5', '15. Qh5', '19. Re1+'],
      turningPoints: [' 12. Nd5 ', '12. Nd5', ''],
      move12Imbalances: ['pawn_structure', 'pawn_structure', 'space'],
      completedBeforeEngine: true,
    });

    expect(payload).toEqual({
      unassistedNotes: 'Key central break on d5',
      turningPoints: ['12. Nd5'],
      move12Imbalances: ['pawn_structure', 'space'],
      wordCount: 5,
      variationCount: 3,
      completedBeforeEngine: true,
    });
    expect(isPersistedSelfReviewQualified(payload)).toBe(true);
    expect(isPersistedSelfReviewQualified(null)).toBe(false);
  });
});
