export type SoundEffectType = 'move' | 'capture' | 'blunder' | 'win';

export interface AudioParamLike {
  setValueAtTime(value: number, startTime: number): void;
  exponentialRampToValueAtTime(value: number, endTime: number): void;
}

export interface OscillatorNodeLike {
  type: OscillatorType;
  frequency: AudioParamLike;
  connect(destination: unknown): unknown;
  start(when?: number): void;
  stop(when?: number): void;
}

export interface GainNodeLike {
  gain: AudioParamLike;
  connect(destination: unknown): unknown;
}

export interface AudioContextLike {
  readonly currentTime: number;
  readonly state?: string;
  readonly destination: unknown;
  createOscillator(): OscillatorNodeLike;
  createGain(): GainNodeLike;
  resume?: () => Promise<void> | void;
  close?: () => Promise<void> | void;
}

export interface SoundFxPort {
  play(type: SoundEffectType): boolean;
  setEnabled(enabled: boolean): void;
  isEnabled(): boolean;
  dispose(): void;
}

export interface WebAudioSoundFxOptions {
  enabled?: boolean;
  createContext?: () => AudioContextLike | null;
}

function defaultCreateAudioContext(): AudioContextLike | null {
  if (typeof window === 'undefined') {
    return null;
  }
  const win = window as Window & {
    webkitAudioContext?: new () => AudioContextLike;
  };
  const AudioCtx = window.AudioContext ?? win.webkitAudioContext;
  if (!AudioCtx) {
    return null;
  }
  try {
    return new AudioCtx() as unknown as AudioContextLike;
  } catch {
    return null;
  }
}

function scheduleTone(
  ctx: AudioContextLike,
  params: {
    wave: OscillatorType;
    startTime: number;
    duration: number;
    startFreq: number;
    endFreq: number;
    peakGain: number;
  },
): void {
  const osc = ctx.createOscillator();
  const gain = ctx.createGain();
  osc.type = params.wave;
  osc.frequency.setValueAtTime(params.startFreq, params.startTime);
  if (params.endFreq !== params.startFreq) {
    osc.frequency.exponentialRampToValueAtTime(
      Math.max(20, params.endFreq),
      params.startTime + params.duration,
    );
  }
  gain.gain.setValueAtTime(params.peakGain, params.startTime);
  gain.gain.exponentialRampToValueAtTime(
    0.001,
    params.startTime + params.duration,
  );
  osc.connect(gain);
  gain.connect(ctx.destination);
  osc.start(params.startTime);
  osc.stop(params.startTime + params.duration + 0.01);
}

export function createWebAudioSoundFx(
  options: WebAudioSoundFxOptions = {},
): SoundFxPort {
  let enabled = options.enabled ?? true;
  const createContext = options.createContext ?? defaultCreateAudioContext;
  let context: AudioContextLike | null = null;

  const ensureContext = (): AudioContextLike | null => {
    if (context && context.state !== 'closed') {
      return context;
    }
    try {
      context = createContext();
      return context;
    } catch {
      context = null;
      return null;
    }
  };

  return {
    play(type: SoundEffectType): boolean {
      if (!enabled) {
        return false;
      }
      const ctx = ensureContext();
      if (!ctx) {
        return false;
      }
      try {
        if (ctx.state === 'suspended' && ctx.resume) {
          const maybePromise = ctx.resume();
          if (
            maybePromise &&
            typeof (maybePromise as Promise<void>).catch === 'function'
          ) {
            (maybePromise as Promise<void>).catch(() => undefined);
          }
        }
        const now = ctx.currentTime;
        switch (type) {
          case 'move':
            scheduleTone(ctx, {
              wave: 'triangle',
              startTime: now,
              duration: 0.09,
              startFreq: 340,
              endFreq: 240,
              peakGain: 0.09,
            });
            return true;

          case 'capture':
            scheduleTone(ctx, {
              wave: 'triangle',
              startTime: now,
              duration: 0.12,
              startFreq: 520,
              endFreq: 320,
              peakGain: 0.11,
            });
            scheduleTone(ctx, {
              wave: 'sine',
              startTime: now + 0.02,
              duration: 0.12,
              startFreq: 260,
              endFreq: 180,
              peakGain: 0.07,
            });
            return true;

          case 'blunder':
            scheduleTone(ctx, {
              wave: 'sawtooth',
              startTime: now,
              duration: 0.2,
              startFreq: 185,
              endFreq: 135,
              peakGain: 0.09,
            });
            return true;

          case 'win': {
            const notes = [523.25, 659.25, 783.99];
            notes.forEach((freq, idx) => {
              scheduleTone(ctx, {
                wave: 'triangle',
                startTime: now + idx * 0.08,
                duration: idx === notes.length - 1 ? 0.18 : 0.1,
                startFreq: freq,
                endFreq: freq,
                peakGain: 0.11,
              });
            });
            return true;
          }
        }
      } catch {
        return false;
      }
    },

    setEnabled(nextEnabled: boolean): void {
      enabled = nextEnabled;
    },

    isEnabled(): boolean {
      return enabled;
    },

    dispose(): void {
      if (context && context.state !== 'closed' && context.close) {
        try {
          const maybePromise = context.close();
          if (
            maybePromise &&
            typeof (maybePromise as Promise<void>).catch === 'function'
          ) {
            (maybePromise as Promise<void>).catch(() => undefined);
          }
        } catch {
          // Ignore teardown errors in restricted browser environments.
        }
      }
      context = null;
    },
  };
}
