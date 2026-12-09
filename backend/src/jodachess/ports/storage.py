"""Persistence port contract."""

from __future__ import annotations

from collections.abc import Sequence
from typing import Protocol

from jodachess.domain.models import (
    AdminFeedbackFilter,
    AdminFeedbackResponse,
    AnnotatedDiaryResponse,
    DiaryModeFilter,
    FeedbackEvent,
    FeedbackPulseRequest,
    FeedbackReactionRequest,
    GameCreateRequest,
    GameRecord,
    GameSessionCreateRequest,
    GameSessionResponse,
    PulseRecord,
    UserAchievementRecord,
    UserExamSession,
    UserExerciseState,
    UserModuleProgress,
    UserProfile,
    UserProfilePatchRequest,
    UserStreakState,
    WoodpeckerCycleRecord,
)


class StoragePort(Protocol):
    """Port abstracting user profiles, games, reactions, and pulses persistence."""

    def get_user(self, uid: str) -> UserProfile | None:
        """Fetch an existing user profile by uid without performing writes."""
        ...

    def upsert_user(self, profile: UserProfile) -> UserProfile:
        """Create or update a user profile record (first sign-in / write paths)."""
        ...

    def update_user_profile(
        self,
        profile: UserProfile,
        patch: UserProfilePatchRequest,
    ) -> UserProfile:
        """Apply validated PATCH /api/me preference and settings mutations."""
        ...

    def issue_game_session(
        self,
        uid: str,
        request: GameSessionCreateRequest,
    ) -> GameSessionResponse:
        """Allocate a server-issued gameId prior to game completion."""
        ...

    def save_game(self, uid: str, request: GameCreateRequest) -> GameRecord:
        """Persist a completed game and its 5D scorecard."""
        ...

    def get_game(self, game_id: str) -> GameRecord | None:
        """Retrieve a persisted game by ID or return None if missing."""
        ...

    def list_games(self, uid: str) -> list[GameRecord]:
        """List games belonging to a user ordered newest first."""
        ...

    def list_annotated_games(
        self,
        uid: str,
        *,
        limit: int = 10,
        cursor: str | None = None,
        mode: DiaryModeFilter = "all",
        imbalance: str | None = None,
        qualified_only: bool = False,
    ) -> AnnotatedDiaryResponse:
        """List paginated games with completed selfReview ordered newest first (#84)."""
        ...

    def log_feedback_event(
        self,
        uid: str,
        request: FeedbackReactionRequest,
    ) -> FeedbackEvent:
        """Persist an in-move coach feedback reaction event."""
        ...

    def log_pulse(self, uid: str, request: FeedbackPulseRequest) -> PulseRecord:
        """Persist a post-game 5-second difficulty pulse."""
        ...

    def list_admin_feedback(
        self,
        filter_mode: AdminFeedbackFilter = "all",
        *,
        limit: int = 25,
        cursor: str | None = None,
        from_date: str | None = None,
    ) -> AdminFeedbackResponse:
        """Return aggregated feedback KPIs and bounded, cursor-paginated events/pulses."""
        ...

    def get_module_progress(
        self,
        uid: str,
        module_id: str,
    ) -> UserModuleProgress | None:
        """Fetch user_module_progress/{uid}__{moduleId} or return None."""
        ...

    def list_module_progress(
        self,
        uid: str,
        *,
        phase_id: str | None = None,
    ) -> list[UserModuleProgress]:
        """List a user's module progress records, optionally filtered by phaseId."""
        ...

    def upsert_module_progress(
        self,
        progress: UserModuleProgress,
    ) -> UserModuleProgress:
        """Persist or update user_module_progress/{uid}__{moduleId}."""
        ...

    def get_exercise_state(
        self,
        uid: str,
        exercise_id: str,
    ) -> UserExerciseState | None:
        """Fetch user_exercise_states/{uid}__{exerciseId} or return None."""
        ...

    def list_mistake_vault(
        self,
        uid: str,
        *,
        limit: int = 50,
        module_id: str | None = None,
    ) -> list[UserExerciseState]:
        """List active Mistake Vault items (inMistakeVault == True) ordered by nextReviewAt."""
        ...

    def upsert_exercise_state(
        self,
        state: UserExerciseState,
    ) -> UserExerciseState:
        """Persist or update user_exercise_states/{uid}__{exerciseId}."""
        ...

    def get_streak_state(self, uid: str) -> UserStreakState | None:
        """Fetch user_streak_states/{uid} or return None if not yet created."""
        ...

    def upsert_streak_state(self, state: UserStreakState) -> UserStreakState:
        """Persist or replace user_streak_states/{uid}."""
        ...

    def get_achievement(
        self,
        uid: str,
        badge_id: str,
    ) -> UserAchievementRecord | None:
        """Fetch user_achievements/{uid}__{badgeId} or return None if untouched."""
        ...

    def list_achievements(self, uid: str) -> list[UserAchievementRecord]:
        """List stored user_achievements records belonging to uid."""
        ...

    def upsert_achievement(
        self,
        record: UserAchievementRecord,
    ) -> UserAchievementRecord:
        """Persist or update user_achievements/{uid}__{badgeId}."""
        ...

    def upsert_achievements(
        self,
        records: Sequence[UserAchievementRecord],
    ) -> list[UserAchievementRecord]:
        """Batch-persist touched or newly unlocked user_achievements records."""
        ...

    def get_woodpecker_cycle(
        self,
        uid: str,
        cycle_number: int,
    ) -> WoodpeckerCycleRecord | None:
        """Fetch woodpecker_cycles/{uid}__c{cycleNumber} or return None."""
        ...

    def list_woodpecker_cycles(self, uid: str) -> list[WoodpeckerCycleRecord]:
        """List a user's Woodpecker cycles ordered by cycleNumber DESC (Index #7)."""
        ...

    def upsert_woodpecker_cycle(
        self,
        cycle: WoodpeckerCycleRecord,
    ) -> WoodpeckerCycleRecord:
        """Persist or replace woodpecker_cycles/{uid}__c{cycleNumber}."""
        ...

    def get_exam_session(
        self,
        uid: str,
        module_id: str,
    ) -> UserExamSession | None:
        """Fetch user_exam_sessions/{uid}__{moduleId} or return None."""
        ...

    def upsert_exam_session(
        self,
        session: UserExamSession,
    ) -> UserExamSession:
        """Persist or replace user_exam_sessions/{uid}__{moduleId}."""
        ...

    def delete_exam_session(
        self,
        uid: str,
        module_id: str,
    ) -> bool:
        """Delete user_exam_sessions/{uid}__{moduleId}; return True if removed."""
        ...
