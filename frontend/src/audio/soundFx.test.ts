import { describe, expect, it, vi } from 'vitest';
import {
  createWebAudioSoundFx,
  type AudioContextLike,
  type GainNodeLike,
  type OscillatorNodeLike,
} from './soundFx';

function createMockAudioHarness(initialState: string = 'running') {
  const oscillators: Array<{
    node: OscillatorNodeLike;
    setValues: Array<{ value: number; time: number }>;
    ramps: Array<{ value: number; time: number }>;
    startedAt: number[];
    stoppedAt: number[];
  }> = [];
  const gains: GainNodeLike[] = [];
  let state = initialState;

  const resume = vi.fn(() => {
    state = 'running';
    return Promise.resolve();
  });
  const close = vi.fn(() => {
    state = 'closed';
    return Promise.resolve();
  });

  const ctx: AudioContextLike = {
    currentTime: 1.5,
    get state() {
      return state;
    },
    destination: {},
    createOscillator: vi.fn(() => {
      const setValues: Array<{ value: number; time: number }> = [];
      const ramps: Array<{ value: number; time: number }> = [];
      const startedAt: number[] = [];
      const stoppedAt: number[] = [];
      const node: OscillatorNodeLike = {
        type: 'sine',
        frequency: {
          setValueAtTime: vi.fn((value: number, time: number) => {
            setValues.push({ value, time });
          }),
          exponentialRampToValueAtTime: vi.fn((value: number, time: number) => {
            ramps.push({ value, time });
          }),
        },
        connect: vi.fn(),
        start: vi.fn((when = 0) => {
          startedAt.push(when);
        }),
        stop: vi.fn((when = 0) => {
          stoppedAt.push(when);
        }),
      };
      oscillators.push({ node, setValues, ramps, startedAt, stoppedAt });
      return node;
    }),
    createGain: vi.fn(() => {
      const node: GainNodeLike = {
        gain: {
          setValueAtTime: vi.fn(),
          exponentialRampToValueAtTime: vi.fn(),
        },
        connect: vi.fn(),
      };
      gains.push(node);
      return node;
    }),
    resume,
    close,
  };

  return { ctx, oscillators, gains, resume, close };
}

describe('createWebAudioSoundFx (REQ-UX-005)', () => {
  it('synthesizes distinct envelopes for move, capture, blunder, and win', () => {
    const harness = createMockAudioHarness('suspended');
    const createContext = vi.fn(() => harness.ctx);
    const fx = createWebAudioSoundFx({ enabled: true, createContext });

    expect(fx.isEnabled()).toBe(true);
    expect(fx.play('move')).toBe(true);
    expect(harness.resume).toHaveBeenCalledTimes(1);
    expect(harness.oscillators).toHaveLength(1);
    expect(harness.oscillators[0].node.type).toBe('triangle');
    expect(harness.oscillators[0].setValues[0].value).toBe(340);

    expect(fx.play('capture')).toBe(true);
    expect(harness.oscillators).toHaveLength(3);
    expect(harness.oscillators[1].setValues[0].value).toBe(520);

    expect(fx.play('blunder')).toBe(true);
    expect(harness.oscillators).toHaveLength(4);
    expect(harness.oscillators[3].node.type).toBe('sawtooth');
    expect(harness.oscillators[3].setValues[0].value).toBe(185);

    expect(fx.play('win')).toBe(true);
    expect(harness.oscillators).toHaveLength(7);
    expect(harness.oscillators.slice(4).map((o) => o.setValues[0].value)).toEqual([
      523.25,
      659.25,
      783.99,
    ]);

    fx.dispose();
    expect(harness.close).toHaveBeenCalledTimes(1);
  });

  it('suppresses AudioContext and oscillator creation when muted and resumes when re-enabled', () => {
    const harness = createMockAudioHarness();
    const createContext = vi.fn(() => harness.ctx);
    const fx = createWebAudioSoundFx({ enabled: false, createContext });

    expect(fx.isEnabled()).toBe(false);
    expect(fx.play('win')).toBe(false);
    expect(createContext).not.toHaveBeenCalled();
    expect(harness.oscillators).toHaveLength(0);

    fx.setEnabled(true);
    expect(fx.isEnabled()).toBe(true);
    expect(fx.play('move')).toBe(true);
    expect(createContext).toHaveBeenCalledTimes(1);
    expect(harness.oscillators).toHaveLength(1);

    fx.setEnabled(false);
    expect(fx.play('capture')).toBe(false);
    expect(harness.oscillators).toHaveLength(1);
  });

  it('handles missing or throwing AudioContext gracefully without throwing', () => {
    const unavailable = createWebAudioSoundFx({
      enabled: true,
      createContext: () => null,
    });
    expect(unavailable.play('move')).toBe(false);

    const throwing = createWebAudioSoundFx({
      enabled: true,
      createContext: () => {
        throw new Error('Autoplay blocked');
      },
    });
    expect(throwing.play('blunder')).toBe(false);
    expect(() => throwing.dispose()).not.toThrow();
  });
});
