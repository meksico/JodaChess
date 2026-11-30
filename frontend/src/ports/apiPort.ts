import type { AdminFilter } from '../shared/routes';
import type {
  AdminFeedbackData,
  CoachCommentRequest,
  CoachCommentResponse,
  FeedbackPulseRequest,
  FeedbackPulseResponse,
  FeedbackReactionRequest,
  FeedbackReactionResponse,
  GameCreateRequest,
  GameCreateResponse,
  GameSummary,
  UserSession,
} from '../shared/types';

export interface ApiPort {
  getMe(): Promise<UserSession>;
  saveGame(payload: GameCreateRequest): Promise<GameCreateResponse>;
  getGame(gameId: string): Promise<GameSummary | null>;
  getAdminFeedback(filter: AdminFilter): Promise<AdminFeedbackData>;
  requestCoachComment(payload: CoachCommentRequest): Promise<CoachCommentResponse>;
  submitFeedbackReaction(payload: FeedbackReactionRequest): Promise<FeedbackReactionResponse>;
  submitFeedbackPulse(payload: FeedbackPulseRequest): Promise<FeedbackPulseResponse>;
}
