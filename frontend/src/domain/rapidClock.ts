import type { RapidTimeControl } from '../shared/routes';

export interface RapidClockSpec {
  baseMs: number;
  incrementMs: number;
}

export const RAPID_CLOCK_SPECS: Record<RapidTimeControl, RapidClockSpec> = {
  '15+10': {
    baseMs: 15 * 60 * 1000,
    incrementMs: 10 * 1000,
  },
  '10+5': {
    baseMs: 10 * 60 * 1000,
    incrementMs: 5 * 1000,
  },
};

export const CLOCK_TROUBLE_THRESHOLD_MS = 120 * 1000;

export type ClockSide = 'w' | 'b';

export interface RapidClockState {
  timeControl: RapidTimeControl;
  baseMs: number;
  incrementMs: number;
  whiteRemainingMs: number;
  blackRemainingMs: number;
  activeTurn: ClockSide;
  running: boolean;
  flaggedSide: ClockSide | null;
  minWhiteRemainingMs: number;
  elapsedMs: number;
}

export interface RapidClockOverrides {
  baseMs?: number;
  incrementMs?: number;
  running?: boolean;
  activeTurn?: ClockSide;
}

export function getRapidClockSpec(tc: RapidTimeControl): RapidClockSpec {
  return RAPID_CLOCK_SPECS[tc];
}

export function createRapidClockState(
  timeControl: RapidTimeControl,
  overrides: RapidClockOverrides = {},
): RapidClockState {
  const spec = getRapidClockSpec(timeControl);
  const baseMs = Math.max(1000, Math.round(overrides.baseMs ?? spec.baseMs));
  const incrementMs = Math.max(0, Math.round(overrides.incrementMs ?? spec.incrementMs));
  return {
    timeControl,
    baseMs,
    incrementMs,
    whiteRemainingMs: baseMs,
    blackRemainingMs: baseMs,
    activeTurn: overrides.activeTurn ?? 'w',
    running: overrides.running ?? true,
    flaggedSide: null,
    minWhiteRemainingMs: baseMs,
    elapsedMs: 0,
  };
}

export function tickRapidClock(
  state: RapidClockState,
  deltaMs: number,
): RapidClockState {
  if (
    !state.running ||
    state.flaggedSide !== null ||
    !Number.isFinite(deltaMs) ||
    deltaMs <= 0
  ) {
    return state;
  }

  if (state.activeTurn === 'w') {
    const nextWhiteMs = Math.max(0, state.whiteRemainingMs - deltaMs);
    const appliedDelta = state.whiteRemainingMs - nextWhiteMs;
    const nextMinWhiteMs = Math.min(state.minWhiteRemainingMs, nextWhiteMs);
    const flagged = nextWhiteMs <= 0;
    return {
      ...state,
      whiteRemainingMs: nextWhiteMs,
      minWhiteRemainingMs: nextMinWhiteMs,
      elapsedMs: state.elapsedMs + appliedDelta,
      running: flagged ? false : state.running,
      flaggedSide: flagged ? 'w' : null,
    };
  }

  const nextBlackMs = Math.max(0, state.blackRemainingMs - deltaMs);
  const appliedDelta = state.blackRemainingMs - nextBlackMs;
  const flagged = nextBlackMs <= 0;
  return {
    ...state,
    blackRemainingMs: nextBlackMs,
    elapsedMs: state.elapsedMs + appliedDelta,
    running: flagged ? false : state.running,
    flaggedSide: flagged ? 'b' : null,
  };
}

export function commitRapidMove(
  state: RapidClockState,
  side: ClockSide,
  elapsedSinceLastTickMs = 0,
): RapidClockState {
  if (state.flaggedSide !== null) {
    return state;
  }

  const ticked =
    elapsedSinceLastTickMs > 0
      ? tickRapidClock(state, elapsedSinceLastTickMs)
      : state;

  if (ticked.flaggedSide !== null) {
    return ticked;
  }

  const preIncrementMinWhiteMs = Math.min(
    ticked.minWhiteRemainingMs,
    ticked.whiteRemainingMs,
  );

  if (side === 'w') {
    return {
      ...ticked,
      whiteRemainingMs: ticked.whiteRemainingMs + ticked.incrementMs,
      minWhiteRemainingMs: preIncrementMinWhiteMs,
      activeTurn: 'b',
      running: true,
    };
  }

  return {
    ...ticked,
    blackRemainingMs: ticked.blackRemainingMs + ticked.incrementMs,
    minWhiteRemainingMs: preIncrementMinWhiteMs,
    activeTurn: 'w',
    running: true,
  };
}

export function pauseRapidClock(state: RapidClockState): RapidClockState {
  if (!state.running) {
    return state;
  }
  return {
    ...state,
    running: false,
  };
}

export function resumeRapidClock(state: RapidClockState): RapidClockState {
  if (state.running || state.flaggedSide !== null) {
    return state;
  }
  return {
    ...state,
    running: true,
  };
}

export function getMinClockRemainingSec(state: RapidClockState): number {
  return Math.max(0, Math.floor(state.minWhiteRemainingMs / 1000));
}

export function getElapsedDurationSec(state: RapidClockState): number {
  return Math.max(0, Math.round(state.elapsedMs / 1000));
}

export function isClockTrouble(remainingMs: number): boolean {
  return remainingMs <= CLOCK_TROUBLE_THRESHOLD_MS;
}

export function formatClockMs(ms: number): string {
  const clamped = Math.max(0, ms);
  const totalSeconds = clamped === 0 ? 0 : Math.ceil(clamped / 1000);
  const minutes = Math.floor(totalSeconds / 60);
  const seconds = totalSeconds % 60;
  return `${String(minutes).padStart(2, '0')}:${String(seconds).padStart(2, '0')}`;
}
