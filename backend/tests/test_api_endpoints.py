"""HTTP integration tests for JodaChess FastAPI endpoints."""

from __future__ import annotations

from pathlib import Path

from fastapi.testclient import TestClient

from jodachess.config import Settings
from jodachess.presentation.app import create_app


def _build_client(
    admin_emails: frozenset[str] = frozenset({"admin@jodachess.local"}),
    static_dir: Path | None = None,
) -> TestClient:
    """Create a TestClient backed by offline adapters."""
    settings = Settings(admin_emails=admin_emails, static_dir=static_dir)
    return TestClient(create_app(settings))


def test_me_and_coach_comment_round_trip() -> None:
    """Verify /api/me and /api/coach/comment with ArrowHint 'from'/'to' aliases."""
    client = _build_client()
    headers = {"Authorization": "Bearer dev:player@jodachess.local"}

    me_res = client.get("/api/me", headers=headers)
    assert me_res.status_code == 200
    assert me_res.json()["email"] == "player@jodachess.local"
    assert me_res.json()["isAdmin"] is False

    coach_payload = {
        "fen": "6k1/5ppp/8/4r3/2N5/8/5PPP/6K1 w - - 0 1",
        "moveSan": "Nc4xe5",
        "actor": "player",
        "trigger": "brilliant",
        "persona": "academy",
        "lang": "en",
        "level": 1,
        "tacticalFacts": {
            "materialBalance": 5,
            "cpDelta": 480,
            "hangingSquares": ["e5"],
            "attackerDefender": {"square": "e5", "attackers": 1, "defenders": 0},
            "bestMove": "c4e5",
            "arrows": [{"from": "c4", "to": "e5", "color": "green"}],
        },
    }
    coach_res = client.post("/api/coach/comment", json=coach_payload, headers=headers)
    assert coach_res.status_code == 200
    body = coach_res.json()
    assert body["mode"] == "fallback"
    assert body["arrows"] == [{"from": "c4", "to": "e5", "color": "green"}]
    assert "simplerText" in body
    assert body["latencyMs"] >= 0


def test_games_and_feedback_admin_rbac_flow() -> None:
    """Verify game persistence, 404 lookup, feedback logging, and admin RBAC."""
    client = _build_client(admin_emails=frozenset({"admin@jodachess.local"}))
    player_headers = {"Authorization": "Bearer dev:beginner@jodachess.local"}
    admin_headers = {"Authorization": "Bearer dev:admin@jodachess.local"}

    game_req = {
        "mode": "etude",
        "etudeId": "etude-1",
        "level": 1,
        "pgn": "1. Nxe5",
        "scores5d": {
            "material": 96,
            "tactics": 100,
            "calculation": 80,
            "kingSafety": 85,
            "tempo": 75,
        },
        "highlightMove": "Nc4xe5",
        "turningPoint": "Nc4xe5",
    }
    create_res = client.post("/api/games", json=game_req, headers=player_headers)
    assert create_res.status_code == 201
    game_id = create_res.json()["gameId"]

    get_res = client.get(f"/api/games/{game_id}", headers=player_headers)
    assert get_res.status_code == 200
    assert get_res.json()["etudeId"] == "etude-1"

    list_res = client.get("/api/games", headers=player_headers)
    assert list_res.status_code == 200
    listed = list_res.json()
    assert len(listed) == 1
    assert listed[0]["gameId"] == game_id

    me_after_game = client.get("/api/me", headers=player_headers)
    assert me_after_game.status_code == 200
    assert me_after_game.json()["latestScores5d"] == game_req["scores5d"]

    missing_res = client.get("/api/games/non-existent-id", headers=player_headers)
    assert missing_res.status_code == 404
    assert missing_res.json()["error"] == "NotFoundError"

    react_res = client.post(
        "/api/feedback/reaction",
        json={
            "gameId": game_id,
            "fen": "6k1/5ppp/8/4r3/2N5/8/5PPP/6K1 w - - 0 1",
            "moveSan": "Nc4xe5",
            "persona": "academy",
            "lang": "en",
            "coachText": "Free rook on e5!",
            "reaction": "helpful",
        },
        headers=player_headers,
    )
    assert react_res.status_code == 201

    pulse_res = client.post(
        "/api/feedback/pulse",
        json={"gameId": game_id, "rating": "just_right", "note": "Fun"},
        headers=player_headers,
    )
    assert pulse_res.status_code == 201

    forbidden_res = client.get("/api/admin/feedback", headers=player_headers)
    assert forbidden_res.status_code == 403
    assert forbidden_res.json()["error"] == "ForbiddenError"

    admin_res = client.get("/api/admin/feedback?filter=all", headers=admin_headers)
    assert admin_res.status_code == 200
    admin_body = admin_res.json()
    assert admin_body["kpis"]["totalEvents"] == 2
    assert admin_body["kpis"]["helpfulRate"] == 1.0
    assert admin_body["kpis"]["justRightCount"] == 1


def test_spa_fallback_serves_index_without_shadowing_api(tmp_path: Path) -> None:
    """Verify non-API routes fall back to SPA index.html while /api/* stays 404."""
    (tmp_path / "index.html").write_text("<html><body>JodaChess</body></html>")
    (tmp_path / "app.js").write_text("console.log('ok');")

    client = _build_client(static_dir=tmp_path)

    deep_link = client.get("/scorecard/game-123")
    assert deep_link.status_code == 200
    assert "JodaChess" in deep_link.text

    asset = client.get("/app.js")
    assert asset.status_code == 200
    assert "console.log" in asset.text

    unknown_api = client.get("/api/unknown-endpoint")
    assert unknown_api.status_code == 404
    assert unknown_api.json()["error"] == "NotFoundError"
