import type { AdminFilter } from '../shared/routes';
import type {
  AdminFeedbackData,
  CoachCommentRequest,
  CoachCommentResponse,
  FeedbackReactionRequest,
  FeedbackReactionResponse,
  GameSummary,
  UserSession,
} from '../shared/types';

export interface ApiPort {
  getMe(): Promise<UserSession>;
  getGame(gameId: string): Promise<GameSummary | null>;
  getAdminFeedback(filter: AdminFilter): Promise<AdminFeedbackData>;
  requestCoachComment(payload: CoachCommentRequest): Promise<CoachCommentResponse>;
  submitFeedbackReaction(payload: FeedbackReactionRequest): Promise<FeedbackReactionResponse>;
}
