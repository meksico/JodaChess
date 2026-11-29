import type { AdminFilter } from '../shared/routes';
import type { AdminFeedbackData, GameSummary, UserSession } from '../shared/types';

export interface ApiPort {
  getMe(): Promise<UserSession>;
  getGame(gameId: string): Promise<GameSummary | null>;
  getAdminFeedback(filter: AdminFilter): Promise<AdminFeedbackData>;
}
