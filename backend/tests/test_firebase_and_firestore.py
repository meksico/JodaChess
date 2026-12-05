"""Unit & HTTP integration tests for FirebaseAuthAdapter and FirestoreStorageAdapter."""

from __future__ import annotations

import copy
from collections.abc import Iterable, Mapping
from datetime import datetime, timezone

import pytest
from fastapi.testclient import TestClient

from jodachess.adapters.deterministic_coach import DeterministicCoachAdapter
from jodachess.adapters.dev_auth import DevAuthAdapter
from jodachess.adapters.firebase_auth import FirebaseAuthAdapter
from jodachess.adapters.firestore_storage import (
    FirestoreStorageAdapter,
    build_firestore_client,
)
from jodachess.adapters.memory_storage import InMemoryStorageAdapter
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
    SelfReviewPayload,
    UserProfile,
)
from jodachess.ports.storage import StoragePort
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
        *,
        client: _FakeFirestoreClient | None = None,
        collection_name: str = "",
    ) -> None:
        self._store = store
        self._doc_id = doc_id
        self._client = client
        self._collection_name = collection_name

    def get(self) -> _FakeSnapshot:
        if self._client is not None:
            self._client.reads[self._collection_name] = (
                self._client.reads.get(self._collection_name, 0) + 1
            )
        return _FakeSnapshot(self._doc_id, self._store.get(self._doc_id))

    def set(
        self,
        document_data: Mapping[str, object],
        merge: bool = False,
    ) -> None:
        if self._client is not None:
            self._client.writes[self._collection_name] = (
                self._client.writes.get(self._collection_name, 0) + 1
            )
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

    def __init__(
        self,
        store: dict[str, dict[str, object]],
        *,
        client: _FakeFirestoreClient | None = None,
        collection_name: str = "",
    ) -> None:
        self._store = store
        self._client = client
        self._collection_name = collection_name

    def document(self, document_id: str) -> _FakeDocumentRef:
        return _FakeDocumentRef(
            self._store,
            document_id,
            client=self._client,
            collection_name=self._collection_name,
        )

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
    """In-memory Native Mode Firestore client fake with collections and op counters."""

    def __init__(self) -> None:
        self.collections: dict[str, dict[str, dict[str, object]]] = {}
        self.reads: dict[str, int] = {}
        self.writes: dict[str, int] = {}

    def collection(self, collection_name: str) -> _FakeCollectionRef:
        bucket = self.collections.setdefault(collection_name, {})
        return _FakeCollectionRef(
            bucket,
            client=self,
            collection_name=collection_name,
        )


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


def test_read_path_eliminates_unconditional_firestore_user_writes() -> None:
    """Read-only endpoints perform zero Firestore user writes after first sign-in."""
    fake_db = _FakeFirestoreClient()
    admin_emails = frozenset({"admin@jodachess.local"})
    settings = Settings(storage_provider="firestore", admin_emails=admin_emails)
    container = AppContainer(
        settings=settings,
        auth=DevAuthAdapter(admin_emails=admin_emails),
        storage=FirestoreStorageAdapter(client=fake_db),
        coach=DeterministicCoachAdapter(),
    )
    client = TestClient(create_app(container=container))
    player_headers = {"Authorization": "Bearer dev:olena@jodachess.local"}
    admin_headers = {"Authorization": "Bearer dev:admin@jodachess.local"}

    # Read endpoints before first sign-in incur ZERO user writes
    assert client.get("/api/games", headers=player_headers).status_code == 200
    assert client.get("/api/admin/feedback", headers=admin_headers).status_code == 200
    assert (
        client.post(
            "/api/games/session",
            headers=player_headers,
            json={"mode": "rapid_training", "timeControl": "15+10", "level": 4},
        ).status_code
        == 201
    )
    assert (
        client.post(
            "/api/coach/comment",
            headers=player_headers,
            json={
                "fen": "6k1/5ppp/8/4r3/2N5/8/5PPP/6K1 w - - 0 1",
                "moveSan": "Nc4xe5",
                "actor": "player",
                "trigger": "brilliant",
                "level": 5,
            },
        ).status_code
        == 200
    )
    assert fake_db.writes.get("users", 0) == 0

    # First sign-in via GET /api/me creates users/{uid} once
    first_me = client.get("/api/me", headers=player_headers)
    assert first_me.status_code == 200
    assert first_me.json()["role"] == "user"
    assert first_me.json()["activePhaseId"] == "phase_1"
    assert first_me.json()["activeModuleId"] == "mg_1_1_1"
    assert first_me.json()["settings"] == {
        "timezone": "UTC",
        "restDays": [6],
        "dailyGoalMin": 20,
        "fatigueCapMin": 90,
    }
    assert fake_db.writes.get("users", 0) == 1

    # Repeated page refreshes incur ZERO additional writes
    for _ in range(4):
        assert client.get("/api/me", headers=player_headers).status_code == 200
    assert fake_db.writes.get("users", 0) == 1


def test_firebase_custom_claims_rbac_and_tampered_role_resistance() -> None:
    """Firebase custom claims grant admin role while tampered DB role cannot escalate."""
    fake_db = _FakeFirestoreClient()
    verifier = _FakeTokenVerifier(
        {
            "claim-admin-bool": {
                "uid": "fb-claim-1",
                "email": "coach1@example.com",
                "email_verified": True,
                "name": "Coach Claim",
                "admin": True,
            },
            "claim-admin-role": {
                "uid": "fb-claim-2",
                "email": "coach2@example.com",
                "email_verified": True,
                "name": "Role Claim",
                "role": "admin",
            },
            "regular-user": {
                "uid": "fb-regular",
                "email": "player@example.com",
                "email_verified": True,
                "name": "Regular Player",
            },
        }
    )
    fake_db.collections.setdefault("users", {})["fb-regular"] = {
        "uid": "fb-regular",
        "email": "player@example.com",
        "displayName": "Regular Player",
        "role": "admin",
        "preferredLang": "uk",
        "preferredPersona": "hustler",
    }
    settings = Settings(auth_provider="firebase", storage_provider="firestore")
    container = AppContainer(
        settings=settings,
        auth=FirebaseAuthAdapter(verifier=verifier),
        storage=FirestoreStorageAdapter(client=fake_db),
        coach=DeterministicCoachAdapter(),
    )
    client = TestClient(create_app(container=container))

    for tok in ("claim-admin-bool", "claim-admin-role"):
        res = client.get("/api/me", headers={"Authorization": f"Bearer {tok}"})
        assert res.status_code == 200
        assert res.json()["isAdmin"] is True
        assert res.json()["role"] == "admin"
        assert (
            client.get(
                "/api/admin/feedback",
                headers={"Authorization": f"Bearer {tok}"},
            ).status_code
            == 200
        )

    writes_before = fake_db.writes.get("users", 0)
    reg_me = client.get("/api/me", headers={"Authorization": "Bearer regular-user"})
    assert reg_me.status_code == 200
    assert reg_me.json()["isAdmin"] is False
    assert reg_me.json()["role"] == "user"
    assert reg_me.json()["preferredLang"] == "uk"
    assert fake_db.writes.get("users", 0) == writes_before
    assert (
        client.get(
            "/api/admin/feedback",
            headers={"Authorization": "Bearer regular-user"},
        ).status_code
        == 403
    )


@pytest.mark.parametrize("backend_name", ["memory", "firestore"])
def test_storage_port_100pct_parity_across_memory_and_firestore(
    backend_name: str,
) -> None:
    """InMemoryStorageAdapter and FirestoreStorageAdapter behave identically end-to-end."""
    admin_emails = frozenset({"admin@jodachess.local"})
    storage: StoragePort
    if backend_name == "memory":
        storage = InMemoryStorageAdapter()
        settings = Settings(storage_provider="memory", admin_emails=admin_emails)
    else:
        storage = FirestoreStorageAdapter(client=_FakeFirestoreClient())
        settings = Settings(storage_provider="firestore", admin_emails=admin_emails)

    container = AppContainer(
        settings=settings,
        auth=DevAuthAdapter(admin_emails=admin_emails),
        storage=storage,
        coach=DeterministicCoachAdapter(),
    )
    client = TestClient(create_app(container=container))
    alice = {"Authorization": "Bearer dev:alice@jodachess.local"}
    bob = {"Authorization": "Bearer dev:bob@jodachess.local"}
    admin = {"Authorization": "Bearer dev:admin@jodachess.local"}

    patch_res = client.patch(
        "/api/me",
        headers=alice,
        json={
            "preferredLang": "uk",
            "preferredPersona": "hustler",
            "activePhaseId": "phase_2",
            "activeModuleId": "st_2_2_1",
            "settings": {
                "timezone": "Europe/Kyiv",
                "restDays": [5, 6],
                "dailyGoalMin": 25,
                "fatigueCapMin": 80,
            },
        },
    )
    assert patch_res.status_code == 200
    assert patch_res.json()["settings"]["timezone"] == "Europe/Kyiv"

    sess_res = client.post(
        "/api/games/session",
        headers=alice,
        json={
            "mode": "rapid_training",
            "moduleId": "mg_1_4_6",
            "level": 6,
            "timeControl": "15+10",
        },
    )
    assert sess_res.status_code == 201
    game_id = sess_res.json()["gameId"]

    save_res = client.post(
        "/api/games",
        headers=alice,
        json={
            "gameId": game_id,
            "mode": "rapid_training",
            "moduleId": "mg_1_4_6",
            "level": 6,
            "timeControl": "15+10",
            "result": "win",
            "movesCount": 32,
            "minClockRemainingSec": 120,
            "pgn": "1. e4 e5 2. Nf3 Nc6",
            "scores5d": {
                "material": 90,
                "tactics": 85,
                "calculation": 80,
                "kingSafety": 88,
                "tempo": 77,
            },
            "selfReview": {
                "unassistedNotes": "Checked candidate captures before committing.",
                "turningPoints": ["12. Nd5"],
                "move12Imbalances": ["minor_pieces"],
                "wordCount": 215,
                "variationCount": 3,
                "completedBeforeEngine": True,
            },
        },
    )
    assert save_res.status_code == 201
    assert save_res.json()["gameId"] == game_id

    # Cross-user session collision must return 403 in both adapters
    assert (
        client.post(
            "/api/games",
            headers=bob,
            json={
                "gameId": game_id,
                "mode": "sparring",
                "level": 1,
                "pgn": "1. d4",
                "scores5d": {
                    "material": 50,
                    "tactics": 50,
                    "calculation": 50,
                    "kingSafety": 50,
                    "tempo": 50,
                },
            },
        ).status_code
        == 403
    )

    loaded = client.get(f"/api/games/{game_id}", headers=alice).json()
    assert loaded["selfReview"]["wordCount"] == 215
    assert loaded["selfReview"]["completedBeforeEngine"] is True
    assert loaded["moduleId"] == "mg_1_4_6"
    assert loaded["movesCount"] == 32

    me_after = client.get("/api/me", headers=alice).json()
    assert me_after["preferredLang"] == "uk"
    assert me_after["activePhaseId"] == "phase_2"
    assert me_after["latestScores5d"]["material"] == 90

    admin_games = client.get("/api/admin/feedback", headers=admin).json()["games"]
    assert len(admin_games) == 1
    assert admin_games[0]["gameId"] == game_id
    assert admin_games[0]["level"] == 6


def test_v0115_firestore_documents_deserialize_with_safe_defaults() -> None:
    """Existing v0.1.15 Firestore users and games docs deserialize cleanly (REQ-NFR-005)."""
    fake_db = _FakeFirestoreClient()
    fake_db.collections["users"] = {
        "fb-legacy-1": {
            "uid": "fb-legacy-1",
            "email": "legacy@jodachess.local",
            "displayName": "Legacy Player",
            "preferredLang": "uk",
            "preferredPersona": "hustler",
            "latestScores5d": {
                "material": 80,
                "tactics": 75,
                "calculation": 70,
                "kingSafety": 82,
                "tempo": 68,
            },
            "createdAt": "2026-12-01T08:00:00Z",
            "lastSeenAt": "2026-12-01T08:30:00Z",
        }
    }
    fake_db.collections["games"] = {
        "game-112233445566": {
            "gameId": "game-112233445566",
            "uid": "fb-legacy-1",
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
            "createdAt": "2026-12-01T08:15:00Z",
        }
    }
    storage = FirestoreStorageAdapter(client=fake_db)

    legacy_user = storage.get_user("fb-legacy-1")
    assert legacy_user is not None
    assert legacy_user.role == "user"
    assert legacy_user.is_admin is False
    assert legacy_user.preferred_lang == "uk"
    assert legacy_user.preferred_persona == "hustler"
    assert legacy_user.active_phase_id == "phase_1"
    assert legacy_user.active_module_id == "mg_1_1_1"
    assert legacy_user.settings.timezone == "UTC"
    assert legacy_user.settings.rest_days == [6]
    assert legacy_user.settings.daily_goal_min == 20
    assert legacy_user.settings.fatigue_cap_min == 90
    assert fake_db.writes.get("users", 0) == 0

    legacy_game = storage.get_game("game-112233445566")
    assert legacy_game is not None
    assert legacy_game.mode == "etude"
    assert legacy_game.etude_id == "etude-1"
    assert legacy_game.module_id is None
    assert legacy_game.time_control is None
    assert legacy_game.result is None
    assert legacy_game.moves_count == 0
    assert legacy_game.resigned_at_move is None
    assert legacy_game.min_clock_remaining_sec is None
    assert legacy_game.void_disconnect is False
    assert legacy_game.self_review is None

    explicit_review = SelfReviewPayload(
        unassisted_notes="Short note",
        word_count=215,
        variation_count=4,
        completed_before_engine=True,
    )
    assert explicit_review.word_count == 215
    derived_review = SelfReviewPayload(
        unassisted_notes="Four words right here",
        completed_before_engine=True,
    )
    assert derived_review.word_count == 4

    admin_view = storage.list_admin_feedback("all")
    assert admin_view.kpis.total_games == 1
    assert admin_view.games[0].game_id == "game-112233445566"
    assert admin_view.games[0].user_email == "legacy@jodachess.local"
