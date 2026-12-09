"""Cloud Firestore Native Mode persistence adapter (STORAGE_PROVIDER=firestore)."""

from __future__ import annotations

import uuid
from collections.abc import Iterable, Mapping, Sequence
from dataclasses import dataclass
from datetime import datetime, timezone
from typing import Protocol

from pydantic import ValidationError

from jodachess.diagnostics import utc_now_iso
from jodachess.domain.exceptions import AdapterConfigurationError, ForbiddenError
from jodachess.domain.feedback_analytics import (
    DEFAULT_ADMIN_FEEDBACK_LIMIT,
    PULSE_RATING_TO_COUNTER_KEY,
    CursorPosition,
    build_admin_feedback_response,
    compute_admin_feedback_counters,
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
    DEFAULT_ACTIVE_MODULE_ID,
    DEFAULT_ACTIVE_PHASE_ID,
    AdminFeedbackCounters,
    AdminFeedbackFilter,
    AdminFeedbackResponse,
    AnnotatedDiaryResponse,
    DiaryModeFilter,
    FeedbackEvent,
    FeedbackPulseRequest,
    FeedbackReaction,
    FeedbackReactionRequest,
    GameCreateRequest,
    GameRecord,
    GameSessionCreateRequest,
    GameSessionResponse,
    PulseDistribution,
    PulseRating,
    PulseRecord,
    ReactionCounts,
    Scores5D,
    UserAchievementRecord,
    UserExamSession,
    UserExerciseState,
    UserModuleProgress,
    UserProfile,
    UserProfilePatchRequest,
    UserSettings,
    UserStreakState,
    WoodpeckerCycleRecord,
    format_exam_session_doc_id,
)
from jodachess.domain.woodpecker_engine import (
    format_woodpecker_doc_id,
    get_target_window_hours,
)

USERS_COLLECTION: str = "users"
GAMES_COLLECTION: str = "games"
FEEDBACK_EVENTS_COLLECTION: str = "feedback_events"
PULSES_COLLECTION: str = "pulses"
USER_MODULE_PROGRESS_COLLECTION: str = "user_module_progress"
USER_EXERCISE_STATES_COLLECTION: str = "user_exercise_states"
USER_STREAK_STATES_COLLECTION: str = "user_streak_states"
USER_ACHIEVEMENTS_COLLECTION: str = "user_achievements"
WOODPECKER_CYCLES_COLLECTION: str = "woodpecker_cycles"
USER_EXAM_SESSIONS_COLLECTION: str = "user_exam_sessions"
SYSTEM_COUNTERS_COLLECTION: str = "system_counters"
ADMIN_FEEDBACK_COUNTER_DOC_ID: str = "admin_feedback"
_ORDER_DESCENDING: str = "DESCENDING"
_ORDER_ASCENDING: str = "ASCENDING"


@dataclass(frozen=True)
class _FallbackIncrement:
    """Fallback numeric increment marker when google-cloud-firestore is absent."""

    value: int


def _make_firestore_increment(delta: int) -> object:
    """Construct a Firestore Increment transform (or offline fallback)."""
    try:
        from google.cloud import firestore

        return firestore.Increment(delta)
    except ImportError:
        return _FallbackIncrement(delta)


def _apply_where(
    query: object,
    field_path: str,
    op_string: str,
    value: object,
) -> object:
    """Apply a Firestore FieldFilter (with fallback for positional-arg doubles)."""
    where_fn = getattr(query, "where", None)
    if not callable(where_fn):
        return query
    try:
        from google.cloud.firestore_v1.base_query import FieldFilter

        return where_fn(filter=FieldFilter(field_path, op_string, value))
    except (TypeError, ImportError):
        return where_fn(field_path, op_string, value)


def _apply_order_by(query: object, field_path: str, direction: str) -> object:
    """Apply an order_by clause on a Firestore query when supported."""
    order_fn = getattr(query, "order_by", None)
    if not callable(order_fn):
        return query
    try:
        from google.cloud import firestore

        resolved_dir = (
            firestore.Query.DESCENDING
            if direction == _ORDER_DESCENDING
            else firestore.Query.ASCENDING
        )
    except ImportError:
        resolved_dir = direction
    return order_fn(field_path, direction=resolved_dir)


class FirestoreSnapshotProtocol(Protocol):
    """Minimal subset of google.cloud.firestore.DocumentSnapshot used by JodaChess."""

    @property
    def id(self) -> str:
        """Return the Firestore document identifier."""
        ...

    @property
    def exists(self) -> bool:
        """Return True when the Firestore document exists."""
        ...

    def to_dict(self) -> dict[str, object] | None:
        """Deserialize document fields into a Python dictionary."""
        ...


class FirestoreDocumentProtocol(Protocol):
    """Minimal subset of google.cloud.firestore.DocumentReference."""

    def get(self) -> FirestoreSnapshotProtocol:
        """Fetch the current snapshot for this document."""
        ...

    def set(
        self,
        document_data: Mapping[str, object],
        merge: bool = False,
    ) -> object:
        """Write or merge document fields."""
        ...

    def delete(self) -> object:
        """Delete this Firestore document."""
        ...


class FirestoreQueryProtocol(Protocol):
    """Minimal subset of google.cloud.firestore.Query."""

    def stream(self) -> Iterable[FirestoreSnapshotProtocol]:
        """Yield matching document snapshots."""
        ...


class FirestoreCollectionProtocol(Protocol):
    """Minimal subset of google.cloud.firestore.CollectionReference."""

    def document(self, document_id: str) -> FirestoreDocumentProtocol:
        """Return a reference to a child document by ID."""
        ...

    def stream(self) -> Iterable[FirestoreSnapshotProtocol]:
        """Yield all document snapshots in this collection."""
        ...


class FirestoreClientProtocol(Protocol):
    """Minimal subset of google.cloud.firestore.Client."""

    def collection(self, collection_name: str) -> FirestoreCollectionProtocol:
        """Return a collection reference by top-level collection name."""
        ...


def _normalize_timestamp(value: object, fallback: str = "") -> str:
    """Convert Firestore Timestamp/datetime or string into UTC ISO-8601 format."""
    if isinstance(value, str) and value.strip():
        return value.strip()
    if isinstance(value, datetime):
        utc_dt = (
            value.astimezone(timezone.utc)
            if value.tzinfo is not None
            else value.replace(tzinfo=timezone.utc)
        )
        if utc_dt.microsecond > 0:
            return utc_dt.strftime("%Y-%m-%dT%H:%M:%S.%fZ")
        return utc_dt.strftime("%Y-%m-%dT%H:%M:%SZ")
    return fallback


def _query_collection_by_uid(
    collection: FirestoreCollectionProtocol,
    uid: str,
) -> Iterable[FirestoreSnapshotProtocol]:
    """Query a Firestore collection by uid without requiring composite indexes."""
    where_fn = getattr(collection, "where", None)
    if callable(where_fn):
        try:
            from google.cloud.firestore_v1.base_query import FieldFilter

            return where_fn(filter=FieldFilter("uid", "==", uid)).stream()
        except TypeError:
            return where_fn("uid", "==", uid).stream()
        except ImportError:
            return where_fn("uid", "==", uid).stream()
    return collection.stream()


def build_firestore_client(
    *,
    project_id: str,
    database: str = "(default)",
) -> FirestoreClientProtocol:
    """Create a production google-cloud-firestore Native Mode client."""
    clean_project = project_id.strip()
    if not clean_project:
        raise AdapterConfigurationError(
            "FIREBASE_PROJECT_ID or GOOGLE_CLOUD_PROJECT is required "
            "when STORAGE_PROVIDER='firestore'."
        )
    try:
        from google.cloud import firestore
    except ImportError as exc:
        raise AdapterConfigurationError(
            "Package 'google-cloud-firestore' is required for STORAGE_PROVIDER='firestore'."
        ) from exc

    clean_db = database.strip() or "(default)"
    try:
        client: FirestoreClientProtocol = firestore.Client(
            project=clean_project,
            database=clean_db,
        )
        return client
    except Exception as exc:
        raise AdapterConfigurationError(
            f"Failed to initialize Cloud Firestore client for '{clean_project}' "
            f"(database='{clean_db}'): {exc}"
        ) from exc


class FirestoreStorageAdapter:
    """Production StoragePort backed by Cloud Firestore Native Mode collections."""

    def __init__(
        self,
        *,
        project_id: str = "",
        database: str = "(default)",
        client: FirestoreClientProtocol | None = None,
    ) -> None:
        """Initialize FirestoreStorageAdapter with an explicit or production client."""
        self._client: FirestoreClientProtocol = (
            client
            if client is not None
            else build_firestore_client(project_id=project_id, database=database)
        )

    def _deserialize_settings(self, raw_settings: object) -> UserSettings:
        """Deserialize users/{uid}.settings with safe v0.1.15 fallback defaults."""
        if not isinstance(raw_settings, Mapping):
            return UserSettings()
        try:
            return UserSettings.model_validate(raw_settings)
        except ValidationError:
            return UserSettings()

    def _deserialize_user(
        self,
        doc_id: str,
        raw: Mapping[str, object],
        *,
        is_admin: bool | None = None,
    ) -> UserProfile | None:
        """Parse a Firestore users/{uid} document with v0.1.15 defaults."""
        raw_email = raw.get("email")
        if not isinstance(raw_email, str) or not raw_email.strip():
            return None
        raw_name = raw.get("displayName")
        display_name = (
            raw_name.strip()
            if isinstance(raw_name, str) and raw_name.strip()
            else raw_email.split("@", 1)[0]
        )
        raw_lang = raw.get("preferredLang")
        preferred_lang = raw_lang if raw_lang in {"en", "uk"} else "en"
        raw_persona = raw.get("preferredPersona")
        preferred_persona = raw_persona if raw_persona in {"academy", "hustler"} else "academy"

        raw_phase = raw.get("activePhaseId")
        active_phase_id = (
            raw_phase.strip()
            if isinstance(raw_phase, str) and raw_phase.strip()
            else DEFAULT_ACTIVE_PHASE_ID
        )
        raw_module = raw.get("activeModuleId")
        active_module_id = (
            raw_module.strip()
            if isinstance(raw_module, str) and raw_module.strip()
            else DEFAULT_ACTIVE_MODULE_ID
        )

        latest_scores_raw = raw.get("latestScores5d")
        latest_scores = (
            Scores5D.model_validate(latest_scores_raw)
            if isinstance(latest_scores_raw, Mapping)
            else None
        )
        resolved_is_admin = (
            is_admin
            if is_admin is not None
            else str(raw.get("role") or "").strip().lower() == "admin"
        )
        settings = self._deserialize_settings(raw.get("settings"))
        return UserProfile(
            uid=str(raw.get("uid") or doc_id),
            email=raw_email.strip().lower(),
            display_name=display_name,
            is_admin=resolved_is_admin,
            role="admin" if resolved_is_admin else "user",
            preferred_lang=preferred_lang,  # type: ignore[arg-type]
            preferred_persona=preferred_persona,  # type: ignore[arg-type]
            active_phase_id=active_phase_id,
            active_module_id=active_module_id,
            latest_scores_5d=latest_scores,
            settings=settings,
        )

    def _deserialize_game(
        self,
        doc_id: str,
        raw: Mapping[str, object],
    ) -> GameRecord:
        """Parse a Firestore games/{gameId} document with v0.1.15 defaults."""
        saved_at = _normalize_timestamp(
            raw.get("createdAt") or raw.get("savedAt"),
            fallback="",
        )
        raw_moves = raw.get("movesCount")
        moves_count = (
            raw_moves
            if isinstance(raw_moves, int) and not isinstance(raw_moves, bool)
            else 0
        )
        raw_self_review = raw.get("selfReview")
        payload: dict[str, object] = {
            "gameId": str(raw.get("gameId") or doc_id),
            "uid": str(raw.get("uid") or ""),
            "mode": raw.get("mode", "sparring"),
            "moduleId": raw.get("moduleId"),
            "etudeId": raw.get("etudeId"),
            "level": raw.get("level", 1),
            "timeControl": raw.get("timeControl"),
            "result": raw.get("result"),
            "movesCount": moves_count,
            "resignedAtMove": raw.get("resignedAtMove"),
            "minClockRemainingSec": raw.get("minClockRemainingSec"),
            "voidDisconnect": bool(raw.get("voidDisconnect", False)),
            "pgn": str(raw.get("pgn") or ""),
            "scores5d": raw.get("scores5d"),
            "selfReview": (
                raw_self_review if isinstance(raw_self_review, Mapping) else None
            ),
            "highlightMove": str(raw.get("highlightMove") or ""),
            "turningPoint": str(raw.get("turningPoint") or ""),
            "savedAt": saved_at,
        }
        return GameRecord.model_validate(payload)

    def _deserialize_event(
        self,
        doc_id: str,
        raw: Mapping[str, object],
    ) -> FeedbackEvent:
        """Parse a Firestore feedback_events/{eventId} document."""
        payload: dict[str, object] = {
            "eventId": str(raw.get("eventId") or doc_id),
            "uid": str(raw.get("uid") or ""),
            "userEmail": raw.get("userEmail"),
            "gameId": str(raw.get("gameId") or ""),
            "fen": str(raw.get("fen") or ""),
            "moveSan": str(raw.get("moveSan") or ""),
            "persona": raw.get("persona", "academy"),
            "lang": raw.get("lang", "en"),
            "coachText": str(raw.get("coachText") or ""),
            "reaction": raw.get("reaction", "helpful"),
            "createdAt": _normalize_timestamp(raw.get("createdAt"), fallback=""),
        }
        return FeedbackEvent.model_validate(payload)

    def _deserialize_pulse(
        self,
        doc_id: str,
        raw: Mapping[str, object],
    ) -> PulseRecord:
        """Parse a Firestore pulses/{pulseId} document."""
        payload: dict[str, object] = {
            "pulseId": str(raw.get("pulseId") or doc_id),
            "uid": str(raw.get("uid") or ""),
            "userEmail": raw.get("userEmail"),
            "gameId": str(raw.get("gameId") or ""),
            "rating": raw.get("rating", "just_right"),
            "note": str(raw.get("note") or ""),
            "createdAt": _normalize_timestamp(raw.get("createdAt"), fallback=""),
        }
        return PulseRecord.model_validate(payload)

    def _lookup_user_email(self, uid: str) -> str | None:
        """Fetch stored email for uid from users/{uid} when available."""
        snapshot = self._client.collection(USERS_COLLECTION).document(uid).get()
        if not snapshot.exists:
            return None
        data = snapshot.to_dict()
        if not isinstance(data, Mapping):
            return None
        email = data.get("email")
        return email.strip().lower() if isinstance(email, str) and email.strip() else None

    def _serialize_user_doc(
        self,
        profile: UserProfile,
        *,
        created_at: str,
        last_seen_at: str,
    ) -> dict[str, object]:
        """Serialize a UserProfile into its canonical Firestore users/{uid} payload."""
        return {
            "uid": profile.uid,
            "email": profile.email,
            "displayName": profile.display_name,
            "role": profile.role,
            "preferredLang": profile.preferred_lang,
            "preferredPersona": profile.preferred_persona,
            "activePhaseId": profile.active_phase_id,
            "activeModuleId": profile.active_module_id,
            "latestScores5d": (
                profile.latest_scores_5d.model_dump(by_alias=True)
                if profile.latest_scores_5d is not None
                else None
            ),
            "settings": profile.settings.model_dump(by_alias=True),
            "createdAt": created_at,
            "lastSeenAt": last_seen_at,
        }

    def get_user(self, uid: str) -> UserProfile | None:
        """Fetch users/{uid} without performing any Firestore write."""
        snapshot = self._client.collection(USERS_COLLECTION).document(uid).get()
        if not snapshot.exists:
            return None
        data = snapshot.to_dict()
        if not isinstance(data, Mapping):
            return None
        return self._deserialize_user(snapshot.id, data)

    def _merge_existing_user(
        self,
        profile: UserProfile,
        existing_data: Mapping[str, object] | None,
        now: str,
    ) -> tuple[UserProfile, str]:
        """Merge stored user preferences/settings with live auth identity."""
        if isinstance(existing_data, Mapping):
            existing = self._deserialize_user(
                profile.uid,
                existing_data,
                is_admin=profile.is_admin,
            )
            created_at = _normalize_timestamp(existing_data.get("createdAt"), fallback=now)
        else:
            existing = None
            created_at = now

        if existing is not None:
            merged = profile.model_copy(
                update={
                    "preferred_lang": existing.preferred_lang,
                    "preferred_persona": existing.preferred_persona,
                    "active_phase_id": existing.active_phase_id,
                    "active_module_id": existing.active_module_id,
                    "latest_scores_5d": existing.latest_scores_5d,
                    "settings": existing.settings,
                }
            )
        else:
            merged = profile
        return merged, created_at

    def upsert_user(self, profile: UserProfile) -> UserProfile:
        """Create or update users/{uid} while preserving saved preferences and scores."""
        now = utc_now_iso()
        doc_ref = self._client.collection(USERS_COLLECTION).document(profile.uid)
        snapshot = doc_ref.get()
        existing_data = snapshot.to_dict() if snapshot.exists else None
        merged, created_at = self._merge_existing_user(profile, existing_data, now)
        doc_payload = self._serialize_user_doc(
            merged,
            created_at=created_at,
            last_seen_at=now,
        )
        doc_ref.set(doc_payload, merge=True)
        return merged

    def update_user_profile(
        self,
        profile: UserProfile,
        patch: UserProfilePatchRequest,
    ) -> UserProfile:
        """Apply validated PATCH /api/me mutations to users/{uid}."""
        now = utc_now_iso()
        doc_ref = self._client.collection(USERS_COLLECTION).document(profile.uid)
        snapshot = doc_ref.get()
        existing_data = snapshot.to_dict() if snapshot.exists else None
        base, created_at = self._merge_existing_user(profile, existing_data, now)
        updated = patch.apply_to(base)
        doc_payload = self._serialize_user_doc(
            updated,
            created_at=created_at,
            last_seen_at=now,
        )
        doc_ref.set(doc_payload, merge=True)
        return updated

    def issue_game_session(
        self,
        uid: str,
        request: GameSessionCreateRequest,
    ) -> GameSessionResponse:
        """Allocate a server-issued gameId with zero Firestore writes."""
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

    def _increment_admin_counters(
        self,
        *,
        now: str,
        total_events_delta: int = 0,
        reaction: FeedbackReaction | None = None,
        pulse_rating: PulseRating | None = None,
        total_games_delta: int = 0,
    ) -> None:
        """Atomically increment system_counters/admin_feedback fields via Firestore Increment."""
        payload: dict[str, object] = {"updatedAt": now}
        if total_events_delta:
            payload["totalEvents"] = _make_firestore_increment(total_events_delta)
        if reaction is not None:
            payload["reactionCounts"] = {reaction: _make_firestore_increment(1)}
        if pulse_rating is not None:
            pulse_key = PULSE_RATING_TO_COUNTER_KEY[pulse_rating]
            payload["pulseDistribution"] = {pulse_key: _make_firestore_increment(1)}
        if total_games_delta:
            payload["totalGames"] = _make_firestore_increment(total_games_delta)
        (
            self._client.collection(SYSTEM_COUNTERS_COLLECTION)
            .document(ADMIN_FEEDBACK_COUNTER_DOC_ID)
            .set(payload, merge=True)
        )

    def _deserialize_admin_counters(
        self,
        raw: Mapping[str, object],
    ) -> AdminFeedbackCounters:
        """Parse system_counters/admin_feedback with zero defaults for unset sub-keys."""
        raw_reactions = raw.get("reactionCounts")
        reaction_counts = (
            ReactionCounts.model_validate(raw_reactions)
            if isinstance(raw_reactions, Mapping)
            else ReactionCounts()
        )
        raw_pulses = raw.get("pulseDistribution")
        pulse_distribution = (
            PulseDistribution.model_validate(raw_pulses)
            if isinstance(raw_pulses, Mapping)
            else PulseDistribution()
        )
        raw_total_events = raw.get("totalEvents")
        total_events = (
            raw_total_events
            if isinstance(raw_total_events, int) and not isinstance(raw_total_events, bool)
            else 0
        )
        raw_total_games = raw.get("totalGames")
        total_games = (
            raw_total_games
            if isinstance(raw_total_games, int) and not isinstance(raw_total_games, bool)
            else 0
        )
        return AdminFeedbackCounters(
            total_events=max(0, total_events),
            reaction_counts=reaction_counts,
            pulse_distribution=pulse_distribution,
            total_games=max(0, total_games),
            updated_at=_normalize_timestamp(raw.get("updatedAt"), fallback=""),
        )

    def _get_or_backfill_admin_counters(self) -> AdminFeedbackCounters:
        """Read system_counters/admin_feedback (1 read) or lazily backfill if absent."""
        doc_ref = self._client.collection(SYSTEM_COUNTERS_COLLECTION).document(
            ADMIN_FEEDBACK_COUNTER_DOC_ID
        )
        snapshot = doc_ref.get()
        if snapshot.exists:
            data = snapshot.to_dict()
            if isinstance(data, Mapping):
                return self._deserialize_admin_counters(data)

        games_count = sum(
            1
            for snap in self._client.collection(GAMES_COLLECTION).stream()
            if snap.exists and isinstance(snap.to_dict(), Mapping)
        )
        events: list[FeedbackEvent] = []
        for snap in self._client.collection(FEEDBACK_EVENTS_COLLECTION).stream():
            if not snap.exists:
                continue
            data = snap.to_dict()
            if isinstance(data, Mapping):
                events.append(self._deserialize_event(snap.id, data))

        pulses: list[PulseRecord] = []
        for snap in self._client.collection(PULSES_COLLECTION).stream():
            if not snap.exists:
                continue
            data = snap.to_dict()
            if isinstance(data, Mapping):
                pulses.append(self._deserialize_pulse(snap.id, data))

        backfilled = compute_admin_feedback_counters(
            games_count=games_count,
            events=events,
            pulses=pulses,
            updated_at=utc_now_iso(),
        )
        doc_ref.set(backfilled.model_dump(by_alias=True), merge=True)
        return backfilled

    def _query_bounded_snapshots(
        self,
        collection: FirestoreCollectionProtocol,
        *,
        limit_plus_one: int,
        from_date: str | None = None,
        reaction_filter: str | None = None,
        cursor_pos: CursorPosition | None = None,
        order_by_name: bool = True,
    ) -> tuple[list[FirestoreSnapshotProtocol], bool]:
        """Run an indexed bounded Firestore query and return (snapshots, used_indexed_query)."""
        order_fn = getattr(collection, "order_by", None)
        limit_fn = getattr(collection, "limit", None)
        if not callable(order_fn) or not callable(limit_fn):
            return list(collection.stream()), False

        query: object = collection
        if reaction_filter is not None:
            query = _apply_where(query, "reaction", "==", reaction_filter)
        if from_date is not None:
            query = _apply_where(query, "createdAt", ">=", from_date)
        query = _apply_order_by(query, "createdAt", _ORDER_DESCENDING)
        if order_by_name:
            query = _apply_order_by(query, "__name__", _ORDER_ASCENDING)
        if cursor_pos is not None:
            start_after_fn = getattr(query, "start_after", None)
            if callable(start_after_fn):
                cur_ts, cur_id = cursor_pos
                query = start_after_fn([cur_ts, collection.document(cur_id)])
        bounded_limit_fn = getattr(query, "limit", None)
        if callable(bounded_limit_fn):
            query = bounded_limit_fn(limit_plus_one)

        stream_fn = getattr(query, "stream", None)
        if callable(stream_fn):
            return list(stream_fn()), True
        return list(collection.stream()), False

    def save_game(self, uid: str, request: GameCreateRequest) -> GameRecord:
        """Persist a completed game in games/{gameId} and update users/{uid}.latestScores5d."""
        now = utc_now_iso()
        game_id = request.game_id or f"game-{uuid.uuid4().hex[:12]}"
        game_ref = self._client.collection(GAMES_COLLECTION).document(game_id)
        is_new_game = True
        if request.game_id is not None:
            existing_snap = game_ref.get()
            if existing_snap.exists:
                is_new_game = False
                existing_raw = existing_snap.to_dict()
                if isinstance(existing_raw, Mapping) and str(existing_raw.get("uid") or "") != uid:
                    raise ForbiddenError(
                        f"Game session '{game_id}' belongs to another user."
                    )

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
            saved_at=now,
        )
        scores_dict = request.scores_5d.model_dump(by_alias=True)
        game_doc: dict[str, object] = {
            "gameId": record.game_id,
            "uid": record.uid,
            "mode": record.mode,
            "moduleId": record.module_id,
            "etudeId": record.etude_id,
            "level": record.level,
            "timeControl": record.time_control,
            "result": record.result,
            "movesCount": record.moves_count,
            "resignedAtMove": record.resigned_at_move,
            "minClockRemainingSec": record.min_clock_remaining_sec,
            "voidDisconnect": record.void_disconnect,
            "pgn": record.pgn,
            "scores5d": scores_dict,
            "selfReview": (
                record.self_review.model_dump(by_alias=True)
                if record.self_review is not None
                else None
            ),
            "highlightMove": record.highlight_move,
            "turningPoint": record.turning_point,
            "createdAt": now,
        }
        game_ref.set(game_doc)
        self._client.collection(USERS_COLLECTION).document(uid).set(
            {
                "latestScores5d": scores_dict,
                "lastSeenAt": now,
            },
            merge=True,
        )
        if is_new_game:
            self._increment_admin_counters(now=now, total_games_delta=1)
        return record

    def get_game(self, game_id: str) -> GameRecord | None:
        """Fetch a persisted game by game_id from games/{gameId}."""
        snapshot = self._client.collection(GAMES_COLLECTION).document(game_id).get()
        if not snapshot.exists:
            return None
        data = snapshot.to_dict()
        if not isinstance(data, Mapping):
            return None
        return self._deserialize_game(snapshot.id, data)

    def list_games(self, uid: str) -> list[GameRecord]:
        """List games belonging to uid ordered newest first."""
        games_col = self._client.collection(GAMES_COLLECTION)
        records: list[GameRecord] = []
        for snapshot in _query_collection_by_uid(games_col, uid):
            if not snapshot.exists:
                continue
            data = snapshot.to_dict()
            if not isinstance(data, Mapping):
                continue
            record = self._deserialize_game(snapshot.id, data)
            if record.uid == uid:
                records.append(record)
        records.sort(key=lambda item: item.saved_at, reverse=True)
        return records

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
        """List paginated games with completed selfReview using games Index #1 (#84)."""
        games_col = self._client.collection(GAMES_COLLECTION)
        query: object = _apply_where(games_col, "uid", "==", uid)
        if callable(getattr(query, "order_by", None)):
            query = _apply_order_by(query, "createdAt", _ORDER_DESCENDING)
        stream_fn = getattr(query, "stream", None)
        snapshots = (
            stream_fn()
            if callable(stream_fn)
            else _query_collection_by_uid(games_col, uid)
        )
        records: list[GameRecord] = []
        for snapshot in snapshots:
            if not snapshot.exists:
                continue
            data = snapshot.to_dict()
            if not isinstance(data, Mapping):
                continue
            record = self._deserialize_game(snapshot.id, data)
            if record.uid == uid:
                records.append(record)
        return build_annotated_diary_response(
            records,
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
        """Persist an in-move coach feedback reaction in feedback_events/{eventId}."""
        now = utc_now_iso()
        user_email = self._lookup_user_email(uid)
        event = FeedbackEvent(
            event_id=f"evt-{uuid.uuid4().hex[:12]}",
            uid=uid,
            user_email=user_email,
            game_id=request.game_id,
            fen=request.fen,
            move_san=request.move_san,
            persona=request.persona,
            lang=request.lang,
            coach_text=request.coach_text,
            reaction=request.reaction,
            created_at=now,
        )
        self._client.collection(FEEDBACK_EVENTS_COLLECTION).document(event.event_id).set(
            event.model_dump(by_alias=True)
        )
        self._increment_admin_counters(
            now=now,
            total_events_delta=1,
            reaction=event.reaction,
        )
        return event

    def log_pulse(self, uid: str, request: FeedbackPulseRequest) -> PulseRecord:
        """Persist a 5-second post-game pulse in pulses/{pulseId}."""
        now = utc_now_iso()
        user_email = self._lookup_user_email(uid)
        pulse = PulseRecord(
            pulse_id=f"pls-{uuid.uuid4().hex[:12]}",
            uid=uid,
            user_email=user_email,
            game_id=request.game_id,
            rating=request.rating,
            note=request.note.strip(),
            created_at=now,
        )
        self._client.collection(PULSES_COLLECTION).document(pulse.pulse_id).set(
            pulse.model_dump(by_alias=True)
        )
        self._increment_admin_counters(
            now=now,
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
        """Return pre-aggregated counters and bounded, indexed Firestore pages."""
        resolved_limit = validate_admin_limit(limit)
        resolved_from_date = normalize_from_date(from_date)
        decoded_cursor = decode_admin_cursor(cursor, expected_filter=filter_mode)

        counters = self._get_or_backfill_admin_counters()

        candidate_events: list[FeedbackEvent] = []
        has_more_events_hint = False
        if filter_mode in {"all", "confusing"}:
            ev_snaps, indexed_ev = self._query_bounded_snapshots(
                self._client.collection(FEEDBACK_EVENTS_COLLECTION),
                limit_plus_one=resolved_limit + 1,
                from_date=resolved_from_date,
                reaction_filter="confusing" if filter_mode == "confusing" else None,
                cursor_pos=decoded_cursor.event_pos if decoded_cursor else None,
                order_by_name=True,
            )
            for snap in ev_snaps:
                if not snap.exists:
                    continue
                data = snap.to_dict()
                if not isinstance(data, Mapping):
                    continue
                evt = self._deserialize_event(snap.id, data)
                if not indexed_ev:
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
            if not indexed_ev:
                candidate_events.sort(key=lambda item: item.event_id)
                candidate_events.sort(key=lambda item: item.created_at, reverse=True)
                has_more_events_hint = len(candidate_events) > resolved_limit + 1
                candidate_events = candidate_events[: resolved_limit + 1]

        candidate_pulses: list[PulseRecord] = []
        has_more_pulses_hint = False
        if filter_mode in {"all", "pulse"}:
            pl_snaps, indexed_pl = self._query_bounded_snapshots(
                self._client.collection(PULSES_COLLECTION),
                limit_plus_one=resolved_limit + 1,
                from_date=resolved_from_date,
                cursor_pos=decoded_cursor.pulse_pos if decoded_cursor else None,
                order_by_name=True,
            )
            for snap in pl_snaps:
                if not snap.exists:
                    continue
                data = snap.to_dict()
                if not isinstance(data, Mapping):
                    continue
                pls = self._deserialize_pulse(snap.id, data)
                if not indexed_pl:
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
            if not indexed_pl:
                candidate_pulses.sort(key=lambda item: item.pulse_id)
                candidate_pulses.sort(key=lambda item: item.created_at, reverse=True)
                has_more_pulses_hint = len(candidate_pulses) > resolved_limit + 1
                candidate_pulses = candidate_pulses[: resolved_limit + 1]

        page_events, page_pulses, next_cursor = slice_admin_feedback_page(
            events=candidate_events,
            pulses=candidate_pulses,
            filter_mode=filter_mode,
            limit=resolved_limit,
            cursor=decoded_cursor,
            has_more_events_hint=has_more_events_hint,
            has_more_pulses_hint=has_more_pulses_hint,
        )

        # Bounded recent games query + point lookups for any gameId referenced on this page
        game_snaps, indexed_games = self._query_bounded_snapshots(
            self._client.collection(GAMES_COLLECTION),
            limit_plus_one=resolved_limit,
            from_date=resolved_from_date,
            order_by_name=False,
        )
        page_games: list[GameRecord] = []
        for snap in game_snaps:
            if not snap.exists:
                continue
            data = snap.to_dict()
            if not isinstance(data, Mapping):
                continue
            game_rec = self._deserialize_game(snap.id, data)
            if not indexed_games and resolved_from_date is not None:
                if game_rec.saved_at < resolved_from_date:
                    continue
            page_games.append(game_rec)
        if not indexed_games:
            page_games.sort(key=lambda item: item.game_id)
            page_games.sort(key=lambda item: item.saved_at, reverse=True)
            page_games = page_games[:resolved_limit]

        loaded_game_ids = {game.game_id for game in page_games}
        missing_game_ids: list[str] = []
        for evt in page_events:
            if evt.game_id and evt.game_id not in loaded_game_ids:
                missing_game_ids.append(evt.game_id)
                loaded_game_ids.add(evt.game_id)
        for pls in page_pulses:
            if pls.game_id and pls.game_id not in loaded_game_ids:
                missing_game_ids.append(pls.game_id)
                loaded_game_ids.add(pls.game_id)
        for gid in missing_game_ids:
            linked = self.get_game(gid)
            if linked is not None:
                page_games.append(linked)

        # Targeted user lookups ONLY for uids referenced on this page (zero users.stream())
        uids_to_lookup: set[str] = {game.uid for game in page_games if game.uid}
        for evt in page_events:
            if evt.user_email is None and evt.uid:
                uids_to_lookup.add(evt.uid)
        for pls in page_pulses:
            if pls.user_email is None and pls.uid:
                uids_to_lookup.add(pls.uid)

        users_by_uid: dict[str, UserProfile] = {}
        for uid in sorted(uids_to_lookup):
            user_profile = self.get_user(uid)
            if user_profile is not None:
                users_by_uid[user_profile.uid] = user_profile

        return build_admin_feedback_response(
            users_by_uid=users_by_uid,
            games=page_games,
            events=page_events,
            pulses=page_pulses,
            filter_mode=filter_mode,
            counters=counters,
            next_cursor=next_cursor,
            limit=resolved_limit,
            from_date=resolved_from_date,
        )

    def _deserialize_module_progress(
        self,
        doc_id: str,
        raw: Mapping[str, object],
    ) -> UserModuleProgress:
        """Parse a Firestore user_module_progress/{uid}__{moduleId} document."""
        fallback_uid, _, fallback_mod = doc_id.partition("__")
        raw_cooldown = raw.get("cooldownUntil")
        cooldown_until = (
            _normalize_timestamp(raw_cooldown, fallback="") or None
            if raw_cooldown is not None
            else None
        )
        raw_completed = raw.get("completedAt")
        completed_at = (
            _normalize_timestamp(raw_completed, fallback="") or None
            if raw_completed is not None
            else None
        )
        payload: dict[str, object] = {
            "uid": str(raw.get("uid") or fallback_uid),
            "moduleId": str(raw.get("moduleId") or fallback_mod),
            "phaseId": str(raw.get("phaseId") or DEFAULT_ACTIVE_PHASE_ID),
            "status": raw.get("status", "locked"),
            "bestScore100": raw.get("bestScore100", 0),
            "stars": raw.get("stars", 0),
            "currentStreak": raw.get("currentStreak", 0),
            "bestStreak": raw.get("bestStreak", 0),
            "attemptsCount": raw.get("attemptsCount", 0),
            "lastSessionId": raw.get("lastSessionId"),
            "cooldownUntil": cooldown_until,
            "completedAt": completed_at,
            "updatedAt": _normalize_timestamp(raw.get("updatedAt"), fallback=""),
        }
        return UserModuleProgress.model_validate(payload)

    def _deserialize_exercise_state(
        self,
        doc_id: str,
        raw: Mapping[str, object],
    ) -> UserExerciseState:
        """Parse a Firestore user_exercise_states/{uid}__{exerciseId} document."""
        fallback_uid, _, fallback_ex = doc_id.partition("__")
        raw_next_review = raw.get("nextReviewAt")
        next_review_at = (
            _normalize_timestamp(raw_next_review, fallback="") or None
            if raw_next_review is not None
            else None
        )
        payload: dict[str, object] = {
            "uid": str(raw.get("uid") or fallback_uid),
            "exerciseId": str(raw.get("exerciseId") or fallback_ex),
            "moduleId": str(raw.get("moduleId") or DEFAULT_ACTIVE_MODULE_ID),
            "attemptsCount": raw.get("attemptsCount", 0),
            "solvedCount": raw.get("solvedCount", 0),
            "blunderCount": raw.get("blunderCount", 0),
            "avgSolveTimeMs": raw.get("avgSolveTimeMs", 0),
            "streakCount": raw.get("streakCount", 0),
            "inMistakeVault": bool(raw.get("inMistakeVault", False)),
            "lastAttemptAt": _normalize_timestamp(raw.get("lastAttemptAt"), fallback=""),
            "nextReviewAt": next_review_at,
        }
        return UserExerciseState.model_validate(payload)

    def get_module_progress(
        self,
        uid: str,
        module_id: str,
    ) -> UserModuleProgress | None:
        """Fetch user_module_progress/{uid}__{moduleId} with O(1) point read."""
        doc_id = f"{uid}__{module_id}"
        snapshot = (
            self._client.collection(USER_MODULE_PROGRESS_COLLECTION)
            .document(doc_id)
            .get()
        )
        if not snapshot.exists:
            return None
        data = snapshot.to_dict()
        if not isinstance(data, Mapping):
            return None
        return self._deserialize_module_progress(snapshot.id, data)

    def list_module_progress(
        self,
        uid: str,
        *,
        phase_id: str | None = None,
    ) -> list[UserModuleProgress]:
        """List module progress for uid using Composite Index #2 when phaseId is set."""
        col = self._client.collection(USER_MODULE_PROGRESS_COLLECTION)
        if phase_id is not None:
            query: object = _apply_where(col, "uid", "==", uid)
            query = _apply_where(query, "phaseId", "==", phase_id)
            query = _apply_order_by(query, "updatedAt", _ORDER_DESCENDING)
            stream_fn = getattr(query, "stream", None)
            snapshots = list(stream_fn()) if callable(stream_fn) else list(col.stream())
        else:
            snapshots = list(_query_collection_by_uid(col, uid))

        records: list[UserModuleProgress] = []
        for snap in snapshots:
            if not snap.exists:
                continue
            data = snap.to_dict()
            if not isinstance(data, Mapping):
                continue
            rec = self._deserialize_module_progress(snap.id, data)
            if rec.uid != uid:
                continue
            if phase_id is not None and rec.phase_id != phase_id:
                continue
            records.append(rec)
        records.sort(key=lambda item: item.module_id)
        records.sort(key=lambda item: item.updated_at, reverse=True)
        return records

    def upsert_module_progress(
        self,
        progress: UserModuleProgress,
    ) -> UserModuleProgress:
        """Persist user_module_progress/{uid}__{moduleId} via merge write."""
        doc_id = f"{progress.uid}__{progress.module_id}"
        payload = progress.model_dump(by_alias=True)
        (
            self._client.collection(USER_MODULE_PROGRESS_COLLECTION)
            .document(doc_id)
            .set(payload, merge=True)
        )
        return progress.model_copy(deep=True)

    def get_exercise_state(
        self,
        uid: str,
        exercise_id: str,
    ) -> UserExerciseState | None:
        """Fetch user_exercise_states/{uid}__{exerciseId} with O(1) point read."""
        doc_id = f"{uid}__{exercise_id}"
        snapshot = (
            self._client.collection(USER_EXERCISE_STATES_COLLECTION)
            .document(doc_id)
            .get()
        )
        if not snapshot.exists:
            return None
        data = snapshot.to_dict()
        if not isinstance(data, Mapping):
            return None
        return self._deserialize_exercise_state(snapshot.id, data)

    def list_mistake_vault(
        self,
        uid: str,
        *,
        limit: int = 50,
        module_id: str | None = None,
    ) -> list[UserExerciseState]:
        """List active Mistake Vault items using Composite Index #3."""
        bounded_limit = max(1, min(100, limit))
        col = self._client.collection(USER_EXERCISE_STATES_COLLECTION)
        query: object = _apply_where(col, "uid", "==", uid)
        query = _apply_where(query, "inMistakeVault", "==", True)
        query = _apply_order_by(query, "nextReviewAt", _ORDER_ASCENDING)
        if module_id is None:
            limit_fn = getattr(query, "limit", None)
            if callable(limit_fn):
                query = limit_fn(bounded_limit)
        stream_fn = getattr(query, "stream", None)
        snapshots = list(stream_fn()) if callable(stream_fn) else list(col.stream())

        items: list[UserExerciseState] = []
        for snap in snapshots:
            if not snap.exists:
                continue
            data = snap.to_dict()
            if not isinstance(data, Mapping):
                continue
            state = self._deserialize_exercise_state(snap.id, data)
            if state.uid != uid or not state.in_mistake_vault:
                continue
            if module_id is not None and state.module_id != module_id:
                continue
            items.append(state)
        items.sort(key=lambda item: (item.next_review_at or "", item.exercise_id))
        return items[:bounded_limit]

    def upsert_exercise_state(
        self,
        state: UserExerciseState,
    ) -> UserExerciseState:
        """Persist user_exercise_states/{uid}__{exerciseId} via merge write."""
        doc_id = f"{state.uid}__{state.exercise_id}"
        payload = state.model_dump(by_alias=True)
        (
            self._client.collection(USER_EXERCISE_STATES_COLLECTION)
            .document(doc_id)
            .set(payload, merge=True)
        )
        return state.model_copy(deep=True)

    def _deserialize_streak_state(
        self,
        doc_id: str,
        raw: Mapping[str, object],
    ) -> UserStreakState:
        """Parse a Firestore user_streak_states/{uid} document with safe defaults."""
        payload: dict[str, object] = dict(raw)
        payload["uid"] = str(raw.get("uid") or doc_id)
        payload["updatedAt"] = _normalize_timestamp(raw.get("updatedAt"), fallback="")
        return UserStreakState.model_validate(payload)

    def _deserialize_achievement(
        self,
        doc_id: str,
        raw: Mapping[str, object],
    ) -> UserAchievementRecord:
        """Parse a Firestore user_achievements/{uid}__{badgeId} document."""
        fallback_uid, _, fallback_badge = doc_id.partition("__")
        raw_unlocked_at = raw.get("unlockedAt")
        unlocked_at = (
            _normalize_timestamp(raw_unlocked_at, fallback="") or None
            if raw_unlocked_at is not None
            else None
        )
        payload: dict[str, object] = {
            "uid": str(raw.get("uid") or fallback_uid),
            "badgeId": str(raw.get("badgeId") or fallback_badge),
            "progressValue": raw.get("progressValue", 0.0),
            "targetThreshold": raw.get("targetThreshold", 1.0),
            "unlocked": bool(raw.get("unlocked", False)),
            "unlockedAt": unlocked_at,
        }
        return UserAchievementRecord.model_validate(payload)

    def get_streak_state(self, uid: str) -> UserStreakState | None:
        """Fetch user_streak_states/{uid} with O(1) point read."""
        snapshot = (
            self._client.collection(USER_STREAK_STATES_COLLECTION)
            .document(uid)
            .get()
        )
        if not snapshot.exists:
            return None
        data = snapshot.to_dict()
        if not isinstance(data, Mapping):
            return None
        return self._deserialize_streak_state(snapshot.id, data)

    def upsert_streak_state(self, state: UserStreakState) -> UserStreakState:
        """Persist user_streak_states/{uid} (full replace so pruned 30d buckets drop)."""
        payload = state.model_dump(by_alias=True)
        (
            self._client.collection(USER_STREAK_STATES_COLLECTION)
            .document(state.uid)
            .set(payload, merge=False)
        )
        return state.model_copy(deep=True)

    def get_achievement(
        self,
        uid: str,
        badge_id: str,
    ) -> UserAchievementRecord | None:
        """Fetch user_achievements/{uid}__{badgeId} with O(1) point read."""
        doc_id = f"{uid}__{badge_id}"
        snapshot = (
            self._client.collection(USER_ACHIEVEMENTS_COLLECTION)
            .document(doc_id)
            .get()
        )
        if not snapshot.exists:
            return None
        data = snapshot.to_dict()
        if not isinstance(data, Mapping):
            return None
        return self._deserialize_achievement(snapshot.id, data)

    def list_achievements(self, uid: str) -> list[UserAchievementRecord]:
        """List stored user_achievements documents for uid."""
        col = self._client.collection(USER_ACHIEVEMENTS_COLLECTION)
        items: list[UserAchievementRecord] = []
        for snap in _query_collection_by_uid(col, uid):
            if not snap.exists:
                continue
            data = snap.to_dict()
            if not isinstance(data, Mapping):
                continue
            rec = self._deserialize_achievement(snap.id, data)
            if rec.uid == uid:
                items.append(rec)
        items.sort(key=lambda item: item.badge_id)
        return items

    def upsert_achievement(
        self,
        record: UserAchievementRecord,
    ) -> UserAchievementRecord:
        """Persist user_achievements/{uid}__{badgeId} via merge write."""
        doc_id = f"{record.uid}__{record.badge_id}"
        payload = record.model_dump(by_alias=True)
        (
            self._client.collection(USER_ACHIEVEMENTS_COLLECTION)
            .document(doc_id)
            .set(payload, merge=True)
        )
        return record.model_copy(deep=True)

    def upsert_achievements(
        self,
        records: Sequence[UserAchievementRecord],
    ) -> list[UserAchievementRecord]:
        """Batch-persist touched/unlocked user_achievements docs (REQ-NFR-001)."""
        if not records:
            return []
        batch_fn = getattr(self._client, "batch", None)
        if callable(batch_fn) and len(records) > 1:
            batch = batch_fn()
            col = self._client.collection(USER_ACHIEVEMENTS_COLLECTION)
            for record in records:
                doc_id = f"{record.uid}__{record.badge_id}"
                batch.set(
                    col.document(doc_id),
                    record.model_dump(by_alias=True),
                    merge=True,
                )
            batch.commit()
            return [record.model_copy(deep=True) for record in records]
        return [self.upsert_achievement(record) for record in records]

    def _deserialize_woodpecker_cycle(
        self,
        doc_id: str,
        raw: Mapping[str, object],
    ) -> WoodpeckerCycleRecord:
        """Parse a Firestore woodpecker_cycles/{uid}__c{1..7} document safely."""
        fallback_uid, _, fallback_suffix = doc_id.partition("__c")
        raw_cycle_num = raw.get("cycleNumber")
        if isinstance(raw_cycle_num, int) and not isinstance(raw_cycle_num, bool):
            cycle_num = raw_cycle_num
        elif fallback_suffix.isdigit():
            cycle_num = int(fallback_suffix)
        else:
            cycle_num = 1
        uid = str(raw.get("uid") or fallback_uid)
        raw_completed_at = raw.get("completedAt")
        completed_at = (
            _normalize_timestamp(raw_completed_at, fallback="") or None
            if raw_completed_at is not None
            else None
        )
        raw_deadline = raw.get("windowDeadlineAt")
        window_deadline = (
            _normalize_timestamp(raw_deadline, fallback="") or None
            if raw_deadline is not None
            else None
        )
        started_at = _normalize_timestamp(raw.get("startedAt"), fallback=utc_now_iso())
        updated_at = _normalize_timestamp(raw.get("updatedAt"), fallback=started_at)
        payload: dict[str, object] = dict(raw)
        payload["id"] = str(raw.get("id") or doc_id)
        payload["uid"] = uid
        payload["cycleNumber"] = cycle_num
        payload["targetWindowHours"] = raw.get(
            "targetWindowHours",
            get_target_window_hours(cycle_num),
        )
        payload["startedAt"] = started_at
        payload["completedAt"] = completed_at
        payload["updatedAt"] = updated_at
        payload["windowDeadlineAt"] = window_deadline
        return WoodpeckerCycleRecord.model_validate(payload)

    def get_woodpecker_cycle(
        self,
        uid: str,
        cycle_number: int,
    ) -> WoodpeckerCycleRecord | None:
        """Fetch woodpecker_cycles/{uid}__c{cycleNumber} with O(1) point read."""
        doc_id = format_woodpecker_doc_id(uid, cycle_number)
        snapshot = (
            self._client.collection(WOODPECKER_CYCLES_COLLECTION)
            .document(doc_id)
            .get()
        )
        if not snapshot.exists:
            return None
        data = snapshot.to_dict()
        if not isinstance(data, Mapping):
            return None
        return self._deserialize_woodpecker_cycle(snapshot.id, data)

    def list_woodpecker_cycles(self, uid: str) -> list[WoodpeckerCycleRecord]:
        """List woodpecker_cycles for uid ordered cycleNumber DESC (Composite Index #7)."""
        col = self._client.collection(WOODPECKER_CYCLES_COLLECTION)
        query: object = _apply_where(col, "uid", "==", uid)
        query = _apply_order_by(query, "cycleNumber", _ORDER_DESCENDING)
        stream_fn = getattr(query, "stream", None)
        snapshots = list(stream_fn()) if callable(stream_fn) else list(col.stream())

        records: list[WoodpeckerCycleRecord] = []
        for snap in snapshots:
            if not snap.exists:
                continue
            data = snap.to_dict()
            if not isinstance(data, Mapping):
                continue
            rec = self._deserialize_woodpecker_cycle(snap.id, data)
            if rec.uid != uid:
                continue
            records.append(rec)
        records.sort(key=lambda item: item.cycle_number, reverse=True)
        return records

    def upsert_woodpecker_cycle(
        self,
        cycle: WoodpeckerCycleRecord,
    ) -> WoodpeckerCycleRecord:
        """Persist woodpecker_cycles/{uid}__c{cycleNumber} via full replace write."""
        doc_id = format_woodpecker_doc_id(cycle.uid, cycle.cycle_number)
        stored = cycle.model_copy(deep=True, update={"id": doc_id})
        payload = stored.model_dump(by_alias=True)
        (
            self._client.collection(WOODPECKER_CYCLES_COLLECTION)
            .document(doc_id)
            .set(payload, merge=False)
        )
        return stored.model_copy(deep=True)

    def _deserialize_exam_session(
        self,
        doc_id: str,
        raw: Mapping[str, object],
    ) -> UserExamSession:
        """Parse a Firestore user_exam_sessions/{uid}__{moduleId} document safely."""
        fallback_uid, _, fallback_mod = doc_id.partition("__")
        uid = str(raw.get("uid") or fallback_uid)
        module_id = str(raw.get("moduleId") or fallback_mod)
        started_at = _normalize_timestamp(raw.get("startedAt"), fallback=utc_now_iso())
        updated_at = _normalize_timestamp(raw.get("updatedAt"), fallback=started_at)

        raw_answers = raw.get("answersByExerciseId")
        normalized_answers: dict[str, dict[str, object]] = {}
        if isinstance(raw_answers, Mapping):
            for ex_id, ans in raw_answers.items():
                if not isinstance(ans, Mapping):
                    continue
                ans_copy: dict[str, object] = dict(ans)
                if "submittedAt" in ans_copy:
                    ans_copy["submittedAt"] = _normalize_timestamp(
                        ans_copy.get("submittedAt"),
                        fallback="",
                    )
                normalized_answers[str(ex_id)] = ans_copy

        payload: dict[str, object] = dict(raw)
        payload["id"] = str(raw.get("id") or doc_id)
        payload["uid"] = uid
        payload["moduleId"] = module_id
        payload["phaseId"] = "phase_6"
        payload["answersByExerciseId"] = normalized_answers
        payload["startedAt"] = started_at
        payload["updatedAt"] = updated_at
        return UserExamSession.model_validate(payload)

    def get_exam_session(
        self,
        uid: str,
        module_id: str,
    ) -> UserExamSession | None:
        """Fetch user_exam_sessions/{uid}__{moduleId} with O(1) point read."""
        doc_id = format_exam_session_doc_id(uid, module_id)
        snapshot = (
            self._client.collection(USER_EXAM_SESSIONS_COLLECTION)
            .document(doc_id)
            .get()
        )
        if not snapshot.exists:
            return None
        data = snapshot.to_dict()
        if not isinstance(data, Mapping):
            return None
        return self._deserialize_exam_session(snapshot.id, data)

    def upsert_exam_session(
        self,
        session: UserExamSession,
    ) -> UserExamSession:
        """Persist user_exam_sessions/{uid}__{moduleId} via full replace write."""
        doc_id = format_exam_session_doc_id(session.uid, session.module_id)
        stored = session.model_copy(deep=True, update={"id": doc_id})
        payload = stored.model_dump(by_alias=True)
        (
            self._client.collection(USER_EXAM_SESSIONS_COLLECTION)
            .document(doc_id)
            .set(payload, merge=False)
        )
        return stored.model_copy(deep=True)

    def delete_exam_session(
        self,
        uid: str,
        module_id: str,
    ) -> bool:
        """Delete user_exam_sessions/{uid}__{moduleId}; skip write if absent."""
        doc_id = format_exam_session_doc_id(uid, module_id)
        doc_ref = self._client.collection(USER_EXAM_SESSIONS_COLLECTION).document(doc_id)
        snapshot = doc_ref.get()
        if not snapshot.exists:
            return False
        delete_fn = getattr(doc_ref, "delete", None)
        if callable(delete_fn):
            delete_fn()
        return True
