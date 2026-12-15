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
    assert admin_body["kpis"]["totalGames"] == 1
    assert admin_body["reactionCounts"] == {
        "helpful": 1,
        "simpler": 0,
        "arrows": 0,
        "harder": 0,
        "confusing": 0,
    }
    assert admin_body["pulseDistribution"] == {
        "tooEasy": 0,
        "justRight": 1,
        "brainFried": 0,
    }
    assert admin_body["events"][0]["userEmail"] == "beginner@jodachess.local"
    assert admin_body["pulses"][0]["userEmail"] == "beginner@jodachess.local"
    assert len(admin_body["games"]) == 1
    assert admin_body["games"][0]["gameId"] == game_id
    assert admin_body["games"][0]["userEmail"] == "beginner@jodachess.local"
    assert admin_body["games"][0]["pgn"] == "1. Nxe5"
    assert admin_body["games"][0]["reactionCount"] == 1
    assert admin_body["games"][0]["confusingCount"] == 0
    assert admin_body["games"][0]["pulseRating"] == "just_right"
    assert admin_body["games"][0]["pulseNote"] == "Fun"


def test_admin_feedback_aggregates_distributions_and_filters() -> None:
    """Verify /api/admin/feedback aggregates all reactions, pulses, and game transcripts."""
    client = _build_client(admin_emails=frozenset({"admin@jodachess.local"}))
    player_headers = {"Authorization": "Bearer dev:tester@jodachess.local"}
    admin_headers = {"Authorization": "Bearer dev:admin@jodachess.local"}

    g1 = client.post(
        "/api/games",
        json={
            "mode": "sparring",
            "etudeId": None,
            "level": 2,
            "pgn": "1. e4 e5 2. Nf3 Nc6",
            "scores5d": {
                "material": 80,
                "tactics": 75,
                "calculation": 70,
                "kingSafety": 85,
                "tempo": 72,
            },
            "highlightMove": "2. Nf3",
            "turningPoint": "2... Nc6",
        },
        headers=player_headers,
    ).json()["gameId"]

    for reaction, san in (
        ("helpful", "e4"),
        ("simpler", "Nf3"),
        ("arrows", "Bb5"),
        ("harder", "O-O"),
        ("confusing", "Re1"),
    ):
        res = client.post(
            "/api/feedback/reaction",
            json={
                "gameId": g1,
                "fen": "rnbqkbnr/pppppppp/8/8/4P3/8/PPPP1PPP/RNBQKBNR b KQkq - 0 1",
                "moveSan": san,
                "persona": "hustler" if reaction == "confusing" else "academy",
                "lang": "uk" if reaction == "confusing" else "en",
                "coachText": f"Coach note for {san}",
                "reaction": reaction,
            },
            headers=player_headers,
        )
        assert res.status_code == 201

    for rating, note in (
        ("too_easy", "Warmup felt gentle"),
        ("just_right", "Good balance"),
        ("brain_fried", "Tough middlegame"),
    ):
        res = client.post(
            "/api/feedback/pulse",
            json={"gameId": g1, "rating": rating, "note": note},
            headers=player_headers,
        )
        assert res.status_code == 201

    all_res = client.get("/api/admin/feedback?filter=all", headers=admin_headers)
    assert all_res.status_code == 200
    body = all_res.json()
    assert body["kpis"]["totalEvents"] == 8
    assert body["kpis"]["helpfulRate"] == 0.2
    assert body["kpis"]["justRightCount"] == 1
    assert body["kpis"]["confusingCount"] == 1
    assert body["kpis"]["totalGames"] == 1
    assert body["reactionCounts"] == {
        "helpful": 1,
        "simpler": 1,
        "arrows": 1,
        "harder": 1,
        "confusing": 1,
    }
    assert body["pulseDistribution"] == {
        "tooEasy": 1,
        "justRight": 1,
        "brainFried": 1,
    }
    assert body["games"][0]["reactionCount"] == 5
    assert body["games"][0]["confusingCount"] == 1
    assert body["games"][0]["pulseRating"] == "brain_fried"
    assert body["games"][0]["pulseNote"] == "Tough middlegame"

    confusing_res = client.get(
        "/api/admin/feedback?filter=confusing",
        headers=admin_headers,
    )
    assert confusing_res.status_code == 200
    c_body = confusing_res.json()
    assert len(c_body["events"]) == 1
    assert c_body["events"][0]["reaction"] == "confusing"
    assert c_body["events"][0]["lang"] == "uk"
    assert c_body["pulses"] == []
    assert len(c_body["games"]) == 1

    pulse_res = client.get("/api/admin/feedback?filter=pulse", headers=admin_headers)
    assert pulse_res.status_code == 200
    p_body = pulse_res.json()
    assert p_body["events"] == []
    assert len(p_body["pulses"]) == 3
    assert len(p_body["games"]) == 1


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


def test_patch_me_updates_preferences_settings_and_rejects_privileged_fields() -> None:
    """PATCH /api/me persists validated fields and rejects role/isAdmin payloads."""
    client = _build_client()
    headers = {"Authorization": "Bearer dev:learner@jodachess.local"}

    patch_res = client.patch(
        "/api/me",
        headers=headers,
        json={
            "preferredLang": "uk",
            "preferredPersona": "hustler",
            "activePhaseId": "phase_2",
            "activeModuleId": "st_2_1_1",
            "settings": {
                "timezone": "Europe/Kyiv",
                "restDays": [6, 2],
                "dailyGoalMin": 30,
                "fatigueCapMin": 75,
            },
        },
    )
    assert patch_res.status_code == 200
    body = patch_res.json()
    assert body["role"] == "user"
    assert body["isAdmin"] is False
    assert body["preferredLang"] == "uk"
    assert body["preferredPersona"] == "hustler"
    assert body["activePhaseId"] == "phase_2"
    assert body["activeModuleId"] == "st_2_1_1"
    assert body["settings"] == {
        "timezone": "Europe/Kyiv",
        "restDays": [2, 6],
        "dailyGoalMin": 30,
        "fatigueCapMin": 75,
    }

    # Partial nested settings patch preserves untouched fields
    partial = client.patch(
        "/api/me",
        headers=headers,
        json={"settings": {"timezone": "America/New_York"}},
    )
    assert partial.status_code == 200
    assert partial.json()["settings"] == {
        "timezone": "America/New_York",
        "restDays": [2, 6],
        "dailyGoalMin": 30,
        "fatigueCapMin": 75,
    }

    me_res = client.get("/api/me", headers=headers)
    assert me_res.status_code == 200
    assert me_res.json()["preferredLang"] == "uk"
    assert me_res.json()["settings"]["timezone"] == "America/New_York"

    invalid_payloads: list[dict[str, object]] = [
        {"role": "admin"},
        {"isAdmin": True},
        {"is_admin": True},
        {"uid": "spoofed-uid"},
        {"email": "admin@jodachess.local"},
        {"preferredLang": "fr"},
        {"preferredPersona": "grandmaster"},
        {"activePhaseId": "phase_9"},
        {"activeModuleId": "../etc/passwd"},
        {"settings": {"timezone": "Mars/Olympus"}},
        {"settings": {"timezone": "   "}},
        {"settings": {"restDays": []}},
        {"settings": {"restDays": [0, 2, 6]}},
        {"settings": {"restDays": [6, 6]}},
        {"settings": {"restDays": [7]}},
        {"settings": {"restDays": [-1]}},
        {"settings": {"restDays": [True]}},
        {"settings": {"dailyGoalMin": 2}},
        {"settings": {"fatigueCapMin": 500}},
        {"settings": {"unknownFlag": True}},
    ]
    for bad in invalid_payloads:
        bad_res = client.patch("/api/me", headers=headers, json=bad)
        assert bad_res.status_code == 422, f"Expected 422 for {bad}, got {bad_res.status_code}"


def test_patch_me_canonicalizes_legacy_iana_timezone_aliases() -> None:
    """PATCH /api/me canonicalizes legacy IANA timezone aliases like Europe/Kiev (#86)."""
    client = _build_client()
    headers = {"Authorization": "Bearer dev:kyiv-player@jodachess.local"}

    patch_res = client.patch(
        "/api/me",
        headers=headers,
        json={"settings": {"timezone": "Europe/Kiev", "restDays": [6]}},
    )
    assert patch_res.status_code == 200
    assert patch_res.json()["settings"]["timezone"] == "Europe/Kyiv"

    me_res = client.get("/api/me", headers=headers)
    assert me_res.status_code == 200
    assert me_res.json()["settings"]["timezone"] == "Europe/Kyiv"

    summary_res = client.get("/api/gamification/summary", headers=headers)
    assert summary_res.status_code == 200
    summary_body = summary_res.json()
    assert summary_body["timezone"] == "Europe/Kyiv"
    ach_by_id = {item["badgeId"]: item for item in summary_body["achievements"]}
    assert ach_by_id["ACH-ST-08"]["unlocked"] is True

    alias_cases: tuple[tuple[str, str], ...] = (
        ("Asia/Calcutta", "Asia/Kolkata"),
        ("Asia/Saigon", "Asia/Ho_Chi_Minh"),
        ("America/Buenos_Aires", "America/Argentina/Buenos_Aires"),
        ("US/Eastern", "America/New_York"),
        ("Etc/UTC", "UTC"),
    )
    for raw_tz, canonical_tz in alias_cases:
        res = client.patch(
            "/api/me",
            headers=headers,
            json={"settings": {"timezone": raw_tz}},
        )
        assert res.status_code == 200, f"Expected 200 for {raw_tz}, got {res.text}"
        assert res.json()["settings"]["timezone"] == canonical_tz

    for bad_tz in ("Mars/Olympus", "   "):
        bad_res = client.patch(
            "/api/me",
            headers=headers,
            json={"settings": {"timezone": bad_tz}},
        )
        assert bad_res.status_code == 422


def test_game_session_and_extended_self_review_telemetry_flow() -> None:
    """POST /api/games/session issues server gameId and POST /api/games persists v0.2.0 fields."""
    client = _build_client(admin_emails=frozenset({"admin@jodachess.local"}))
    alice = {"Authorization": "Bearer dev:alice@jodachess.local"}
    bob = {"Authorization": "Bearer dev:bob@jodachess.local"}
    admin = {"Authorization": "Bearer dev:admin@jodachess.local"}

    default_sess = client.post("/api/games/session", headers=alice)
    assert default_sess.status_code == 201
    assert default_sess.json()["gameId"].startswith("game-")
    assert default_sess.json()["mode"] == "sparring"

    rapid_sess = client.post(
        "/api/games/session",
        headers=alice,
        json={
            "mode": "rapid_training",
            "moduleId": "mg_1_4_6",
            "level": 6,
            "timeControl": "15+10",
        },
    )
    assert rapid_sess.status_code == 201
    game_id = rapid_sess.json()["gameId"]
    assert rapid_sess.json()["level"] == 6
    assert rapid_sess.json()["timeControl"] == "15+10"

    notes = "My knight on c3 was overloaded defending both e4 and b5."
    create_res = client.post(
        "/api/games",
        headers=alice,
        json={
            "gameId": game_id,
            "mode": "rapid_training",
            "moduleId": "mg_1_4_6",
            "level": 6,
            "timeControl": "15+10",
            "result": "win",
            "movesCount": 34,
            "resignedAtMove": None,
            "minClockRemainingSec": 185,
            "voidDisconnect": False,
            "pgn": "1. e4 e5 2. Nf3 Nc6 3. Bb5 a6",
            "scores5d": {
                "material": 91,
                "tactics": 88,
                "calculation": 84,
                "kingSafety": 92,
                "tempo": 80,
            },
            "selfReview": {
                "unassistedNotes": notes,
                "turningPoints": ["14. Nxd5", "22. Qh5+"],
                "move12Imbalances": ["pawn_structure", "lead_in_development"],
                "variationCount": 3,
                "completedBeforeEngine": True,
            },
            "highlightMove": "14. Nxd5",
            "turningPoint": "22. Qh5+",
        },
    )
    assert create_res.status_code == 201
    assert create_res.json()["gameId"] == game_id

    # Sandbox mode with level 8 persists cleanly
    sandbox_res = client.post(
        "/api/games",
        headers=alice,
        json={
            "mode": "sandbox",
            "moduleId": "mg_1_1_3",
            "level": 8,
            "result": "win",
            "movesCount": 9,
            "pgn": "1. Ra1-a8",
            "scores5d": {
                "material": 100,
                "tactics": 95,
                "calculation": 90,
                "kingSafety": 100,
                "tempo": 95,
            },
        },
    )
    assert sandbox_res.status_code == 201

    # Cross-user overwrite of Alice's gameId fails with 403
    hijack = client.post(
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
    )
    assert hijack.status_code == 403

    # Non-server gameId format rejected with 422
    bad_gid = client.post(
        "/api/games",
        headers=alice,
        json={
            "gameId": "bad-client-id",
            "mode": "sparring",
            "level": 1,
            "pgn": "1. e4",
            "scores5d": {
                "material": 50,
                "tactics": 50,
                "calculation": 50,
                "kingSafety": 50,
                "tempo": 50,
            },
        },
    )
    assert bad_gid.status_code == 422

    loaded = client.get(f"/api/games/{game_id}", headers=alice)
    assert loaded.status_code == 200
    g_body = loaded.json()
    assert g_body["mode"] == "rapid_training"
    assert g_body["moduleId"] == "mg_1_4_6"
    assert g_body["level"] == 6
    assert g_body["result"] == "win"
    assert g_body["movesCount"] == 34
    assert g_body["minClockRemainingSec"] == 185
    assert g_body["voidDisconnect"] is False
    assert g_body["selfReview"] == {
        "unassistedNotes": notes,
        "turningPoints": ["14. Nxd5", "22. Qh5+"],
        "move12Imbalances": ["pawn_structure", "lead_in_development"],
        "wordCount": len(notes.split()),
        "variationCount": 3,
        "completedBeforeEngine": True,
    }

    admin_res = client.get("/api/admin/feedback?filter=all", headers=admin)
    assert admin_res.status_code == 200
    admin_games = {item["gameId"]: item for item in admin_res.json()["games"]}
    assert admin_games[game_id]["mode"] == "rapid_training"
    assert admin_games[game_id]["moduleId"] == "mg_1_4_6"
    assert admin_games[game_id]["level"] == 6
    assert admin_games[game_id]["timeControl"] == "15+10"
    assert admin_games[game_id]["result"] == "win"
    assert admin_games[game_id]["movesCount"] == 34


def test_admin_feedback_http_pagination_date_bounds_validation_and_rbac() -> None:
    """GET /api/admin/feedback supports limit/cursor/fromDate, 422 validation, and 403 RBAC."""
    client = _build_client(admin_emails=frozenset({"admin@jodachess.local"}))
    player = {"Authorization": "Bearer dev:player@jodachess.local"}
    admin = {"Authorization": "Bearer dev:admin@jodachess.local"}

    g_res = client.post(
        "/api/games",
        headers=player,
        json={
            "mode": "sparring",
            "level": 1,
            "pgn": "1. e4 e5 2. Nf3",
            "scores5d": {
                "material": 80,
                "tactics": 75,
                "calculation": 70,
                "kingSafety": 82,
                "tempo": 74,
            },
        },
    )
    assert g_res.status_code == 201
    game_id = g_res.json()["gameId"]

    for idx, reaction in enumerate(("helpful", "confusing", "arrows", "confusing")):
        r_res = client.post(
            "/api/feedback/reaction",
            headers=player,
            json={
                "gameId": game_id,
                "fen": "rnbqkbnr/pppppppp/8/8/4P3/8/PPPP1PPP/RNBQKBNR b KQkq - 0 1",
                "moveSan": f"M{idx}",
                "persona": "academy",
                "lang": "en",
                "coachText": f"Comment {idx}",
                "reaction": reaction,
            },
        )
        assert r_res.status_code == 201

    p_res = client.post(
        "/api/feedback/pulse",
        headers=player,
        json={"gameId": game_id, "rating": "just_right", "note": "Good pacing"},
    )
    assert p_res.status_code == 201

    # Non-admin receives 403 even with pagination params
    forbidden = client.get(
        "/api/admin/feedback?filter=all&limit=2&fromDate=2026-01-01",
        headers=player,
    )
    assert forbidden.status_code == 403

    # Walk pages of size 2 across all 5 total events (4 reactions + 1 pulse)
    collected_ids: list[str] = []
    cursor: str | None = None
    pages = 0
    while True:
        url = "/api/admin/feedback?filter=all&limit=2"
        if cursor:
            url += f"&cursor={cursor}"
        resp = client.get(url, headers=admin)
        assert resp.status_code == 200
        body = resp.json()
        assert body["limit"] == 2
        assert body["kpis"]["totalEvents"] == 5
        assert body["kpis"]["totalGames"] == 1
        page_ids = [e["eventId"] for e in body["events"]] + [
            p["pulseId"] for p in body["pulses"]
        ]
        assert 1 <= len(page_ids) <= 2
        collected_ids.extend(page_ids)
        pages += 1
        cursor = body["nextCursor"]
        if cursor is None:
            break

    assert pages == 3
    assert len(collected_ids) == 5
    assert len(set(collected_ids)) == 5

    # Future fromDate yields empty items while preserving global counter KPIs
    future = client.get(
        "/api/admin/feedback?filter=all&limit=10&fromDate=2099-01-01",
        headers=admin,
    )
    assert future.status_code == 200
    f_body = future.json()
    assert f_body["events"] == []
    assert f_body["pulses"] == []
    assert f_body["nextCursor"] is None
    assert f_body["kpis"]["totalEvents"] == 5

    # Validation checks -> 422
    assert (
        client.get("/api/admin/feedback?limit=0", headers=admin).status_code == 422
    )
    assert (
        client.get("/api/admin/feedback?limit=101", headers=admin).status_code == 422
    )
    assert (
        client.get("/api/admin/feedback?cursor=not-valid-base64!!!", headers=admin).status_code
        == 422
    )
    assert (
        client.get("/api/admin/feedback?fromDate=2026-99-99", headers=admin).status_code
        == 422
    )

    # Mismatched cursor filter -> 422
    page1_confusing = client.get(
        "/api/admin/feedback?filter=confusing&limit=1",
        headers=admin,
    ).json()
    confusing_cursor = page1_confusing["nextCursor"]
    assert confusing_cursor is not None
    mismatch = client.get(
        f"/api/admin/feedback?filter=pulse&limit=1&cursor={confusing_cursor}",
        headers=admin,
    )
    assert mismatch.status_code == 422


def test_post_game_self_review_attachment_avoids_duplication_and_unlocks_ach_pr_02() -> None:
    """Attaching selfReview to an existing game updates in-place and unlocks ACH-PR-02."""
    client = _build_client(admin_emails=frozenset({"admin@jodachess.local"}))
    player = {"Authorization": "Bearer dev:reviewer@jodachess.local"}
    admin = {"Authorization": "Bearer dev:admin@jodachess.local"}

    # 1. Save initial Rapid game without selfReview
    session_res = client.post(
        "/api/games/session",
        headers=player,
        json={"mode": "rapid_training", "timeControl": "15+10", "level": 4},
    )
    assert session_res.status_code == 201
    game_id = session_res.json()["gameId"]

    base_payload: dict[str, object] = {
        "gameId": game_id,
        "mode": "rapid_training",
        "level": 4,
        "timeControl": "15+10",
        "result": "win",
        "movesCount": 32,
        "minClockRemainingSec": 240,
        "pgn": "1. e4 e5 2. Nf3 Nc6 3. Bb5 a6",
        "scores5d": {
            "material": 88,
            "tactics": 82,
            "calculation": 76,
            "kingSafety": 85,
            "tempo": 78,
        },
        "highlightMove": "12. Nd5 (+3)",
        "turningPoint": "18. Qh5 (+180 cp)",
    }

    first_res = client.post("/api/games", headers=player, json=base_payload)
    assert first_res.status_code == 201
    assert "ACH-PR-02" not in {
        b["badgeId"] for b in first_res.json()["newlyUnlockedBadges"]
    }
    assert len(client.get("/api/games", headers=player).json()) == 1
    assert client.get("/api/admin/feedback", headers=admin).json()["kpis"]["totalGames"] == 1

    # 2. Attach unassisted self-review (3 variations, completedBeforeEngine=True)
    attach_payload = {
        **base_payload,
        "selfReview": {
            "unassistedNotes": "Analyzed the d5 outpost and queenside tension before engine.",
            "turningPoints": ["12. Nd5", "18. Qh5"],
            "move12Imbalances": ["pawn_structure", "minor_pieces"],
            "wordCount": 9,
            "variationCount": 3,
            "completedBeforeEngine": True,
        },
    }
    attach_res = client.post("/api/games", headers=player, json=attach_payload)
    assert attach_res.status_code == 201
    attach_body = attach_res.json()
    assert attach_body["gameId"] == game_id
    assert attach_body["streakDelta"]["selfReviewValid"] is True
    assert "ACH-PR-02" in {b["badgeId"] for b in attach_body["newlyUnlockedBadges"]}

    # Verify zero game duplication in list_games and admin counters
    games_list = client.get("/api/games", headers=player).json()
    assert len(games_list) == 1
    assert games_list[0]["gameId"] == game_id
    assert client.get("/api/admin/feedback", headers=admin).json()["kpis"]["totalGames"] == 1

    # Verify GET /api/games/{gameId} persists selfReview across reload
    reloaded = client.get(f"/api/games/{game_id}", headers=player)
    assert reloaded.status_code == 200
    assert reloaded.json()["selfReview"] == {
        "unassistedNotes": "Analyzed the d5 outpost and queenside tension before engine.",
        "turningPoints": ["12. Nd5", "18. Qh5"],
        "move12Imbalances": ["pawn_structure", "minor_pieces"],
        "wordCount": 9,
        "variationCount": 3,
        "completedBeforeEngine": True,
    }

    # 3. Editing saved selfReview does NOT double-credit validSelfReviewsCount or re-unlock
    edit_res = client.post("/api/games", headers=player, json=attach_payload)
    assert edit_res.status_code == 201
    assert edit_res.json()["newlyUnlockedBadges"] == []
    summary_res = client.get("/api/gamification/summary", headers=player)
    assert summary_res.status_code == 200
    assert summary_res.json()["streak"]["validSelfReviewsCount"] == 1
