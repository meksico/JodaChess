import type { ArrowHint, BackendTacticalFactsPayload } from '../domain/chessTypes';
import type { EtudeId, SparringLevel } from './routes';

export type Lang = 'en' | 'uk';
export type Persona = 'academy' | 'hustler';
export type ToastTone = 'info' | 'success' | 'warning' | 'error';

export type CoachActor = 'player' | 'ai';
export type CoachTrigger =
  | 'ai_move'
  | 'blunder'
  | 'missed'
  | 'brilliant'
  | 'hint'
  | 'why'
  | 'simpler'
  | 'routine';
export type CoachMode = 'gemini' | 'fallback' | 'skipped';
export type CoachDeliveryMode = 'live' | 'debrief';
export type FeedbackReaction =
  | 'helpful'
  | 'simpler'
  | 'arrows'
  | 'harder'
  | 'confusing';

export interface CoachCommentRequest {
  fen: string;
  moveSan: string;
  actor: CoachActor;
  trigger: CoachTrigger;
  persona: Persona;
  lang: Lang;
  level: SparringLevel;
  tacticalFacts: BackendTacticalFactsPayload;
}

export interface CoachCommentResponse {
  text: string;
  simplerText: string;
  mode: CoachMode;
  arrows: ArrowHint[];
  latencyMs: number;
  triggered: boolean;
  skipReason?: string | null;
  fallbackReason?: string | null;
}

export interface FeedbackReactionRequest {
  gameId: string;
  fen: string;
  moveSan: string;
  persona: Persona;
  lang: Lang;
  coachText: string;
  reaction: FeedbackReaction;
}

export interface FeedbackReactionResponse {
  eventId: string;
}

export type PulseRating = 'too_easy' | 'just_right' | 'brain_fried';

export interface FeedbackPulseRequest {
  gameId: string;
  rating: PulseRating;
  note: string;
}

export interface FeedbackPulseResponse {
  pulseId: string;
}

export interface DebriefNote {
  id: string;
  moveSan: string;
  kind: 'ai_move' | 'blunder' | 'missed' | 'brilliant';
  summary: string;
}

export interface CoachCommentCard {
  id: string;
  kind: 'ai_move' | 'blunder' | 'missed' | 'brilliant' | 'hint' | 'why' | 'welcome' | 'etude';
  moveSan: string;
  fen: string;
  level: SparringLevel;
  actor: CoachActor;
  trigger: CoachTrigger;
  persona: Persona;
  lang: Lang;
  mode: CoachMode;
  text: string;
  simplerText: string;
  arrows: ArrowHint[];
  tacticalFacts?: BackendTacticalFactsPayload;
  simplerExpanded: boolean;
  reactions: Partial<Record<FeedbackReaction, boolean>>;
  headline?: string;
  fallbackReason?: string | null;
}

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

export interface GameCreateRequest {
  mode: 'sparring' | 'etude';
  etudeId: EtudeId | null;
  level: SparringLevel;
  pgn: string;
  scores5d: Scores5D;
  highlightMove: string;
  turningPoint: string;
}

export interface GameCreateResponse {
  gameId: string;
  savedAt: string;
}

export interface GameSummary {
  gameId: string;
  mode: 'sparring' | 'etude';
  etudeId: EtudeId | null;
  level: 1 | 2 | 3;
  pgn?: string;
  scores5d: Scores5D;
  highlightMove: string;
  turningPoint: string;
  savedAt?: string;
}

export interface ReactionCounts {
  helpful: number;
  simpler: number;
  arrows: number;
  harder: number;
  confusing: number;
}

export interface PulseDistribution {
  tooEasy: number;
  justRight: number;
  brainFried: number;
}

export interface AdminGameTranscript {
  gameId: string;
  uid: string;
  userEmail?: string | null;
  mode: 'sparring' | 'etude';
  etudeId: EtudeId | null;
  level: 1 | 2 | 3;
  pgn: string;
  scores5d: Scores5D;
  highlightMove: string;
  turningPoint: string;
  savedAt: string;
  reactionCount: number;
  confusingCount: number;
  pulseRating: PulseRating | null;
  pulseNote: string;
}

export interface FeedbackEventItem {
  eventId: string;
  kind: 'reaction' | 'pulse';
  gameId?: string;
  userEmail?: string | null;
  moveSan: string;
  fen: string;
  label: string;
  reaction?: FeedbackReaction;
  pulseRating?: PulseRating;
  note?: string;
  lang: Lang;
  persona: Persona;
  createdAt?: string;
}

export interface AdminFeedbackQueryOptions {
  limit?: number;
  cursor?: string | null;
  fromDate?: string | null;
}

export interface AdminFeedbackData {
  kpis: {
    totalEvents: number;
    helpfulRate: number;
    justRightCount: number;
    confusingCount: number;
    totalGames?: number;
  };
  reactionCounts: ReactionCounts;
  pulseDistribution: PulseDistribution;
  events: FeedbackEventItem[];
  games: AdminGameTranscript[];
  nextCursor?: string | null;
  limit?: number;
  fromDate?: string | null;
}

export interface UserSession {
  uid: string;
  email: string;
  displayName: string;
  isAdmin: boolean;
  latestScores5d?: Scores5D | null;
}
