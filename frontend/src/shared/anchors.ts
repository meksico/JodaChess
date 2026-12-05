/**
 * Centralized BEM Anchor Registry (RULE-BEM-ID).
 * Structural landmark, panel, and form container IDs only — no state modifiers (`--open`)
 * and no redundant IDs on child buttons or links.
 */
export const ANCHORS = {
  signinView: 'signin-view',
  signinViewCard: 'signin-view__card',
  portraitGuard: 'portrait-guard',
  playArena: 'play-arena',
  playArenaHud: 'play-arena__hud',
  playArenaScenarioSelect: 'play-arena__scenario-select',
  playArenaMaterialBar: 'play-arena__material-bar',
  playArenaCapturedStrip: 'play-arena__captured-strip',
  playArenaBoard: 'play-arena__board',
  playArenaArrows: 'play-arena__arrows',
  playArenaAdPill: 'play-arena__ad-pill',
  visualAidsPopover: 'visual-aids-popover',
  accountMenuPopover: 'account-menu-popover',
  coachCorner: 'coach-corner',
  coachCornerHeader: 'coach-corner__header',
  coachCornerEtudeBar: 'coach-corner__etude-bar',
  coachCornerFeed: 'coach-corner__feed',
  coachCornerEtudeResult: 'coach-corner__etude-result',
  coachCornerBlunderAlert: 'coach-corner__blunder-alert',
  coachCornerFooter: 'coach-corner__footer',
  scorecardView: 'scorecard-view',
  scorecardViewRadar: 'scorecard-view__radar',
  scorecardViewPulse: 'scorecard-view__pulse',
  scorecardViewPulseNote: 'scorecard-view__pulse-note',
  adminFeedback: 'admin-feedback',
  adminFeedbackKpis: 'admin-feedback__kpis',
  adminFeedbackDistributions: 'admin-feedback__distributions',
  adminFeedbackList: 'admin-feedback__list',
  adminFeedbackFromDate: 'admin-feedback__from-date',
  adminFeedbackLimit: 'admin-feedback__limit',
  adminFeedbackPagination: 'admin-feedback__pagination',
  adminFeedbackTranscript: 'admin-feedback__transcript',
  toastBanner: 'toast-banner',
} as const;

export type AnchorId = (typeof ANCHORS)[keyof typeof ANCHORS];
