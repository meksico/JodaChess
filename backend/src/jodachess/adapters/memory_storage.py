"""Thread-safe in-memory storage adapter (STORAGE_PROVIDER=memory)."""

from __future__ import annotations

import threading
import uuid

from jodachess.diagnostics import utc_now_iso
from jodachess.domain.models import (
    AdminFeedbackFilter,
    AdminFeedbackKpis,
    AdminFeedbackResponse,
    FeedbackEvent,
    FeedbackPulseRequest,
    FeedbackReactionRequest,
    GameCreateRequest,
    GameRecord,
    PulseRecord,
    UserProfile,
)


class InMemoryStorageAdapter:
    """Offline StoragePort implementation backed by in-memory collections."""

    def __init__(self) -> None:
        """Initialize thread-safe in-memory stores for users, games, and feedback."""
        self._lock = threading.Lock()
        self._users: dict[str, UserProfile] = {}
        self._games: dict[str, GameRecord] = {}
        self._game_order: list[str] = []
        self._events: list[FeedbackEvent] = []
        self._pulses: list[PulseRecord] = []

    def upsert_user(self, profile: UserProfile) -> UserProfile:
        """Store or update the user profile keyed by uid."""
        with self._lock:
            existing = self._users.get(profile.uid)
            if existing is not None:
                merged = profile.model_copy(
                    update={
                        "preferred_lang": existing.preferred_lang,
                        "preferred_persona": existing.preferred_persona,
                        "latest_scores_5d": existing.latest_scores_5d,
                    }
                )
            else:
                merged = profile
            self._users[profile.uid] = merged
            return merged

    def save_game(self, uid: str, request: GameCreateRequest) -> GameRecord:
        """Persist a completed game and update the player's latest 5D scores."""
        record = GameRecord(
            game_id=f"game-{uuid.uuid4().hex[:12]}",
            uid=uid,
            mode=request.mode,
            etude_id=request.etude_id,
            level=request.level,
            pgn=request.pgn,
            scores_5d=request.scores_5d,
            highlight_move=request.highlight_move,
            turning_point=request.turning_point,
            saved_at=utc_now_iso(),
        )
        with self._lock:
            self._games[record.game_id] = record
            self._game_order.append(record.game_id)
            existing_user = self._users.get(uid)
            if existing_user is not None:
                self._users[uid] = existing_user.model_copy(
                    update={"latest_scores_5d": request.scores_5d}
                )
        return record

    def get_game(self, game_id: str) -> GameRecord | None:
        """Return a persisted game by game_id or None if absent."""
        with self._lock:
            return self._games.get(game_id)

    def list_games(self, uid: str) -> list[GameRecord]:
        """List games created by uid ordered newest first."""
        with self._lock:
            results = [
                self._games[gid]
                for gid in reversed(self._game_order)
                if self._games[gid].uid == uid
            ]
        return results

    def log_feedback_event(
        self,
        uid: str,
        request: FeedbackReactionRequest,
    ) -> FeedbackEvent:
        """Store an in-move coach feedback reaction event."""
        event = FeedbackEvent(
            event_id=f"evt-{uuid.uuid4().hex[:12]}",
            uid=uid,
            game_id=request.game_id,
            fen=request.fen,
            move_san=request.move_san,
            persona=request.persona,
            lang=request.lang,
            coach_text=request.coach_text,
            reaction=request.reaction,
            created_at=utc_now_iso(),
        )
        with self._lock:
            self._events.append(event)
        return event

    def log_pulse(self, uid: str, request: FeedbackPulseRequest) -> PulseRecord:
        """Store a post-game 5-second pulse rating."""
        pulse = PulseRecord(
            pulse_id=f"pls-{uuid.uuid4().hex[:12]}",
            uid=uid,
            game_id=request.game_id,
            rating=request.rating,
            note=request.note.strip(),
            created_at=utc_now_iso(),
        )
        with self._lock:
            self._pulses.append(pulse)
        return pulse

    def list_admin_feedback(
        self,
        filter_mode: AdminFeedbackFilter = "all",
    ) -> AdminFeedbackResponse:
        """Aggregate feedback KPIs and filter events/pulses for admin review."""
        with self._lock:
            all_events = list(reversed(self._events))
            all_pulses = list(reversed(self._pulses))

        total_reactions = len(all_events)
        helpful_count = sum(1 for evt in all_events if evt.reaction == "helpful")
        confusing_count = sum(1 for evt in all_events if evt.reaction == "confusing")
        just_right_count = sum(1 for pls in all_pulses if pls.rating == "just_right")
        helpful_rate = (
            round(helpful_count / total_reactions, 4) if total_reactions > 0 else 0.0
        )

        kpis = AdminFeedbackKpis(
            total_events=total_reactions + len(all_pulses),
            helpful_rate=helpful_rate,
            just_right_count=just_right_count,
            confusing_count=confusing_count,
        )

        if filter_mode == "confusing":
            filtered_events = [evt for evt in all_events if evt.reaction == "confusing"]
            filtered_pulses: list[PulseRecord] = []
        elif filter_mode == "pulse":
            filtered_events = []
            filtered_pulses = all_pulses
        else:
            filtered_events = all_events
            filtered_pulses = all_pulses

        return AdminFeedbackResponse(
            kpis=kpis,
            events=filtered_events,
            pulses=filtered_pulses,
        )
