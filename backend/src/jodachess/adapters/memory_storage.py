"""Thread-safe in-memory storage adapter (STORAGE_PROVIDER=memory)."""

from __future__ import annotations

import threading
import uuid

from jodachess.diagnostics import utc_now_iso
from jodachess.domain.models import (
    AdminFeedbackFilter,
    AdminFeedbackKpis,
    AdminFeedbackResponse,
    AdminGameTranscript,
    FeedbackEvent,
    FeedbackPulseRequest,
    FeedbackReactionRequest,
    GameCreateRequest,
    GameRecord,
    PulseDistribution,
    PulseRecord,
    ReactionCounts,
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

        enriched_events: list[FeedbackEvent] = []
        for evt in all_events:
            if evt.user_email is None and evt.uid in users_snapshot:
                enriched_events.append(
                    evt.model_copy(update={"user_email": users_snapshot[evt.uid].email})
                )
            else:
                enriched_events.append(evt)

        enriched_pulses: list[PulseRecord] = []
        for pls in all_pulses:
            if pls.user_email is None and pls.uid in users_snapshot:
                enriched_pulses.append(
                    pls.model_copy(update={"user_email": users_snapshot[pls.uid].email})
                )
            else:
                enriched_pulses.append(pls)

        reaction_counts = ReactionCounts(
            helpful=sum(1 for evt in enriched_events if evt.reaction == "helpful"),
            simpler=sum(1 for evt in enriched_events if evt.reaction == "simpler"),
            arrows=sum(1 for evt in enriched_events if evt.reaction == "arrows"),
            harder=sum(1 for evt in enriched_events if evt.reaction == "harder"),
            confusing=sum(1 for evt in enriched_events if evt.reaction == "confusing"),
        )
        pulse_distribution = PulseDistribution(
            too_easy=sum(1 for pls in enriched_pulses if pls.rating == "too_easy"),
            just_right=sum(1 for pls in enriched_pulses if pls.rating == "just_right"),
            brain_fried=sum(1 for pls in enriched_pulses if pls.rating == "brain_fried"),
        )

        total_reactions = len(enriched_events)
        helpful_rate = (
            round(reaction_counts.helpful / total_reactions, 4)
            if total_reactions > 0
            else 0.0
        )

        events_by_game: dict[str, list[FeedbackEvent]] = {}
        for evt in enriched_events:
            events_by_game.setdefault(evt.game_id, []).append(evt)

        latest_pulse_by_game: dict[str, PulseRecord] = {}
        for pls in enriched_pulses:
            if pls.game_id not in latest_pulse_by_game:
                latest_pulse_by_game[pls.game_id] = pls

        game_transcripts: list[AdminGameTranscript] = []
        for game in all_games:
            game_events = events_by_game.get(game.game_id, [])
            game_pulse = latest_pulse_by_game.get(game.game_id)
            user_profile = users_snapshot.get(game.uid)
            game_transcripts.append(
                AdminGameTranscript(
                    game_id=game.game_id,
                    uid=game.uid,
                    user_email=user_profile.email if user_profile is not None else None,
                    mode=game.mode,
                    etude_id=game.etude_id,
                    level=game.level,
                    pgn=game.pgn,
                    scores_5d=game.scores_5d,
                    highlight_move=game.highlight_move,
                    turning_point=game.turning_point,
                    saved_at=game.saved_at,
                    reaction_count=len(game_events),
                    confusing_count=sum(
                        1 for evt in game_events if evt.reaction == "confusing"
                    ),
                    pulse_rating=game_pulse.rating if game_pulse is not None else None,
                    pulse_note=game_pulse.note if game_pulse is not None else "",
                )
            )

        kpis = AdminFeedbackKpis(
            total_events=total_reactions + len(enriched_pulses),
            helpful_rate=helpful_rate,
            just_right_count=pulse_distribution.just_right,
            confusing_count=reaction_counts.confusing,
            total_games=len(game_transcripts),
        )

        if filter_mode == "confusing":
            filtered_events = [
                evt for evt in enriched_events if evt.reaction == "confusing"
            ]
            filtered_pulses: list[PulseRecord] = []
        elif filter_mode == "pulse":
            filtered_events = []
            filtered_pulses = enriched_pulses
        else:
            filtered_events = enriched_events
            filtered_pulses = enriched_pulses

        return AdminFeedbackResponse(
            kpis=kpis,
            reaction_counts=reaction_counts,
            pulse_distribution=pulse_distribution,
            events=filtered_events,
            pulses=filtered_pulses,
            games=game_transcripts,
        )
