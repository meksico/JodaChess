import type { EtudeId } from './routes';

export type Lang = 'en' | 'uk';
export type Persona = 'academy' | 'hustler';
export type ToastTone = 'info' | 'success' | 'warning' | 'error';

export interface VisualAidsState {
  values: boolean;
  halos: boolean;
  arrows: boolean;
  ad: boolean;
  sound: boolean;
}

export const DEFAULT_VISUAL_AIDS: VisualAidsState = {
  values: true,
  halos: true,
  arrows: true,
  ad: true,
  sound: true,
};

export interface ToastMessage {
  id: number;
  message: string;
  tone: ToastTone;
}

export interface Scores5D {
  material: number;
  tactics: number;
  calculation: number;
  kingSafety: number;
  tempo: number;
}

export interface GameSummary {
  gameId: string;
  mode: 'sparring' | 'etude';
  etudeId: EtudeId | null;
  level: 1 | 2 | 3;
  scores5d: Scores5D;
  highlightMove: string;
  turningPoint: string;
}

export interface FeedbackEventItem {
  eventId: string;
  kind: 'reaction' | 'pulse';
  moveSan: string;
  fen: string;
  label: string;
  note?: string;
  lang: Lang;
  persona: Persona;
}

export interface AdminFeedbackData {
  kpis: {
    totalEvents: number;
    helpfulRate: number;
    justRightCount: number;
    confusingCount: number;
  };
  events: FeedbackEventItem[];
}

export interface UserSession {
  uid: string;
  email: string;
  displayName: string;
  isAdmin: boolean;
}
