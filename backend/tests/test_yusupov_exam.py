"""Unit & HTTP tests for Phase 6 Yusupov LESSON_EXAM engine and user_exam_sessions (#76)."""

from __future__ import annotations

from dataclasses import replace
from datetime import datetime, timezone

import pytest
from fastapi.testclient import TestClient

from jodachess.adapters.deterministic_coach import DeterministicCoachAdapter
from jodachess.adapters.dev_auth import DevAuthAdapter
from jodachess.adapters.firestore_storage import (
    USER_EXAM_SESSIONS_COLLECTION,
    FirestoreStorageAdapter,
)
from jodachess.adapters.memory_storage import InMemoryStorageAdapter
from jodachess.adapters.static_catalog import StaticJsonCatalogAdapter
from jodachess.config import Settings
from jodachess.domain.catalog_schemas import (
    ExamExerciseSpec,
    ExamPartialCreditLine,
    LocalizedText,
    PuzzleSolutionTree,
)
from jodachess.domain.curriculum_catalog import CurriculumCatalog
from jodachess.domain.models import (
    CurriculumExerciseAttempt,
    CurriculumSessionCreateRequest,
    ExamSessionAnswer,
    UserExamSession,
    UserModuleProgress,
    UserStreakState,
    WoodpeckerCycleRecord,
    format_exam_session_doc_id,
)
from jodachess.domain.progression_gate import (
    EXAM_COOLDOWN_ERROR_CODE,
    compute_session_metrics,
    plan_curriculum_session,
)
from jodachess.ports.storage import StoragePort
from jodachess.presentation import app as app_module
from jodachess.presentation.app import create_app
from jodachess.presentation.dependencies import AppContainer
from tests.test_firebase_and_firestore import _FakeFirestoreClient

V040_RELEASES = frozenset({"v0.2.0", "v0.3.0", "v0.4.0"})


def _build_client(
    *,
    storage: StoragePort | None = None,
    active_releases: frozenset[str] = V040_RELEASES,
) -> tuple[TestClient, StoragePort]:
    """Create a FastAPI TestClient with v0.4.0 releases enabled by default."""
    resolved_storage: StoragePort = (
        storage if storage is not None else InMemoryStorageAdapter()
    )
    settings = Settings(
        auth_provider="dev",
        storage_provider="memory",
        coach_provider="deterministic",
        active_playable_releases=active_releases,  # type: ignore[arg-type]
    )
    container = AppContainer(
        settings=settings,
        auth=DevAuthAdapter(),
        storage=resolved_storage,
        coach=DeterministicCoachAdapter(),
        catalog=StaticJsonCatalogAdapter(),
    )
    return TestClient(create_app(container=container)), resolved_storage


def _unlock_phase_6_for_user(storage: StoragePort, uid: str) -> None:
    """Master Phase 5 exit prerequisites (WP-5.3.6 + WP-5.4.6) to unlock Phase 6."""
    for mod_id in ("wp_5_3_6", "wp_5_4_6"):
        storage.upsert_module_progress(
            UserModuleProgress(
                uid=uid,
                module_id=mod_id,
                phase_id="phase_5",
                status="mastered",
                best_score_100=100,
                stars=3,
                current_streak=1,
                best_streak=1,
                attempts_count=1,
                completed_at="2026-12-01T10:00:00Z",
                updated_at="2026-12-01T10:00:00Z",
            )
        )


def _master_phase_6_modules(
    storage: StoragePort,
    uid: str,
    module_ids: list[str],
) -> None:
    """Seed mastered progress docs for a list of Phase 6 modules."""
    for mod_id in module_ids:
        storage.upsert_module_progress(
            UserModuleProgress(
                uid=uid,
                module_id=mod_id,
                phase_id="phase_6",
                status="mastered",
                best_score_100=88,
                stars=3,
                current_streak=1,
                best_streak=1,
                attempts_count=1,
                completed_at="2026-12-02T10:00:00Z",
                updated_at="2026-12-02T10:00:00Z",
            )
        )


def _build_12_puzzle_attempts(
    module_id: str,
    points_list: list[int],
) -> list[dict[str, object]]:
    """Build 12-puzzle chapter exam attempt dicts with explicit 0/1/2 points."""
    attempts: list[dict[str, object]] = []
    for idx, pts in enumerate(points_list, start=1):
        attempts.append(
            {
                "exerciseId": f"ex_{module_id}_{idx:02d}",
                "solved": pts == 2,
                "mistakesCount": 0 if pts == 2 else 1,
                "hintsUsed": 0,
                "solveTimeMs": 12_000,
                "pointsEarned": pts,
                "maxPoints": 2,
            }
        )
    return attempts


def _build_24_puzzle_attempts(
    module_id: str,
    solved_count: int,
    *,
    points_override: int | None = None,
) -> list[dict[str, object]]:
    """Build 24-puzzle synthesis exam attempt dicts with 0/1 points."""
    attempts: list[dict[str, object]] = []
    for idx in range(1, 25):
        is_solved = idx <= solved_count
        pts = (
            points_override
            if (is_solved and points_override is not None)
            else (1 if is_solved else 0)
        )
        attempts.append(
            {
                "exerciseId": f"ex_{module_id}_{idx:02d}",
                "solved": is_solved,
                "mistakesCount": 0 if is_solved else 1,
                "hintsUsed": 0,
                "solveTimeMs": 15_000,
                "pointsEarned": pts,
                "maxPoints": 2 if points_override == 2 else 1,
            }
        )
    return attempts


def test_user_exam_session_model_and_storage_parity() -> None:
    """AC-2: UserExamSession validation & 100% InMemory/Firestore get/upsert/delete parity."""
    with pytest.raises(ValueError, match="remainingSec cannot exceed totalLimitSec"):
        UserExamSession(
            id="u1__yu_6_1_1",
            uid="u1",
            module_id="yu_6_1_1",
            total_limit_sec=3600,
            remaining_sec=3601,
            started_at="2026-12-08T10:00:00Z",
            updated_at="2026-12-08T10:00:00Z",
        )

    with pytest.raises(ValueError, match="Invalid UCI move"):
        ExamSessionAnswer(uci_moves=["z9z9"], partial_points=1, time_spent_sec=30)

    fake_db = _FakeFirestoreClient()
    mem = InMemoryStorageAdapter()
    fs = FirestoreStorageAdapter(client=fake_db)

    for adapter in (mem, fs):
        assert adapter.get_exam_session("u1", "yu_6_1_1") is None
        assert adapter.delete_exam_session("u1", "yu_6_1_1") is False

        draft = UserExamSession(
            id=format_exam_session_doc_id("u1", "yu_6_1_1"),
            uid="u1",
            module_id="yu_6_1_1",
            status="in_progress",
            total_limit_sec=3600,
            remaining_sec=3120,
            answers_by_exercise_id={
                "ex_yu_6_1_1_01": ExamSessionAnswer(
                    uci_moves=["e2e4", "e7e5"],
                    partial_points=2,
                    time_spent_sec=145,
                    submitted_at="2026-12-08T10:02:25Z",
                ),
                "ex_yu_6_1_1_02": ExamSessionAnswer(
                    uci_moves=["g1f3"],
                    partial_points=1,
                    time_spent_sec=210,
                    submitted_at="2026-12-08T10:05:55Z",
                ),
            },
            started_at="2026-12-08T10:00:00Z",
            updated_at="2026-12-08T10:05:55Z",
        )
        saved = adapter.upsert_exam_session(draft)
        loaded = adapter.get_exam_session("u1", "yu_6_1_1")
        assert loaded is not None
        assert loaded.model_dump(by_alias=True) == saved.model_dump(by_alias=True)
        assert loaded.id == "u1__yu_6_1_1"
        assert loaded.answers_by_exercise_id["ex_yu_6_1_1_02"].partial_points == 1

        # Full replace removes dropped answer keys cleanly (no stale map merge).
        replaced = draft.model_copy(
            update={
                "remaining_sec": 2900,
                "answers_by_exercise_id": {
                    "ex_yu_6_1_1_01": draft.answers_by_exercise_id["ex_yu_6_1_1_01"],
                },
                "updated_at": "2026-12-08T10:09:00Z",
            }
        )
        adapter.upsert_exam_session(replaced)
        reloaded = adapter.get_exam_session("u1", "yu_6_1_1")
        assert reloaded is not None
        assert list(reloaded.answers_by_exercise_id.keys()) == ["ex_yu_6_1_1_01"]
        assert reloaded.remaining_sec == 2900

        assert adapter.delete_exam_session("u1", "yu_6_1_1") is True
        assert adapter.get_exam_session("u1", "yu_6_1_1") is None
        assert adapter.delete_exam_session("u1", "yu_6_1_1") is False

    # Firestore datetime Timestamp deserialization parity
    fake_db.collection(USER_EXAM_SESSIONS_COLLECTION).document("u2__yu_6_1_1").set(
        {
            "uid": "u2",
            "moduleId": "yu_6_1_1",
            "phaseId": "phase_6",
            "status": "in_progress",
            "totalLimitSec": 3600,
            "remainingSec": 2500,
            "answersByExerciseId": {
                "ex_yu_6_1_1_01": {
                    "uciMoves": ["d2d4"],
                    "partialPoints": 1,
                    "timeSpentSec": 90,
                    "submittedAt": datetime(2026, 12, 8, 11, 0, tzinfo=timezone.utc),
                }
            },
            "startedAt": datetime(2026, 12, 8, 10, 45, tzinfo=timezone.utc),
            "updatedAt": datetime(2026, 12, 8, 11, 0, tzinfo=timezone.utc),
        }
    )
    ts_loaded = fs.get_exam_session("u2", "yu_6_1_1")
    assert ts_loaded is not None
    assert ts_loaded.started_at == "2026-12-08T10:45:00Z"
    assert (
        ts_loaded.answers_by_exercise_id["ex_yu_6_1_1_01"].submitted_at
        == "2026-12-08T11:00:00Z"
    )


def test_exam_partial_credit_uci_tree_and_fixed_24pt_denominator() -> None:
    """AC-1: Authoritative 0/1/2 UCI scoring, fallback scoring, and fixed 24-pt denominator."""
    base_catalog = StaticJsonCatalogAdapter().get_catalog()
    yu_mod = base_catalog.modules_by_id["yu_6_1_1"]

    ex1 = ExamExerciseSpec(
        exercise_id="ex_yu_6_1_1_01",
        module_id="yu_6_1_1",
        color_tier="Orange",
        book_number=1,
        exam_slot=1,
        fen="r1bqkbnr/pppppppp/2n5/8/4P3/5N2/PPPP1PPP/RNBQKB1R w KQkq - 2 3",
        player_color="w",
        theme_tags=["mating_motifs"],
        rating_band=1650,
        max_points=2,
        prompt=LocalizedText(en="Find the forcing win.", uk="Знайдіть форсований виграш."),
        solution_tree=PuzzleSolutionTree(
            uci_moves=["f1b5", "a7a6", "b5a4"],
            alt_winning_moves=["d2d4"],
            max_points=2,
        ),
        partial_credit_lines=[
            ExamPartialCreditLine(
                uci_moves=["f1c4"],
                awarded_points=1,
                note=LocalizedText(en="Solid second-best line.", uk="Надійний другий варіант."),
            )
        ],
    )
    ex2 = ex1.model_copy(
        update={
            "exercise_id": "ex_yu_6_1_1_02",
            "exam_slot": 2,
        }
    )
    ex3 = ex1.model_copy(
        update={
            "exercise_id": "ex_yu_6_1_1_03",
            "exam_slot": 3,
        }
    )
    ex4 = ex1.model_copy(
        update={
            "exercise_id": "ex_yu_6_1_1_04",
            "exam_slot": 4,
        }
    )
    extra_exercises = (ex1, ex2, ex3, ex4)
    patched_by_id = dict(base_catalog.exercises_by_id)
    for item in extra_exercises:
        patched_by_id[item.exercise_id] = item
    patched_by_mod = dict(base_catalog.exercises_by_module)
    patched_by_mod["yu_6_1_1"] = extra_exercises
    patched_catalog = replace(
        base_catalog,
        exercises=base_catalog.exercises + extra_exercises,
        exercises_by_id=patched_by_id,
        exercises_by_module=patched_by_mod,
    )

    # 1) Main line (2) + accepted alternative (2) + partial line (1) + timedOut (0) = 5 / 24
    req = CurriculumSessionCreateRequest(
        session_id="sess-yu-uci-tree-01",
        module_id="yu_6_1_1",
        duration_sec=1200,
        attempts=[
            CurriculumExerciseAttempt(
                exercise_id="ex_yu_6_1_1_01",
                solved=True,
                submitted_uci_moves=["f1b5", "a7a6", "b5a4"],
            ),
            CurriculumExerciseAttempt(
                exercise_id="ex_yu_6_1_1_02",
                solved=True,
                submitted_uci_moves=["d2d4"],
            ),
            CurriculumExerciseAttempt(
                exercise_id="ex_yu_6_1_1_03",
                solved=False,
                submitted_uci_moves=["f1c4"],
            ),
            CurriculumExerciseAttempt(
                exercise_id="ex_yu_6_1_1_04",
                solved=True,
                timed_out=True,
                submitted_uci_moves=["f1b5", "a7a6", "b5a4"],
            ),
        ],
    )
    metrics = compute_session_metrics(yu_mod, req, patched_catalog)
    assert metrics.exam_points_earned == 5
    assert metrics.exam_points_max == 24
    assert metrics.score_100 == 21  # round(5 / 24 * 100) — never 5/8!

    # 2) Fallback scoring when pointsEarned is omitted: 8x2 + 1x1 + 3x0 = 17/24 (71%, 2*)
    fallback_attempts = [
        CurriculumExerciseAttempt(
            exercise_id=f"ex_yu_fb_{idx:02d}",
            solved=(idx <= 9),
            mistakes_count=(0 if idx <= 8 else 1),
        )
        for idx in range(1, 13)
    ]
    fb_req = CurriculumSessionCreateRequest(
        session_id="sess-yu-fallback-01",
        module_id="yu_6_1_1",
        duration_sec=1800,
        attempts=fallback_attempts,
    )
    fb_metrics = compute_session_metrics(yu_mod, fb_req, base_catalog)
    assert fb_metrics.exam_points_earned == 17
    assert fb_metrics.exam_points_max == 24
    assert fb_metrics.score_100 == 71
    assert fb_metrics.stars == 2


def test_chapter_exam_pass_cooldown_reset_and_expiry_lifecycle(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """AC-1 & AC-3: 12-puzzle pass (>=17), 21d cooldown (13-16), reset (<=12), & expiry."""
    client, storage = _build_client()
    headers = {"Authorization": "Bearer dev:yusupov-chapter@jodachess.org"}
    uid = client.get("/api/me", headers=headers).json()["uid"]
    _unlock_phase_6_for_user(storage, uid)

    # 1) Reset band: 12/24 (6x2 + 6x0) resets yu_6_1_1 to unlocked (0 stars, 0 bestScore)
    monkeypatch.setattr(app_module, "utc_now_iso", lambda: "2026-12-08T10:00:00Z")
    res_fail = client.post(
        "/api/curriculum/sessions",
        headers=headers,
        json={
            "sessionId": "sess-yu611-fail-12",
            "moduleId": "yu_6_1_1",
            "durationSec": 2400,
            "attempts": _build_12_puzzle_attempts(
                "yu_6_1_1",
                [2, 2, 2, 2, 2, 2, 0, 0, 0, 0, 0, 0],
            ),
        },
    )
    assert res_fail.status_code == 200
    body_fail = res_fail.json()
    assert body_fail["examPointsEarned"] == 12
    assert body_fail["examPointsMax"] == 24
    assert body_fail["score100"] == 50
    assert body_fail["passedGate"] is False
    assert body_fail["resetModuleIds"] == ["yu_6_1_1"]
    assert body_fail["cooldownUntil"] is None
    assert body_fail["progress"]["status"] == "unlocked"
    assert body_fail["progress"]["bestScore100"] == 0
    assert body_fail["progress"]["stars"] == 0

    # 2) Partial band: 16/24 (7x2 + 2x1 + 3x0) applies 21-day cooldown
    monkeypatch.setattr(app_module, "utc_now_iso", lambda: "2026-12-08T12:00:00Z")
    res_partial = client.post(
        "/api/curriculum/sessions",
        headers=headers,
        json={
            "sessionId": "sess-yu611-partial-16",
            "moduleId": "yu_6_1_1",
            "durationSec": 3000,
            "attempts": _build_12_puzzle_attempts(
                "yu_6_1_1",
                [2, 2, 2, 2, 2, 2, 2, 1, 1, 0, 0, 0],
            ),
        },
    )
    assert res_partial.status_code == 200
    body_partial = res_partial.json()
    assert body_partial["examPointsEarned"] == 16
    assert body_partial["score100"] == 67
    assert body_partial["stars"] == 1
    assert body_partial["passedGate"] is False
    assert body_partial["resetModuleIds"] == []
    assert body_partial["cooldownUntil"] == "2026-12-29T12:00:00Z"
    assert body_partial["progress"]["status"] == "cooldown"

    # 3) While cooldownUntil > now, PUT exam session and POST session both return 403 structured
    monkeypatch.setattr(app_module, "utc_now_iso", lambda: "2026-12-15T12:00:00Z")
    get_cd = client.get("/api/curriculum/exams/yu_6_1_1/session", headers=headers)
    assert get_cd.status_code == 200
    get_cd_body = get_cd.json()
    assert get_cd_body["cooldownActive"] is True
    assert get_cd_body["cooldownUntil"] == "2026-12-29T12:00:00Z"
    assert get_cd_body["cooldownRemainingSec"] == 14 * 86400

    put_cd = client.put(
        "/api/curriculum/exams/yu_6_1_1/session",
        headers=headers,
        json={"remainingSec": 3500, "answersByExerciseId": {}},
    )
    assert put_cd.status_code == 403
    put_cd_err = put_cd.json()
    assert put_cd_err["error"] == "ForbiddenError"
    assert put_cd_err["code"] == EXAM_COOLDOWN_ERROR_CODE
    assert put_cd_err["details"]["moduleId"] == "yu_6_1_1"
    assert put_cd_err["details"]["moduleCode"] == "YU-6.1.1"
    assert put_cd_err["details"]["cooldownUntil"] == "2026-12-29T12:00:00Z"
    assert put_cd_err["details"]["cooldownRemainingSec"] == 14 * 86400

    post_cd = client.post(
        "/api/curriculum/sessions",
        headers=headers,
        json={
            "sessionId": "sess-yu611-blocked-during-cd",
            "moduleId": "yu_6_1_1",
            "durationSec": 1800,
            "attempts": _build_12_puzzle_attempts("yu_6_1_1", [2] * 12),
        },
    )
    assert post_cd.status_code == 403
    post_cd_err = post_cd.json()
    assert post_cd_err["code"] == EXAM_COOLDOWN_ERROR_CODE
    assert post_cd_err["details"]["cooldownUntil"] == "2026-12-29T12:00:00Z"

    # 4) Once now >= cooldownUntil, GET projects unlocked (0 writes) & pass (17/24) masters!
    monkeypatch.setattr(app_module, "utc_now_iso", lambda: "2026-12-29T12:00:01Z")
    get_after_cd = client.get("/api/curriculum/exams/yu_6_1_1/session", headers=headers)
    assert get_after_cd.status_code == 200
    assert get_after_cd.json()["cooldownActive"] is False
    assert get_after_cd.json()["cooldownUntil"] is None

    phases_after_cd = client.get(
        "/api/curriculum/phases?phaseId=phase_6",
        headers=headers,
    ).json()
    yu611_entry = phases_after_cd["phases"][0]["modules"][0]
    assert yu611_entry["progress"]["status"] == "unlocked"

    # Save resumable checkpoint, then pass with 17/24 (8x2 + 1x1 + 3x0) -> deletes checkpoint
    put_ok = client.put(
        "/api/curriculum/exams/yu_6_1_1/session",
        headers=headers,
        json={
            "remainingSec": 2100,
            "answersByExerciseId": {
                "ex_yu_6_1_1_01": {
                    "uciMoves": ["e2e4"],
                    "partialPoints": 2,
                    "timeSpentSec": 120,
                    "submittedAt": "2026-12-29T12:05:00Z",
                }
            },
        },
    )
    assert put_ok.status_code == 200
    assert put_ok.json()["exists"] is True
    assert storage.get_exam_session(uid, "yu_6_1_1") is not None

    res_pass = client.post(
        "/api/curriculum/sessions",
        headers=headers,
        json={
            "sessionId": "sess-yu611-pass-17",
            "moduleId": "yu_6_1_1",
            "durationSec": 2500,
            "attempts": _build_12_puzzle_attempts(
                "yu_6_1_1",
                [2, 2, 2, 2, 2, 2, 2, 2, 1, 0, 0, 0],
            ),
        },
    )
    assert res_pass.status_code == 200
    body_pass = res_pass.json()
    assert body_pass["examPointsEarned"] == 17
    assert body_pass["score100"] == 71
    assert body_pass["stars"] == 2
    assert body_pass["passedGate"] is True
    assert body_pass["progress"]["status"] == "mastered"
    assert "yu_6_1_2" in body_pass["unlockedModuleIds"]
    # Grading cleans up the resumable exam session checkpoint
    assert storage.get_exam_session(uid, "yu_6_1_1") is None


def test_synthesis_24_puzzle_block_reset_and_idempotent_replay(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """AC-1: 24-puzzle synthesis clamps 0/1 points and resets full Book block on <=12/24."""
    client, storage = _build_client()
    headers = {"Authorization": "Bearer dev:yusupov-book@jodachess.org"}
    uid = client.get("/api/me", headers=headers).json()["uid"]
    _unlock_phase_6_for_user(storage, uid)
    _master_phase_6_modules(
        storage,
        uid,
        ["yu_6_1_1", "yu_6_1_2", "yu_6_1_3", "yu_6_1_4", "yu_6_1_5"],
    )

    # Even if client tries passing pointsEarned=2 on a 24-puzzle exam, clamped to 1 pt/puzzle!
    # 12 solved out of 24 => 12/24 (<= 12/24) => full Book 1 block reset!
    monkeypatch.setattr(app_module, "utc_now_iso", lambda: "2026-12-08T14:00:00Z")
    payload = {
        "sessionId": "sess-yu616-block-reset-01",
        "moduleId": "yu_6_1_6",
        "durationSec": 4800,
        "attempts": _build_24_puzzle_attempts(
            "yu_6_1_6",
            solved_count=12,
            points_override=2,
        ),
    }
    res = client.post("/api/curriculum/sessions", headers=headers, json=payload)
    assert res.status_code == 200
    body = res.json()
    assert body["examPointsEarned"] == 12
    assert body["examPointsMax"] == 24
    assert body["score100"] == 50
    assert body["passedGate"] is False
    assert body["resetModuleIds"] == [
        "yu_6_1_1",
        "yu_6_1_2",
        "yu_6_1_3",
        "yu_6_1_4",
        "yu_6_1_5",
        "yu_6_1_6",
    ]
    assert body["progress"]["status"] == "locked"

    # First module of the reset block is unlocked; modules 2..6 are locked with cleared mastery.
    p_first = storage.get_module_progress(uid, "yu_6_1_1")
    assert p_first is not None
    assert p_first.status == "unlocked"
    assert p_first.stars == 0
    assert p_first.best_score_100 == 0
    assert p_first.completed_at is None
    for locked_mid in ("yu_6_1_2", "yu_6_1_3", "yu_6_1_4", "yu_6_1_5", "yu_6_1_6"):
        prog = storage.get_module_progress(uid, locked_mid)
        assert prog is not None
        assert prog.status == "locked"
        assert prog.stars == 0
        assert prog.best_score_100 == 0

    # Idempotent replay of the exact reset submission succeeds without duplicate writes.
    replay = client.post("/api/curriculum/sessions", headers=headers, json=payload)
    assert replay.status_code == 200
    replay_body = replay.json()
    assert replay_body["idempotentReplay"] is True
    assert replay_body["examPointsEarned"] == 12


def test_grand_graduation_yu_6_3_18_thresholds_cooldown_reset_and_rapid_gate(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """AC-1: YU-6.3.18 needs >=18/24 + >=10 Rapid reviews; 30d CD on 14-17; <=13 resets."""
    client, storage = _build_client()
    headers = {"Authorization": "Bearer dev:grand-grad@jodachess.org"}
    uid = client.get("/api/me", headers=headers).json()["uid"]
    _unlock_phase_6_for_user(storage, uid)

    catalog = StaticJsonCatalogAdapter().get_catalog()
    all_p6_except_final = [
        m.module_id
        for m in catalog.modules_by_phase["phase_6"]
        if m.module_id != "yu_6_3_18"
    ]
    _master_phase_6_modules(storage, uid, all_p6_except_final)

    # 1) 18/24 with only 9 annotated Rapid games -> held in_progress (NO cooldown, NO reset!)
    storage.upsert_streak_state(
        UserStreakState(uid=uid, valid_self_reviews_count=9)
    )
    monkeypatch.setattr(app_module, "utc_now_iso", lambda: "2026-12-08T15:00:00Z")
    res_missing_rapid = client.post(
        "/api/curriculum/sessions",
        headers=headers,
        json={
            "sessionId": "sess-yu6318-need-rapid",
            "moduleId": "yu_6_3_18",
            "durationSec": 9000,
            "attempts": _build_24_puzzle_attempts("yu_6_3_18", solved_count=18),
        },
    )
    assert res_missing_rapid.status_code == 200
    body_mr = res_missing_rapid.json()
    assert body_mr["examPointsEarned"] == 18
    assert body_mr["passedGate"] is False
    assert body_mr["cooldownUntil"] is None
    assert body_mr["resetModuleIds"] == []
    assert body_mr["progress"]["status"] == "in_progress"
    assert "9/10" in body_mr["gateReason"]

    # 2) 17/24 on YU-6.3.18 -> partial band (14..17/24) triggers 30-day cooldown!
    monkeypatch.setattr(app_module, "utc_now_iso", lambda: "2026-12-08T16:00:00Z")
    res_cd30 = client.post(
        "/api/curriculum/sessions",
        headers=headers,
        json={
            "sessionId": "sess-yu6318-cd-30d",
            "moduleId": "yu_6_3_18",
            "durationSec": 9500,
            "attempts": _build_24_puzzle_attempts("yu_6_3_18", solved_count=17),
        },
    )
    assert res_cd30.status_code == 200
    body_cd30 = res_cd30.json()
    assert body_cd30["examPointsEarned"] == 17
    assert body_cd30["passedGate"] is False
    assert body_cd30["cooldownUntil"] == "2027-01-07T16:00:00Z"
    assert body_cd30["progress"]["status"] == "cooldown"

    # 3) After 30-day cooldown expires, 13/24 (<=13/24) triggers Book 9 reset (yu_6_3_13..18)!
    monkeypatch.setattr(app_module, "utc_now_iso", lambda: "2027-01-08T16:00:00Z")
    res_reset13 = client.post(
        "/api/curriculum/sessions",
        headers=headers,
        json={
            "sessionId": "sess-yu6318-reset-13",
            "moduleId": "yu_6_3_18",
            "durationSec": 9800,
            "attempts": _build_24_puzzle_attempts("yu_6_3_18", solved_count=13),
        },
    )
    assert res_reset13.status_code == 200
    body_r13 = res_reset13.json()
    assert body_r13["examPointsEarned"] == 13
    assert body_r13["passedGate"] is False
    assert body_r13["resetModuleIds"] == [
        "yu_6_3_13",
        "yu_6_3_14",
        "yu_6_3_15",
        "yu_6_3_16",
        "yu_6_3_17",
        "yu_6_3_18",
    ]
    p_prev_book = storage.get_module_progress(uid, "yu_6_3_12")
    p_book9_start = storage.get_module_progress(uid, "yu_6_3_13")
    p_book9_end = storage.get_module_progress(uid, "yu_6_3_18")
    assert p_prev_book is not None and p_prev_book.status == "mastered"
    assert p_book9_start is not None and p_book9_start.status == "unlocked"
    assert p_book9_end is not None and p_book9_end.status == "locked"

    # 4) Re-master Book 9, log 10th annotated Rapid game, pass 18/24 -> MASTERED + ACH-PH-08
    _master_phase_6_modules(
        storage,
        uid,
        ["yu_6_3_13", "yu_6_3_14", "yu_6_3_15", "yu_6_3_16", "yu_6_3_17"],
    )
    storage.upsert_streak_state(
        UserStreakState(uid=uid, valid_self_reviews_count=10)
    )
    monkeypatch.setattr(app_module, "utc_now_iso", lambda: "2027-01-20T16:00:00Z")
    res_grad = client.post(
        "/api/curriculum/sessions",
        headers=headers,
        json={
            "sessionId": "sess-yu6318-grand-pass",
            "moduleId": "yu_6_3_18",
            "durationSec": 9900,
            "attempts": _build_24_puzzle_attempts("yu_6_3_18", solved_count=18),
        },
    )
    assert res_grad.status_code == 200
    body_grad = res_grad.json()
    assert body_grad["examPointsEarned"] == 18
    assert body_grad["score100"] == 75
    assert body_grad["stars"] == 2
    assert body_grad["passedGate"] is True
    assert body_grad["progress"]["status"] == "mastered"
    assert any(b["badgeId"] == "ACH-PH-08" for b in body_grad["newlyUnlockedBadges"])

    # 5) Subsequent practice run below threshold preserves mastered status (no cooldown/reset)
    monkeypatch.setattr(app_module, "utc_now_iso", lambda: "2027-01-25T16:00:00Z")
    res_practice = client.post(
        "/api/curriculum/sessions",
        headers=headers,
        json={
            "sessionId": "sess-yu6318-practice-low",
            "moduleId": "yu_6_3_18",
            "durationSec": 3000,
            "attempts": _build_24_puzzle_attempts("yu_6_3_18", solved_count=10),
        },
    )
    assert res_practice.status_code == 200
    body_pr = res_practice.json()
    assert body_pr["progress"]["status"] == "mastered"
    assert body_pr["cooldownUntil"] is None
    assert body_pr["resetModuleIds"] == []


def test_exam_session_endpoints_validation_firestore_budget_and_delete(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """AC-2 & AC-3: GET/PUT/DELETE exam session endpoints, error guards & Firestore budget."""
    fake_db = _FakeFirestoreClient()
    fs_storage = FirestoreStorageAdapter(client=fake_db)
    client, _ = _build_client(storage=fs_storage)
    headers = {"Authorization": "Bearer dev:exam-http@jodachess.org"}
    uid = client.get("/api/me", headers=headers).json()["uid"]
    _unlock_phase_6_for_user(fs_storage, uid)

    # 404 unknown module
    res_missing = client.get(
        "/api/curriculum/exams/nonexistent_mod/session",
        headers=headers,
    )
    assert res_missing.status_code == 404
    # 422 non-exam module
    assert client.get("/api/curriculum/exams/mg_1_1_1/session", headers=headers).status_code == 422
    # 403 locked exam module (yu_6_1_2 requires yu_6_1_1 mastered)
    locked_put = client.put(
        "/api/curriculum/exams/yu_6_1_2/session",
        headers=headers,
        json={"remainingSec": 3500, "answersByExerciseId": {}},
    )
    assert locked_put.status_code == 403
    assert locked_put.json()["code"] is None

    # 422 remainingSec > module timeLimitSec (3600)
    overtime_put = client.put(
        "/api/curriculum/exams/yu_6_1_1/session",
        headers=headers,
        json={"remainingSec": 4000, "answersByExerciseId": {}},
    )
    assert overtime_put.status_code == 422

    # 422 partialPoints=2 rejected on 24-puzzle synthesis exam (max 1 pt/item)
    _master_phase_6_modules(
        fs_storage,
        uid,
        ["yu_6_1_1", "yu_6_1_2", "yu_6_1_3", "yu_6_1_4", "yu_6_1_5"],
    )
    bad_pts_put = client.put(
        "/api/curriculum/exams/yu_6_1_6/session",
        headers=headers,
        json={
            "remainingSec": 5000,
            "answersByExerciseId": {
                "ex_yu_6_1_6_01": {
                    "uciMoves": ["e2e4"],
                    "partialPoints": 2,
                    "timeSpentSec": 45,
                }
            },
        },
    )
    assert bad_pts_put.status_code == 422

    # GET performs 0 Firestore writes
    writes_before_get = dict(fake_db.writes)
    monkeypatch.setattr(app_module, "utc_now_iso", lambda: "2026-12-08T18:00:00Z")
    get_empty = client.get("/api/curriculum/exams/yu_6_1_1/session", headers=headers)
    assert get_empty.status_code == 200
    assert get_empty.json()["exists"] is False
    assert get_empty.json()["session"] is None
    assert get_empty.json()["totalLimitSec"] == 3600
    assert fake_db.writes == writes_before_get

    # PUT checkpoint 1 sets startedAt, PUT checkpoint 2 preserves startedAt
    put_1 = client.put(
        "/api/curriculum/exams/yu_6_1_1/session",
        headers=headers,
        json={
            "remainingSec": 3400,
            "answersByExerciseId": {
                "ex_yu_6_1_1_01": {
                    "uciMoves": ["e2e4", "e7e5"],
                    "partialPoints": 2,
                    "timeSpentSec": 200,
                    "submittedAt": "2026-12-08T18:03:20Z",
                }
            },
        },
    )
    assert put_1.status_code == 200
    assert put_1.json()["session"]["startedAt"] == "2026-12-08T18:00:00Z"
    assert fake_db.writes.get(USER_EXAM_SESSIONS_COLLECTION, 0) == 1

    monkeypatch.setattr(app_module, "utc_now_iso", lambda: "2026-12-08T18:10:00Z")
    put_2 = client.put(
        "/api/curriculum/exams/yu_6_1_1/session",
        headers=headers,
        json={
            "remainingSec": 2800,
            "answersByExerciseId": {
                "ex_yu_6_1_1_01": {
                    "uciMoves": ["e2e4", "e7e5"],
                    "partialPoints": 2,
                    "timeSpentSec": 200,
                    "submittedAt": "2026-12-08T18:03:20Z",
                }
            },
        },
    )
    assert put_2.status_code == 200
    assert put_2.json()["session"]["startedAt"] == "2026-12-08T18:00:00Z"
    assert put_2.json()["session"]["updatedAt"] == "2026-12-08T18:10:00Z"

    # DELETE cleans up session and reports deleted=True then False
    del_1 = client.delete("/api/curriculum/exams/yu_6_1_1/session", headers=headers)
    assert del_1.status_code == 200
    assert del_1.json() == {"moduleId": "yu_6_1_1", "deleted": True}
    del_2 = client.delete("/api/curriculum/exams/yu_6_1_1/session", headers=headers)
    assert del_2.status_code == 200
    assert del_2.json() == {"moduleId": "yu_6_1_1", "deleted": False}


def test_exam_anti_gaming_guards_and_release_gate() -> None:
    """AC-1: Reject duplicate exam exerciseIds, excess attempts, hints, and gated releases."""
    client_v030, _ = _build_client(active_releases=frozenset({"v0.2.0", "v0.3.0"}))
    headers = {"Authorization": "Bearer dev:exam-guards@jodachess.org"}
    res_gated = client_v030.get("/api/curriculum/exams/yu_6_1_1/session", headers=headers)
    assert res_gated.status_code == 403

    client, storage = _build_client()
    uid = client.get("/api/me", headers=headers).json()["uid"]
    _unlock_phase_6_for_user(storage, uid)

    # Duplicate exerciseId in exam attempts -> 422
    dup_res = client.post(
        "/api/curriculum/sessions",
        headers=headers,
        json={
            "sessionId": "sess-yu-dup-ex",
            "moduleId": "yu_6_1_1",
            "durationSec": 600,
            "attempts": [
                {"exerciseId": "ex_yu_dup_01", "solved": True, "pointsEarned": 2},
                {"exerciseId": "ex_yu_dup_01", "solved": True, "pointsEarned": 2},
            ],
        },
    )
    assert dup_res.status_code == 422

    # Excess attempts (>12 on 12-puzzle chapter exam) -> 422
    excess_res = client.post(
        "/api/curriculum/sessions",
        headers=headers,
        json={
            "sessionId": "sess-yu-excess-ex",
            "moduleId": "yu_6_1_1",
            "durationSec": 600,
            "attempts": [
                {"exerciseId": f"ex_yu_ex_{i:02d}", "solved": True, "pointsEarned": 2}
                for i in range(1, 14)
            ],
        },
    )
    assert excess_res.status_code == 422

    # Hints > 0 disqualifies exam even with 24/24 points
    hint_res = client.post(
        "/api/curriculum/sessions",
        headers=headers,
        json={
            "sessionId": "sess-yu-hints-disqualify",
            "moduleId": "yu_6_1_1",
            "durationSec": 1200,
            "hintsUsed": 1,
            "attempts": _build_12_puzzle_attempts("yu_6_1_1", [2] * 12),
        },
    )
    assert hint_res.status_code == 200
    assert hint_res.json()["passedGate"] is False
    assert "hint limit" in hint_res.json()["gateReason"].lower()


def test_phase6_unlock_via_woodpecker_cycles_enables_exam_session_and_grading() -> None:
    """Phase 6 unlocks via verified Cycle 6 woodpecker_cycles + WP-5.4.6 without WP-5.3.6 doc."""
    client, storage = _build_client()
    headers = {"Authorization": "Bearer dev:wp-cycle-unlock@jodachess.org"}
    uid = client.get("/api/me", headers=headers).json()["uid"]

    storage.upsert_module_progress(
        UserModuleProgress(
            uid=uid,
            module_id="wp_5_4_6",
            phase_id="phase_5",
            status="mastered",
            best_score_100=90,
            stars=3,
        )
    )
    storage.upsert_woodpecker_cycle(
        WoodpeckerCycleRecord(
            id=f"{uid}__c6",
            uid=uid,
            cycle_number=6,
            status="completed",
            deck_size=700,
            completed_count=700,
            correct_count=620,
            accuracy_pct=88.6,
            target_window_hours=24,
            started_at="2026-12-07T08:00:00Z",
            completed_at="2026-12-07T20:00:00Z",
            updated_at="2026-12-07T20:00:00Z",
        )
    )

    put_res = client.put(
        "/api/curriculum/exams/yu_6_1_1/session",
        headers=headers,
        json={"remainingSec": 3500, "answersByExerciseId": {}},
    )
    assert put_res.status_code == 200
    assert put_res.json()["exists"] is True

    post_res = client.post(
        "/api/curriculum/sessions",
        headers=headers,
        json={
            "sessionId": "sess-yu611-via-wp-cycle",
            "moduleId": "yu_6_1_1",
            "durationSec": 2100,
            "attempts": _build_12_puzzle_attempts(
                "yu_6_1_1",
                [2, 2, 2, 2, 2, 2, 2, 2, 2, 0, 0, 0],
            ),
        },
    )
    assert post_res.status_code == 200
    assert post_res.json()["passedGate"] is True
    assert post_res.json()["examPointsEarned"] == 18

