"""Cloud Firestore Native Mode persistence adapter (STORAGE_PROVIDER=firestore)."""

from __future__ import annotations

import uuid
from collections.abc import Iterable, Mapping
from datetime import datetime, timezone
from typing import Protocol

from jodachess.diagnostics import utc_now_iso
from jodachess.domain.exceptions import AdapterConfigurationError
from jodachess.domain.feedback_analytics import build_admin_feedback_response
from jodachess.domain.models import (
    AdminFeedbackFilter,
    AdminFeedbackResponse,
    FeedbackEvent,
    FeedbackPulseRequest,
    FeedbackReactionRequest,
    GameCreateRequest,
    GameRecord,
    PulseRecord,
    Scores5D,
    UserProfile,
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

    def _deserialize_user(
        self,
        doc_id: str,
        raw: Mapping[str, object],
        *,
        is_admin: bool = False,
    ) -> UserProfile | None:
        """Parse a Firestore users/{uid} document into a domain UserProfile."""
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

        latest_scores_raw = raw.get("latestScores5d")
        latest_scores = (
            Scores5D.model_validate(latest_scores_raw)
            if isinstance(latest_scores_raw, Mapping)
            else None
        )
        return UserProfile(
            uid=str(raw.get("uid") or doc_id),
            email=raw_email.strip().lower(),
            display_name=display_name,
            is_admin=is_admin,
            preferred_lang=preferred_lang,  # type: ignore[arg-type]
            preferred_persona=preferred_persona,  # type: ignore[arg-type]
            latest_scores_5d=latest_scores,
        )

    def _deserialize_game(
        self,
        doc_id: str,
        raw: Mapping[str, object],
    ) -> GameRecord:
        """Parse a Firestore games/{gameId} document into a domain GameRecord."""
        saved_at = _normalize_timestamp(
            raw.get("createdAt") or raw.get("savedAt"),
            fallback="",
        )
        payload: dict[str, object] = {
            "gameId": str(raw.get("gameId") or doc_id),
            "uid": str(raw.get("uid") or ""),
            "mode": raw.get("mode", "sparring"),
            "etudeId": raw.get("etudeId"),
            "level": raw.get("level", 1),
            "pgn": str(raw.get("pgn") or ""),
            "scores5d": raw.get("scores5d"),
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

    def upsert_user(self, profile: UserProfile) -> UserProfile:
        """Create or update users/{uid} while preserving saved preferences and scores."""
        now = utc_now_iso()
        doc_ref = self._client.collection(USERS_COLLECTION).document(profile.uid)
        snapshot = doc_ref.get()
        existing_data = snapshot.to_dict() if snapshot.exists else None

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
                    "latest_scores_5d": existing.latest_scores_5d,
                }
            )
        else:
            merged = profile

        doc_payload: dict[str, object] = {
            "uid": merged.uid,
            "email": merged.email,
            "displayName": merged.display_name,
            "preferredLang": merged.preferred_lang,
            "preferredPersona": merged.preferred_persona,
            "latestScores5d": (
                merged.latest_scores_5d.model_dump(by_alias=True)
                if merged.latest_scores_5d is not None
                else None
            ),
            "createdAt": created_at,
            "lastSeenAt": now,
        }
        doc_ref.set(doc_payload, merge=True)
        return merged

    def save_game(self, uid: str, request: GameCreateRequest) -> GameRecord:
        """Persist a completed game in games/{gameId} and update users/{uid}.latestScores5d."""
        now = utc_now_iso()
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
            saved_at=now,
        )
        scores_dict = request.scores_5d.model_dump(by_alias=True)
        game_doc: dict[str, object] = {
            "gameId": record.game_id,
            "uid": record.uid,
            "mode": record.mode,
            "etudeId": record.etude_id,
            "level": record.level,
            "pgn": record.pgn,
            "scores5d": scores_dict,
            "highlightMove": record.highlight_move,
            "turningPoint": record.turning_point,
            "createdAt": now,
        }
        self._client.collection(GAMES_COLLECTION).document(record.game_id).set(game_doc)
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
