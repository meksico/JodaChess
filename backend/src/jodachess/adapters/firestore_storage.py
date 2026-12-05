"""Cloud Firestore Native Mode persistence adapter (STORAGE_PROVIDER=firestore)."""

from __future__ import annotations

import uuid
from collections.abc import Iterable, Mapping
from datetime import datetime, timezone
from typing import Protocol

from pydantic import ValidationError

from jodachess.diagnostics import utc_now_iso
from jodachess.domain.exceptions import AdapterConfigurationError, ForbiddenError
from jodachess.domain.feedback_analytics import build_admin_feedback_response
from jodachess.domain.models import (
    DEFAULT_ACTIVE_MODULE_ID,
    DEFAULT_ACTIVE_PHASE_ID,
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
    Scores5D,
    UserProfile,
    UserProfilePatchRequest,
    UserSettings,
)

USERS_COLLECTION: str = "users"
GAMES_COLLECTION: str = "games"
FEEDBACK_EVENTS_COLLECTION: str = "feedback_events"
PULSES_COLLECTION: str = "pulses"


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

    def save_game(self, uid: str, request: GameCreateRequest) -> GameRecord:
        """Persist a completed game in games/{gameId} and update users/{uid}.latestScores5d."""
        now = utc_now_iso()
        game_id = request.game_id or f"game-{uuid.uuid4().hex[:12]}"
        game_ref = self._client.collection(GAMES_COLLECTION).document(game_id)
        if request.game_id is not None:
            existing_snap = game_ref.get()
            if existing_snap.exists:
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
        return pulse

    def list_admin_feedback(
        self,
        filter_mode: AdminFeedbackFilter = "all",
    ) -> AdminFeedbackResponse:
        """Aggregate Firestore collections into AdminFeedbackResponse."""
        users_by_uid: dict[str, UserProfile] = {}
        for snap in self._client.collection(USERS_COLLECTION).stream():
            if not snap.exists:
                continue
            data = snap.to_dict()
            if not isinstance(data, Mapping):
                continue
            parsed_user = self._deserialize_user(snap.id, data)
            if parsed_user is not None:
                users_by_uid[parsed_user.uid] = parsed_user

        games: list[GameRecord] = []
        for snap in self._client.collection(GAMES_COLLECTION).stream():
            if not snap.exists:
                continue
            data = snap.to_dict()
            if isinstance(data, Mapping):
                games.append(self._deserialize_game(snap.id, data))
        games.sort(key=lambda item: item.saved_at, reverse=True)

        events: list[FeedbackEvent] = []
        for snap in self._client.collection(FEEDBACK_EVENTS_COLLECTION).stream():
            if not snap.exists:
                continue
            data = snap.to_dict()
            if isinstance(data, Mapping):
                events.append(self._deserialize_event(snap.id, data))
        events.sort(key=lambda item: item.created_at, reverse=True)

        pulses: list[PulseRecord] = []
        for snap in self._client.collection(PULSES_COLLECTION).stream():
            if not snap.exists:
                continue
            data = snap.to_dict()
            if isinstance(data, Mapping):
                pulses.append(self._deserialize_pulse(snap.id, data))
        pulses.sort(key=lambda item: item.created_at, reverse=True)

        return build_admin_feedback_response(
            users_by_uid=users_by_uid,
            games=games,
            events=events,
            pulses=pulses,
            filter_mode=filter_mode,
        )
