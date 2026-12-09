import type { ArrowHint, BackendTacticalFactsPayload } from '../domain/chessTypes';
import type { SilmanImbalanceKey } from '../domain/selfReview';
import type { DiaryModeFilter, EtudeId } from './routes';

export type Lang = 'en' | 'uk';
export type Persona = 'academy' | 'hustler';
export type ToastTone = 'info' | 'success' | 'warning' | 'error';
export type BotLevel = 1 | 2 | 3 | 4 | 5 | 6 | 7 | 8;
export type GameMode = 'sparring' | 'etude' | 'rapid_training' | 'sandbox';
export type GameResult = 'win' | 'loss' | 'draw';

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
  level: BotLevel;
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
  level: BotLevel;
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

export interface GameSessionCreateRequest {
  mode?: GameMode;
  moduleId?: string | null;
  etudeId?: EtudeId | null;
  level?: BotLevel;
  timeControl?: string | null;
}

export interface GameSessionResponse {
  gameId: string;
  uid: string;
  mode: GameMode;
  moduleId?: string | null;
  etudeId?: EtudeId | null;
  level: BotLevel;
  timeControl?: string | null;
  issuedAt: string;
}

export interface SelfReviewPayload {
  unassistedNotes: string;
  turningPoints: string[];
  move12Imbalances: string[];
  wordCount: number;
  variationCount: number;
  completedBeforeEngine: boolean;
}

export interface GameCreateRequest {
  gameId?: string | null;
  mode: GameMode;
  moduleId?: string | null;
  etudeId: EtudeId | null;
  level: BotLevel;
  timeControl?: string | null;
  result?: GameResult | null;
  movesCount?: number;
  resignedAtMove?: number | null;
  minClockRemainingSec?: number | null;
  voidDisconnect?: boolean;
  pgn: string;
  scores5d: Scores5D;
  selfReview?: SelfReviewPayload | null;
  highlightMove: string;
  turningPoint: string;
  durationSec?: number | null;
}

export interface GameCreateResponse {
  gameId: string;
  savedAt: string;
  streakDelta?: StreakDeltaSummary | null;
  newlyUnlockedBadges?: NewlyUnlockedBadge[];
  unlockedPhaseIds?: string[];
}

export interface GameSummary {
  gameId: string;
  mode: GameMode;
  moduleId?: string | null;
  etudeId: EtudeId | null;
  level: BotLevel;
  timeControl?: string | null;
  result?: GameResult | null;
  movesCount?: number;
  resignedAtMove?: number | null;
  minClockRemainingSec?: number | null;
  voidDisconnect?: boolean;
  pgn?: string;
  scores5d: Scores5D;
  selfReview?: SelfReviewPayload | null;
  highlightMove: string;
  turningPoint: string;
  savedAt?: string;
}

export interface AnnotatedDiaryQueryOptions {
  limit?: number;
  cursor?: string | null;
  mode?: DiaryModeFilter;
  imbalance?: SilmanImbalanceKey | null;
  qualifiedOnly?: boolean;
}

export interface AnnotatedDiaryResponse {
  items: GameSummary[];
  total: number;
  qualifiedCount: number;
  move12Count: number;
  limit: number;
  nextCursor?: string | null;
  hasMore: boolean;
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
  mode: GameMode;
  moduleId?: string | null;
  etudeId: EtudeId | null;
  level: BotLevel;
  timeControl?: string | null;
  result?: GameResult | null;
  movesCount?: number;
  resignedAtMove?: number | null;
  minClockRemainingSec?: number | null;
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

export interface UserSettings {
  timezone: string;
  restDays: number[];
  dailyGoalMin: number;
  fatigueCapMin: number;
}

export interface UserSettingsPatch {
  timezone?: string;
  restDays?: number[];
  dailyGoalMin?: number;
  fatigueCapMin?: number;
}

export interface UserProfilePatchRequest {
  preferredLang?: Lang;
  preferredPersona?: Persona;
  activePhaseId?: string;
  activeModuleId?: string;
  settings?: UserSettingsPatch;
}

export interface UserSession {
  uid: string;
  email: string;
  displayName: string;
  isAdmin: boolean;
  preferredLang?: Lang;
  preferredPersona?: Persona;
  activePhaseId?: string;
  activeModuleId?: string;
  latestScores5d?: Scores5D | null;
  settings?: UserSettings;
}

export type AchievementFamily =
  | 'PHASE_GATE'
  | 'COGNITIVE_SKILL'
  | 'CONTINUITY_PROCESS'
  | 'STREAK_CADENCE';

export type AchievementTierRank = 'BRONZE' | 'SILVER' | 'GOLD' | 'MASTER';

export interface WeeklyLoopRatio {
  curriculumPct: number;
  rapidPct: number;
  reviewPct: number;
  balanced: boolean;
  phase1GraceActive: boolean;
  totalActiveMinutes7d: number;
}

export interface DailyActivityBucket {
  curriculumMin: number;
  rapidMin: number;
  reviewMin: number;
  woodpeckerSprintMin: number;
  lessonsCompleted: number;
  calibratedPuzzlesSolved: number;
  calibratedPuzzlesCorrect: number;
  qualified: boolean;
}

export interface UserStreakState {
  uid: string;
  currentDailyStreak: number;
  longestDailyStreak: number;
  totalActiveDays: number;
  streakShieldsAvailable: number;
  shieldsConsumedInRun: number;
  shieldEarnedDates: string[];
  pausedPeakStreak: number;
  reboundWeekActive: boolean;
  reboundQualifiedDays: number;
  reboundWindowStartDate?: string | null;
  reboundRestoredCount: number;
  lastQualifiedLocalDate?: string | null;
  lastEvaluatedLocalDate?: string | null;
  weeklyCadenceStreak: number;
  lastCadenceIsoWeek?: string | null;
  weeklyLoopRatio: WeeklyLoopRatio;
  dailyActiveMinutesToday: number;
  fatigueWarningActive: boolean;
  fatigueCapReachedToday: boolean;
  distinctPhasesTouched: string[];
  zeroHangPuzzleStreak: number;
  bestZeroHangPuzzleStreak: number;
  totalCalibratedPuzzlesSolved: number;
  totalCalibratedPuzzlesCorrect: number;
  validRapidGamesCount: number;
  validSelfReviewsCount: number;
  dailyBuckets?: Record<string, DailyActivityBucket>;
  updatedAt: string;
}

export interface StreakDeltaSummary {
  logicalDate: string;
  qualifiedToday: boolean;
  newlyQualifiedToday: boolean;
  currentDailyStreak: number;
  longestDailyStreak: number;
  streakShieldsAvailable: number;
  shieldEarnedToday: boolean;
  shieldsConsumedOnGap: number;
  softResetApplied: boolean;
  reboundWeekActive: boolean;
  reboundRestored: boolean;
  dailyActiveMinutesToday: number;
  fatigueWarningActive: boolean;
  fatigueCapReachedToday: boolean;
  creditFrozenByFatigue: boolean;
  woodpeckerSprintExempt: boolean;
  rapidGameValid?: boolean | null;
  selfReviewValid?: boolean | null;
}

export interface NewlyUnlockedBadge {
  badgeId: string;
  family: AchievementFamily;
  tierRank: AchievementTierRank;
  title: LocalizedText;
  description: LocalizedText;
  iconKey: string;
  unlockedAt: string;
}

export interface AchievementSummaryItem {
  badgeId: string;
  family: AchievementFamily;
  tierRank: AchievementTierRank;
  order: number;
  title: LocalizedText;
  description: LocalizedText;
  criteriaCode: string;
  targetThreshold: number;
  playableInRelease: CurriculumReleaseTag;
  iconKey: string;
  progressValue: number;
  unlocked: boolean;
  unlockedAt?: string | null;
}

export interface GamificationSummaryResponse {
  uid: string;
  logicalDate: string;
  timezone: string;
  restDays: number[];
  dailyGoalMin: number;
  fatigueCapMin: number;
  streak: UserStreakState;
  achievements: AchievementSummaryItem[];
  unlockedCount: number;
  totalBadges: number;
}

export type CurriculumReleaseTag = 'v0.2.0' | 'v0.3.0' | 'v0.4.0';
export type PedagogySystem =
  | 'MINIGAMES'
  | 'STEPS'
  | 'ENDGAMES'
  | 'IMBALANCES'
  | 'WOODPECKER'
  | 'YUSUPOV';
export type ModuleSubTier = 'Intro' | 'Core' | 'Mastery' | 'Gate' | 'Orange' | 'Blue' | 'Green';
export type LessonContentType = 'CONCEPT_CARD' | 'ANNOTATED_GAME' | 'IMBALANCE_GUIDE';
export type ExerciseMode =
  | 'SANDBOX_DRILL'
  | 'PUZZLE_GUIDED'
  | 'PUZZLE_DIAGNOSTIC'
  | 'WOODPECKER_ITEM'
  | 'IMBALANCE_TAGGER'
  | 'LESSON_EXAM';
export type GateRuleType =
  | 'none'
  | 'min_score'
  | 'consecutive_clears'
  | 'diagnostic_accuracy'
  | 'exam_points'
  | 'woodpecker_sprint';
export type ModuleProgressStatus = 'locked' | 'unlocked' | 'in_progress' | 'cooldown' | 'mastered';

export interface LocalizedText {
  en: string;
  uk: string;
}

export interface EloBand {
  min: number;
  max: number;
}

export interface StarRubric {
  oneStarMin: number;
  twoStarMin: number;
  threeStarMin: number;
}

export interface GateRule {
  ruleType: GateRuleType;
  requiredModuleId?: string | null;
  minScore100?: number | null;
  minAccuracyPct?: number | null;
  consecutiveClears?: number | null;
  maxHintsAllowed?: number | null;
  timeLimitSec?: number | null;
  cooldownDaysOnPartial?: number | null;
  minExamPoints?: number | null;
  partialMinExamPoints?: number | null;
  resetBlockModuleIds?: string[];
  starRubric: StarRubric;
}

export interface CurriculumPhaseSpec {
  phaseId: 'phase_1' | 'phase_2' | 'phase_3' | 'phase_4' | 'phase_5' | 'phase_6';
  order: number;
  pedagogySystem: PedagogySystem;
  title: LocalizedText;
  summary: LocalizedText;
  targetEloBand: EloBand;
  playableInRelease: CurriculumReleaseTag;
  unlockGate: GateRule;
}

export interface ModuleSpec {
  moduleId: string;
  code: string;
  phaseId: 'phase_1' | 'phase_2' | 'phase_3' | 'phase_4' | 'phase_5' | 'phase_6';
  tierCode: string;
  order: number;
  title: LocalizedText;
  objective: LocalizedText;
  subTier: ModuleSubTier;
  playableInRelease: CurriculumReleaseTag;
  primaryMode: ExerciseMode;
  secondaryModes?: ExerciseMode[];
  isDiagnosticMix: boolean;
  hintsEnabled: boolean;
  sessionDrawCount: number;
  poolSize: number;
  skillWeights: Scores5D;
  exitGate: GateRule;
}

export interface UserModuleProgress {
  uid: string;
  moduleId: string;
  phaseId: 'phase_1' | 'phase_2' | 'phase_3' | 'phase_4' | 'phase_5' | 'phase_6';
  status: ModuleProgressStatus;
  bestScore100: number;
  stars: number;
  currentStreak: number;
  bestStreak: number;
  attemptsCount: number;
  lastSessionId?: string | null;
  cooldownUntil?: string | null;
  completedAt?: string | null;
  updatedAt: string;
}

export interface ModuleWithProgress {
  module: ModuleSpec;
  progress: UserModuleProgress;
}

export interface CurriculumPhaseSummary {
  phase: CurriculumPhaseSpec;
  unlocked: boolean;
  totalModules: number;
  playableModules: number;
  masteredModules: number;
  earnedStars: number;
  maxStars: number;
  modules: ModuleWithProgress[];
}

export interface CurriculumPhasesResponse {
  schemaVersion: string;
  catalogRevision: string;
  etag: string;
  activeReleases?: CurriculumReleaseTag[];
  phases: CurriculumPhaseSummary[];
}

export interface LessonBoardState {
  initialFen: string;
  pgnLine: string;
  highlights: string[];
  arrows: ArrowHint[];
}

export interface LessonMicroCheck {
  prompt: LocalizedText;
  validUciMoves: string[];
  successNote: LocalizedText;
  hintNote: LocalizedText;
}

export interface LessonBlock {
  lessonId: string;
  moduleId: string;
  phaseId: 'phase_1' | 'phase_2' | 'phase_3' | 'phase_4' | 'phase_5' | 'phase_6';
  order: number;
  contentType: LessonContentType;
  title: LocalizedText;
  bodyMarkdown: LocalizedText;
  boardState: LessonBoardState;
  microCheck: LessonMicroCheck | null;
}

export type VariantEngineType =
  | 'standard_8x8'
  | 'kingless_pawns'
  | 'rook_gem_maze'
  | 'advancing_pawns'
  | 'queen_vs_pawns'
  | 'rooks_vs_pawns'
  | 'micro_6x6'
  | 'half_board_4x8';

export type SandboxWinCondition =
  | 'checkmate'
  | 'promotion'
  | 'collect_gems'
  | 'eliminate_all'
  | 'survive_moves'
  | 'zero_hang_win'
  | 'hold_draw';

export type EndgameCategory =
  | 'pawn'
  | 'rook'
  | 'minor_piece'
  | 'queen'
  | 'theoretical_draw'
  | 'conversion';

export interface BoardDimensions {
  files: number;
  ranks: number;
}

export interface SandboxConfig {
  engineType: VariantEngineType;
  boardDimensions: BoardDimensions;
  botLevel: BotLevel;
  winCondition: SandboxWinCondition;
  parMoves?: number | null;
  maxMovesLimit?: number | null;
  boardMask: string[];
  gemSquares: string[];
  mineSquares: string[];
  scriptedOpponentMoves: string[];
  drawEvalBandCp?: number | null;
  drawSurviveMoves?: number | null;
  randomizeOrientation?: boolean;
}

export interface Phase1ExerciseSpec {
  exerciseId: string;
  moduleId: string;
  phaseId: 'phase_1';
  mode: 'SANDBOX_DRILL';
  fen: string;
  playerColor: 'w' | 'b';
  themeTags: string[];
  ratingBand: number;
  prompt: LocalizedText;
  sandboxConfig: SandboxConfig;
}

export interface PuzzleSolutionTree {
  uciMoves: string[];
  altWinningMoves: string[];
  maxPoints: number;
  remedialModuleId?: string | null;
}

export interface Phase2ExerciseSpec {
  exerciseId: string;
  moduleId: string;
  phaseId: 'phase_2';
  mode: 'PUZZLE_GUIDED' | 'PUZZLE_DIAGNOSTIC';
  source: 'lichess_cc0' | 'jodachess_original';
  sourcePuzzleId?: string | null;
  fen: string;
  playerColor: 'w' | 'b';
  themeTags: string[];
  ratingBand: number;
  prompt: LocalizedText;
  hintText?: LocalizedText | null;
  timeLimitSec?: number | null;
  solutionTree: PuzzleSolutionTree;
}

export type Phase3ExerciseMode = 'SANDBOX_DRILL' | 'PUZZLE_GUIDED' | 'PUZZLE_DIAGNOSTIC';

export interface Phase3ExerciseSpec {
  exerciseId: string;
  moduleId: string;
  phaseId: 'phase_3';
  mode: Phase3ExerciseMode;
  source: 'lichess_cc0' | 'jodachess_original';
  sourcePuzzleId?: string | null;
  fen: string;
  playerColor: 'w' | 'b';
  themeTags: string[];
  ratingBand: number;
  prompt: LocalizedText;
  hintText?: LocalizedText | null;
  timeLimitSec?: number | null;
  endgameCategory?: EndgameCategory | null;
  sandboxConfig?: SandboxConfig | null;
  solutionTree?: PuzzleSolutionTree | null;
}

export type ImbalanceCategory =
  | 'superior_minor_piece'
  | 'pawn_structure'
  | 'space'
  | 'material'
  | 'control_of_key_files_squares'
  | 'lead_in_development'
  | 'initiative'
  | 'king_safety';

export type CanonicalImbalanceCategory =
  | 'superior_minor_piece'
  | 'pawn_structure'
  | 'space'
  | 'material'
  | 'control_of_key_files_squares'
  | 'lead_in_development'
  | 'initiative';

export type FavoredSide = 'w' | 'b' | 'equal';

export type Phase4ExerciseMode =
  | 'IMBALANCE_TAGGER'
  | 'PUZZLE_GUIDED'
  | 'PUZZLE_DIAGNOSTIC'
  | 'SANDBOX_DRILL';

export interface ImbalancePlanOption {
  optionId: string;
  label: LocalizedText;
  explanation: LocalizedText;
  isCorrect: boolean;
  candidateUci?: string | null;
  refutationUci: string[];
}

export interface ImbalanceTaggerConfig {
  primaryImbalances: ImbalanceCategory[];
  favoredSide: FavoredSide;
  planOptions: ImbalancePlanOption[];
  keySquares: string[];
  tacticalSafetyUci: string[];
}

export interface Phase4ExerciseSpec {
  exerciseId: string;
  moduleId: string;
  phaseId: 'phase_4';
  mode: Phase4ExerciseMode;
  source: 'lichess_cc0' | 'jodachess_original';
  sourcePuzzleId?: string | null;
  fen: string;
  playerColor: 'w' | 'b';
  themeTags: string[];
  ratingBand: number;
  prompt: LocalizedText;
  hintText?: LocalizedText | null;
  timeLimitSec?: number | null;
  isDiagnostic: boolean;
  imbalanceConfig?: ImbalanceTaggerConfig | null;
  sandboxConfig?: SandboxConfig | null;
  solutionTree?: PuzzleSolutionTree | null;
}

export type WoodpeckerBatch = 'A' | 'B' | 'C' | 'transfer';

export type Phase5ExerciseMode =
  | 'WOODPECKER_ITEM'
  | 'PUZZLE_GUIDED'
  | 'PUZZLE_DIAGNOSTIC'
  | 'SANDBOX_DRILL';

export interface Phase5ExerciseSpec {
  exerciseId: string;
  moduleId: string;
  phaseId: 'phase_5';
  mode: Phase5ExerciseMode;
  source: 'lichess_cc0' | 'jodachess_original';
  sourcePuzzleId?: string | null;
  fen: string;
  playerColor: 'w' | 'b';
  themeTags: string[];
  ratingBand: number;
  batch: WoodpeckerBatch;
  deckIndex?: number | null;
  parTimeSec: number;
  prompt: LocalizedText;
  hintText?: LocalizedText | null;
  timeLimitSec?: number | null;
  solutionTree?: PuzzleSolutionTree | null;
  sandboxConfig?: SandboxConfig | null;
}

export type WoodpeckerPuzzleExerciseSpec = Phase5ExerciseSpec & {
  mode: 'WOODPECKER_ITEM' | 'PUZZLE_GUIDED' | 'PUZZLE_DIAGNOSTIC';
  solutionTree: PuzzleSolutionTree;
};

export type YusupovColorTier = 'Orange' | 'Blue' | 'Green';

export interface ExamPartialCreditLine {
  uciMoves: string[];
  awardedPoints: number;
  note: LocalizedText;
}

export interface ExamExerciseSpec {
  exerciseId: string;
  moduleId: string;
  phaseId: 'phase_6';
  mode: 'LESSON_EXAM';
  source: 'lichess_cc0' | 'jodachess_original';
  sourcePuzzleId?: string | null;
  colorTier: YusupovColorTier;
  bookNumber: number;
  examSlot: number;
  fen: string;
  playerColor: 'w' | 'b';
  themeTags: string[];
  ratingBand: number;
  maxPoints: 1 | 2;
  prompt: LocalizedText;
  timeLimitSec?: number | null;
  solutionTree: PuzzleSolutionTree;
  partialCreditLines: ExamPartialCreditLine[];
}

export type ImbalanceExerciseSpec = Phase4ExerciseSpec & {
  mode: 'IMBALANCE_TAGGER';
  imbalanceConfig: ImbalanceTaggerConfig;
};

export type SandboxExerciseSpec =
  | Phase1ExerciseSpec
  | (Phase3ExerciseSpec & { mode: 'SANDBOX_DRILL'; sandboxConfig: SandboxConfig })
  | (Phase4ExerciseSpec & { mode: 'SANDBOX_DRILL'; sandboxConfig: SandboxConfig })
  | (Phase5ExerciseSpec & { mode: 'SANDBOX_DRILL'; sandboxConfig: SandboxConfig });

export type PuzzleExerciseSpec =
  | Phase2ExerciseSpec
  | (Phase3ExerciseSpec & {
      mode: 'PUZZLE_GUIDED' | 'PUZZLE_DIAGNOSTIC';
      solutionTree: PuzzleSolutionTree;
    })
  | (Phase4ExerciseSpec & {
      mode: 'PUZZLE_GUIDED' | 'PUZZLE_DIAGNOSTIC';
      solutionTree: PuzzleSolutionTree;
    })
  | (Phase5ExerciseSpec & {
      mode: 'WOODPECKER_ITEM' | 'PUZZLE_GUIDED' | 'PUZZLE_DIAGNOSTIC';
      solutionTree: PuzzleSolutionTree;
    });

export type CurriculumExerciseItem =
  | Phase1ExerciseSpec
  | Phase2ExerciseSpec
  | Phase3ExerciseSpec
  | Phase4ExerciseSpec
  | Phase5ExerciseSpec
  | ExamExerciseSpec;

export function isExamExercise(
  exercise: CurriculumExerciseItem,
): exercise is ExamExerciseSpec {
  return (
    exercise.phaseId === 'phase_6' &&
    exercise.mode === 'LESSON_EXAM' &&
    'solutionTree' in exercise &&
    exercise.solutionTree !== null &&
    exercise.solutionTree !== undefined
  );
}

export function isWoodpeckerExercise(
  exercise: CurriculumExerciseItem,
): exercise is WoodpeckerPuzzleExerciseSpec {
  return (
    exercise.phaseId === 'phase_5' &&
    (exercise.mode === 'WOODPECKER_ITEM' ||
      exercise.mode === 'PUZZLE_GUIDED' ||
      exercise.mode === 'PUZZLE_DIAGNOSTIC') &&
    'solutionTree' in exercise &&
    exercise.solutionTree !== null &&
    exercise.solutionTree !== undefined
  );
}

export function isImbalanceExercise(
  exercise: CurriculumExerciseItem,
): exercise is ImbalanceExerciseSpec {
  return (
    exercise.mode === 'IMBALANCE_TAGGER' &&
    'imbalanceConfig' in exercise &&
    exercise.imbalanceConfig !== null &&
    exercise.imbalanceConfig !== undefined
  );
}

export function isSandboxExercise(
  exercise: CurriculumExerciseItem,
): exercise is SandboxExerciseSpec {
  return (
    exercise.mode === 'SANDBOX_DRILL' &&
    'sandboxConfig' in exercise &&
    exercise.sandboxConfig !== null &&
    exercise.sandboxConfig !== undefined
  );
}

export function isPuzzleExercise(
  exercise: CurriculumExerciseItem,
): exercise is PuzzleExerciseSpec {
  return (
    (exercise.mode === 'PUZZLE_GUIDED' || exercise.mode === 'PUZZLE_DIAGNOSTIC') &&
    'solutionTree' in exercise &&
    exercise.solutionTree !== null &&
    exercise.solutionTree !== undefined
  );
}

export function isPhase1SandboxExercise(
  exercise: CurriculumExerciseItem,
): exercise is SandboxExerciseSpec {
  return isSandboxExercise(exercise);
}

export function isPhase2PuzzleExercise(
  exercise: CurriculumExerciseItem,
): exercise is PuzzleExerciseSpec {
  return isPuzzleExercise(exercise);
}

export interface MistakeVaultItem {
  state: UserExerciseState;
  exercise: CurriculumExerciseItem | null;
  moduleTitle: LocalizedText | null;
}

export interface MistakeVaultResponse {
  total: number;
  limit: number;
  items: MistakeVaultItem[];
}

export interface UserExerciseState {
  uid: string;
  exerciseId: string;
  moduleId: string;
  attemptsCount: number;
  solvedCount: number;
  blunderCount: number;
  avgSolveTimeMs: number;
  streakCount: number;
  inMistakeVault: boolean;
  lastAttemptAt: string;
  nextReviewAt?: string | null;
}

export interface CurriculumExerciseAttempt {
  exerciseId: string;
  solved: boolean;
  mistakesCount: number;
  hintsUsed: number;
  solveTimeMs: number;
  timedOut: boolean;
  blundered: boolean;
  flaggedForVault?: boolean;
  pointsEarned?: number | null;
  maxPoints?: number | null;
  submittedUciMoves?: string[] | null;
  movesPlayed?: number | null;
  parMoves?: number | null;
}

export type CurriculumSessionType = 'standard' | 'woodpecker_sprint';

export interface CurriculumSessionCreateRequest {
  sessionId: string;
  moduleId: string;
  attempts: CurriculumExerciseAttempt[];
  durationSec: number;
  hintsUsed?: number | null;
  completedLesson?: boolean;
  sessionType?: CurriculumSessionType;
}

export type WoodpeckerCycleStatus = 'in_progress' | 'completed' | 'expired';

export interface WoodpeckerWindowSpec {
  cycleNumber: number;
  targetWindowHours: number;
  targetAccuracyPct: number;
  windowCompressionFactor: number;
}

export interface WoodpeckerCycleRecord {
  id: string;
  uid: string;
  cycleNumber: number;
  status: WoodpeckerCycleStatus;
  deckSize: number;
  completedCount: number;
  correctCount: number;
  accuracyPct: number;
  targetWindowHours: number;
  activeElapsedSec: number;
  batchCheckpointsCount: number;
  bottleneckIds: string[];
  startedAt: string;
  completedAt?: string | null;
  updatedAt: string;
  lastBatchId?: string | null;
  processedBatchIds: string[];
  missedExerciseIds: string[];
  exerciseTimingsMs: Record<string, number>;
  blindGuessCount: number;
  avgSolveTimeSec: number;
  speedCompressionRatio?: number | null;
  windowDeadlineAt?: string | null;
  windowRemainingSec?: number | null;
}

export interface WoodpeckerPuzzleAttempt {
  exerciseId: string;
  deckIndex?: number | null;
  solved: boolean;
  firstTry: boolean;
  timeSpentMs: number;
  wrongMovesCount: number;
  blindGuessFlagged: boolean;
}

export interface WoodpeckerBatchCreateRequest {
  batchId: string;
  deckSize: number;
  attempts: WoodpeckerPuzzleAttempt[];
  activeElapsedSec?: number | null;
  resetCycle?: boolean;
}

export interface WoodpeckerBatchResponse {
  cycle: WoodpeckerCycleRecord;
  batchId: string;
  idempotentReplay: boolean;
  acceptedAttemptsCount: number;
  duplicateExercisesSkipped: number;
  batchCorrectCount: number;
  batchAccuracyPct: number;
  blindGuessDetectedInBatch: number;
  blindGuessWarning: boolean;
  cycleCompletedNow: boolean;
  cycleExpiredNow: boolean;
  windowCompressionFactor: number;
  accuracyDeltaVsCycle1?: number | null;
  recordedAt: string;
}

export interface WoodpeckerCyclesListResponse {
  cycles: WoodpeckerCycleRecord[];
  activeCycleNumber?: number | null;
  latestCompletedCycleNumber?: number | null;
  recommendedNextCycleNumber: number;
  totalCycles: number;
  targetWindows: WoodpeckerWindowSpec[];
  bottleneckQueueIds: string[];
  cycle1BaselineAvgSec?: number | null;
  bestSpeedCompressionRatio?: number | null;
  singleDaySprintVerified: boolean;
}

export type ExamSessionStatus = 'in_progress' | 'submitted' | 'expired';

export interface ExamSessionAnswer {
  uciMoves: string[];
  partialPoints: number;
  timeSpentSec: number;
  submittedAt: string;
}

export interface UserExamSession {
  id: string;
  uid: string;
  moduleId: string;
  phaseId: 'phase_6';
  status: ExamSessionStatus;
  totalLimitSec: number;
  remainingSec: number;
  answersByExerciseId: Record<string, ExamSessionAnswer>;
  startedAt: string;
  updatedAt: string;
}

export interface ExamSessionUpsertRequest {
  remainingSec: number;
  answersByExerciseId: Record<string, ExamSessionAnswer>;
  status?: ExamSessionStatus;
  resetSession?: boolean;
}

export interface ExamSessionResponse {
  moduleId: string;
  phaseId: 'phase_6';
  exists: boolean;
  totalLimitSec: number;
  cooldownActive: boolean;
  cooldownUntil?: string | null;
  cooldownRemainingSec: number;
  resetBlockModuleIds: string[];
  session: UserExamSession | null;
}

export interface ExamSessionDeleteResponse {
  moduleId: string;
  deleted: boolean;
}

export interface CurriculumSessionResponse {
  sessionId: string;
  moduleId: string;
  phaseId: string;
  idempotentReplay: boolean;
  score100: number;
  stars: number;
  accuracyPct: number;
  examPointsEarned?: number | null;
  examPointsMax?: number | null;
  passedGate: boolean;
  gateReason: string;
  progress: UserModuleProgress;
  cooldownUntil?: string | null;
  resetModuleIds?: string[];
  unlockedModuleIds: string[];
  unlockedPhaseIds: string[];
  mistakeVaultUpdated: UserExerciseState[];
  remedialModuleIds: string[];
  streakDelta?: StreakDeltaSummary | null;
  newlyUnlockedBadges?: NewlyUnlockedBadge[];
  recordedAt: string;
}

export interface CurriculumModuleDetailResponse {
  catalogRevision: string;
  phase: CurriculumPhaseSpec;
  module: ModuleSpec;
  progress: UserModuleProgress;
  lessons: LessonBlock[];
  exercises: CurriculumExerciseItem[];
  mistakeVaultExerciseIds: string[];
}
