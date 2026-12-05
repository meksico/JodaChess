"""Thread-safe in-memory storage adapter (STORAGE_PROVIDER=memory)."""

from __future__ import annotations

import threading
import uuid

from jodachess.diagnostics import utc_now_iso
from jodachess.domain.exceptions import ForbiddenError
from jodachess.domain.feedback_analytics import build_admin_feedback_response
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

    def get_user(self, uid: str) -> UserProfile | None:
        """Fetch an existing user profile by uid without mutating state."""
        with self._lock:
            return self._users.get(uid)

    def _merge_profile(
        self,
        existing: UserProfile | None,
        incoming: UserProfile,
    ) -> UserProfile:
        """Preserve stored user preferences/settings while refreshing auth identity."""
        if existing is None:
            return incoming
        return incoming.model_copy(
            update={
                "preferred_lang": existing.preferred_lang,
                "preferred_persona": existing.preferred_persona,
                "active_phase_id": existing.active_phase_id,
                "active_module_id": existing.active_module_id,
                "latest_scores_5d": existing.latest_scores_5d,
                "settings": existing.settings,
            }
        )

    def upsert_user(self, profile: UserProfile) -> UserProfile:
        """Store or update the user profile keyed by uid."""
        with self._lock:
            merged = self._merge_profile(self._users.get(profile.uid), profile)
            self._users[profile.uid] = merged
            return merged

    def update_user_profile(
        self,
        profile: UserProfile,
        patch: UserProfilePatchRequest,
    ) -> UserProfile:
        """Apply validated PATCH /api/me preference and settings updates."""
        with self._lock:
            base = self._merge_profile(self._users.get(profile.uid), profile)
            updated = patch.apply_to(base)
            self._users[profile.uid] = updated
            return updated

    def issue_game_session(
        self,
        uid: str,
        request: GameSessionCreateRequest,
    ) -> GameSessionResponse:
        """Allocate a server-issued gameId prior to game completion."""
        return GameSessionResponse(
            game_id=f"game-{uuid.uuid4().hex[:12]}",
            uid=uid,
            mode=request.mode,
            module_id=request.module_id,
            etude_id=request.etude_id,
            level=request.level,
            time_control=request.time_control,
            issued_at=utc_now_iso(),
        )

    def save_game(self, uid: str, request: GameCreateRequest) -> GameRecord:
        """Persist a completed game and update the player's latest 5D scores."""
        game_id = request.game_id or f"game-{uuid.uuid4().hex[:12]}"
        record = GameRecord(
            game_id=game_id,
            uid=uid,
            mode=request.mode,
            module_id=request.module_id,
            etude_id=request.etude_id,
            level=request.level,
            time_control=request.time_control,
            result=request.result,
            moves_count=request.moves_count,
            resigned_at_move=request.resigned_at_move,
            min_clock_remaining_sec=request.min_clock_remaining_sec,
            void_disconnect=request.void_disconnect,
            pgn=request.pgn,
            scores_5d=request.scores_5d,
            self_review=request.self_review,
            highlight_move=request.highlight_move,
            turning_point=request.turning_point,
            saved_at=utc_now_iso(),
        )
        with self._lock:
            existing_game = self._games.get(game_id)
            if existing_game is not None and existing_game.uid != uid:
                raise ForbiddenError(
                    f"Game session '{game_id}' belongs to another user."
                )
            self._games[record.game_id] = record
            if record.game_id in self._game_order:
                self._game_order.remove(record.game_id)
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
        with self._lock:
            user_profile = self._users.get(uid)
            event = FeedbackEvent(
                event_id=f"evt-{uuid.uuid4().hex[:12]}",
                uid=uid,
                user_email=user_profile.email if user_profile is not None else None,
                game_id=request.game_id,
                fen=request.fen,
                move_san=request.move_san,
                persona=request.persona,
                lang=request.lang,
                coach_text=request.coach_text,
                reaction=request.reaction,
                created_at=utc_now_iso(),
            )
            self._events.append(event)
        return event

    def log_pulse(self, uid: str, request: FeedbackPulseRequest) -> PulseRecord:
        """Store a post-game 5-second pulse rating."""
        with self._lock:
            user_profile = self._users.get(uid)
            pulse = PulseRecord(
                pulse_id=f"pls-{uuid.uuid4().hex[:12]}",
                uid=uid,
                user_email=user_profile.email if user_profile is not None else None,
                game_id=request.game_id,
                rating=request.rating,
                note=request.note.strip(),
                created_at=utc_now_iso(),
            )
            self._pulses.append(pulse)
        return pulse

    def list_admin_feedback(
        self,
        filter_mode: AdminFeedbackFilter = "all",
    ) -> AdminFeedbackResponse:
        """Aggregate feedback KPIs, distributions, transcripts, and filtered events."""
        with self._lock:
            users_snapshot = dict(self._users)
            all_games = [self._games[gid] for gid in reversed(self._game_order)]
            all_events = list(reversed(self._events))
            all_pulses = list(reversed(self._pulses))

        return build_admin_feedback_response(
            users_by_uid=users_snapshot,
            games=all_games,
            events=all_events,
            pulses=all_pulses,
            filter_mode=filter_mode,
        )
