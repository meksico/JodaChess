import { describe, expect, it } from 'vitest';
import {
  CLOCK_TROUBLE_THRESHOLD_MS,
  commitRapidMove,
  createRapidClockState,
  formatClockMs,
  getElapsedDurationSec,
  getMinClockRemainingSec,
  isClockTrouble,
  pauseRapidClock,
  resumeRapidClock,
  tickRapidClock,
} from './rapidClock';

describe('rapidClock Fischer engine (REQ-RAPID-001)', () => {
  it('initializes 15+10 and 10+5 specs accurately', () => {
    const c15 = createRapidClockState('15+10');
    expect(c15.baseMs).toBe(900_000);
    expect(c15.incrementMs).toBe(10_000);
    expect(c15.whiteRemainingMs).toBe(900_000);
    expect(c15.blackRemainingMs).toBe(900_000);
    expect(c15.activeTurn).toBe('w');
    expect(c15.running).toBe(true);
    expect(c15.flaggedSide).toBeNull();
    expect(getMinClockRemainingSec(c15)).toBe(900);
    expect(formatClockMs(c15.whiteRemainingMs)).toBe('15:00');

    const c10 = createRapidClockState('10+5');
    expect(c10.baseMs).toBe(600_000);
    expect(c10.incrementMs).toBe(5_000);
    expect(formatClockMs(c10.whiteRemainingMs)).toBe('10:00');
  });

  it('decrements active side, applies Fischer increment on commit, and tracks minClockRemainingSec before increment', () => {
    let state = createRapidClockState('15+10');

    // White thinks for 45 seconds -> down to 855s
    state = tickRapidClock(state, 45_000);
    expect(state.whiteRemainingMs).toBe(855_000);
    expect(state.blackRemainingMs).toBe(900_000);
    expect(getMinClockRemainingSec(state)).toBe(855);

    // White commits after 2 more seconds (853s pre-increment), then gets +10s -> 863s
    state = commitRapidMove(state, 'w', 2_000);
    expect(state.whiteRemainingMs).toBe(863_000);
    expect(state.activeTurn).toBe('b');
    // Low-water mark MUST stay at 853s (pre-increment), not 863s!
    expect(getMinClockRemainingSec(state)).toBe(853);

    // Black thinks for 3 seconds and commits (+10s -> 907s)
    state = tickRapidClock(state, 3_000);
    expect(state.blackRemainingMs).toBe(897_000);
    state = commitRapidMove(state, 'b', 0);
    expect(state.blackRemainingMs).toBe(907_000);
    expect(state.activeTurn).toBe('w');
    expect(getElapsedDurationSec(state)).toBe(50);
  });

  it('detects flag on White or Black and prevents increment after flag', () => {
    let whiteClock = createRapidClockState('10+5', { baseMs: 5_000, incrementMs: 5_000 });
    whiteClock = tickRapidClock(whiteClock, 3_000);
    expect(whiteClock.whiteRemainingMs).toBe(2_000);
    expect(whiteClock.flaggedSide).toBeNull();
    expect(isClockTrouble(whiteClock.whiteRemainingMs)).toBe(true);

    // Over-tick flags White at 00:00
    whiteClock = tickRapidClock(whiteClock, 2_500);
    expect(whiteClock.whiteRemainingMs).toBe(0);
    expect(whiteClock.flaggedSide).toBe('w');
    expect(whiteClock.running).toBe(false);
    expect(getMinClockRemainingSec(whiteClock)).toBe(0);
    expect(formatClockMs(whiteClock.whiteRemainingMs)).toBe('00:00');

    // Subsequent commit or tick does NOT revive flagged clock
    const afterCommit = commitRapidMove(whiteClock, 'w', 500);
    expect(afterCommit.whiteRemainingMs).toBe(0);
    expect(afterCommit.flaggedSide).toBe('w');
    expect(resumeRapidClock(afterCommit).running).toBe(false);

    // Black flag detection
    let blackClock = createRapidClockState('10+5', {
      baseMs: 4_000,
      incrementMs: 5_000,
      activeTurn: 'b',
    });
    blackClock = tickRapidClock(blackClock, 4_000);
    expect(blackClock.flaggedSide).toBe('b');
    expect(blackClock.blackRemainingMs).toBe(0);
    expect(blackClock.running).toBe(false);
  });

  it('supports pause/resume and formats clock trouble & boundary values cleanly', () => {
    let state = createRapidClockState('10+5');
    state = pauseRapidClock(state);
    expect(state.running).toBe(false);
    const tickedWhilePaused = tickRapidClock(state, 10_000);
    expect(tickedWhilePaused.whiteRemainingMs).toBe(600_000);

    state = resumeRapidClock(tickedWhilePaused);
    expect(state.running).toBe(true);
    state = tickRapidClock(state, 1_500);
    expect(state.whiteRemainingMs).toBe(598_500);

    expect(isClockTrouble(CLOCK_TROUBLE_THRESHOLD_MS)).toBe(true);
    expect(isClockTrouble(CLOCK_TROUBLE_THRESHOLD_MS + 1)).toBe(false);

    expect(formatClockMs(900_000)).toBe('15:00');
    expect(formatClockMs(899_001)).toBe('15:00');
    expect(formatClockMs(899_000)).toBe('14:59');
    expect(formatClockMs(1)).toBe('00:01');
    expect(formatClockMs(0)).toBe('00:00');
    expect(formatClockMs(-500)).toBe('00:00');
  });
});
