"""Tests for Story #35: Curriculum models, static JSON catalog, Mistake Vault & sessions."""

from __future__ import annotations

import json
from pathlib import Path

import pytest
from fastapi.testclient import TestClient

from jodachess.adapters.deterministic_coach import DeterministicCoachAdapter
from jodachess.adapters.dev_auth import DevAuthAdapter
from jodachess.adapters.firestore_storage import FirestoreStorageAdapter
from jodachess.adapters.memory_storage import InMemoryStorageAdapter
from jodachess.adapters.static_catalog import StaticJsonCatalogAdapter
from jodachess.config import Settings
from jodachess.domain.catalog_schemas import (
    GateRule,
    LocalizedText,
    SkillWeights5D,
    StarRubric,
)
from jodachess.domain.curriculum_catalog import (
    CurriculumCatalog,
    CurriculumPhase,
    LessonBlock,
    Module,
    build_bootstrap_catalog,
    load_curriculum_catalog_from_dir,
)
from jodachess.domain.exceptions import AdapterConfigurationError
from jodachess.domain.models import (
    CurriculumExerciseAttempt,
    CurriculumSessionCreateRequest,
    UserExerciseState,
    UserModuleProgress,
)
from jodachess.domain.progression_gate import (
    SessionScoreMetrics,
    compute_stars,
    evaluate_exit_gate,
)
from jodachess.ports.storage import StoragePort
from jodachess.presentation.app import create_app
from jodachess.presentation.dependencies import AppContainer
from tests.test_firebase_and_firestore import _FakeFirestoreClient


def _write_catalog_bundles(target_dir: Path, catalog: CurriculumCatalog) -> None:
    """Serialize a CurriculumCatalog into the 6 canonical static JSON files."""
    target_dir.mkdir(parents=True, exist_ok=True)
    p1_exercises = [ex for ex in catalog.exercises if ex.phase_id == "phase_1"]
    p2_exercises = [ex for ex in catalog.exercises if ex.phase_id == "phase_2"]

    bundles = {
        "phases.json": {
            "schemaVersion": catalog.schema_version,
            "catalogRevision": catalog.catalog_revision,
            "phases": [item.model_dump(by_alias=True) for item in catalog.phases],
        },
        "modules.json": {
            "schemaVersion": catalog.schema_version,
            "catalogRevision": catalog.catalog_revision,
            "modules": [item.model_dump(by_alias=True) for item in catalog.modules],
        },
        "lessons_p1_p2.json": {
            "schemaVersion": catalog.schema_version,
            "catalogRevision": catalog.catalog_revision,
            "lessons": [item.model_dump(by_alias=True) for item in catalog.lessons],
        },
        "exercises_p1.json": {
            "schemaVersion": catalog.schema_version,
            "catalogRevision": catalog.catalog_revision,
            "exercises": [item.model_dump(by_alias=True) for item in p1_exercises],
        },
        "exercises_p2.json": {
            "schemaVersion": catalog.schema_version,
            "catalogRevision": catalog.catalog_revision,
            "exercises": [item.model_dump(by_alias=True) for item in p2_exercises],
        },
        "badges.json": {
            "schemaVersion": catalog.schema_version,
            "catalogRevision": catalog.catalog_revision,
            "badges": [item.model_dump(by_alias=True) for item in catalog.badges],
        },
    }
    for filename, payload in bundles.items():
        (target_dir / filename).write_text(
            json.dumps(payload, indent=2, ensure_ascii=False),
            encoding="utf-8",
        )


def _make_app_client(
    storage: StoragePort,
    *,
    catalog_dir: Path | None = None,
) -> TestClient:
    """Build a TestClient backed by the provided StoragePort and StaticJsonCatalogAdapter."""
    settings = Settings(catalog_dir=catalog_dir)
    container = AppContainer(
        settings=settings,
        auth=DevAuthAdapter(),
        storage=storage,
        coach=DeterministicCoachAdapter(),
        catalog=StaticJsonCatalogAdapter(catalog_dir=catalog_dir),
    )
    app = create_app(settings=settings, container=container)
    return TestClient(app)


def test_static_json_catalog_loader_loads_validates_and_rejects_broken_refs(
    tmp_path: Path,
) -> None:
    """StaticJsonCatalogAdapter loads all 6 JSON bundles and enforces cross-file integrity."""
    bootstrap = build_bootstrap_catalog()
    _write_catalog_bundles(tmp_path, bootstrap)

    loaded = load_curriculum_catalog_from_dir(tmp_path)
    assert loaded.schema_version == "v1"
    assert loaded.catalog_revision == bootstrap.catalog_revision
    assert loaded.etag.startswith('"v1-')
    assert loaded.etag == load_curriculum_catalog_from_dir(tmp_path).etag
    assert len(loaded.phases) == 6
    assert isinstance(loaded.phases[0], CurriculumPhase)
    assert isinstance(loaded.modules[0], Module)
    assert isinstance(loaded.lessons[0], LessonBlock)
    assert loaded.phases[0].title.en and loaded.phases[0].title.uk

    adapter = StaticJsonCatalogAdapter(catalog_dir=tmp_path)
    assert adapter.etag() == loaded.etag
    assert adapter.get_phase("phase_1") is not None
    assert adapter.get_module("mg_1_1_1") is not None
    assert len(adapter.get_lessons("mg_1_1_1")) == 1
    assert len(adapter.get_exercises("st_2_1_1")) == 2
    assert adapter.get_exercise("ex_st_2_1_1_001") is not None
    assert len(adapter.list_badges()) == 1
    assert len(adapter.list_modules("phase_2")) == 2

    # Missing file -> AdapterConfigurationError
    missing_dir = tmp_path / "missing_bundle"
    _write_catalog_bundles(missing_dir, bootstrap)
    (missing_dir / "badges.json").unlink()
    with pytest.raises(AdapterConfigurationError, match="Missing static catalog bundle"):
        load_curriculum_catalog_from_dir(missing_dir)

    # Broken lesson -> unknown moduleId reference
    bad_ref_dir = tmp_path / "bad_ref"
    _write_catalog_bundles(bad_ref_dir, bootstrap)
    lessons_raw = json.loads((bad_ref_dir / "lessons_p1_p2.json").read_text(encoding="utf-8"))
    lessons_raw["lessons"][0]["moduleId"] = "nonexistent_mod"
    (bad_ref_dir / "lessons_p1_p2.json").write_text(
        json.dumps(lessons_raw),
        encoding="utf-8",
    )
    with pytest.raises(AdapterConfigurationError, match="unknown moduleId"):
        load_curriculum_catalog_from_dir(bad_ref_dir)

    # Duplicate exerciseId across exercises_p1.json and exercises_p2.json
    dup_ex_dir = tmp_path / "dup_ex"
    _write_catalog_bundles(dup_ex_dir, bootstrap)
    p2_raw = json.loads((dup_ex_dir / "exercises_p2.json").read_text(encoding="utf-8"))
    p2_raw["exercises"][0]["exerciseId"] = "ex_mg_1_1_1_01"
    (dup_ex_dir / "exercises_p2.json").write_text(json.dumps(p2_raw), encoding="utf-8")
    with pytest.raises(AdapterConfigurationError, match="Duplicate exerciseId"):
        load_curriculum_catalog_from_dir(dup_ex_dir)


def test_star_rubric_and_exam_cooldown_gate_logic() -> None:
    """Verify 0..3 star boundaries and exam_points partial-pass cooldown transition."""
    rubric = StarRubric(one_star_min=60, two_star_min=75, three_star_min=90)
    assert compute_stars(0, rubric) == 0
    assert compute_stars(59, rubric) == 0
    assert compute_stars(60, rubric) == 1
    assert compute_stars(74, rubric) == 1
    assert compute_stars(75, rubric) == 2
    assert compute_stars(89, rubric) == 2
    assert compute_stars(90, rubric) == 3
    assert compute_stars(100, rubric) == 3

    exam_mod = Module(
        module_id="yu_6_1_1",
        code="YU-6.1.1",
        phase_id="phase_6",
        tier_code="6.1",
        order=1,
        title=LocalizedText(en="Exam 1", uk="Іспит 1"),
        objective=LocalizedText(en="Score 70+.", uk="Наберіть 70+."),
        sub_tier="Orange",
        playable_in_release="v0.2.0",
        primary_mode="LESSON_EXAM",
        is_diagnostic_mix=False,
        hints_enabled=False,
        session_draw_count=1,
        pool_size=1,
        skill_weights=SkillWeights5D(
            material=0.2,
            tactics=0.2,
            calculation=0.2,
            king_safety=0.2,
            tempo=0.2,
        ),
        exit_gate=GateRule(
            rule_type="exam_points",
            min_score_100=70,
            cooldown_days_on_partial=21,
        ),
    )
    partial_metrics = SessionScoreMetrics(
        score_100=62,
        stars=1,
        accuracy_pct=62.5,
        total_hints_used=0,
        remedial_module_ids=(),
    )
    decision = evaluate_exit_gate(
        exam_mod,
        partial_metrics,
        previous=None,
        duration_sec=1200,
        now_iso="2026-12-05T12:00:00Z",
    )
    assert decision.passed_gate is False
    assert decision.next_status == "cooldown"
    assert decision.cooldown_until == "2026-12-26T12:00:00Z"


def _run_full_curriculum_journey(client: TestClient) -> dict[str, object]:
    """Execute end-to-end curriculum progression, replay, and Mistake Vault journey."""
    headers = {"Authorization": "Bearer dev:learner@jodachess.org"}

    # 1. Cold GET /api/curriculum/phases -> Phase 1 unlocked, mg_1_1_1 unlocked, others locked
    res_phases = client.get("/api/curriculum/phases", headers=headers)
    assert res_phases.status_code == 200
    assert res_phases.headers["X-Catalog-ETag"].startswith('"v1-')
    phases_data = res_phases.json()
    assert len(phases_data["phases"]) == 6
    p1 = phases_data["phases"][0]
    p2 = phases_data["phases"][1]
    assert p1["phase"]["phaseId"] == "phase_1"
    assert p1["unlocked"] is True
    assert p1["modules"][0]["module"]["moduleId"] == "mg_1_1_1"
    assert p1["modules"][0]["progress"]["status"] == "unlocked"
    assert p1["modules"][1]["progress"]["status"] == "locked"
    assert p2["unlocked"] is False
    assert p2["modules"][0]["progress"]["status"] == "locked"

    # 2. Filtered GET /api/curriculum/phases?phaseId=phase_1 and 404 on unknown phaseId
    res_p1_only = client.get("/api/curriculum/phases?phaseId=phase_1", headers=headers)
    assert res_p1_only.status_code == 200
    assert len(res_p1_only.json()["phases"]) == 1
    assert client.get("/api/curriculum/phases?phaseId=phase_9", headers=headers).status_code == 404

    # 3. GET /api/curriculum/modules/mg_1_1_1 returns bilingual lesson & exercise
    res_mod = client.get("/api/curriculum/modules/mg_1_1_1", headers=headers)
    assert res_mod.status_code == 200
    mod_data = res_mod.json()
    assert mod_data["module"]["title"]["en"] == "Pawn Breakthrough"
    assert mod_data["module"]["title"]["uk"] == "Прорив пішаків"
    assert len(mod_data["lessons"]) == 1
    assert len(mod_data["exercises"]) == 1
    assert mod_data["progress"]["status"] == "unlocked"
    assert client.get("/api/curriculum/modules/unknown_mod", headers=headers).status_code == 404

    # 4. Submitting a locked module (mg_1_4_6) or v0.3.0 module (eg_3_1_1) returns 403
    locked_attempt = {
        "sessionId": "sess-locked-001",
        "moduleId": "mg_1_4_6",
        "attempts": [{"exerciseId": "ex_mg_1_4_6_01", "solved": True, "solveTimeMs": 5000}],
    }
    assert (
        client.post("/api/curriculum/sessions", json=locked_attempt, headers=headers).status_code
        == 403
    )
    future_attempt = {
        "sessionId": "sess-future-001",
        "moduleId": "eg_3_1_1",
        "attempts": [{"exerciseId": "ex_eg_3_1_1_01", "solved": True, "solveTimeMs": 5000}],
    }
    assert (
        client.post("/api/curriculum/sessions", json=future_attempt, headers=headers).status_code
        == 403
    )

    # 5. Submitting an exercise from another module returns 422
    wrong_ex = {
        "sessionId": "sess-wrong-ex-001",
        "moduleId": "mg_1_1_1",
        "attempts": [{"exerciseId": "ex_st_2_1_1_001", "solved": True, "solveTimeMs": 5000}],
    }
    assert (
        client.post("/api/curriculum/sessions", json=wrong_ex, headers=headers).status_code
        == 422
    )

    # 6. Pass mg_1_1_1 cleanly (fast solve) -> 3 stars, mastered, unlocks mg_1_4_6, 0 vault writes
    s1_payload = {
        "sessionId": "sess-mg-111-001",
        "moduleId": "mg_1_1_1",
        "durationSec": 25,
        "attempts": [
            {
                "exerciseId": "ex_mg_1_1_1_01",
                "solved": True,
                "solveTimeMs": 12000,
                "movesPlayed": 7,
                "parMoves": 8,
            }
        ],
    }
    res_s1 = client.post("/api/curriculum/sessions", json=s1_payload, headers=headers)
    assert res_s1.status_code == 200
    s1 = res_s1.json()
    assert s1["idempotentReplay"] is False
    assert s1["score100"] == 100
    assert s1["stars"] == 3
    assert s1["passedGate"] is True
    assert s1["progress"]["status"] == "mastered"
    assert s1["progress"]["attemptsCount"] == 1
    assert s1["unlockedModuleIds"] == ["mg_1_4_6"]
    assert s1["mistakeVaultUpdated"] == []

    # 7. Exact idempotent replay of sess-mg-111-001 -> idempotentReplay=True, attemptsCount still 1
    res_s1_replay = client.post("/api/curriculum/sessions", json=s1_payload, headers=headers)
    assert res_s1_replay.status_code == 200
    s1_replay = res_s1_replay.json()
    assert s1_replay["idempotentReplay"] is True
    assert s1_replay["progress"]["attemptsCount"] == 1
    assert s1_replay["unlockedModuleIds"] == []
    assert s1_replay["mistakeVaultUpdated"] == []

    # 8. Consecutive clears gate on mg_1_4_6 (needs 3 in a row):
    # Clear 1 -> 1/3; fail -> resets to 0; then 3 consecutive clears -> unlocks phase_2
    for idx, (sid, solved) in enumerate(
        [
            ("sess-146-run-1", True),
            ("sess-146-run-2", False),
            ("sess-146-run-3", True),
            ("sess-146-run-4", True),
            ("sess-146-run-5", True),
        ],
        start=1,
    ):
        res_run = client.post(
            "/api/curriculum/sessions",
            json={
                "sessionId": sid,
                "moduleId": "mg_1_4_6",
                "durationSec": 40,
                "attempts": [
                    {
                        "exerciseId": "ex_mg_1_4_6_01",
                        "solved": solved,
                        "solveTimeMs": 15000,
                    }
                ],
            },
            headers=headers,
        )
        assert res_run.status_code == 200
        body = res_run.json()
        if idx == 1:
            assert body["passedGate"] is False
            assert body["progress"]["currentStreak"] == 1
            assert body["progress"]["status"] == "in_progress"
        elif idx == 2:
            assert body["passedGate"] is False
            assert body["progress"]["currentStreak"] == 0
            assert body["progress"]["bestStreak"] == 1
            assert len(body["mistakeVaultUpdated"]) == 1
            assert body["mistakeVaultUpdated"][0]["inMistakeVault"] is True
        elif idx == 3:
            assert body["progress"]["currentStreak"] == 1
            # First clean solve while in vault increments streakCount to 1 (stays in vault)
            assert len(body["mistakeVaultUpdated"]) == 1
            assert body["mistakeVaultUpdated"][0]["streakCount"] == 1
            assert body["mistakeVaultUpdated"][0]["inMistakeVault"] is True
        elif idx == 4:
            assert body["progress"]["currentStreak"] == 2
            # Second consecutive clean fast solve graduates item out of Mistake Vault!
            assert len(body["mistakeVaultUpdated"]) == 1
            assert body["mistakeVaultUpdated"][0]["streakCount"] == 2
            assert body["mistakeVaultUpdated"][0]["inMistakeVault"] is False
            assert body["mistakeVaultUpdated"][0]["nextReviewAt"] is None
        elif idx == 5:
            assert body["passedGate"] is True
            assert body["progress"]["status"] == "mastered"
            assert body["progress"]["currentStreak"] == 3
            assert body["unlockedPhaseIds"] == ["phase_2"]
            assert body["unlockedModuleIds"] == ["st_2_1_1"]
            # Already graduated & clean fast solve -> 0 vault writes!
            assert body["mistakeVaultUpdated"] == []

    # 9. Phase 2 Guided module (st_2_1_1): 1 clean fast solve + 1 slow solve (55s >= 85% of 60s)
    res_p2 = client.post(
        "/api/curriculum/sessions",
        json={
            "sessionId": "sess-st-211-001",
            "moduleId": "st_2_1_1",
            "durationSec": 65,
            "attempts": [
                {
                    "exerciseId": "ex_st_2_1_1_001",
                    "solved": True,
                    "solveTimeMs": 9000,
                },
                {
                    "exerciseId": "ex_st_2_1_1_002",
                    "solved": True,
                    "solveTimeMs": 55000,
                },
            ],
        },
        headers=headers,
    )
    assert res_p2.status_code == 200
    p2_body = res_p2.json()
    assert p2_body["score100"] == 100
    assert p2_body["stars"] == 3
    assert p2_body["passedGate"] is True
    assert p2_body["unlockedModuleIds"] == ["st_2_4_6"]
    # Only the slow exercise was written to Mistake Vault!
    assert [item["exerciseId"] for item in p2_body["mistakeVaultUpdated"]] == [
        "ex_st_2_1_1_002"
    ]

    # 10. GET /api/curriculum/mistake-vault returns the slow exercise with catalog enrichment
    res_vault = client.get("/api/curriculum/mistake-vault", headers=headers)
    assert res_vault.status_code == 200
    vault = res_vault.json()
    assert vault["total"] == 1
    assert vault["items"][0]["state"]["exerciseId"] == "ex_st_2_1_1_002"
    assert vault["items"][0]["exercise"]["exerciseId"] == "ex_st_2_1_1_002"
    assert vault["items"][0]["moduleTitle"]["uk"] == "Безкоштовні взяття"

    # 11. GET /api/curriculum/modules/st_2_1_1 prioritizes Mistake Vault exercise first
    res_mod_p2 = client.get("/api/curriculum/modules/st_2_1_1", headers=headers)
    assert res_mod_p2.status_code == 200
    mod_p2 = res_mod_p2.json()
    assert mod_p2["mistakeVaultExerciseIds"] == ["ex_st_2_1_1_002"]
    assert mod_p2["exercises"][0]["exerciseId"] == "ex_st_2_1_1_002"

    # 12. Phase 2 Diagnostic Mix (st_2_4_6): enforces hints=0 and returns remedialModuleIds on miss
    res_diag_hint = client.post(
        "/api/curriculum/sessions",
        json={
            "sessionId": "sess-st-246-hint",
            "moduleId": "st_2_4_6",
            "durationSec": 120,
            "hintsUsed": 1,
            "attempts": [
                {"exerciseId": "ex_st_2_4_6_001", "solved": True, "solveTimeMs": 10000},
                {"exerciseId": "ex_st_2_4_6_002", "solved": True, "solveTimeMs": 10000},
            ],
        },
        headers=headers,
    )
    assert res_diag_hint.status_code == 200
    assert res_diag_hint.json()["passedGate"] is False
    assert "hint limit" in res_diag_hint.json()["gateReason"].lower()

    res_diag_miss = client.post(
        "/api/curriculum/sessions",
        json={
            "sessionId": "sess-st-246-miss",
            "moduleId": "st_2_4_6",
            "durationSec": 120,
            "attempts": [
                {"exerciseId": "ex_st_2_4_6_001", "solved": True, "solveTimeMs": 10000},
                {"exerciseId": "ex_st_2_4_6_002", "solved": False, "solveTimeMs": 20000},
            ],
        },
        headers=headers,
    )
    assert res_diag_miss.status_code == 200
    diag_miss = res_diag_miss.json()
    assert diag_miss["passedGate"] is False
    assert diag_miss["accuracyPct"] == 50.0
    assert diag_miss["remedialModuleIds"] == ["st_2_1_1"]
    assert [item["exerciseId"] for item in diag_miss["mistakeVaultUpdated"]] == [
        "ex_st_2_4_6_002"
    ]

    # 13. Passing Diagnostic Mix with 100% accuracy and 0 hints -> mastered!
    res_diag_pass = client.post(
        "/api/curriculum/sessions",
        json={
            "sessionId": "sess-st-246-pass",
            "moduleId": "st_2_4_6",
            "durationSec": 90,
            "attempts": [
                {"exerciseId": "ex_st_2_4_6_001", "solved": True, "solveTimeMs": 9000},
                {"exerciseId": "ex_st_2_4_6_002", "solved": True, "solveTimeMs": 11000},
            ],
        },
        headers=headers,
    )
    assert res_diag_pass.status_code == 200
    diag_pass = res_diag_pass.json()
    assert diag_pass["passedGate"] is True
    assert diag_pass["stars"] == 3
    assert diag_pass["progress"]["status"] == "mastered"

    final_phases = client.get("/api/curriculum/phases", headers=headers).json()
    final_vault = client.get("/api/curriculum/mistake-vault", headers=headers).json()
    return {"phases": final_phases, "vault": final_vault}


def test_in_memory_and_firestore_adapters_have_100_pct_curriculum_parity(
    tmp_path: Path,
) -> None:
    """Verify identical curriculum behavior across InMemory and Firestore adapters."""
    _write_catalog_bundles(tmp_path, build_bootstrap_catalog())

    memory_storage = InMemoryStorageAdapter()
    memory_client = _make_app_client(memory_storage, catalog_dir=tmp_path)
    memory_snapshot = _run_full_curriculum_journey(memory_client)

    fake_fs = _FakeFirestoreClient()
    firestore_storage = FirestoreStorageAdapter(client=fake_fs)
    firestore_client = _make_app_client(firestore_storage, catalog_dir=tmp_path)
    firestore_snapshot = _run_full_curriculum_journey(firestore_client)

    # Strip dynamic timestamps before comparing deep structural parity
    def _strip_timestamps(obj: object) -> object:
        if isinstance(obj, list):
            return [_strip_timestamps(item) for item in obj]
        if isinstance(obj, dict):
            return {
                key: _strip_timestamps(val)
                for key, val in obj.items()
                if key not in {"updatedAt", "completedAt", "lastAttemptAt", "nextReviewAt"}
            }
        return obj

    assert _strip_timestamps(memory_snapshot) == _strip_timestamps(firestore_snapshot)

    # Verify graduated ex_mg_1_4_6_01 is NOT in active vault; ex_st_2_1_1_001 was NEVER written
    mem_uid = memory_storage.list_module_progress(
        memory_storage._users[next(iter(memory_storage._users))].uid
    )[0].uid
    assert memory_storage.get_exercise_state(mem_uid, "ex_st_2_1_1_001") is None
    assert firestore_storage.get_exercise_state(mem_uid, "ex_st_2_1_1_001") is None
    graduated_mem = memory_storage.get_exercise_state(mem_uid, "ex_mg_1_4_6_01")
    graduated_fs = firestore_storage.get_exercise_state(mem_uid, "ex_mg_1_4_6_01")
    assert graduated_mem is not None and graduated_mem.in_mistake_vault is False
    assert graduated_fs is not None and graduated_fs.in_mistake_vault is False


def test_firestore_cost_ceilings_zero_catalog_reads_and_zero_replay_writes() -> None:
    """Verify REQ-NFR-001: 0 catalog reads, 0 auth writes on GET, 0 writes on replay."""
    fake_fs = _FakeFirestoreClient()
    storage = FirestoreStorageAdapter(client=fake_fs)
    client = _make_app_client(storage)
    headers = {"Authorization": "Bearer dev:cost@jodachess.org"}

    # Read endpoints perform ZERO writes across all collections
    assert client.get("/api/curriculum/phases", headers=headers).status_code == 200
    assert client.get("/api/curriculum/modules/mg_1_1_1", headers=headers).status_code == 200
    assert client.get("/api/curriculum/mistake-vault", headers=headers).status_code == 200
    assert fake_fs.writes == {}
    assert "phases" not in fake_fs.reads
    assert "modules" not in fake_fs.reads
    assert "exercises" not in fake_fs.reads

    # Clean fast session writes <= 3 docs total (first-time users doc + progress + unlock)
    # and ZERO user_exercise_states writes
    payload = {
        "sessionId": "sess-cost-001",
        "moduleId": "mg_1_1_1",
        "durationSec": 18,
        "attempts": [
            {"exerciseId": "ex_mg_1_1_1_01", "solved": True, "solveTimeMs": 9000}
        ],
    }
    res = client.post("/api/curriculum/sessions", json=payload, headers=headers)
    assert res.status_code == 200
    assert fake_fs.writes.get("user_exercise_states", 0) == 0
    assert fake_fs.writes.get("user_module_progress", 0) == 2

    # Replay performs ZERO writes across all collections
    writes_before_replay = dict(fake_fs.writes)
    replay_res = client.post("/api/curriculum/sessions", json=payload, headers=headers)
    assert replay_res.status_code == 200
    assert replay_res.json()["idempotentReplay"] is True
    assert fake_fs.writes == writes_before_replay

    # Verify list_module_progress(phase_id=...) uses Composite Index #2 path cleanly
    uid = res.json()["progress"]["uid"]
    p1_records = storage.list_module_progress(uid, phase_id="phase_1")
    assert {item.module_id for item in p1_records} == {"mg_1_1_1", "mg_1_1_2"}
    assert storage.list_module_progress(uid, phase_id="phase_2") == []


def test_mistake_vault_preserves_historical_counts_across_graduation_and_relapse() -> None:
    """Graduating from Mistake Vault and later relapsing keeps cumulative telemetry."""
    storage = InMemoryStorageAdapter()
    client = _make_app_client(storage)
    headers = {"Authorization": "Bearer dev:relapse@jodachess.org"}

    # Miss -> Clean -> Clean (graduates!) -> Miss again (relapse!)
    for sid, solved in [
        ("sess-rel-001", False),
        ("sess-rel-002", True),
        ("sess-rel-003", True),
        ("sess-rel-004", False),
    ]:
        res = client.post(
            "/api/curriculum/sessions",
            json={
                "sessionId": sid,
                "moduleId": "mg_1_1_1",
                "durationSec": 20,
                "attempts": [
                    {"exerciseId": "ex_mg_1_1_1_01", "solved": solved, "solveTimeMs": 10000}
                ],
            },
            headers=headers,
        )
        assert res.status_code == 200

    uid = res.json()["progress"]["uid"]
    state = storage.get_exercise_state(uid, "ex_mg_1_1_1_01")
    assert state is not None
    assert state.in_mistake_vault is True
    assert state.attempts_count == 4
    assert state.solved_count == 2
    assert state.blunder_count == 2
    assert state.streak_count == 0


def test_curriculum_request_models_validate_bounds() -> None:
    """Verify Pydantic validation for UserModuleProgress, UserExerciseState, and session req."""
    progress = UserModuleProgress(
        uid="u1",
        module_id="mg_1_1_1",
        phase_id="phase_1",
        status="mastered",
        best_score_100=95,
        stars=3,
    )
    assert progress.model_dump(by_alias=True)["bestScore100"] == 95

    ex_state = UserExerciseState(
        uid="u1",
        exercise_id="ex_st_2_1_1_001",
        module_id="st_2_1_1",
        in_mistake_vault=True,
    )
    assert ex_state.model_dump(by_alias=True)["inMistakeVault"] is True

    with pytest.raises(ValueError):
        CurriculumExerciseAttempt(
            exercise_id="ex_st_2_1_1_001",
            solved=True,
            points_earned=15,
            max_points=10,
        )

    with pytest.raises(ValueError):
        CurriculumSessionCreateRequest(
            session_id="bad",
            module_id="mg_1_1_1",
            attempts=[CurriculumExerciseAttempt(exercise_id="ex_1_1_1", solved=True)],
        )


def test_configurable_multi_release_gates_enable_v030_and_block_v040(
    tmp_path: Path,
) -> None:
    """Verify Story #50: active_playable_releases toggles v0.3.0 while gating v0.4.0."""
    _write_catalog_bundles(tmp_path, build_bootstrap_catalog())
    headers = {"Authorization": "Bearer dev:releases@jodachess.org"}

    # 0. GA default (#85): Settings enable all three releases (v0.2.0 + v0.3.0 + v0.4.0)
    ga_client = _make_app_client(InMemoryStorageAdapter(), catalog_dir=tmp_path)
    ga_body = ga_client.get("/api/curriculum/phases", headers=headers).json()
    assert ga_body["activeReleases"] == ["v0.2.0", "v0.3.0", "v0.4.0"]
    ga_p5 = next(p for p in ga_body["phases"] if p["phase"]["phaseId"] == "phase_5")
    assert ga_p5["playableModules"] == ga_p5["totalModules"] > 0

    # 1. Pre-GA pinned Settings enable v0.2.0 + v0.3.0, keeping v0.4.0 blocked (403)
    storage_default = InMemoryStorageAdapter()
    pre_ga_settings = Settings(
        catalog_dir=tmp_path,
        active_playable_releases=frozenset({"v0.2.0", "v0.3.0"}),
    )
    client_default = TestClient(
        create_app(
            settings=pre_ga_settings,
            container=AppContainer(
                settings=pre_ga_settings,
                auth=DevAuthAdapter(),
                storage=storage_default,
                coach=DeterministicCoachAdapter(),
                catalog=StaticJsonCatalogAdapter(catalog_dir=tmp_path),
            ),
        )
    )
    res_phases = client_default.get("/api/curriculum/phases", headers=headers)
    assert res_phases.status_code == 200
    body = res_phases.json()
    assert body["activeReleases"] == ["v0.2.0", "v0.3.0"]
    p3_summary = next(p for p in body["phases"] if p["phase"]["phaseId"] == "phase_3")
    p5_summary = next(p for p in body["phases"] if p["phase"]["phaseId"] == "phase_5")
    assert p3_summary["playableModules"] == 1
    assert p5_summary["playableModules"] == 0

    # Submitting a v0.4.0 module returns 403 ("scheduled for v0.4.0")
    res_v040 = client_default.post(
        "/api/curriculum/sessions",
        json={
            "sessionId": "sess-v040-blocked",
            "moduleId": "wp_5_1_1",
            "attempts": [{"exerciseId": "ex_wp_5_1_1_01", "solved": True, "solveTimeMs": 4000}],
        },
        headers=headers,
    )
    assert res_v040.status_code == 403
    assert "v0.4.0" in res_v040.text

    # Mastering st_2_4_6 unlocks Phase 3 (eg_3_1_1) and allows submitting v0.3.0 session
    uid = storage_default.upsert_user(
        DevAuthAdapter().verify_token("dev:releases@jodachess.org")
    ).uid
    storage_default.upsert_module_progress(
        UserModuleProgress(
            uid=uid,
            module_id="st_2_4_6",
            phase_id="phase_2",
            status="mastered",
            best_score_100=90,
            stars=3,
        )
    )
    res_v030 = client_default.post(
        "/api/curriculum/sessions",
        json={
            "sessionId": "sess-v030-allowed",
            "moduleId": "eg_3_1_1",
            "durationSec": 25,
            "attempts": [{"exerciseId": "ex_eg_3_1_1_01", "solved": True, "solveTimeMs": 9000}],
        },
        headers=headers,
    )
    assert res_v030.status_code == 200
    assert res_v030.json()["passedGate"] is True

    # 2. Restricting ACTIVE_PLAYABLE_RELEASES=v0.2.0 blocks v0.3.0 even when unlocked
    v020_settings = Settings(
        catalog_dir=tmp_path,
        active_playable_releases=frozenset({"v0.2.0"}),
    )
    container_v020 = AppContainer(
        settings=v020_settings,
        auth=DevAuthAdapter(),
        storage=storage_default,
        coach=DeterministicCoachAdapter(),
        catalog=StaticJsonCatalogAdapter(catalog_dir=tmp_path),
    )
    client_v020 = TestClient(create_app(settings=v020_settings, container=container_v020))
    res_v020_phases = client_v020.get("/api/curriculum/phases", headers=headers)
    assert res_v020_phases.json()["activeReleases"] == ["v0.2.0"]
    res_v030_blocked = client_v020.post(
        "/api/curriculum/sessions",
        json={
            "sessionId": "sess-v030-blocked",
            "moduleId": "eg_3_1_1",
            "attempts": [{"exerciseId": "ex_eg_3_1_1_01", "solved": True, "solveTimeMs": 9000}],
        },
        headers=headers,
    )
    assert res_v030_blocked.status_code == 403
    assert "v0.3.0" in res_v030_blocked.text

    # 3. Settings.from_env parses ACTIVE_PLAYABLE_RELEASES and rejects unknown tags
    parsed = Settings.from_env(env={"ACTIVE_PLAYABLE_RELEASES": "v0.2.0, v0.3.0"})
    assert parsed.active_playable_releases == frozenset({"v0.2.0", "v0.3.0"})
    with pytest.raises(ValueError, match="ACTIVE_PLAYABLE_RELEASES"):
        Settings.from_env(env={"ACTIVE_PLAYABLE_RELEASES": "v9.9.9"})


def test_phase3_seeded_modules_endpoint_serves_bilingual_lessons_and_hybrid_exercises() -> None:
    """Verify Story #56: GET /api/curriculum/modules/{eg_3_*} serves real v1 Phase 3 bundles."""
    storage = InMemoryStorageAdapter()
    client = _make_app_client(storage, catalog_dir=None)
    headers = {"Authorization": "Bearer dev:phase3@jodachess.org"}

    res_hybrid = client.get("/api/curriculum/modules/eg_3_1_1", headers=headers)
    assert res_hybrid.status_code == 200
    assert res_hybrid.headers["X-Catalog-ETag"].startswith('"v1-')
    hybrid_body = res_hybrid.json()
    assert len(hybrid_body["lessons"]) == 1
    assert hybrid_body["lessons"][0]["microCheck"]["validUciMoves"] == ["a5a6"]
    assert len(hybrid_body["exercises"]) == 14
    assert {ex["mode"] for ex in hybrid_body["exercises"]} == {
        "PUZZLE_DIAGNOSTIC",
        "SANDBOX_DRILL",
    }

    res_trial = client.get("/api/curriculum/modules/eg_3_3_6", headers=headers)
    assert res_trial.status_code == 200
    trial_body = res_trial.json()
    assert len(trial_body["lessons"]) == 1
    assert len(trial_body["exercises"]) == 6
    assert [ex["sandboxConfig"]["winCondition"] for ex in trial_body["exercises"]] == [
        "promotion",
        "hold_draw",
        "promotion",
        "hold_draw",
        "promotion",
        "hold_draw",
    ]

    res_boss = client.get("/api/curriculum/modules/eg_3_4_6", headers=headers)
    assert res_boss.status_code == 200
    boss_body = res_boss.json()
    assert len(boss_body["lessons"]) == 1
    assert len(boss_body["exercises"]) == 12
    assert sum(1 for ex in boss_body["exercises"] if ex["mode"] == "PUZZLE_DIAGNOSTIC") == 8
    assert sum(1 for ex in boss_body["exercises"] if ex["mode"] == "SANDBOX_DRILL") == 4


def test_phase3_endgame_gates_ach_ph03_ach_ph05_and_phase4_unlock() -> None:
    """Verify Story #59: EG-3.2.6 -> ACH-PH-03, EG-3.3.6 6-streak -> ACH-PH-05, EG-3.4.6 -> P4."""
    storage = InMemoryStorageAdapter()
    client = _make_app_client(storage, catalog_dir=None)
    headers = {"Authorization": "Bearer dev:endgame-master@jodachess.org"}

    # Seed user and unlock Phase 3 up to EG-3.2.6 (master st_2_4_6 + eg_3_1_1..eg_3_2_5)
    uid = storage.upsert_user(
        DevAuthAdapter().verify_token("dev:endgame-master@jodachess.org")
    ).uid
    storage.upsert_module_progress(
        UserModuleProgress(
            uid=uid,
            module_id="st_2_4_6",
            phase_id="phase_2",
            status="mastered",
            best_score_100=92,
            stars=3,
        )
    )
    catalog = StaticJsonCatalogAdapter().get_catalog()
    p3_modules = catalog.modules_by_phase["phase_3"]
    for mod in p3_modules:
        if mod.module_id == "eg_3_2_6":
            break
        storage.upsert_module_progress(
            UserModuleProgress(
                uid=uid,
                module_id=mod.module_id,
                phase_id="phase_3",
                status="mastered",
                best_score_100=95,
                stars=3,
            )
        )

    # 1. EG-3.2.6: Failing (< 80% accuracy) does NOT unlock ACH-PH-03 and records misses to Vault
    eg_326_ids = [ex.exercise_id for ex in catalog.exercises_by_module["eg_3_2_6"]]
    assert len(eg_326_ids) == 10
    res_326_fail = client.post(
        "/api/curriculum/sessions",
        json={
            "sessionId": "sess-eg326-fail",
            "moduleId": "eg_3_2_6",
            "durationSec": 300,
            "hintsUsed": 0,
            "attempts": [
                {"exerciseId": eid, "solved": idx < 7, "solveTimeMs": 12000}
                for idx, eid in enumerate(eg_326_ids)
            ],
        },
        headers=headers,
    )
    assert res_326_fail.status_code == 200
    body_326_fail = res_326_fail.json()
    assert body_326_fail["passedGate"] is False
    assert body_326_fail["accuracyPct"] == 70.0
    assert not any(b["badgeId"] == "ACH-PH-03" for b in body_326_fail["newlyUnlockedBadges"])
    assert len(body_326_fail["mistakeVaultUpdated"]) == 3

    # 2. EG-3.2.6: Passing (>= 80% accuracy, 0 hints, <= 1200s) masters module & unlocks ACH-PH-03
    res_326_pass = client.post(
        "/api/curriculum/sessions",
        json={
            "sessionId": "sess-eg326-pass",
            "moduleId": "eg_3_2_6",
            "durationSec": 420,
            "hintsUsed": 0,
            "attempts": [
                {"exerciseId": eid, "solved": idx < 9, "solveTimeMs": 14000}
                for idx, eid in enumerate(eg_326_ids)
            ],
        },
        headers=headers,
    )
    assert res_326_pass.status_code == 200
    body_326_pass = res_326_pass.json()
    assert body_326_pass["passedGate"] is True
    assert body_326_pass["progress"]["status"] == "mastered"
    assert "eg_3_3_1" in body_326_pass["unlockedModuleIds"]
    assert any(b["badgeId"] == "ACH-PH-03" for b in body_326_pass["newlyUnlockedBadges"])

    # Unlock prerequisites up to EG-3.3.6 (eg_3_3_1..eg_3_3_5)
    for mid in ("eg_3_3_1", "eg_3_3_2", "eg_3_3_3", "eg_3_3_4", "eg_3_3_5"):
        storage.upsert_module_progress(
            UserModuleProgress(
                uid=uid,
                module_id=mid,
                phase_id="phase_3",
                status="mastered",
                best_score_100=95,
                stars=3,
            )
        )

    # 3. EG-3.3.6: Failing round 4 resets currentStreak to 0, keeps bestStreak=3, adds Vault entry
    eg_336_ids = [ex.exercise_id for ex in catalog.exercises_by_module["eg_3_3_6"]]
    assert len(eg_336_ids) == 6
    res_336_broken = client.post(
        "/api/curriculum/sessions",
        json={
            "sessionId": "sess-eg336-broken",
            "moduleId": "eg_3_3_6",
            "durationSec": 260,
            "hintsUsed": 0,
            "attempts": [
                {"exerciseId": eg_336_ids[0], "solved": True, "solveTimeMs": 15000},
                {"exerciseId": eg_336_ids[1], "solved": True, "solveTimeMs": 16000},
                {"exerciseId": eg_336_ids[2], "solved": True, "solveTimeMs": 14000},
                {"exerciseId": eg_336_ids[3], "solved": False, "solveTimeMs": 19000},
            ],
        },
        headers=headers,
    )
    assert res_336_broken.status_code == 200
    body_336_broken = res_336_broken.json()
    assert body_336_broken["passedGate"] is False
    assert body_336_broken["progress"]["currentStreak"] == 0
    assert body_336_broken["progress"]["bestStreak"] == 3
    assert "reset" in body_336_broken["gateReason"].lower()
    assert [v["exerciseId"] for v in body_336_broken["mistakeVaultUpdated"]] == [eg_336_ids[3]]
    assert not any(b["badgeId"] == "ACH-PH-05" for b in body_336_broken["newlyUnlockedBadges"])

    # 4. EG-3.3.6: Hint violation & timeout fail the gate and keep currentStreak=0
    res_336_hint = client.post(
        "/api/curriculum/sessions",
        json={
            "sessionId": "sess-eg336-hint",
            "moduleId": "eg_3_3_6",
            "durationSec": 240,
            "hintsUsed": 1,
            "attempts": [
                {"exerciseId": eid, "solved": True, "solveTimeMs": 12000}
                for eid in eg_336_ids
            ],
        },
        headers=headers,
    )
    assert res_336_hint.status_code == 200
    assert res_336_hint.json()["passedGate"] is False
    assert res_336_hint.json()["progress"]["currentStreak"] == 0

    res_336_timeout = client.post(
        "/api/curriculum/sessions",
        json={
            "sessionId": "sess-eg336-timeout",
            "moduleId": "eg_3_3_6",
            "durationSec": 721,
            "hintsUsed": 0,
            "attempts": [
                {"exerciseId": eid, "solved": True, "solveTimeMs": 12000}
                for eid in eg_336_ids
            ],
        },
        headers=headers,
    )
    assert res_336_timeout.status_code == 200
    assert res_336_timeout.json()["passedGate"] is False
    assert res_336_timeout.json()["progress"]["currentStreak"] == 0

    # 5. EG-3.3.6: 6 consecutive clean zero-hint rounds -> mastered + ACH-PH-05 unlock!
    res_336_pass = client.post(
        "/api/curriculum/sessions",
        json={
            "sessionId": "sess-eg336-pass",
            "moduleId": "eg_3_3_6",
            "durationSec": 480,
            "hintsUsed": 0,
            "attempts": [
                {"exerciseId": eid, "solved": True, "solveTimeMs": 14000}
                for eid in eg_336_ids
            ],
        },
        headers=headers,
    )
    assert res_336_pass.status_code == 200
    body_336_pass = res_336_pass.json()
    assert body_336_pass["passedGate"] is True
    assert body_336_pass["progress"]["status"] == "mastered"
    assert body_336_pass["progress"]["currentStreak"] == 6
    assert body_336_pass["progress"]["bestStreak"] == 6
    assert "eg_3_4_1" in body_336_pass["unlockedModuleIds"]
    assert any(b["badgeId"] == "ACH-PH-05" for b in body_336_pass["newlyUnlockedBadges"])

    # Unlock prerequisites up to EG-3.4.6 (eg_3_4_1..eg_3_4_5)
    for mid in ("eg_3_4_1", "eg_3_4_2", "eg_3_4_3", "eg_3_4_4", "eg_3_4_5"):
        storage.upsert_module_progress(
            UserModuleProgress(
                uid=uid,
                module_id=mid,
                phase_id="phase_3",
                status="mastered",
                best_score_100=95,
                stars=3,
            )
        )

    # Confirm Phase 4 is still locked prior to EG-3.4.6 mastery
    p4_before = client.get("/api/curriculum/phases?phaseId=phase_4", headers=headers).json()
    assert p4_before["phases"][0]["unlocked"] is False

    # 6. EG-3.4.6: 15-minute clock violation (>900s) and <80% accuracy keep Phase 4 locked
    eg_346_ids = [ex.exercise_id for ex in catalog.exercises_by_module["eg_3_4_6"]]
    assert len(eg_346_ids) == 12
    res_346_slow = client.post(
        "/api/curriculum/sessions",
        json={
            "sessionId": "sess-eg346-timeout",
            "moduleId": "eg_3_4_6",
            "durationSec": 901,
            "hintsUsed": 0,
            "attempts": [
                {"exerciseId": eid, "solved": True, "solveTimeMs": 12000}
                for eid in eg_346_ids
            ],
        },
        headers=headers,
    )
    assert res_346_slow.status_code == 200
    assert res_346_slow.json()["passedGate"] is False
    assert res_346_slow.json()["unlockedPhaseIds"] == []

    res_346_low = client.post(
        "/api/curriculum/sessions",
        json={
            "sessionId": "sess-eg346-low",
            "moduleId": "eg_3_4_6",
            "durationSec": 600,
            "hintsUsed": 0,
            "attempts": [
                {"exerciseId": eid, "solved": idx < 9, "solveTimeMs": 11000}
                for idx, eid in enumerate(eg_346_ids)
            ],
        },
        headers=headers,
    )
    assert res_346_low.status_code == 200
    assert res_346_low.json()["passedGate"] is False
    assert res_346_low.json()["accuracyPct"] == 75.0
    assert res_346_low.json()["unlockedPhaseIds"] == []

    # 7. EG-3.4.6: 10/12 (83.33% >= 80%, 0 hints, <= 900s) unlocks Phase 4 & im_4_1_1!
    res_346_pass = client.post(
        "/api/curriculum/sessions",
        json={
            "sessionId": "sess-eg346-pass",
            "moduleId": "eg_3_4_6",
            "durationSec": 780,
            "hintsUsed": 0,
            "attempts": [
                {"exerciseId": eid, "solved": idx < 10, "solveTimeMs": 12000}
                for idx, eid in enumerate(eg_346_ids)
            ],
        },
        headers=headers,
    )
    assert res_346_pass.status_code == 200
    body_346_pass = res_346_pass.json()
    assert body_346_pass["passedGate"] is True
    assert body_346_pass["progress"]["status"] == "mastered"
    assert body_346_pass["unlockedPhaseIds"] == ["phase_4"]
    assert body_346_pass["unlockedModuleIds"] == ["im_4_1_1"]

    p4_after = client.get("/api/curriculum/phases?phaseId=phase_4", headers=headers).json()
    assert p4_after["phases"][0]["unlocked"] is True
    assert p4_after["phases"][0]["modules"][0]["module"]["moduleId"] == "im_4_1_1"
    assert p4_after["phases"][0]["modules"][0]["progress"]["status"] == "unlocked"

    # 8. Phase 4 module detail returns bilingual IMBALANCE_GUIDE lesson + distinct-FEN exercises
    res_im411 = client.get("/api/curriculum/modules/im_4_1_1", headers=headers)
    assert res_im411.status_code == 200
    im411_body = res_im411.json()
    assert len(im411_body["lessons"]) == 1
    assert im411_body["lessons"][0]["contentType"] == "IMBALANCE_GUIDE"
    assert im411_body["lessons"][0]["microCheck"]["validUciMoves"] == ["c4d5"]
    assert len(im411_body["exercises"]) == 12
    assert len({ex["fen"] for ex in im411_body["exercises"]}) == 12
    assert im411_body["exercises"][0]["mode"] == "IMBALANCE_TAGGER"
    assert im411_body["exercises"][0]["imbalanceConfig"]["primaryImbalances"]
    assert im411_body["exercises"][0]["imbalanceConfig"]["tacticalSafetyUci"]

    # Unlock im_4_4_5 and im_4_4_6 to verify Move-12 & 15-item Boss detail contracts
    for mid in ("im_4_4_5", "im_4_4_6"):
        storage.upsert_module_progress(
            UserModuleProgress(
                uid=uid,
                module_id=mid,
                phase_id="phase_4",
                status="unlocked",
            )
        )
    res_im445 = client.get("/api/curriculum/modules/im_4_4_5", headers=headers)
    assert res_im445.status_code == 200
    assert len(res_im445.json()["exercises"]) == 10
    assert all(ex["hintText"] is None for ex in res_im445.json()["exercises"])

    res_im446 = client.get("/api/curriculum/modules/im_4_4_6", headers=headers)
    assert res_im446.status_code == 200
    assert len(res_im446.json()["exercises"]) == 15
    assert all(
        ex["isDiagnostic"] is True and ex["hintText"] is None
        for ex in res_im446.json()["exercises"]
    )

    # 9. Phase 5 Woodpecker module details serve bilingual lessons + batched core/transfer pools
    res_wp513 = client.get("/api/curriculum/modules/wp_5_1_3?drawCount=25", headers=headers)
    assert res_wp513.status_code == 200
    wp513_body = res_wp513.json()
    assert len(wp513_body["lessons"]) == 1
    assert wp513_body["lessons"][0]["contentType"] == "CONCEPT_CARD"
    assert len(wp513_body["exercises"]) == 25
    assert wp513_body["exercises"][0]["batch"] == "A"
    assert wp513_body["exercises"][0]["deckIndex"] == 1

    # Virtual full-deck compression cycle (wp_5_2_1) resolves from core 700-puzzle deck
    res_wp521 = client.get("/api/curriculum/modules/wp_5_2_1?drawCount=25", headers=headers)
    assert res_wp521.status_code == 200
    assert len(res_wp521.json()["lessons"]) == 1
    assert len(res_wp521.json()["exercises"]) == 25
    assert res_wp521.json()["exercises"][0]["deckIndex"] == 1

    # Tier 5.4 Lv 7 conversion & unseen Boss endpoints
    res_wp544 = client.get("/api/curriculum/modules/wp_5_4_4", headers=headers)
    assert res_wp544.status_code == 200
    assert len(res_wp544.json()["exercises"]) == 6
    assert res_wp544.json()["exercises"][0]["sandboxConfig"]["botLevel"] == 7

    res_wp546 = client.get("/api/curriculum/modules/wp_5_4_6", headers=headers)
    assert res_wp546.status_code == 200
    assert len(res_wp546.json()["exercises"]) == 30
    assert all(ex["batch"] == "transfer" for ex in res_wp546.json()["exercises"])
