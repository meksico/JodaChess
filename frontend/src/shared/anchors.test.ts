import { describe, expect, it } from 'vitest';
import { ANCHORS } from './anchors';

describe('ANCHORS registry (RULE-BEM-ID)', () => {
  it('uses strict kebab-case BEM Block or Block__Element format without modifiers', () => {
    const bemRegex = /^[a-z][a-z0-9-]*(__[a-z][a-z0-9-]*)?$/;
    const values = Object.values(ANCHORS);

    for (const id of values) {
      expect(id).toMatch(bemRegex);
      expect(id).not.toContain('--');
    }

    expect(new Set(values).size).toBe(values.length);
  });

  it('includes all canonical structural landmarks from ARCHITECTURE.md', () => {
    expect(ANCHORS.signinView).toBe('signin-view');
    expect(ANCHORS.signinViewCard).toBe('signin-view__card');
    expect(ANCHORS.portraitGuard).toBe('portrait-guard');
    expect(ANCHORS.playArena).toBe('play-arena');
    expect(ANCHORS.playArenaHud).toBe('play-arena__hud');
    expect(ANCHORS.playArenaMaterialBar).toBe('play-arena__material-bar');
    expect(ANCHORS.playArenaCapturedStrip).toBe('play-arena__captured-strip');
    expect(ANCHORS.playArenaBoard).toBe('play-arena__board');
    expect(ANCHORS.playArenaArrows).toBe('play-arena__arrows');
    expect(ANCHORS.playArenaAdPill).toBe('play-arena__ad-pill');
    expect(ANCHORS.visualAidsPopover).toBe('visual-aids-popover');
    expect(ANCHORS.accountMenuPopover).toBe('account-menu-popover');
    expect(ANCHORS.coachCorner).toBe('coach-corner');
    expect(ANCHORS.coachCornerHeader).toBe('coach-corner__header');
    expect(ANCHORS.coachCornerEtudeBar).toBe('coach-corner__etude-bar');
    expect(ANCHORS.coachCornerFeed).toBe('coach-corner__feed');
    expect(ANCHORS.coachCornerEtudeResult).toBe('coach-corner__etude-result');
    expect(ANCHORS.coachCornerBlunderAlert).toBe('coach-corner__blunder-alert');
    expect(ANCHORS.coachCornerFooter).toBe('coach-corner__footer');
    expect(ANCHORS.scorecardView).toBe('scorecard-view');
    expect(ANCHORS.scorecardViewRadar).toBe('scorecard-view__radar');
    expect(ANCHORS.scorecardViewPulse).toBe('scorecard-view__pulse');
    expect(ANCHORS.adminFeedback).toBe('admin-feedback');
    expect(ANCHORS.adminFeedbackKpis).toBe('admin-feedback__kpis');
    expect(ANCHORS.adminFeedbackList).toBe('admin-feedback__list');
    expect(ANCHORS.toastBanner).toBe('toast-banner');
  });
});
