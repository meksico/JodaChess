"""Unit, HTTP API, write-budget, and adapter-parity tests for Woodpecker cycles (#69)."""

from __future__ import annotations

from datetime import datetime, timedelta, timezone

import pytest
from fastapi.testclient import TestClient

from jodachess.adapters.deterministic_coach import DeterministicCoachAdapter
from jodachess.adapters.dev_auth import DevAuthAdapter
from jodachess.adapters.firestore_storage import FirestoreStorageAdapter
from jodachess.adapters.memory_storage import InMemoryStorageAdapter
from jodachess.adapters.static_catalog import StaticJsonCatalogAdapter
from jodachess.config import Settings
from jodachess.domain.exceptions import InvalidQueryError
from jodachess.domain.models import (
    WoodpeckerBatchCreateRequest,
    WoodpeckerCycleRecord,
    WoodpeckerPuzzleAttempt,
)
from jodachess.domain.woodpecker_engine import (
    WOODPECKER_MAX_BOTTLENECK_IDS,
    WOODPECKER_TARGET_WINDOW_HOURS,
    build_woodpecker_cycles_list_response,
    extract_bottleneck_ids,
    get_target_window_hours,
    get_window_compression_factor,
    plan_woodpecker_batch,
    project_woodpecker_cycle,
    validate_cycle_number,
)
from jodachess.presentation.app import create_app
from jodachess.presentation.dependencies import AppContainer
from tests.test_firebase_and_firestore import _FakeFirestoreClient


def _make_memory_client() -> TestClient:
    """Create a TestClient backed by InMemoryStorageAdapter and DevAuthAdapter."""
    settings = Settings(
        auth_provider="dev",
        storage_provider="memory",
        coach_provider="deterministic",
    )
    app = create_app(settings=settings)
    return TestClient(app)


def _make_firestore_client() -> tuple[TestClient, _FakeFirestoreClient]:
    """Create a TestClient backed by FirestoreStorageAdapter + _FakeFirestoreClient."""
    fake_db = _FakeFirestoreClient()
    settings = Settings(
        auth_provider="dev",
        storage_provider="firestore",
        coach_provider="deterministic",
    )
    container = AppContainer(
        settings=settings,
        auth=DevAuthAdapter(),
        storage=FirestoreStorageAdapter(client=fake_db),
        coach=DeterministicCoachAdapter(),
        catalog=StaticJsonCatalogAdapter(),
    )
    return TestClient(create_app(settings=settings, container=container)), fake_db


def _build_attempts(
    start_idx: int,
    count: int,
    *,
    time_ms: int = 12000,
    miss_every: int = 0,
    blind_indices: set[int] | None = None,
) -> list[dict[str, object]]:
    """Generate deterministic Woodpecker puzzle attempt dicts for HTTP requests."""
    blind_set = blind_indices or set()
    rows: list[dict[str, object]] = []
    for offset in range(count):
        idx = start_idx + offset
        is_blind = idx in blind_set
        is_miss = is_blind or (miss_every > 0 and idx % miss_every == 0)
        rows.append(
            {
                "exerciseId": f"wp_core_{idx:03d}",
                "deckIndex": idx,
                "solved": not is_miss,
                "firstTry": not is_miss,
                "timeSpentMs": 800 if is_blind else time_ms + (idx % 7) * 500,
                "wrongMovesCount": 1 if is_miss else 0,
            }
        )
    return rows


def test_window_validation_and_compression_schedule() -> None:
    """Verify exact 7-cycle compression windows (672h->6h) and invalid cycle guards."""
    expected_hours = {1: 672, 2: 336, 3: 168, 4: 84, 5: 48, 6: 24, 7: 6}
    assert dict(WOODPECKER_TARGET_WINDOW_HOURS) == expected_hours
    for cycle_num, hours in expected_hours.items():
        assert validate_cycle_number(cycle_num) == cycle_num
        assert get_target_window_hours(cycle_num) == hours

    assert get_window_compression_factor(1) == 1.0
    assert get_window_compression_factor(2) == 2.0
    assert get_window_compression_factor(3) == 4.0
    assert get_window_compression_factor(4) == 8.0
    assert get_window_compression_factor(5) == 14.0
    assert get_window_compression_factor(6) == 28.0
    assert get_window_compression_factor(7) == 112.0

    for invalid in (0, -1, 8, 99, True, False):
        with pytest.raises(InvalidQueryError):
            validate_cycle_number(invalid)


def test_bottleneck_extraction_slowest_15_pct_plus_missed_capped_150() -> None:
    """Bottleneck IDs prioritize missed puzzles + slowest 15% and cap at <= 150 IDs."""
    # Small deterministic set: 20 puzzles -> slowest 15% = ceil(3.0) = 3 slowest
    timings = {f"wp_p_{i:02d}": (i + 1) * 1000 for i in range(1, 21)}
    missed = ["wp_p_02", "wp_p_05", "wp_p_20"]
    extracted = extract_bottleneck_ids(timings, missed)
    # Missed ordered slowest-first: wp_p_20 (21s), wp_p_05 (6s), wp_p_02 (3s)
    # Remaining slowest 15% (top 3 are wp_p_20, wp_p_19, wp_p_18): wp_p_19, wp_p_18
    assert extracted == ["wp_p_20", "wp_p_05", "wp_p_02", "wp_p_19", "wp_p_18"]

    # Full 700-puzzle deck with 200 misses must cap strictly at 150 IDs
    full_timings = {f"wp_core_{i:03d}": i * 100 for i in range(1, 701)}
    many_missed = [f"wp_core_{i:03d}" for i in range(1, 201)]
    capped = extract_bottleneck_ids(full_timings, many_missed)
    assert len(capped) == WOODPECKER_MAX_BOTTLENECK_IDS == 150
    assert capped[0] == "wp_core_200"


def test_blind_guess_detection_and_window_expiration_projection() -> None:
    """Detect <1.5s wrong spam streaks and project expired windows with zero writes."""
    start_iso = "2026-12-01T10:00:00Z"
    req = WoodpeckerBatchCreateRequest(
        batch_id="wp-c6-batch-001",
        deck_size=10,
        attempts=[
            WoodpeckerPuzzleAttempt(
                exercise_id="wp_c6_001",
                solved=True,
                first_try=True,
                time_spent_ms=900,  # Fast correct solve is NOT blind guessing
            ),
            WoodpeckerPuzzleAttempt(
                exercise_id="wp_c6_002",
                solved=False,
                first_try=False,
                time_spent_ms=700,
                wrong_moves_count=1,
            ),
            WoodpeckerPuzzleAttempt(
                exercise_id="wp_c6_003",
                solved=True,
                first_try=False,
                time_spent_ms=1100,
                wrong_moves_count=1,
            ),
            WoodpeckerPuzzleAttempt(
                exercise_id="wp_c6_004",
                solved=False,
                first_try=False,
                time_spent_ms=1499,
                wrong_moves_count=2,
            ),
        ],
    )
    plan = plan_woodpecker_batch(
        uid="u-blind",
        cycle_number=6,
        request=req,
        existing_cycle=None,
        cycle1_cycle=None,
        now_iso=start_iso,
    )
    assert plan.should_write is True
    assert plan.response.blind_guess_detected_in_batch == 3
    assert plan.response.blind_guess_warning is True
    assert plan.cycle.blind_guess_count == 3
    assert plan.cycle.correct_count == 1
    assert plan.cycle.accuracy_pct == 25.0
    assert plan.cycle.target_window_hours == 24
    assert plan.cycle.window_deadline_at == "2026-12-02T10:00:00Z"

    # Project 25 hours later -> Cycle 6 (24h window) projects as expired without mutation
    after_deadline = datetime(2026, 12, 2, 11, 0, 0, tzinfo=timezone.utc)
    projected = project_woodpecker_cycle(plan.cycle, now_utc=after_deadline)
    assert projected.status == "expired"
    assert projected.window_remaining_sec == 0

    # Late batch submitted after 24h deadline marks cycle expired while preserving work
    late_req = WoodpeckerBatchCreateRequest(
        batch_id="wp-c6-batch-002",
        deck_size=10,
        attempts=[
            WoodpeckerPuzzleAttempt(
                exercise_id="wp_c6_005",
                solved=True,
                first_try=True,
                time_spent_ms=5000,
            ),
        ],
    )
    late_plan = plan_woodpecker_batch(
        uid="u-blind",
        cycle_number=6,
        request=late_req,
        existing_cycle=plan.cycle,
        cycle1_cycle=None,
        now_iso="2026-12-02T11:00:00Z",
    )
    assert late_plan.cycle.status == "expired"
    assert late_plan.response.cycle_expired_now is True
    assert late_plan.cycle.completed_count == 5

    # Further batch on expired cycle fails unless resetCycle=True
    retry_req = WoodpeckerBatchCreateRequest(
        batch_id="wp-c6-batch-003",
        deck_size=10,
        attempts=[
            WoodpeckerPuzzleAttempt(
                exercise_id="wp_c6_006",
                solved=True,
                first_try=True,
                time_spent_ms=5000,
            ),
        ],
    )
    with pytest.raises(InvalidQueryError):
        plan_woodpecker_batch(
            uid="u-blind",
            cycle_number=6,
            request=retry_req,
            existing_cycle=late_plan.cycle,
            cycle1_cycle=None,
            now_iso="2026-12-02T12:00:00Z",
        )

    # Restarting with resetCycle=True opens a fresh 24h window and wipes old timings
    reset_req = WoodpeckerBatchCreateRequest(
        batch_id="wp-c6-reset-001",
        deck_size=10,
        reset_cycle=True,
        attempts=[
            WoodpeckerPuzzleAttempt(
                exercise_id="wp_c6_001",
                solved=True,
                first_try=True,
                time_spent_ms=4000,
            ),
        ],
    )
    reset_plan = plan_woodpecker_batch(
        uid="u-blind",
        cycle_number=6,
        request=reset_req,
        existing_cycle=late_plan.cycle,
        cycle1_cycle=None,
        now_iso="2026-12-02T12:00:00Z",
    )
    assert reset_plan.cycle.status == "in_progress"
    assert reset_plan.cycle.completed_count == 1
    assert reset_plan.cycle.started_at == "2026-12-02T12:00:00Z"
    assert list(reset_plan.cycle.exercise_timings_ms.keys()) == ["wp_c6_001"]


def test_full_700_puzzle_cycle_within_firestore_write_budget_and_idempotency() -> None:
    """700 puzzles in 14x50 batches uses <=2 writes/batch, <=20 writes/cycle, 0 on replay."""
    client, fake_db = _make_firestore_client()

    # Initial GET returns empty cycles + 7 static window specs with 0 writes
    init_resp = client.get("/api/woodpecker/cycles")
    assert init_resp.status_code == 200
    init_body = init_resp.json()
    assert init_body["cycles"] == []
    assert init_body["recommendedNextCycleNumber"] == 1
    assert len(init_body["targetWindows"]) == 7
    assert [w["targetWindowHours"] for w in init_body["targetWindows"]] == [
        672,
        336,
        168,
        84,
        48,
        24,
        6,
    ]
    assert fake_db.writes == {}

    total_cycle_writes = 0
    for batch_idx in range(14):
        start_num = batch_idx * 50 + 1
        fake_db.writes.clear()
        payload = {
            "batchId": f"wp-c1-b{batch_idx + 1:03d}",
            "deckSize": 700,
            "attempts": _build_attempts(start_num, 50, time_ms=20000, miss_every=10),
        }
        res = client.post("/api/woodpecker/cycles/1/batch", json=payload)
        assert res.status_code == 200, res.text
        body = res.json()
        assert body["idempotentReplay"] is False
        assert body["acceptedAttemptsCount"] == 50

        batch_writes = sum(fake_db.writes.values())
        assert batch_writes <= 2, f"Batch {batch_idx + 1} exceeded <=2 writes: {fake_db.writes}"
        if batch_idx > 0:
            assert batch_writes == 1
        total_cycle_writes += fake_db.writes.get("woodpecker_cycles", 0)

    assert total_cycle_writes == 14
    assert total_cycle_writes <= 20

    # Replaying both the latest batch and an earlier batch performs 0 Firestore writes
    for replay_idx in (13, 2):
        fake_db.writes.clear()
        replay_payload = {
            "batchId": f"wp-c1-b{replay_idx + 1:03d}",
            "deckSize": 700,
            "attempts": _build_attempts(replay_idx * 50 + 1, 50, time_ms=20000, miss_every=10),
        }
        replay_res = client.post("/api/woodpecker/cycles/1/batch", json=replay_payload)
        assert replay_res.status_code == 200
        replay_body = replay_res.json()
        assert replay_body["idempotentReplay"] is True
        assert replay_body["acceptedAttemptsCount"] == 0
        assert replay_body["cycle"]["completedCount"] == 700
        assert replay_body["cycle"]["batchCheckpointsCount"] == 14
        assert fake_db.writes == {}

    # GET /api/woodpecker/cycles uses Composite Index #7 query with 0 full scans & 0 writes
    fake_db.writes.clear()
    fake_db.full_scans.clear()
    list_res = client.get("/api/woodpecker/cycles")
    assert list_res.status_code == 200
    list_body = list_res.json()
    assert fake_db.writes == {}
    assert fake_db.full_scans == {}
    assert len(list_body["cycles"]) == 1
    c1 = list_body["cycles"][0]
    assert c1["id"].endswith("__c1")
    assert c1["id"] == f"{c1['uid']}__c1"
    assert c1["status"] == "completed"
    assert c1["completedCount"] == 700
    assert c1["correctCount"] == 630
    assert c1["accuracyPct"] == 90.0
    assert c1["batchCheckpointsCount"] == 14
    assert c1["speedCompressionRatio"] == 1.0
    assert len(c1["bottleneckIds"]) <= 150
    assert list_body["latestCompletedCycleNumber"] == 1
    assert list_body["recommendedNextCycleNumber"] == 2
    assert list_body["singleDaySprintVerified"] is False


def test_speed_compression_ratio_ordering_and_adapter_parity() -> None:
    """InMemory and Firestore return identical cycle compression telemetry & DESC order."""
    mem_client = _make_memory_client()
    fs_client, fake_db = _make_firestore_client()

    # Cycle 1: 10-puzzle mini deck @ 30s/puzzle, 80% accuracy
    c1_payload = {
        "batchId": "wp-parity-c1-01",
        "deckSize": 10,
        "activeElapsedSec": 300,
        "attempts": _build_attempts(1, 10, time_ms=30000, miss_every=5),
    }
    # Cycle 6 (24h sprint): same 10-puzzle deck @ 10s/puzzle (3.0x faster!), 90% accuracy
    c6_payload = {
        "batchId": "wp-parity-c6-01",
        "deckSize": 10,
        "activeElapsedSec": 100,
        "attempts": _build_attempts(1, 10, time_ms=10000, miss_every=10),
    }

    mem_c1 = mem_client.post("/api/woodpecker/cycles/1/batch", json=c1_payload)
    fs_c1 = fs_client.post("/api/woodpecker/cycles/1/batch", json=c1_payload)
    assert mem_c1.status_code == 200
    assert fs_c1.status_code == 200
    assert mem_c1.json()["cycle"]["accuracyPct"] == fs_c1.json()["cycle"]["accuracyPct"] == 80.0

    mem_c6 = mem_client.post("/api/woodpecker/cycles/6/batch", json=c6_payload)
    fs_c6 = fs_client.post("/api/woodpecker/cycles/6/batch", json=c6_payload)
    assert mem_c6.status_code == 200
    assert fs_c6.status_code == 200

    for resp in (mem_c6.json(), fs_c6.json()):
        assert resp["cycle"]["status"] == "completed"
        assert resp["cycle"]["speedCompressionRatio"] == 3.0
        assert resp["windowCompressionFactor"] == 28.0
        assert resp["accuracyDeltaVsCycle1"] == 10.0
        assert resp["cycleCompletedNow"] is True

    mem_list = mem_client.get("/api/woodpecker/cycles").json()
    fs_list = fs_client.get("/api/woodpecker/cycles").json()
    assert fake_db.full_scans == {}

    # Both ordered cycleNumber DESC: [6, 1]
    assert [c["cycleNumber"] for c in mem_list["cycles"]] == [6, 1]
    assert [c["cycleNumber"] for c in fs_list["cycles"]] == [6, 1]
    assert mem_list["bestSpeedCompressionRatio"] == fs_list["bestSpeedCompressionRatio"] == 3.0
    assert mem_list["cycle1BaselineAvgSec"] == fs_list["cycle1BaselineAvgSec"] == 30.0
    assert mem_list["singleDaySprintVerified"] is True
    assert fs_list["singleDaySprintVerified"] is True
    assert mem_list["latestCompletedCycleNumber"] == 6
    assert fs_list["latestCompletedCycleNumber"] == 6
    assert mem_list["recommendedNextCycleNumber"] == 7
    assert fs_list["recommendedNextCycleNumber"] == 7
    assert mem_list["bottleneckQueueIds"] == fs_list["bottleneckQueueIds"]


def test_woodpecker_api_validation_errors_and_duplicate_skipping() -> None:
    """Reject out-of-range cycles, duplicate batch IDs, deck mismatches, and capacity overflow."""
    client = _make_memory_client()

    # Invalid cycleNumber (0 and 8) -> HTTP 422 InvalidQueryError
    bad_payload = {
        "batchId": "wp-invalid-001",
        "deckSize": 10,
        "attempts": _build_attempts(1, 2),
    }
    assert client.post("/api/woodpecker/cycles/0/batch", json=bad_payload).status_code == 422
    assert client.post("/api/woodpecker/cycles/8/batch", json=bad_payload).status_code == 422

    # Duplicate exerciseId within same batch -> HTTP 422
    dup_in_batch = {
        "batchId": "wp-dup-batch-1",
        "deckSize": 10,
        "attempts": [
            {"exerciseId": "wp_core_001", "solved": True, "timeSpentMs": 5000},
            {"exerciseId": "wp_core_001", "solved": False, "timeSpentMs": 6000},
        ],
    }
    assert client.post("/api/woodpecker/cycles/1/batch", json=dup_in_batch).status_code == 422

    # First valid batch of 3 puzzles in 5-puzzle deck
    first = client.post(
        "/api/woodpecker/cycles/1/batch",
        json={
            "batchId": "wp-valid-001",
            "deckSize": 5,
            "attempts": _build_attempts(1, 3),
        },
    )
    assert first.status_code == 200
    assert first.json()["cycle"]["completedCount"] == 3

    # Mismatched deckSize mid-cycle -> HTTP 422
    mismatch = client.post(
        "/api/woodpecker/cycles/1/batch",
        json={
            "batchId": "wp-mismatch-002",
            "deckSize": 10,
            "attempts": _build_attempts(4, 2),
        },
    )
    assert mismatch.status_code == 422

    # Overlap with exercise 3 skipped cleanly; exercises 4 & 5 finish the 5-puzzle deck
    second = client.post(
        "/api/woodpecker/cycles/1/batch",
        json={
            "batchId": "wp-overlap-002",
            "deckSize": 5,
            "attempts": _build_attempts(3, 3),
        },
    )
    assert second.status_code == 200
    sec_body = second.json()
    assert sec_body["acceptedAttemptsCount"] == 2
    assert sec_body["duplicateExercisesSkipped"] == 1
    assert sec_body["cycle"]["completedCount"] == 5
    assert sec_body["cycle"]["status"] == "completed"

    # Submitting another batch to completed cycle without resetCycle=True -> HTTP 422
    extra = client.post(
        "/api/woodpecker/cycles/1/batch",
        json={
            "batchId": "wp-after-done-003",
            "deckSize": 5,
            "attempts": _build_attempts(6, 1),
        },
    )
    assert extra.status_code == 422


def test_list_response_projection_marks_stale_cycle_expired() -> None:
    """build_woodpecker_cycles_list_response projects stale in_progress cycles as expired."""
    started = datetime(2026, 11, 1, 0, 0, 0, tzinfo=timezone.utc)
    stale = WoodpeckerCycleRecord(
        id="u1__c5",
        uid="u1",
        cycle_number=5,
        status="in_progress",
        deck_size=100,
        completed_count=40,
        correct_count=32,
        accuracy_pct=80.0,
        target_window_hours=48,
        active_elapsed_sec=400,
        batch_checkpoints_count=1,
        bottleneck_ids=["wp_core_001"],
        started_at=started.strftime("%Y-%m-%dT%H:%M:%SZ"),
        updated_at=started.strftime("%Y-%m-%dT%H:%M:%SZ"),
    )
    summary = build_woodpecker_cycles_list_response(
        [stale],
        now_utc=started + timedelta(hours=50),
    )
    assert summary.cycles[0].status == "expired"
    assert summary.cycles[0].window_remaining_sec == 0
    assert summary.active_cycle_number is None


def test_storage_adapters_woodpecker_direct_parity_and_user_isolation() -> None:
    """Direct StoragePort methods isolate users and preserve identical DESC order."""
    mem = InMemoryStorageAdapter()
    fake_db = _FakeFirestoreClient()
    fs = FirestoreStorageAdapter(client=fake_db)

    for adapter in (mem, fs):
        for uid, cycles in (("u-alpha", (1, 3, 2)), ("u-beta", (1, 4))):
            for c_num in cycles:
                rec = WoodpeckerCycleRecord(
                    id=f"{uid}__c{c_num}",
                    uid=uid,
                    cycle_number=c_num,
                    status="in_progress",
                    deck_size=700,
                    completed_count=50,
                    correct_count=42,
                    accuracy_pct=84.0,
                    target_window_hours=get_target_window_hours(c_num),
                    active_elapsed_sec=600,
                    batch_checkpoints_count=1,
                    bottleneck_ids=[f"wp_{c_num}_001"],
                    started_at="2026-12-08T08:00:00Z",
                    updated_at="2026-12-08T08:10:00Z",
                )
                adapter.upsert_woodpecker_cycle(rec)

    mem_alpha = mem.list_woodpecker_cycles("u-alpha")
    fs_alpha = fs.list_woodpecker_cycles("u-alpha")
    assert [c.cycle_number for c in mem_alpha] == [3, 2, 1]
    assert [c.cycle_number for c in fs_alpha] == [3, 2, 1]
    assert [c.model_dump(by_alias=True) for c in mem_alpha] == [
        c.model_dump(by_alias=True) for c in fs_alpha
    ]

    assert mem.get_woodpecker_cycle("u-beta", 4) == fs.get_woodpecker_cycle("u-beta", 4)
    assert mem.get_woodpecker_cycle("u-alpha", 4) is None
    assert fs.get_woodpecker_cycle("u-alpha", 4) is None


def test_bottleneck_modules_prioritize_live_woodpecker_telemetry() -> None:
    """GET /api/curriculum/modules/wp_5_2_2 & wp_5_3_3 draw live missed/>15s items first (#72)."""
    client = _make_memory_client()

    # Fetch first 2 Batch A core exercises via wp_5_1_3
    mod_a = client.get("/api/curriculum/modules/wp_5_1_3")
    assert mod_a.status_code == 200
    batch_a = mod_a.json()["exercises"]
    ex_missed = batch_a[0]["exerciseId"]
    ex_outlier = batch_a[1]["exerciseId"]
    ex_fast = batch_a[2]["exerciseId"]

    res = client.post(
        "/api/woodpecker/cycles/1/batch",
        json={
            "batchId": "wp-bn-live-001",
            "deckSize": 700,
            "attempts": [
                {
                    "exerciseId": ex_missed,
                    "deckIndex": 1,
                    "solved": False,
                    "firstTry": False,
                    "timeSpentMs": 5_000,
                    "wrongMovesCount": 1,
                    "blindGuessFlagged": False,
                },
                {
                    "exerciseId": ex_outlier,
                    "deckIndex": 2,
                    "solved": True,
                    "firstTry": True,
                    "timeSpentMs": 22_000,
                    "wrongMovesCount": 0,
                    "blindGuessFlagged": False,
                },
                {
                    "exerciseId": ex_fast,
                    "deckIndex": 3,
                    "solved": True,
                    "firstTry": True,
                    "timeSpentMs": 3_000,
                    "wrongMovesCount": 0,
                    "blindGuessFlagged": False,
                },
            ],
        },
    )
    assert res.status_code == 200

    # WP-5.2.2 puts missed + slowest 15% from Batch A at the very front of the 80-item draw
    res_522 = client.get("/api/curriculum/modules/wp_5_2_2")
    assert res_522.status_code == 200
    ids_522 = [ex["exerciseId"] for ex in res_522.json()["exercises"]]
    assert ids_522[0] == ex_missed
    assert ex_outlier in ids_522[:5]

    # WP-5.3.3 puts >15s outlier first, followed by missed item
    res_533 = client.get("/api/curriculum/modules/wp_5_3_3")
    assert res_533.status_code == 200
    ids_533 = [ex["exerciseId"] for ex in res_533.json()["exercises"]]
    assert ids_533[0] == ex_outlier
    assert ids_533[1] == ex_missed
