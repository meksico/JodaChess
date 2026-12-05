"""Persistence port contract."""

from __future__ import annotations

from typing import Protocol

from jodachess.domain.models import (
    AdminFeedbackFilter,
    AdminFeedbackResponse,
    FeedbackEvent,
    FeedbackPulseRequest,
    FeedbackReactionRequest,
    GameCreateRequest,
    GameRecord,
    GameSessionCreateRequest,
    GameSessionResponse,
    PulseRecord,
    UserProfile,
    UserProfilePatchRequest,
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
