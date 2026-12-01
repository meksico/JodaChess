"""Unit & HTTP integration tests for FirebaseAuthAdapter and FirestoreStorageAdapter."""

from __future__ import annotations

import copy
from collections.abc import Iterable, Mapping
from datetime import datetime, timezone

import pytest
from fastapi.testclient import TestClient

from jodachess.adapters.deterministic_coach import DeterministicCoachAdapter
from jodachess.adapters.firebase_auth import FirebaseAuthAdapter
from jodachess.adapters.firestore_storage import (
    FirestoreStorageAdapter,
    build_firestore_client,
)
from jodachess.config import Settings
from jodachess.domain.exceptions import (
    AdapterConfigurationError,
    AuthError,
    ForbiddenError,
)
from jodachess.domain.models import (
    FeedbackPulseRequest,
    FeedbackReactionRequest,
    GameCreateRequest,
    Scores5D,
    UserProfile,
)
from jodachess.presentation.app import create_app
from jodachess.presentation.dependencies import AppContainer


class _FakeTokenVerifier:
    """In-memory FirebaseTokenVerifier double for deterministic tests."""

    def __init__(self, tokens: dict[str, dict[str, object]]) -> None:
        self._tokens = tokens
        self.calls: list[tuple[str, bool]] = []

    def verify_id_token(
        self,
        id_token: str,
        *,
        check_revoked: bool = False,
    ) -> Mapping[str, object]:
        self.calls.append((id_token, check_revoked))
        if id_token == "boom-secret-jwt":
            raise RuntimeError(f"signature mismatch for {id_token}")
        claims = self._tokens.get(id_token)
        if claims is None:
            raise AuthError("Invalid Firebase ID token.")
        return claims


class _FakeSnapshot:
    """In-memory stand-in for google.cloud.firestore.DocumentSnapshot."""

    def __init__(self, doc_id: str, data: dict[str, object] | None) -> None:
        self._id = doc_id
        self._data = copy.deepcopy(data) if data is not None else None

    @property
    def id(self) -> str:
        return self._id

    @property
    def exists(self) -> bool:
        return self._data is not None

    def to_dict(self) -> dict[str, object] | None:
        return copy.deepcopy(self._data) if self._data is not None else None


class _FakeDocumentRef:
    """In-memory stand-in for google.cloud.firestore.DocumentReference."""

    def __init__(
        self,
        store: dict[str, dict[str, object]],
        doc_id: str,
    ) -> None:
        self._store = store
        self._doc_id = doc_id

    def get(self) -> _FakeSnapshot:
        return _FakeSnapshot(self._doc_id, self._store.get(self._doc_id))

    def set(
        self,
        document_data: Mapping[str, object],
        merge: bool = False,
    ) -> None:
        incoming = copy.deepcopy(dict(document_data))
        if merge and self._doc_id in self._store:
            updated = copy.deepcopy(self._store[self._doc_id])
            updated.update(incoming)
            self._store[self._doc_id] = updated
        else:
            self._store[self._doc_id] = incoming


class _FakeQuery:
    """In-memory stand-in for google.cloud.firestore.Query."""

    def __init__(self, snapshots: list[_FakeSnapshot]) -> None:
        self._snapshots = snapshots

    def stream(self) -> Iterable[_FakeSnapshot]:
        return list(self._snapshots)


class _FakeCollectionRef:
    """In-memory stand-in for google.cloud.firestore.CollectionReference."""

    def __init__(self, store: dict[str, dict[str, object]]) -> None:
        self._store = store

    def document(self, document_id: str) -> _FakeDocumentRef:
        return _FakeDocumentRef(self._store, document_id)

    def where(
        self,
        field_path: str | None = None,
        op_string: str | None = None,
        value: object = None,
        *,
        filter: object | None = None,
    ) -> _FakeQuery:
        if filter is not None:
            resolved_field = str(getattr(filter, "field_path", ""))
            resolved_op = str(getattr(filter, "op_string", "=="))
            resolved_val = getattr(filter, "value", None)
        else:
            resolved_field = str(field_path or "")
            resolved_op = str(op_string or "==")
            resolved_val = value
        matches: list[_FakeSnapshot] = []
        for doc_id, data in self._store.items():
            if resolved_op == "==" and data.get(resolved_field) == resolved_val:
                matches.append(_FakeSnapshot(doc_id, data))
        return _FakeQuery(matches)

    def stream(self) -> Iterable[_FakeSnapshot]:
        return [_FakeSnapshot(doc_id, data) for doc_id, data in self._store.items()]


class _FakeFirestoreClient:
    """In-memory Native Mode Firestore client fake with collections dict."""

    def __init__(self) -> None:
        self.collections: dict[str, dict[str, dict[str, object]]] = {}

    def collection(self, collection_name: str) -> _FakeCollectionRef:
        bucket = self.collections.setdefault(collection_name, {})
        return _FakeCollectionRef(bucket)


def test_firebase_auth_adapter_verifies_claims_rbac_and_rejects_dev_bypass() -> None:
    """FirebaseAuthAdapter verifies Google JWTs, enforces RBAC/allowlist, and scrubs secrets."""
    verifier = _FakeTokenVerifier(
        {
            "admin-jwt": {
                "uid": "fb-admin-1",
                "email": "Coach@JodaChess.org",
                "email_verified": True,
                "name": "Coach Admin",
            },
            "player-jwt": {
                "sub": "fb-player-2",
                "email": "olena.chess@gmail.com",
                "email_verified": True,
            },
            "unverified-jwt": {
                "uid": "fb-unv-3",
                "email": "unverified@gmail.com",
                "email_verified": False,
            },
            "stranger-jwt": {
                "uid": "fb-str-4",
                "email": "stranger@example.com",
                "email_verified": True,
            },
            "no-email-jwt": {
                "uid": "fb-no-email",
                "email_verified": True,
            },
        }
    )
    adapter = FirebaseAuthAdapter(
        admin_emails=frozenset({"coach@jodachess.org"}),
        allowed_emails=frozenset({"coach@jodachess.org", "olena.chess@gmail.com"}),
        verifier=verifier,
    )

    admin_user = adapter.verify_token(token="admin-jwt", dev_email="ignored@evil.com")
    assert admin_user.uid == "fb-admin-1"
    assert admin_user.email == "coach@jodachess.org"
    assert admin_user.display_name == "Coach Admin"
    assert admin_user.is_admin is True

    player_user = adapter.verify_token(token="player-jwt")
    assert player_user.uid == "fb-player-2"
    assert player_user.email == "olena.chess@gmail.com"
    assert player_user.display_name == "Olena Chess"
    assert player_user.is_admin is False

    # Missing token must never fall back to dev_email
    with pytest.raises(AuthError):
        adapter.verify_token(token=None, dev_email="coach@jodachess.org")
    with pytest.raises(AuthError):
        adapter.verify_token(token="   ", dev_email="coach@jodachess.org")

    # Unverified email or missing email fails closed
    with pytest.raises(AuthError, match="verified"):
        adapter.verify_token(token="unverified-jwt")
    with pytest.raises(AuthError, match="email"):
        adapter.verify_token(token="no-email-jwt")

    # Account outside ALLOWED_EMAILS raises 403 ForbiddenError
    with pytest.raises(ForbiddenError, match="ALLOWED_EMAILS"):
        adapter.verify_token(token="stranger-jwt")

    # Unexpected verifier errors scrub the raw JWT token
    with pytest.raises(AuthError) as exc_info:
        adapter.verify_token(token="boom-secret-jwt")
    assert "boom-secret-jwt" not in str(exc_info.value)
    assert "[REDACTED_TOKEN]" in str(exc_info.value)


def test_firebase_and_firestore_require_project_id_when_unconfigured() -> None:
    """Production Firebase/Firestore constructors fail fast without a project ID."""
    with pytest.raises(AdapterConfigurationError, match="FIREBASE_PROJECT_ID"):
        FirebaseAuthAdapter(project_id="")
    with pytest.raises(AdapterConfigurationError, match="FIREBASE_PROJECT_ID"):
        build_firestore_client(project_id="")


def test_firestore_storage_adapter_persists_users_games_feedback_and_pulses() -> None:
    """FirestoreStorageAdapter mirrors ARCHITECTURE.md collections & aggregation parity."""
    fake_db = _FakeFirestoreClient()
    storage = FirestoreStorageAdapter(client=fake_db)

    initial_profile = UserProfile(
        uid="fb-u1",
        email="learner@gmail.com",
        display_name="Learner One",
        is_admin=False,
        preferred_lang="uk",
        preferred_persona="hustler",
    )
    saved_profile = storage.upsert_user(initial_profile)
    assert saved_profile.preferred_lang == "uk"
    assert saved_profile.preferred_persona == "hustler"
    assert "fb-u1" in fake_db.collections["users"]
    created_at_first = fake_db.collections["users"]["fb-u1"]["createdAt"]

    scores = Scores5D(
        material=88,
        tactics=79,
        calculation=67,
        king_safety=82,
        tempo=74,
    )
    game = storage.save_game(
        uid="fb-u1",
        request=GameCreateRequest(
            mode="sparring",
            level=2,
            pgn="1. e4 e5 2. Nf3 Nc6 3. Bb5",
            scores_5d=scores,
            highlight_move="3. Bb5",
            turning_point="2... Nc6",
        ),
    )

    assert "createdAt" in fake_db.collections["games"][game.game_id]
    assert storage.get_game(game.game_id) == game
    assert storage.get_game("missing-game") is None
    assert storage.list_games("fb-u1") == [game]
    assert storage.list_games("other-uid") == []

    # Re-upserting user preserves preferences, latestScores5d, and original createdAt
    refreshed = storage.upsert_user(
        UserProfile(
            uid="fb-u1",
            email="learner@gmail.com",
            display_name="Learner Updated",
            is_admin=True,
        )
    )
    assert refreshed.display_name == "Learner Updated"
    assert refreshed.is_admin is True
    assert refreshed.preferred_lang == "uk"
    assert refreshed.preferred_persona == "hustler"
    assert refreshed.latest_scores_5d == scores
    assert fake_db.collections["users"]["fb-u1"]["createdAt"] == created_at_first

    # Simulate a native datetime Timestamp stored by Firestore server
    fake_db.collections["games"][game.game_id]["createdAt"] = datetime(
        2026, 11, 30, 18, 0, 0, tzinfo=timezone.utc
    )
    loaded_dt_game = storage.get_game(game.game_id)
    assert loaded_dt_game is not None
    assert loaded_dt_game.saved_at == "2026-11-30T18:00:00Z"

    storage.log_feedback_event(
        uid="fb-u1",
        request=FeedbackReactionRequest(
            game_id=game.game_id,
            fen="r1bqkbnr/pppp1ppp/2n5/1B2p3/4P3/5N2/PPPP1PPP/RNBQK2R b KQkq - 3 3",
            move_san="Bb5",
            persona="hustler",
            lang="uk",
            coach_text="Слон на b5 тисне на c6!",
            reaction="helpful",
        ),
    )
    storage.log_feedback_event(
        uid="fb-u1",
        request=FeedbackReactionRequest(
            game_id=game.game_id,
            fen="r1bqkbnr/pppp1ppp/2n5/1B2p3/4P3/5N2/PPPP1PPP/RNBQK2R b KQkq - 3 3",
            move_san="Nc6",
            persona="academy",
            lang="en",
            coach_text="Knight defends e5.",
            reaction="confusing",
        ),
    )
    storage.log_pulse(
        uid="fb-u1",
        request=FeedbackPulseRequest(
            game_id=game.game_id,
            rating="just_right",
            note="Super clear arrows in Firestore!",
        ),
    )

    all_feedback = storage.list_admin_feedback("all")
    assert all_feedback.kpis.total_events == 3
    assert all_feedback.kpis.helpful_rate == 0.5
    assert all_feedback.kpis.just_right_count == 1
    assert all_feedback.kpis.confusing_count == 1
    assert all_feedback.kpis.total_games == 1
    assert all_feedback.reaction_counts.helpful == 1
    assert all_feedback.reaction_counts.confusing == 1
    assert all_feedback.pulse_distribution.just_right == 1
    assert len(all_feedback.events) == 2
    assert all_feedback.events[0].user_email == "learner@gmail.com"
    assert len(all_feedback.pulses) == 1
    assert all_feedback.pulses[0].user_email == "learner@gmail.com"
    assert len(all_feedback.games) == 1
    assert all_feedback.games[0].reaction_count == 2
    assert all_feedback.games[0].confusing_count == 1
    assert all_feedback.games[0].pulse_rating == "just_right"
    assert all_feedback.games[0].pulse_note == "Super clear arrows in Firestore!"

    confusing_only = storage.list_admin_feedback("confusing")
    assert len(confusing_only.events) == 1
    assert confusing_only.events[0].reaction == "confusing"
    assert confusing_only.pulses == []

    pulses_only = storage.list_admin_feedback("pulse")
    assert pulses_only.events == []
    assert len(pulses_only.pulses) == 1


def test_fastapi_full_firebase_and_firestore_http_round_trip() -> None:
    """FastAPI endpoints work end-to-end with FirebaseAuthAdapter + FirestoreStorageAdapter."""
    fake_db = _FakeFirestoreClient()
    verifier = _FakeTokenVerifier(
        {
            "jwt-alice": {
                "uid": "fb-alice",
                "email": "alice@gmail.com",
                "email_verified": True,
                "name": "Alice Beginner",
            },
            "jwt-bob": {
                "uid": "fb-bob",
                "email": "bob@gmail.com",
                "email_verified": True,
                "name": "Bob Beginner",
            },
            "jwt-admin": {
                "uid": "fb-admin",
                "email": "admin@jodachess.org",
                "email_verified": True,
                "name": "Admin Reviewer",
            },
            "jwt-blocked": {
                "uid": "fb-blocked",
                "email": "outsider@example.com",
                "email_verified": True,
                "name": "Outsider",
            },
        }
    )
    settings = Settings(
        auth_provider="firebase",
        storage_provider="firestore",
        coach_provider="deterministic",
        firebase_project_id="jodachess-poc",
        firebase_web_api_key="public-web-config-key-demo",
        firebase_app_id="1:123456:web:abcdef",
        admin_emails=frozenset({"admin@jodachess.org"}),
        allowed_emails=frozenset(
            {"alice@gmail.com", "bob@gmail.com", "admin@jodachess.org"}
        ),
    )
    container = AppContainer(
        settings=settings,
        auth=FirebaseAuthAdapter(
            admin_emails=settings.admin_emails,
            allowed_emails=settings.allowed_emails,
            verifier=verifier,
        ),
        storage=FirestoreStorageAdapter(client=fake_db),
        coach=DeterministicCoachAdapter(),
    )
    client = TestClient(create_app(container=container))

    # 1. Public /api/auth/config exposes Firebase Web config without auth
    cfg_res = client.get("/api/auth/config")
    assert cfg_res.status_code == 200
    assert cfg_res.json() == {
        "authProvider": "firebase",
        "firebaseConfig": {
            "apiKey": "public-web-config-key-demo",
            "authDomain": "jodachess-poc.firebaseapp.com",
            "projectId": "jodachess-poc",
            "appId": "1:123456:web:abcdef",
        },
    }

    # 2. Missing bearer or X-Dev-Email header fails with 401
    unauth_res = client.get("/api/me", headers={"X-Dev-Email": "admin@jodachess.org"})
    assert unauth_res.status_code == 401
    assert unauth_res.json()["error"] == "AuthError"

    # 3. Non-allowlisted user receives 403 Forbidden
    blocked_res = client.get(
        "/api/me",
        headers={"Authorization": "Bearer jwt-blocked"},
    )
    assert blocked_res.status_code == 403
    assert blocked_res.json()["error"] == "ForbiddenError"

    # 4. Alice signs in, saves a game, logs reaction & pulse
    alice_headers = {"Authorization": "Bearer jwt-alice"}
    bob_headers = {"Authorization": "Bearer jwt-bob"}
    admin_headers = {"Authorization": "Bearer jwt-admin"}

    me_res = client.get("/api/me", headers=alice_headers)
    assert me_res.status_code == 200
    assert me_res.json()["uid"] == "fb-alice"
    assert me_res.json()["isAdmin"] is False

    create_res = client.post(
        "/api/games",
        headers=alice_headers,
        json={
            "mode": "etude",
            "etudeId": "etude-1",
            "level": 1,
            "pgn": "1. Nxe5",
            "scores5d": {
                "material": 95,
                "tactics": 100,
                "calculation": 80,
                "kingSafety": 85,
                "tempo": 78,
            },
            "highlightMove": "Nc4xe5",
            "turningPoint": "Nc4xe5",
        },
    )
    assert create_res.status_code == 201
    game_id = create_res.json()["gameId"]

    # Alice & Admin can view Alice's game; Bob receives 403 Forbidden
    assert client.get(f"/api/games/{game_id}", headers=alice_headers).status_code == 200
    assert client.get(f"/api/games/{game_id}", headers=admin_headers).status_code == 200
    assert client.get(f"/api/games/{game_id}", headers=bob_headers).status_code == 403

    # Alice's /api/me now includes latestScores5d persisted in Firestore
    me_after = client.get("/api/me", headers=alice_headers)
    assert me_after.status_code == 200
    assert me_after.json()["latestScores5d"]["tactics"] == 100

    # Alice logs feedback & pulse; Admin inspects aggregated dashboard
    assert (
        client.post(
            "/api/feedback/reaction",
            headers=alice_headers,
            json={
                "gameId": game_id,
                "fen": "6k1/5ppp/8/4r3/2N5/8/5PPP/6K1 w - - 0 1",
                "moveSan": "Nc4xe5",
                "persona": "academy",
                "lang": "en",
                "coachText": "Free 5-point Rook on e5!",
                "reaction": "helpful",
            },
        ).status_code
        == 201
    )
    assert (
        client.post(
            "/api/feedback/pulse",
            headers=alice_headers,
            json={"gameId": game_id, "rating": "just_right", "note": "Great"},
        ).status_code
        == 201
    )

    assert client.get("/api/admin/feedback", headers=alice_headers).status_code == 403
    admin_res = client.get("/api/admin/feedback?filter=all", headers=admin_headers)
    assert admin_res.status_code == 200
    admin_data = admin_res.json()
    assert admin_data["kpis"]["totalEvents"] == 2
    assert admin_data["kpis"]["totalGames"] == 1
    assert admin_data["games"][0]["userEmail"] == "alice@gmail.com"
    assert admin_data["games"][0]["pulseRating"] == "just_right"
