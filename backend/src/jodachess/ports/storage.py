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
    PulseRecord,
    UserProfile,
)


class StoragePort(Protocol):
    """Port abstracting user profiles, games, reactions, and pulses persistence."""

    def upsert_user(self, profile: UserProfile) -> UserProfile:
        """Create or update a user profile record."""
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
    ) -> AdminFeedbackResponse:
        """Return aggregated feedback KPIs and filtered events/pulses."""
        ...
