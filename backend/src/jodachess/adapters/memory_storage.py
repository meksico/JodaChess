"""Thread-safe in-memory storage adapter (STORAGE_PROVIDER=memory)."""

from __future__ import annotations

import threading
import uuid
from collections.abc import Sequence

from jodachess.diagnostics import utc_now_iso
from jodachess.domain.exceptions import ForbiddenError
from jodachess.domain.feedback_analytics import (
    DEFAULT_ADMIN_FEEDBACK_LIMIT,
    apply_counter_delta,
    build_admin_feedback_response,
    decode_admin_cursor,
    is_after_cursor,
    normalize_from_date,
    slice_admin_feedback_page,
    validate_admin_limit,
)
from jodachess.domain.game_diary import (
    DEFAULT_DIARY_LIMIT,
    build_annotated_diary_response,
)
from jodachess.domain.models import (
    AdminFeedbackCounters,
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
    format_exam_session_doc_id,
)
from jodachess.domain.woodpecker_engine import format_woodpecker_doc_id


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
        self._admin_counters: AdminFeedbackCounters = AdminFeedbackCounters()
        self._module_progress: dict[str, UserModuleProgress] = {}
        self._exercise_states: dict[str, UserExerciseState] = {}
        self._streak_states: dict[str, UserStreakState] = {}
        self._achievements: dict[str, UserAchievementRecord] = {}
        self._woodpecker_cycles: dict[str, WoodpeckerCycleRecord] = {}
        self._exam_sessions: dict[str, UserExamSession] = {}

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
            is_new_game = existing_game is None
            self._games[record.game_id] = record
            if record.game_id in self._game_order:
                self._game_order.remove(record.game_id)
            self._game_order.append(record.game_id)
            existing_user = self._users.get(uid)
            if existing_user is not None:
                self._users[uid] = existing_user.model_copy(
                    update={"latest_scores_5d": request.scores_5d}
                )
            if is_new_game:
                self._admin_counters = apply_counter_delta(
                    self._admin_counters,
                    updated_at=record.saved_at,
                    total_games_delta=1,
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

    def list_annotated_games(
        self,
        uid: str,
        *,
        limit: int = DEFAULT_DIARY_LIMIT,
        cursor: str | None = None,
        mode: DiaryModeFilter = "all",
        imbalance: str | None = None,
        qualified_only: bool = False,
    ) -> AnnotatedDiaryResponse:
        """Return paginated games with completed selfReview for uid (newest first)."""
        user_games = self.list_games(uid)
        return build_annotated_diary_response(
            user_games,
            limit=limit,
            cursor=cursor,
            mode=mode,
            imbalance=imbalance,
            qualified_only=qualified_only,
        )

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
            self._admin_counters = apply_counter_delta(
                self._admin_counters,
                updated_at=event.created_at,
                total_events_delta=1,
                reaction=event.reaction,
            )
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
            self._admin_counters = apply_counter_delta(
                self._admin_counters,
                updated_at=pulse.created_at,
                total_events_delta=1,
                pulse_rating=pulse.rating,
            )
        return pulse

    def list_admin_feedback(
        self,
        filter_mode: AdminFeedbackFilter = "all",
        *,
        limit: int = DEFAULT_ADMIN_FEEDBACK_LIMIT,
        cursor: str | None = None,
        from_date: str | None = None,
    ) -> AdminFeedbackResponse:
        """Return pre-aggregated KPIs and bounded, cursor-paginated feedback records."""
        resolved_limit = validate_admin_limit(limit)
        resolved_from_date = normalize_from_date(from_date)
        decoded_cursor = decode_admin_cursor(cursor, expected_filter=filter_mode)

        with self._lock:
            users_snapshot = dict(self._users)
            games_by_id = dict(self._games)
            all_games = list(self._games.values())
            all_events = list(self._events)
            all_pulses = list(self._pulses)
            counters_snapshot = self._admin_counters.model_copy(deep=True)

        candidate_events: list[FeedbackEvent] = []
        if filter_mode in {"all", "confusing"}:
            for evt in all_events:
                if filter_mode == "confusing" and evt.reaction != "confusing":
                    continue
                if resolved_from_date is not None and evt.created_at < resolved_from_date:
                    continue
                if decoded_cursor is not None and decoded_cursor.event_pos is not None:
                    if not is_after_cursor(
                        evt.created_at,
                        evt.event_id,
                        decoded_cursor.event_pos,
                    ):
                        continue
                candidate_events.append(evt)
            candidate_events.sort(key=lambda item: item.event_id)
            candidate_events.sort(key=lambda item: item.created_at, reverse=True)

        candidate_pulses: list[PulseRecord] = []
        if filter_mode in {"all", "pulse"}:
            for pls in all_pulses:
                if resolved_from_date is not None and pls.created_at < resolved_from_date:
                    continue
                if decoded_cursor is not None and decoded_cursor.pulse_pos is not None:
                    if not is_after_cursor(
                        pls.created_at,
                        pls.pulse_id,
                        decoded_cursor.pulse_pos,
                    ):
                        continue
                candidate_pulses.append(pls)
            candidate_pulses.sort(key=lambda item: item.pulse_id)
            candidate_pulses.sort(key=lambda item: item.created_at, reverse=True)

        page_events, page_pulses, next_cursor = slice_admin_feedback_page(
            events=candidate_events[: resolved_limit + 1],
            pulses=candidate_pulses[: resolved_limit + 1],
            filter_mode=filter_mode,
            limit=resolved_limit,
            cursor=decoded_cursor,
            has_more_events_hint=len(candidate_events) > resolved_limit + 1,
            has_more_pulses_hint=len(candidate_pulses) > resolved_limit + 1,
        )

        filtered_games = [
            game
            for game in all_games
            if resolved_from_date is None or game.saved_at >= resolved_from_date
        ]
        filtered_games.sort(key=lambda item: item.game_id)
        filtered_games.sort(key=lambda item: item.saved_at, reverse=True)
        page_games: list[GameRecord] = filtered_games[:resolved_limit]
        loaded_game_ids = {game.game_id for game in page_games}

        referenced_game_ids: list[str] = []
        for evt in page_events:
            if evt.game_id and evt.game_id not in loaded_game_ids:
                referenced_game_ids.append(evt.game_id)
                loaded_game_ids.add(evt.game_id)
        for pls in page_pulses:
            if pls.game_id and pls.game_id not in loaded_game_ids:
                referenced_game_ids.append(pls.game_id)
                loaded_game_ids.add(pls.game_id)
        for gid in referenced_game_ids:
            linked = games_by_id.get(gid)
            if linked is not None:
                page_games.append(linked)

        return build_admin_feedback_response(
            users_by_uid=users_snapshot,
            games=page_games,
            events=page_events,
            pulses=page_pulses,
            filter_mode=filter_mode,
            counters=counters_snapshot,
            next_cursor=next_cursor,
            limit=resolved_limit,
            from_date=resolved_from_date,
        )

    def get_module_progress(
        self,
        uid: str,
        module_id: str,
    ) -> UserModuleProgress | None:
        """Fetch user_module_progress/{uid}__{moduleId} from in-memory store."""
        doc_id = f"{uid}__{module_id}"
        with self._lock:
            record = self._module_progress.get(doc_id)
            return record.model_copy(deep=True) if record is not None else None

    def list_module_progress(
        self,
        uid: str,
        *,
        phase_id: str | None = None,
    ) -> list[UserModuleProgress]:
        """List module progress entries for uid (optionally filtered by phaseId)."""
        with self._lock:
            items = [
                item.model_copy(deep=True)
                for item in self._module_progress.values()
                if item.uid == uid and (phase_id is None or item.phase_id == phase_id)
            ]
        items.sort(key=lambda item: item.module_id)
        items.sort(key=lambda item: item.updated_at, reverse=True)
        return items

    def upsert_module_progress(
        self,
        progress: UserModuleProgress,
    ) -> UserModuleProgress:
        """Upsert user_module_progress/{uid}__{moduleId}."""
        doc_id = f"{progress.uid}__{progress.module_id}"
        stored = progress.model_copy(deep=True)
        with self._lock:
            self._module_progress[doc_id] = stored
        return stored.model_copy(deep=True)

    def get_exercise_state(
        self,
        uid: str,
        exercise_id: str,
    ) -> UserExerciseState | None:
        """Fetch user_exercise_states/{uid}__{exerciseId} from in-memory store."""
        doc_id = f"{uid}__{exercise_id}"
        with self._lock:
            record = self._exercise_states.get(doc_id)
            return record.model_copy(deep=True) if record is not None else None

    def list_mistake_vault(
        self,
        uid: str,
        *,
        limit: int = 50,
        module_id: str | None = None,
    ) -> list[UserExerciseState]:
        """List active Mistake Vault items ordered by nextReviewAt ASC."""
        bounded_limit = max(1, min(100, limit))
        with self._lock:
            items = [
                item.model_copy(deep=True)
                for item in self._exercise_states.values()
                if (
                    item.uid == uid
                    and item.in_mistake_vault
                    and (module_id is None or item.module_id == module_id)
                )
            ]
        items.sort(key=lambda item: (item.next_review_at or "", item.exercise_id))
        return items[:bounded_limit]

    def upsert_exercise_state(
        self,
        state: UserExerciseState,
    ) -> UserExerciseState:
        """Upsert user_exercise_states/{uid}__{exerciseId}."""
        doc_id = f"{state.uid}__{state.exercise_id}"
        stored = state.model_copy(deep=True)
        with self._lock:
            self._exercise_states[doc_id] = stored
        return stored.model_copy(deep=True)

    def get_streak_state(self, uid: str) -> UserStreakState | None:
        """Fetch user_streak_states/{uid} from in-memory store."""
        with self._lock:
            record = self._streak_states.get(uid)
            return record.model_copy(deep=True) if record is not None else None

    def upsert_streak_state(self, state: UserStreakState) -> UserStreakState:
        """Store or replace user_streak_states/{uid}."""
        stored = state.model_copy(deep=True)
        with self._lock:
            self._streak_states[state.uid] = stored
        return stored.model_copy(deep=True)

    def get_achievement(
        self,
        uid: str,
        badge_id: str,
    ) -> UserAchievementRecord | None:
        """Fetch user_achievements/{uid}__{badgeId} from in-memory store."""
        doc_id = f"{uid}__{badge_id}"
        with self._lock:
            record = self._achievements.get(doc_id)
            return record.model_copy(deep=True) if record is not None else None

    def list_achievements(self, uid: str) -> list[UserAchievementRecord]:
        """List stored user_achievements records belonging to uid."""
        with self._lock:
            items = [
                item.model_copy(deep=True)
                for item in self._achievements.values()
                if item.uid == uid
            ]
        items.sort(key=lambda item: item.badge_id)
        return items

    def upsert_achievement(
        self,
        record: UserAchievementRecord,
    ) -> UserAchievementRecord:
        """Upsert user_achievements/{uid}__{badgeId}."""
        doc_id = f"{record.uid}__{record.badge_id}"
        stored = record.model_copy(deep=True)
        with self._lock:
            self._achievements[doc_id] = stored
        return stored.model_copy(deep=True)

    def upsert_achievements(
        self,
        records: Sequence[UserAchievementRecord],
    ) -> list[UserAchievementRecord]:
        """Batch-upsert touched or newly unlocked user_achievements records."""
        if not records:
            return []
        saved: list[UserAchievementRecord] = []
        with self._lock:
            for record in records:
                doc_id = f"{record.uid}__{record.badge_id}"
                stored = record.model_copy(deep=True)
                self._achievements[doc_id] = stored
                saved.append(stored.model_copy(deep=True))
        return saved

    def get_woodpecker_cycle(
        self,
        uid: str,
        cycle_number: int,
    ) -> WoodpeckerCycleRecord | None:
        """Fetch woodpecker_cycles/{uid}__c{cycleNumber} from in-memory store."""
        doc_id = format_woodpecker_doc_id(uid, cycle_number)
        with self._lock:
            record = self._woodpecker_cycles.get(doc_id)
            return record.model_copy(deep=True) if record is not None else None

    def list_woodpecker_cycles(self, uid: str) -> list[WoodpeckerCycleRecord]:
        """List Woodpecker cycles for uid ordered by cycleNumber DESC."""
        with self._lock:
            items = [
                item.model_copy(deep=True)
                for item in self._woodpecker_cycles.values()
                if item.uid == uid
            ]
        items.sort(key=lambda item: item.cycle_number, reverse=True)
        return items

    def upsert_woodpecker_cycle(
        self,
        cycle: WoodpeckerCycleRecord,
    ) -> WoodpeckerCycleRecord:
        """Store or replace woodpecker_cycles/{uid}__c{cycleNumber}."""
        doc_id = format_woodpecker_doc_id(cycle.uid, cycle.cycle_number)
        stored = cycle.model_copy(deep=True, update={"id": doc_id})
        with self._lock:
            self._woodpecker_cycles[doc_id] = stored
        return stored.model_copy(deep=True)

    def get_exam_session(
        self,
        uid: str,
        module_id: str,
    ) -> UserExamSession | None:
        """Fetch user_exam_sessions/{uid}__{moduleId} from in-memory store."""
        doc_id = format_exam_session_doc_id(uid, module_id)
        with self._lock:
            record = self._exam_sessions.get(doc_id)
            return record.model_copy(deep=True) if record is not None else None

    def upsert_exam_session(
        self,
        session: UserExamSession,
    ) -> UserExamSession:
        """Store or replace user_exam_sessions/{uid}__{moduleId}."""
        doc_id = format_exam_session_doc_id(session.uid, session.module_id)
        stored = session.model_copy(deep=True, update={"id": doc_id})
        with self._lock:
            self._exam_sessions[doc_id] = stored
        return stored.model_copy(deep=True)

    def delete_exam_session(
        self,
        uid: str,
        module_id: str,
    ) -> bool:
        """Delete user_exam_sessions/{uid}__{moduleId}; return True if removed."""
        doc_id = format_exam_session_doc_id(uid, module_id)
        with self._lock:
            return self._exam_sessions.pop(doc_id, None) is not None
