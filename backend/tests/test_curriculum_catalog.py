"""Automated verification suite for Story #36 static JSON catalog & seed pipeline."""

from __future__ import annotations

import gzip
import importlib.util
import json
import shutil
import sys
import time
from pathlib import Path

import pytest

from jodachess.adapters.static_catalog import (
    DEFAULT_STATIC_CATALOG_DIR,
    StaticJsonCatalogAdapter,
)
from jodachess.domain.catalog_schemas import (
    ExamExerciseSpec,
    ImbalanceExerciseSpec,
    Phase1ExerciseSpec,
    Phase2ExerciseSpec,
    Phase3ExerciseSpec,
    WoodpeckerExerciseSpec,
)
from jodachess.domain.catalog_validator import (
    CANONICAL_SEVEN_IMBALANCES,
    validate_catalog,
    validate_catalog_directory,
    validate_standard_fen_and_uci_line,
)
from jodachess.domain.curriculum_catalog import (
    WOODPECKER_BOTTLENECK_MODULE_IDS,
    WOODPECKER_FULL_DECK_MODULE_IDS,
    load_curriculum_catalog_from_dir,
)
from jodachess.domain.exceptions import AdapterConfigurationError
from jodachess.domain.models import (
    CurriculumExerciseAttempt,
    CurriculumSessionCreateRequest,
)
from jodachess.domain.progression_gate import (
    compute_session_metrics,
    draw_module_exercises,
)

REPO_ROOT: Path = Path(__file__).resolve().parents[2]
SEED_SCRIPT_PATH: Path = REPO_ROOT / "scripts" / "seed_curriculum.py"


def _load_seed_module() -> object:
    """Dynamically load scripts/seed_curriculum.py for pipeline tests."""
    spec = importlib.util.spec_from_file_location("seed_curriculum_mod", SEED_SCRIPT_PATH)
    assert spec is not None and spec.loader is not None
    module = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = module
    spec.loader.exec_module(module)
    return module


def test_committed_v1_catalog_passes_full_integrity_and_legality_validation() -> None:
    """Committed backend/src/jodachess/catalog/v1/*.json passes all #36 invariants."""
    catalog, errors = validate_catalog_directory(DEFAULT_STATIC_CATALOG_DIR)
    assert errors == [], f"Catalog validation errors: {errors}"

    # Default StaticJsonCatalogAdapter loads the real seeded v1 bundles directly
    adapter = StaticJsonCatalogAdapter()
    assert adapter.etag() == catalog.etag
    assert len(adapter.list_phases()) == 6
    assert len(adapter.list_modules()) == 174
    assert len(adapter.list_modules("phase_1")) == 24
    assert len(adapter.list_modules("phase_2")) == 24
    assert len(adapter.list_modules("phase_3")) == 24
    assert len(adapter.list_modules("phase_4")) == 24
    assert len(adapter.list_modules("phase_5")) == 24
    assert len(adapter.list_modules("phase_6")) == 54
    assert len(adapter.list_badges()) == 32
    assert len(catalog.lessons) == 174
    assert len(catalog.exercises) == 2313
    assert len(adapter.loaded_bundles()) == 16
    assert "lessons_p3.json" in adapter.loaded_bundles()
    assert "exercises_p3.json" in adapter.loaded_bundles()
    assert "lessons_p4.json" in adapter.loaded_bundles()
    assert "exercises_p4.json" in adapter.loaded_bundles()
    assert "lessons_p5.json" in adapter.loaded_bundles()
    assert "exercises_p5.json" in adapter.loaded_bundles()
    assert "lessons_p6.json" in adapter.loaded_bundles()
    assert "exercises_p6_orange.json" in adapter.loaded_bundles()
    assert "exercises_p6_blue.json" in adapter.loaded_bundles()
    assert "exercises_p6_green.json" in adapter.loaded_bundles()


def test_phase1_dual_rule_routing_and_phase2_diagnostic_invariants() -> None:
    """Verify exact 14 standard_8x8 + 10 variant Phase 1 split & Phase 2 diagnostic lockouts."""
    catalog, errors = validate_catalog_directory(DEFAULT_STATIC_CATALOG_DIR)
    assert errors == []

    p1_exercises = [ex for ex in catalog.exercises if isinstance(ex, Phase1ExerciseSpec)]
    assert len(p1_exercises) == 24
    standard_ids = {
        ex.module_id
        for ex in p1_exercises
        if ex.sandbox_config.engine_type == "standard_8x8"
    }
    variant_ids = {
        ex.module_id
        for ex in p1_exercises
        if ex.sandbox_config.engine_type != "standard_8x8"
    }
    assert len(standard_ids) == 14
    assert len(variant_ids) == 10
    assert variant_ids == {
        "mg_1_1_2",
        "mg_1_1_3",
        "mg_1_1_4",
        "mg_1_3_2",
        "mg_1_3_3",
        "mg_1_4_1",
        "mg_1_4_2",
        "mg_1_4_3",
        "mg_1_4_4",
        "mg_1_4_5",
    }

    diag_module_ids = {"st_2_1_6", "st_2_2_6", "st_2_3_6", "st_2_4_6"}
    for mod_id in diag_module_ids:
        mod = catalog.modules_by_id[mod_id]
        assert mod.is_diagnostic_mix is True
        assert mod.hints_enabled is False
        assert mod.primary_mode == "PUZZLE_DIAGNOSTIC"
        mod_exercises = catalog.exercises_by_module[mod_id]
        assert len(mod_exercises) >= 6
        for ex in mod_exercises:
            assert isinstance(ex, Phase2ExerciseSpec)
            assert ex.hint_text is None
            assert ex.solution_tree.remedial_module_id in catalog.modules_by_id


def test_fide_validator_rejects_illegal_fens_and_illegal_uci_moves() -> None:
    """Pure-Python FIDE validator catches self-check, blocked rays, bad turns, and bad FENs."""
    # Legal castling & promotion checks
    validate_standard_fen_and_uci_line(
        "r3k2r/8/8/8/8/8/8/R3K2R w KQkq - 0 1",
        ["e1g1", "e8c8"],
        expected_player_color="w",
    )
    validate_standard_fen_and_uci_line(
        "7k/4P3/6K1/8/8/8/8/8 w - - 0 1",
        ["e7e8q"],
        expected_player_color="w",
    )

    # Illegal: non-moving king already in check
    with pytest.raises(ValueError, match="already in check"):
        validate_standard_fen_and_uci_line(
            "4k3/8/8/8/8/8/8/4R1K1 w - - 0 1",
            ["e1e2"],
        )

    # Illegal: moving pinned piece exposes own king to check
    with pytest.raises(ValueError, match="leaves own king in check"):
        validate_standard_fen_and_uci_line(
            "4r1k1/8/8/8/8/8/4N3/4K3 w - - 0 1",
            ["e2c3"],
        )

    # Illegal: missing promotion suffix on rank 8
    with pytest.raises(ValueError, match="promotion"):
        validate_standard_fen_and_uci_line(
            "7k/4P3/6K1/8/8/8/8/8 w - - 0 1",
            ["e7e8"],
        )


def test_validator_flags_placeholder_leaks_and_missing_ukrainian() -> None:
    """Validator catches placeholder text, copyright markers, and untranslated UK strings."""
    catalog, _ = validate_catalog_directory(DEFAULT_STATIC_CATALOG_DIR)
    bad_phase = catalog.phases[0].model_copy(
        update={
            "title": catalog.phases[0].title.model_copy(
                update={"en": "TODO placeholder title", "uk": "English only"}
            )
        }
    )
    tampered = CurriculumCatalog_with_phase(catalog, bad_phase)
    errs = validate_catalog(tampered)
    assert any("Ukrainian Cyrillic" in err for err in errs)
    assert any("placeholder marker" in err for err in errs)


def CurriculumCatalog_with_phase(
    catalog: object,
    phase_override: object,
) -> object:
    """Return a shallow clone of CurriculumCatalog with phase 0 replaced."""
    from dataclasses import replace

    phases = (phase_override, *getattr(catalog, "phases")[1:])
    return replace(catalog, phases=phases)


def test_seed_pipeline_ingests_cc0_lichess_csv_and_cross_checks_chessjs(
    tmp_path: Path,
) -> None:
    """Seed pipeline ingests CC0 Lichess CSV rows, validates legality, and passes chess.js."""
    seed_mod = _load_seed_module()
    sample_csv = tmp_path / "lichess_sample.csv"
    # Synthetic CC0-format row: setup move d8d7 exposes rook on e5 to knight on c4 -> c4e5
    sample_csv.write_text(
        "PuzzleId,FEN,Moves,Rating,RatingDeviation,Popularity,NbPlays,Themes,GameUrl\n"
        "CC0TEST1,3q2k1/5ppp/8/4r3/2N5/8/5PPP/6K1 b - - 0 1,"
        "d8d7 c4e5,820,50,95,500,hangingPiece short,https://lichess.org/test\n"
        "CC0OUTOFRANGE,6k1/5ppp/8/4r3/2N5/8/5PPP/6K1 w - - 0 1,"
        "c4e5,1900,50,95,500,hangingPiece,https://lichess.org/high\n",
        encoding="utf-8",
    )

    out_dir = tmp_path / "seeded_v1"
    write_fn = getattr(seed_mod, "write_catalog_bundles")
    seeded = write_fn(out_dir, lichess_csv=sample_csv)
    st_211_pool = seeded.exercises_by_module["st_2_1_1"]
    assert any(
        isinstance(ex, Phase2ExerciseSpec) and ex.source_puzzle_id == "CC0TEST1"
        for ex in st_211_pool
    )
    assert not any(
        isinstance(ex, Phase2ExerciseSpec) and ex.source_puzzle_id == "CC0OUTOFRANGE"
        for ex in seeded.exercises
    )

    # Cross-check committed catalog with Node chess.js when available
    cross_check_fn = getattr(seed_mod, "cross_check_with_chessjs")
    assert cross_check_fn(DEFAULT_STATIC_CATALOG_DIR) == []


def test_phase3_to_6_spreadsheet_sync_and_option_a_badges() -> None:
    """Verify Story #50: 126 Phase 3-6 metadata sync, multi-release tags, & ACH-PH-03..08."""
    catalog, errors = validate_catalog_directory(DEFAULT_STATIC_CATALOG_DIR)
    assert errors == []

    # Release split across phases and 174 modules
    phase_releases = {phase.phase_id: phase.playable_in_release for phase in catalog.phases}
    assert phase_releases == {
        "phase_1": "v0.2.0",
        "phase_2": "v0.2.0",
        "phase_3": "v0.3.0",
        "phase_4": "v0.3.0",
        "phase_5": "v0.4.0",
        "phase_6": "v0.4.0",
    }
    assert sum(1 for m in catalog.modules if m.playable_in_release == "v0.2.0") == 48
    assert sum(1 for m in catalog.modules if m.playable_in_release == "v0.3.0") == 48
    assert sum(1 for m in catalog.modules if m.playable_in_release == "v0.4.0") == 78

    # Phase 4 unlock gate aligns to EG-3.4.6 diagnostic boss (>=80%, 0 hints)
    p4 = catalog.phases_by_id["phase_4"]
    assert p4.unlock_gate.rule_type == "diagnostic_accuracy"
    assert p4.unlock_gate.required_module_id == "eg_3_4_6"
    assert p4.unlock_gate.min_accuracy_pct == 80.0

    # Key Phase 3 spreadsheet gates
    eg_3_1_1 = catalog.modules_by_id["eg_3_1_1"]
    assert eg_3_1_1.title.en == "The Rule of the Square (Pawn Race Geometry)"
    assert eg_3_1_1.primary_mode == "PUZZLE_DIAGNOSTIC"
    assert eg_3_1_1.secondary_modes == ["SANDBOX_DRILL"]

    eg_3_3_6 = catalog.modules_by_id["eg_3_3_6"]
    assert eg_3_3_6.title.en == "Lucena & Philidor 3x Streak Trial (Core Phase Gate)"
    assert eg_3_3_6.exit_gate.rule_type == "consecutive_clears"
    assert eg_3_3_6.exit_gate.consecutive_clears == 6
    assert eg_3_3_6.exit_gate.max_hints_allowed == 0
    assert eg_3_3_6.session_draw_count == 6

    eg_3_4_6 = catalog.modules_by_id["eg_3_4_6"]
    assert eg_3_4_6.title.en == "Phase 3 Endgame & Conversion Boss Gauntlet"
    assert eg_3_4_6.primary_mode == "PUZZLE_DIAGNOSTIC"
    assert eg_3_4_6.secondary_modes == ["SANDBOX_DRILL"]
    assert eg_3_4_6.session_draw_count == 12
    assert eg_3_4_6.exit_gate.rule_type == "diagnostic_accuracy"
    assert eg_3_4_6.exit_gate.min_accuracy_pct == 80.0
    assert eg_3_4_6.exit_gate.time_limit_sec == 900

    # Key Phase 4 spreadsheet gates
    im_4_4_5 = catalog.modules_by_id["im_4_4_5"]
    assert im_4_4_5.title.en == "Move-12 Rapid Check-In Protocol"
    assert im_4_4_5.session_draw_count == 10
    im_4_4_6 = catalog.modules_by_id["im_4_4_6"]
    assert im_4_4_6.title.en == "Grand Imbalances Synthesis Boss (Phase 4 Exit)"
    assert im_4_4_6.session_draw_count == 15
    assert im_4_4_6.exit_gate.min_accuracy_pct == 80.0
    assert im_4_4_6.exit_gate.max_hints_allowed == 0

    # Key Phase 5 spreadsheet gates
    wp_5_3_6 = catalog.modules_by_id["wp_5_3_6"]
    assert wp_5_3_6.title.en == "Single-Day ≥85% Mastery Gate"
    assert wp_5_3_6.playable_in_release == "v0.4.0"
    assert wp_5_3_6.exit_gate.rule_type == "woodpecker_sprint"
    assert wp_5_3_6.exit_gate.min_accuracy_pct == 85.0
    wp_5_4_6 = catalog.modules_by_id["wp_5_4_6"]
    assert wp_5_4_6.title.en == "Grand Woodpecker & Rapid Transfer Boss (Phase 5 Exit)"
    assert wp_5_4_6.session_draw_count == 30
    assert wp_5_4_6.exit_gate.time_limit_sec == 600

    # All 54 Phase 6 Yusupov modules (yu_6_1_1..yu_6_3_18) & 24-puzzle synthesis exams
    p6_mods = catalog.modules_by_phase["phase_6"]
    assert len(p6_mods) == 54
    for mod in p6_mods:
        assert mod.playable_in_release == "v0.4.0"
        assert mod.primary_mode == "LESSON_EXAM"
        assert mod.hints_enabled is False
        idx = int(mod.code.split(".")[-1])
        if idx in {6, 12, 18}:
            assert mod.session_draw_count == 24
            assert mod.is_diagnostic_mix is True
            assert len(mod.exit_gate.reset_block_module_ids) == 6
        else:
            assert mod.session_draw_count == 12
            assert mod.exit_gate.reset_block_module_ids == [mod.module_id]

    yu_grad = catalog.modules_by_id["yu_6_3_18"]
    assert yu_grad.code == "YU-6.3.18"
    assert yu_grad.exit_gate.min_exam_points == 18
    assert yu_grad.exit_gate.partial_min_exam_points == 14
    assert yu_grad.exit_gate.cooldown_days_on_partial == 30
    assert yu_grad.exit_gate.time_limit_sec == 10800

    # Option A badge reconciliation (REQ-GAM-003): 26 live v0.2.0 badges preserved
    v020_badges = [b for b in catalog.badges if b.playable_in_release == "v0.2.0"]
    v030_badges = [b for b in catalog.badges if b.playable_in_release == "v0.3.0"]
    v040_badges = [b for b in catalog.badges if b.playable_in_release == "v0.4.0"]
    assert len(v020_badges) == 26
    assert {b.badge_id for b in v030_badges} == {"ACH-PH-03", "ACH-PH-04", "ACH-PH-05"}
    assert {b.badge_id for b in v040_badges} == {"ACH-PH-06", "ACH-PH-07", "ACH-PH-08"}
    assert catalog.badges_by_id["ACH-PH-05"].target_threshold == 6.0


def test_phase3_endgame_catalog_bilingual_integrity_gates_and_referential_checks(
    tmp_path: Path,
) -> None:
    """Verify Story #56: 24 Phase 3 bilingual lessons, 218 exercises, gates & ETag integrity."""
    adapter = StaticJsonCatalogAdapter()
    catalog = adapter.get_catalog()

    p3_modules = adapter.list_modules("phase_3")
    assert len(p3_modules) == 24
    p3_lessons = [les for les in catalog.lessons if les.phase_id == "phase_3"]
    p3_exercises = [ex for ex in catalog.exercises if isinstance(ex, Phase3ExerciseSpec)]
    assert len(p3_lessons) == 24
    assert len(p3_exercises) == 218

    # Every Phase 3 module has a lesson with verified microCheck + >= pool_size distinct exercises
    for mod in p3_modules:
        mod_lessons = adapter.get_lessons(mod.module_id)
        assert len(mod_lessons) == 1
        assert mod_lessons[0].micro_check is not None
        assert mod_lessons[0].board_state.arrows
        mod_exercises = adapter.get_exercises(mod.module_id)
        assert len(mod_exercises) >= mod.session_draw_count
        assert len(mod_exercises) >= mod.pool_size
        fens = [ex.fen for ex in mod_exercises]
        assert len(set(fens)) == len(fens), f"Duplicate FENs in {mod.module_id}"
        if mod.secondary_modes:
            assert adapter.is_hybrid_module(mod.module_id) is True
            assert set(adapter.get_module_exercise_modes(mod.module_id)) == {
                mod.primary_mode,
                *mod.secondary_modes,
            }

    # Special Phase 3 gates (REQ-ENDG-002 / REQ-ENDG-003)
    eg_336 = adapter.get_exercises("eg_3_3_6")
    assert len(eg_336) == 6
    assert [
        ex.sandbox_config.win_condition
        for ex in eg_336
        if isinstance(ex, Phase3ExerciseSpec) and ex.sandbox_config is not None
    ] == ["promotion", "hold_draw", "promotion", "hold_draw", "promotion", "hold_draw"]

    eg_346 = adapter.get_exercises("eg_3_4_6")
    assert len(eg_346) == 12
    assert sum(1 for ex in eg_346 if ex.mode == "PUZZLE_DIAGNOSTIC") == 8
    assert sum(1 for ex in eg_346 if ex.mode == "SANDBOX_DRILL") == 4

    # Deterministic ETag reacts to edits in lessons_p3.json & exercises_p3.json
    copy_dir = tmp_path / "p3_etag"
    shutil.copytree(DEFAULT_STATIC_CATALOG_DIR, copy_dir)
    baseline = load_curriculum_catalog_from_dir(copy_dir)
    assert baseline.etag == catalog.etag

    p3_les_path = copy_dir / "lessons_p3.json"
    p3_les_raw = json.loads(p3_les_path.read_text(encoding="utf-8"))
    p3_les_raw["lessons"][0]["title"]["en"] = "The Rule of the Square (Updated)"
    p3_les_path.write_text(json.dumps(p3_les_raw), encoding="utf-8")
    mutated = load_curriculum_catalog_from_dir(copy_dir)
    assert mutated.etag != baseline.etag

    # Cross-file referential integrity rejects undeclared exercise mode in exercises_p3.json
    bad_mode_dir = tmp_path / "p3_bad_mode"
    shutil.copytree(DEFAULT_STATIC_CATALOG_DIR, bad_mode_dir)
    p3_ex_path = bad_mode_dir / "exercises_p3.json"
    p3_ex_raw = json.loads(p3_ex_path.read_text(encoding="utf-8"))
    # eg_3_1_2 only declares SANDBOX_DRILL, so assigning a PUZZLE_GUIDED to it must fail
    target_ex = next(ex for ex in p3_ex_raw["exercises"] if ex["moduleId"] == "eg_3_2_1")
    target_ex["moduleId"] = "eg_3_1_2"
    p3_ex_path.write_text(json.dumps(p3_ex_raw), encoding="utf-8")
    with pytest.raises(AdapterConfigurationError, match="not declared on module"):
        load_curriculum_catalog_from_dir(bad_mode_dir)

    # Cross-check all committed bundles (incl. Phase 3 & Phase 4) via Node chess.js
    seed_mod = _load_seed_module()
    cross_check_fn = getattr(seed_mod, "cross_check_with_chessjs")
    assert cross_check_fn(DEFAULT_STATIC_CATALOG_DIR) == []


def test_phase4_imbalances_catalog_distinct_fens_taxonomy_and_referential_checks(
    tmp_path: Path,
) -> None:
    """Verify Story #62: 24 Phase 4 lessons, 277 distinct-FEN exercises, 7 imbalances & ETag."""
    adapter = StaticJsonCatalogAdapter()
    catalog = adapter.get_catalog()

    p4_modules = adapter.list_modules("phase_4")
    assert len(p4_modules) == 24
    p4_lessons = adapter.list_phase_lessons("phase_4")
    p4_exercises = [
        ex for ex in adapter.list_phase_exercises("phase_4")
        if isinstance(ex, ImbalanceExerciseSpec)
    ]
    assert len(p4_lessons) == 24
    assert len(p4_exercises) == 277

    # 100% globally distinct FENs across the entire Phase 4 catalog (zero placeholder FENs)
    all_p4_fens = [ex.fen for ex in p4_exercises]
    assert len(set(all_p4_fens)) == 277

    # Exact mode counts across all 24 Phase 4 modules
    assert sum(1 for ex in p4_exercises if ex.mode == "IMBALANCE_TAGGER") == 206
    assert sum(1 for ex in p4_exercises if ex.mode == "SANDBOX_DRILL") == 37
    assert sum(1 for ex in p4_exercises if ex.mode == "PUZZLE_GUIDED") == 34

    # Every module has a bilingual IMBALANCE_GUIDE lesson with verified microCheck & >= poolSize
    covered_imbalances: set[str] = set()
    for mod in p4_modules:
        mod_lessons = adapter.get_lessons(mod.module_id)
        assert len(mod_lessons) == 1
        assert mod_lessons[0].content_type == "IMBALANCE_GUIDE"
        assert mod_lessons[0].micro_check is not None
        assert mod_lessons[0].board_state.arrows
        mod_exercises = adapter.get_exercises(mod.module_id)
        assert len(mod_exercises) >= mod.session_draw_count
        assert len(mod_exercises) >= mod.pool_size
        if mod.secondary_modes:
            assert adapter.is_hybrid_module(mod.module_id) is True
            assert set(adapter.get_module_exercise_modes(mod.module_id)) == {
                mod.primary_mode,
                *mod.secondary_modes,
            }
        for ex in mod_exercises:
            assert isinstance(ex, ImbalanceExerciseSpec)
            if mod.is_diagnostic_mix or not mod.hints_enabled:
                assert ex.hint_text is None
            if ex.imbalance_config is not None:
                covered_imbalances.update(ex.imbalance_config.primary_imbalances)
                assert ex.imbalance_config.tactical_safety_uci

    assert covered_imbalances == CANONICAL_SEVEN_IMBALANCES

    # Special Phase 4 gate contracts: IM-4.4.5 (10 Move-12 items) & IM-4.4.6 (15 Boss items)
    im_445 = adapter.get_exercises("im_4_4_5")
    assert len(im_445) == 10
    for ex in im_445:
        assert isinstance(ex, ImbalanceExerciseSpec)
        assert ex.mode == "IMBALANCE_TAGGER"
        assert ex.time_limit_sec == 60
        assert ex.hint_text is None
        assert ex.imbalance_config is not None
        assert len(ex.imbalance_config.primary_imbalances) == 2

    im_446 = adapter.get_exercises("im_4_4_6")
    assert len(im_446) == 15
    boss_imbalances: set[str] = set()
    for ex in im_446:
        assert isinstance(ex, ImbalanceExerciseSpec)
        assert ex.mode == "IMBALANCE_TAGGER"
        assert ex.is_diagnostic is True
        assert ex.hint_text is None
        assert ex.imbalance_config is not None
        boss_imbalances.update(ex.imbalance_config.primary_imbalances)
    assert boss_imbalances == CANONICAL_SEVEN_IMBALANCES

    # Deterministic ETag reacts to edits in lessons_p4.json & exercises_p4.json
    copy_dir = tmp_path / "p4_etag"
    shutil.copytree(DEFAULT_STATIC_CATALOG_DIR, copy_dir)
    baseline = load_curriculum_catalog_from_dir(copy_dir)
    assert baseline.etag == catalog.etag

    p4_les_path = copy_dir / "lessons_p4.json"
    p4_les_raw = json.loads(p4_les_path.read_text(encoding="utf-8"))
    p4_les_raw["lessons"][0]["title"]["en"] = "Anatomy of the 7 Imbalances (Updated)"
    p4_les_path.write_text(json.dumps(p4_les_raw), encoding="utf-8")
    assert load_curriculum_catalog_from_dir(copy_dir).etag != baseline.etag

    # Validator rejects duplicate FENs in exercises_p4.json
    dup_dir = tmp_path / "p4_dup_fen"
    shutil.copytree(DEFAULT_STATIC_CATALOG_DIR, dup_dir)
    p4_ex_path = dup_dir / "exercises_p4.json"
    p4_ex_raw = json.loads(p4_ex_path.read_text(encoding="utf-8"))
    p4_ex_raw["exercises"][1]["fen"] = p4_ex_raw["exercises"][0]["fen"]
    p4_ex_raw["exercises"][1]["playerColor"] = p4_ex_raw["exercises"][0]["playerColor"]
    p4_ex_path.write_text(json.dumps(p4_ex_raw), encoding="utf-8")
    _, dup_errors = validate_catalog_directory(dup_dir)
    assert any("duplicate Phase 4 FEN" in err for err in dup_errors)


def test_phase5_woodpecker_catalog_700_deck_transfer_pools_cc0_csv_and_payload_budget(
    tmp_path: Path,
) -> None:
    """Verify Story #70: 24 Phase 5 lessons, 700-puzzle deck, transfer pools, CC0 CSV & budget."""
    adapter = StaticJsonCatalogAdapter()
    catalog = adapter.get_catalog()

    # 1. Exact 24 Phase 5 lessons & 934 globally distinct exercises (0 overlap with Phases 2-4)
    p5_modules = adapter.list_modules("phase_5")
    assert len(p5_modules) == 24
    p5_lessons = adapter.list_phase_lessons("phase_5")
    p5_exercises = [
        ex for ex in adapter.list_phase_exercises("phase_5")
        if isinstance(ex, WoodpeckerExerciseSpec)
    ]
    assert len(p5_lessons) == 24
    assert len(p5_exercises) == 934
    p5_fens = {ex.fen for ex in p5_exercises}
    assert len(p5_fens) == 934

    prior_fens = {
        ex.fen
        for ex in catalog.exercises
        if ex.phase_id in {"phase_2", "phase_3", "phase_4"}
    }
    assert p5_fens.isdisjoint(prior_fens)

    # 2. Exact 700-puzzle core deck (Batch A 1..200, B 201..450, C 451..700) & 234 transfer items
    core_deck = adapter.list_woodpecker_core_deck()
    batch_a = adapter.list_woodpecker_core_deck("A")
    batch_b = adapter.list_woodpecker_core_deck("B")
    batch_c = adapter.list_woodpecker_core_deck("C")
    transfer_pool = adapter.list_woodpecker_transfer_exercises()
    assert len(core_deck) == 700
    assert [ex.deck_index for ex in core_deck] == list(range(1, 701))
    assert len(batch_a) == 200 and all(ex.module_id == "wp_5_1_3" for ex in batch_a)
    assert len(batch_b) == 250 and all(ex.module_id == "wp_5_1_4" for ex in batch_b)
    assert len(batch_c) == 250 and all(ex.module_id == "wp_5_1_5" for ex in batch_c)
    assert len(transfer_pool) == 234
    assert {ex.fen for ex in core_deck}.isdisjoint({ex.fen for ex in transfer_pool})

    # 3. Virtual core-deck resolution for Cycles 2-7 & Bottleneck modules (zero JSON duplication)
    for mod_id in sorted(WOODPECKER_FULL_DECK_MODULE_IDS | WOODPECKER_BOTTLENECK_MODULE_IDS):
        mod = catalog.modules_by_id[mod_id]
        drawn, _ = draw_module_exercises(mod, catalog, [], draw_count=25)
        assert len(drawn) == 25
        assert all(isinstance(ex, WoodpeckerExerciseSpec) for ex in drawn)

    # 4. Special Tier 5.3/5.4 transfer, Zwischenzug, Lv 7 conversion, and Boss contracts
    assert len(adapter.get_exercises("wp_5_3_5")) == 30
    assert len(adapter.get_exercises("wp_5_4_1")) == 15
    assert len(adapter.get_exercises("wp_5_4_2")) == 10
    assert len(adapter.get_exercises("wp_5_4_3")) == 15
    wp_544 = adapter.get_exercises("wp_5_4_4")
    assert len(wp_544) == 6
    assert all(
        isinstance(ex, WoodpeckerExerciseSpec)
        and ex.mode == "SANDBOX_DRILL"
        and ex.rating_band == 1650
        and ex.sandbox_config is not None
        and ex.sandbox_config.bot_level == 7
        for ex in wp_544
    )
    assert len(adapter.get_exercises("wp_5_4_5")) == 8
    wp_546 = adapter.get_exercises("wp_5_4_6")
    assert len(wp_546) == 30
    assert all(
        isinstance(ex, WoodpeckerExerciseSpec)
        and ex.batch == "transfer"
        and ex.mode == "PUZZLE_DIAGNOSTIC"
        and ex.hint_text is None
        and 1500 <= ex.rating_band <= 1750
        for ex in wp_546
    )

    # 5. Compressed payload budget verification (REQ-NFR-001 / REQ-UX-010)
    p5_les_gz = len(
        gzip.compress((DEFAULT_STATIC_CATALOG_DIR / "lessons_p5.json").read_bytes(), 9)
    )
    p5_ex_gz = len(
        gzip.compress((DEFAULT_STATIC_CATALOG_DIR / "exercises_p5.json").read_bytes(), 9)
    )
    total_gz = sum(
        len(gzip.compress(p.read_bytes(), 9))
        for p in DEFAULT_STATIC_CATALOG_DIR.glob("*.json")
    )
    assert p5_les_gz < 30 * 1024, f"lessons_p5.json gzip {p5_les_gz} bytes exceeds 30 KB"
    assert p5_ex_gz < 100 * 1024, f"exercises_p5.json gzip {p5_ex_gz} bytes exceeds 100 KB"
    assert total_gz < 400 * 1024, f"Total catalog gzip {total_gz} bytes exceeds 400 KB"

    # 6. Deterministic ETag reacts to edits in lessons_p5.json & exercises_p5.json
    copy_dir = tmp_path / "p5_etag"
    shutil.copytree(DEFAULT_STATIC_CATALOG_DIR, copy_dir)
    baseline = load_curriculum_catalog_from_dir(copy_dir)
    assert baseline.etag == catalog.etag

    p5_les_path = copy_dir / "lessons_p5.json"
    p5_les_raw = json.loads(p5_les_path.read_text(encoding="utf-8"))
    p5_les_raw["lessons"][0]["title"]["en"] = "Woodpecker Protocol (Updated)"
    p5_les_path.write_text(json.dumps(p5_les_raw), encoding="utf-8")
    assert load_curriculum_catalog_from_dir(copy_dir).etag != baseline.etag

    # 7. Validator rejects duplicate FENs in exercises_p5.json
    dup_dir = tmp_path / "p5_dup_fen"
    shutil.copytree(DEFAULT_STATIC_CATALOG_DIR, dup_dir)
    p5_ex_path = dup_dir / "exercises_p5.json"
    p5_ex_raw = json.loads(p5_ex_path.read_text(encoding="utf-8"))
    p5_ex_raw["exercises"][1]["fen"] = p5_ex_raw["exercises"][0]["fen"]
    p5_ex_raw["exercises"][1]["playerColor"] = p5_ex_raw["exercises"][0]["playerColor"]
    p5_ex_path.write_text(json.dumps(p5_ex_raw), encoding="utf-8")
    _, dup_errors = validate_catalog_directory(dup_dir)
    assert any("duplicate Phase 5 FEN" in err for err in dup_errors)

    # 8. CC0 Lichess CSV ingestion deterministically populates Phase 5 batches & Zwischenzug pool
    seed_mod = _load_seed_module()
    p5_csv = tmp_path / "lichess_p5_sample.csv"
    p5_csv.write_text(
        "PuzzleId,FEN,Moves,Rating,RatingDeviation,Popularity,NbPlays,Themes,GameUrl\n"
        "WPP5A001,6k1/5ppp/p7/8/8/7P/5PP1/3R2K1 b - - 0 25,"
        "a6a5 d1d8,1180,45,96,1200,backRankMate short,https://lichess.org/p5a\n"
        "WPP5B001,2r3k1/5ppp/p7/8/8/7P/3R1PP1/3R2K1 b - - 0 25,"
        "a6a5 d2d8 c8d8 d1d8,1420,45,94,950,deflection backRankMate,https://lichess.org/p5b\n"
        "WPP5C001,2r1r1k1/5ppp/p7/8/8/7P/4RPP1/4R1K1 b - - 0 25,"
        "a6a5 e2e8 c8e8 e1e8,1620,45,95,880,backRankMate sacrifice,https://lichess.org/p5c\n"
        "WPP5ZW01,2r3k1/5ppp/p7/3N4/8/7P/5PP1/6K1 b - - 0 25,"
        "a6a5 d5e7 g8h8 e7c8,1660,45,97,1100,intermezzo fork,https://lichess.org/p5zw\n",
        encoding="utf-8",
    )
    seeded_dir = tmp_path / "seeded_p5_v1"
    write_fn = getattr(seed_mod, "write_catalog_bundles")
    seeded = write_fn(seeded_dir, lichess_csv=p5_csv)
    assert any(
        isinstance(ex, WoodpeckerExerciseSpec)
        and ex.source == "lichess_cc0"
        and ex.source_puzzle_id == "WPP5A001"
        and ex.batch == "A"
        and ex.deck_index == 1
        for ex in seeded.exercises_by_module["wp_5_1_3"]
    )
    assert any(
        isinstance(ex, WoodpeckerExerciseSpec)
        and ex.source == "lichess_cc0"
        and ex.source_puzzle_id == "WPP5B001"
        and ex.batch == "B"
        and ex.deck_index == 201
        for ex in seeded.exercises_by_module["wp_5_1_4"]
    )
    assert any(
        isinstance(ex, WoodpeckerExerciseSpec)
        and ex.source == "lichess_cc0"
        and ex.source_puzzle_id == "WPP5C001"
        and ex.batch == "C"
        and ex.deck_index == 451
        for ex in seeded.exercises_by_module["wp_5_1_5"]
    )
    assert any(
        isinstance(ex, WoodpeckerExerciseSpec)
        and ex.source == "lichess_cc0"
        and ex.source_puzzle_id == "WPP5ZW01"
        and ex.batch == "transfer"
        and ex.deck_index is None
        for ex in seeded.exercises_by_module["wp_5_4_3"]
    )

    # Cross-check seeded CSV output with Node chess.js
    cross_check_fn = getattr(seed_mod, "cross_check_with_chessjs")
    assert cross_check_fn(seeded_dir) == []


def test_phase6_yusupov_lessons_and_orange_blue_exam_catalog(
    tmp_path: Path,
) -> None:
    """Verify Story #78: 54 Phase 6 lessons, 504 Orange/Blue exams, partial credit & CI."""
    adapter = StaticJsonCatalogAdapter()
    catalog = adapter.get_catalog()

    # 1. All 54 Phase 6 modules have bilingual master-concept cards with verified microChecks
    p6_modules = adapter.list_modules("phase_6")
    assert len(p6_modules) == 54
    p6_lessons = adapter.list_phase_lessons("phase_6")
    assert len(p6_lessons) == 54
    concept_cards = sum(1 for les in p6_lessons if les.content_type == "CONCEPT_CARD")
    annotated_cards = sum(1 for les in p6_lessons if les.content_type == "ANNOTATED_GAME")
    assert (concept_cards, annotated_cards) == (45, 9)
    for mod in p6_modules:
        mod_lessons = adapter.get_lessons(mod.module_id)
        assert len(mod_lessons) == 1
        assert mod_lessons[0].micro_check is not None
        assert mod_lessons[0].board_state.arrows

    # 2. Exact 252 Orange + 252 Blue + 252 Green = 756 globally distinct Phase 6 exams
    orange_exams = adapter.list_phase6_exams(color_tier="Orange")
    blue_exams = adapter.list_phase6_exams(color_tier="Blue")
    green_exams = adapter.list_phase6_exams(color_tier="Green")
    all_p6_exams = adapter.list_phase6_exams()
    assert len(orange_exams) == 252
    assert len(blue_exams) == 252
    assert len(green_exams) == 252
    assert len(all_p6_exams) == 756
    assert len(adapter.list_phase6_exams(book_number=1)) == 84
    assert len(adapter.list_phase6_exams(book_number=6)) == 84
    assert len(adapter.list_phase6_exams(book_number=9)) == 84

    p6_fens = {ex.fen for ex in all_p6_exams}
    assert len(p6_fens) == 756
    prior_fens = {
        ex.fen
        for ex in catalog.exercises
        if ex.phase_id in {"phase_2", "phase_3", "phase_4", "phase_5"}
    }
    assert p6_fens.isdisjoint(prior_fens)

    # 3. Verify 12-puzzle 2-pt partial-credit chapters & 24-puzzle 1-pt synthesis exams
    for mod in p6_modules:
        if mod.sub_tier not in {"Orange", "Blue"}:
            continue
        mod_exs = [
            ex for ex in adapter.get_exercises(mod.module_id) if isinstance(ex, ExamExerciseSpec)
        ]
        mod_idx = int(mod.code.split(".")[-1])
        if mod_idx in {6, 12, 18}:
            assert len(mod_exs) == 24
            assert [ex.exam_slot for ex in mod_exs] == list(range(1, 25))
            for ex in mod_exs:
                assert ex.max_points == 1
                assert ex.solution_tree.max_points == 1
                assert ex.partial_credit_lines == []
                assert ex.solution_tree.remedial_module_id in catalog.modules_by_id
        else:
            assert len(mod_exs) == 12
            assert [ex.exam_slot for ex in mod_exs] == list(range(1, 13))
            for ex in mod_exs:
                assert ex.max_points == 2
                assert ex.solution_tree.max_points == 2
                assert len(ex.partial_credit_lines) >= 1
                assert ex.partial_credit_lines[0].awarded_points == 1

    # 4. Live scoring integration: 2/2 main line, 1/2 partial credit, 0/2 miss + remedial link
    yu_611 = catalog.modules_by_id["yu_6_1_1"]
    yu_611_exs = [
        ex for ex in adapter.get_exercises("yu_6_1_1") if isinstance(ex, ExamExerciseSpec)
    ]
    attempts_611: list[CurriculumExerciseAttempt] = []
    for idx, ex in enumerate(yu_611_exs):
        if idx < 8:
            # 8 x 2 pts = 16 pts
            attempts_611.append(
                CurriculumExerciseAttempt(
                    exercise_id=ex.exercise_id,
                    solved=True,
                    solve_time_ms=15_000,
                    submitted_uci_moves=list(ex.solution_tree.uci_moves),
                )
            )
        elif idx < 10:
            # 2 x 1 pt partial credit = 2 pts (total 18/24 -> pass!)
            attempts_611.append(
                CurriculumExerciseAttempt(
                    exercise_id=ex.exercise_id,
                    solved=False,
                    mistakes_count=1,
                    solve_time_ms=18_000,
                    submitted_uci_moves=list(ex.partial_credit_lines[0].uci_moves),
                )
            )
        else:
            # 2 x 0 pts
            attempts_611.append(
                CurriculumExerciseAttempt(
                    exercise_id=ex.exercise_id,
                    solved=False,
                    mistakes_count=2,
                    solve_time_ms=20_000,
                    submitted_uci_moves=["a1a1"],
                )
            )
    req_611 = CurriculumSessionCreateRequest(
        session_id="sess-p6-catalog-partial",
        module_id="yu_6_1_1",
        duration_sec=1800,
        attempts=attempts_611,
    )
    metrics_611 = compute_session_metrics(yu_611, req_611, catalog)
    assert metrics_611.exam_points_earned == 18
    assert metrics_611.exam_points_max == 24
    assert metrics_611.score_100 == 75

    yu_616 = catalog.modules_by_id["yu_6_1_6"]
    yu_616_exs = [
        ex for ex in adapter.get_exercises("yu_6_1_6") if isinstance(ex, ExamExerciseSpec)
    ]
    attempts_616 = [
        CurriculumExerciseAttempt(
            exercise_id=ex.exercise_id,
            solved=(idx > 0),
            mistakes_count=(0 if idx > 0 else 1),
            solve_time_ms=15_000,
            submitted_uci_moves=(
                list(ex.solution_tree.uci_moves) if idx > 0 else ["a1a1"]
            ),
        )
        for idx, ex in enumerate(yu_616_exs)
    ]
    metrics_616 = compute_session_metrics(
        yu_616,
        CurriculumSessionCreateRequest(
            session_id="sess-p6-synth-remedial",
            module_id="yu_6_1_6",
            duration_sec=3600,
            attempts=attempts_616,
        ),
        catalog,
    )
    assert metrics_616.exam_points_earned == 23
    assert yu_616_exs[0].solution_tree.remedial_module_id in metrics_616.remedial_module_ids

    # 5. Compressed payload budgets remain lean (< 400 KB total)
    p6_les_gz = len(
        gzip.compress((DEFAULT_STATIC_CATALOG_DIR / "lessons_p6.json").read_bytes(), 9)
    )
    p6_or_gz = len(
        gzip.compress(
            (DEFAULT_STATIC_CATALOG_DIR / "exercises_p6_orange.json").read_bytes(), 9
        )
    )
    p6_bl_gz = len(
        gzip.compress(
            (DEFAULT_STATIC_CATALOG_DIR / "exercises_p6_blue.json").read_bytes(), 9
        )
    )
    assert p6_les_gz < 40 * 1024
    assert p6_or_gz < 30 * 1024
    assert p6_bl_gz < 30 * 1024

    # 6. ETag reacts to edits in lessons_p6.json & exercises_p6_orange.json
    copy_dir = tmp_path / "p6_etag"
    shutil.copytree(DEFAULT_STATIC_CATALOG_DIR, copy_dir)
    baseline = load_curriculum_catalog_from_dir(copy_dir)
    assert baseline.etag == catalog.etag

    p6_les_path = copy_dir / "lessons_p6.json"
    p6_les_raw = json.loads(p6_les_path.read_text(encoding="utf-8"))
    p6_les_raw["lessons"][0]["title"]["en"] = "Build Up 1: Candidate Moves (Updated)"
    p6_les_path.write_text(json.dumps(p6_les_raw), encoding="utf-8")
    assert load_curriculum_catalog_from_dir(copy_dir).etag != baseline.etag

    # 7. Validator rejects duplicate Phase 6 FEN, copyright leaks & illegal partial-credit UCI
    bad_dir = tmp_path / "p6_bad"
    shutil.copytree(DEFAULT_STATIC_CATALOG_DIR, bad_dir)
    p6_or_path = bad_dir / "exercises_p6_orange.json"
    p6_or_raw = json.loads(p6_or_path.read_text(encoding="utf-8"))
    p6_or_raw["exercises"][1]["fen"] = p6_or_raw["exercises"][0]["fen"]
    p6_or_raw["exercises"][1]["playerColor"] = p6_or_raw["exercises"][0]["playerColor"]
    p6_or_raw["exercises"][2]["partialCreditLines"][0]["uciMoves"] = ["a1h8"]
    p6_or_raw["exercises"][3]["prompt"]["en"] = "Quality Chess ISBN 978-1906552"
    p6_or_path.write_text(json.dumps(p6_or_raw), encoding="utf-8")
    _, bad_errors = validate_catalog_directory(bad_dir)
    assert any("duplicate Phase 6 FEN" in err for err in bad_errors)
    assert any("publisher copyright leak" in err for err in bad_errors)
    assert any(p6_or_raw["exercises"][2]["exerciseId"] in err for err in bad_errors)

    # 8. CC0 Lichess CSV ingestion populates Phase 6 Orange & Blue slots & passes chess.js
    seed_mod = _load_seed_module()
    p6_csv = tmp_path / "lichess_p6_sample.csv"
    p6_csv.write_text(
        "PuzzleId,FEN,Moves,Rating,RatingDeviation,Popularity,NbPlays,Themes,GameUrl\n"
        "P6OR0001,6k1/5ppp/p7/8/8/7P/3R1PP1/4R1K1 b - - 0 28,"
        "a6a5 e1e8,1560,45,96,1200,backRankMate short,https://lichess.org/p6or\n"
        "P6BL0001,2r3k1/5ppp/p7/8/8/7P/3R1PP1/3R2K1 b - - 0 28,"
        "a6a5 d2d8 c8d8 d1d8,1860,45,95,900,deflection backRankMate,https://lichess.org/p6bl\n",
        encoding="utf-8",
    )
    seeded_dir = tmp_path / "seeded_p6_v1"
    write_fn = getattr(seed_mod, "write_catalog_bundles")
    seeded = write_fn(seeded_dir, lichess_csv=p6_csv)
    assert any(
        isinstance(ex, ExamExerciseSpec)
        and ex.source == "lichess_cc0"
        and ex.source_puzzle_id == "P6OR0001"
        and ex.color_tier == "Orange"
        for ex in seeded.exercises
    )
    assert any(
        isinstance(ex, ExamExerciseSpec)
        and ex.source == "lichess_cc0"
        and ex.source_puzzle_id == "P6BL0001"
        and ex.color_tier == "Blue"
        for ex in seeded.exercises
    )
    cross_check_fn = getattr(seed_mod, "cross_check_with_chessjs")
    assert cross_check_fn(seeded_dir) == []


def test_phase6_green_tier_grand_graduation_and_full_174_module_ci_suite(
    tmp_path: Path,
) -> None:
    """Verify Story #79: Green Tier (18 modules), Grand Graduation, <250ms load & 6-phase CI."""
    # 1. Cold-start benchmark test (<250ms for all 16 bundles / 174 modules / 2,313 exercises)
    load_times_ms: list[float] = []
    adapter: StaticJsonCatalogAdapter | None = None
    for _ in range(3):
        t0 = time.perf_counter()
        adapter = StaticJsonCatalogAdapter()
        load_times_ms.append((time.perf_counter() - t0) * 1000.0)
    assert adapter is not None
    median_ms = sorted(load_times_ms)[1]
    assert median_ms < 250.0, (
        f"StaticJsonCatalogAdapter median load {median_ms:.1f}ms exceeds 250ms budget "
        f"(runs={[round(v, 1) for v in load_times_ms]})"
    )
    catalog = adapter.get_catalog()

    # 2. All 16 bundles loaded, deterministic ETag, and 174/174 module coverage
    expected_bundles = (
        "phases.json",
        "modules.json",
        "lessons_p1_p2.json",
        "exercises_p1.json",
        "exercises_p2.json",
        "badges.json",
        "lessons_p3.json",
        "lessons_p4.json",
        "lessons_p5.json",
        "lessons_p6.json",
        "exercises_p3.json",
        "exercises_p4.json",
        "exercises_p5.json",
        "exercises_p6_orange.json",
        "exercises_p6_blue.json",
        "exercises_p6_green.json",
    )
    assert adapter.loaded_bundles() == expected_bundles
    assert len(catalog.modules) == 174
    assert len(catalog.lessons) == 174
    virtual_wp = WOODPECKER_FULL_DECK_MODULE_IDS | WOODPECKER_BOTTLENECK_MODULE_IDS
    for mod in catalog.modules:
        assert adapter.get_lessons(mod.module_id), f"Missing lesson for {mod.module_id}"
        if mod.module_id not in virtual_wp:
            assert len(adapter.get_exercises(mod.module_id)) >= mod.session_draw_count, (
                f"Module {mod.module_id} has fewer exercises than sessionDrawCount"
            )

    # 3. Verify all 18 Green-Tier modules (Books 7-9, 252 exams, 2000-2350 Elo)
    green_modules = [
        mod for mod in adapter.list_modules("phase_6") if mod.sub_tier == "Green"
    ]
    assert len(green_modules) == 18
    green_exams = adapter.list_phase6_exams(color_tier="Green")
    assert len(green_exams) == 252
    for book_num in (7, 8, 9):
        book_items = adapter.list_phase6_exams(color_tier="Green", book_number=book_num)
        assert len(book_items) == 84
    for ex in green_exams:
        assert 2000 <= ex.rating_band <= 2350
        assert ex.color_tier == "Green"

    for mod in green_modules:
        mod_exs = [
            ex for ex in adapter.get_exercises(mod.module_id) if isinstance(ex, ExamExerciseSpec)
        ]
        mod_idx = int(mod.code.split(".")[-1])
        if mod_idx in {6, 12, 18}:
            assert len(mod_exs) == 24
            assert [ex.exam_slot for ex in mod_exs] == list(range(1, 25))
            expected_t = 450 if mod_idx == 18 else 250
            for ex in mod_exs:
                assert ex.max_points == 1
                assert ex.time_limit_sec == expected_t
                assert ex.partial_credit_lines == []
                assert ex.solution_tree.remedial_module_id in catalog.modules_by_id
        else:
            assert len(mod_exs) == 12
            assert [ex.exam_slot for ex in mod_exs] == list(range(1, 13))
            for ex in mod_exs:
                assert ex.max_points == 2
                assert ex.time_limit_sec == 300
                assert len(ex.partial_credit_lines) >= 1
                assert ex.partial_credit_lines[0].awarded_points == 1

    # 4. Grand Graduation Exam (YU-6.3.18): 24 puzzles, 2000+ Elo, 180m, all 3 tiers remedial
    grad_mod = catalog.modules_by_id["yu_6_3_18"]
    grad_exs = [
        ex for ex in adapter.get_exercises("yu_6_3_18") if isinstance(ex, ExamExerciseSpec)
    ]
    assert len(grad_exs) == 24
    grad_remedial_tiers = {
        catalog.modules_by_id[ex.solution_tree.remedial_module_id].sub_tier
        for ex in grad_exs
        if ex.solution_tree.remedial_module_id is not None
    }
    assert grad_remedial_tiers == {"Orange", "Blue", "Green"}
    assert sum(ex.time_limit_sec or 0 for ex in grad_exs) == 10_800
    assert all(2000 <= ex.rating_band <= 2350 for ex in grad_exs)

    # 5. Live scoring integration on Green chapter (yu_6_3_1) & Grand Graduation (yu_6_3_18)
    yu_631 = catalog.modules_by_id["yu_6_3_1"]
    yu_631_exs = [
        ex for ex in adapter.get_exercises("yu_6_3_1") if isinstance(ex, ExamExerciseSpec)
    ]
    attempts_631 = [
        CurriculumExerciseAttempt(
            exercise_id=ex.exercise_id,
            solved=(idx < 7),
            mistakes_count=(0 if idx < 7 else 1),
            solve_time_ms=18_000,
            submitted_uci_moves=(
                list(ex.solution_tree.uci_moves)
                if idx < 7
                else (
                    list(ex.partial_credit_lines[0].uci_moves)
                    if idx < 10
                    else ["a1a1"]
                )
            ),
        )
        for idx, ex in enumerate(yu_631_exs)
    ]
    metrics_631 = compute_session_metrics(
        yu_631,
        CurriculumSessionCreateRequest(
            session_id="sess-p6-green-partial",
            module_id="yu_6_3_1",
            duration_sec=2400,
            attempts=attempts_631,
        ),
        catalog,
    )
    assert metrics_631.exam_points_earned == 17  # 7*2 + 3*1 = 17/24 pass
    assert metrics_631.exam_points_max == 24

    attempts_grad = [
        CurriculumExerciseAttempt(
            exercise_id=ex.exercise_id,
            solved=(idx < 18),
            mistakes_count=(0 if idx < 18 else 1),
            solve_time_ms=25_000,
            submitted_uci_moves=(
                list(ex.solution_tree.uci_moves) if idx < 18 else ["a1a1"]
            ),
        )
        for idx, ex in enumerate(grad_exs)
    ]
    metrics_grad = compute_session_metrics(
        grad_mod,
        CurriculumSessionCreateRequest(
            session_id="sess-p6-grand-grad",
            module_id="yu_6_3_18",
            duration_sec=7200,
            attempts=attempts_grad,
        ),
        catalog,
    )
    assert metrics_grad.exam_points_earned == 18
    assert metrics_grad.score_100 == 75
    assert len(metrics_grad.remedial_module_ids) >= 1

    # 6. Compressed payload budget (<30 KB Green bundle, <400 KB full 16-bundle catalog)
    green_gz = len(
        gzip.compress(
            (DEFAULT_STATIC_CATALOG_DIR / "exercises_p6_green.json").read_bytes(), 9
        )
    )
    total_gz = sum(
        len(gzip.compress(path.read_bytes(), 9))
        for path in sorted(DEFAULT_STATIC_CATALOG_DIR.glob("*.json"))
    )
    assert green_gz < 30 * 1024
    assert total_gz < 400 * 1024

    # 7. Deterministic ETag reacts to edits in exercises_p6_green.json & missing Green fails
    copy_dir = tmp_path / "p6_green_etag"
    shutil.copytree(DEFAULT_STATIC_CATALOG_DIR, copy_dir)
    baseline = load_curriculum_catalog_from_dir(copy_dir)
    assert baseline.etag == catalog.etag

    green_path = copy_dir / "exercises_p6_green.json"
    green_raw = json.loads(green_path.read_text(encoding="utf-8"))
    green_raw["exercises"][0]["prompt"]["en"] = "Calculate the candidate master line cleanly."
    green_path.write_text(json.dumps(green_raw), encoding="utf-8")
    assert load_curriculum_catalog_from_dir(copy_dir).etag != baseline.etag

    missing_green_dir = tmp_path / "p6_missing_green"
    shutil.copytree(DEFAULT_STATIC_CATALOG_DIR, missing_green_dir)
    (missing_green_dir / "exercises_p6_green.json").unlink()
    _, missing_errs = validate_catalog_directory(missing_green_dir)
    assert any("Phase 6 Green tier: expected exactly 252" in err for err in missing_errs)

    # 8. CC0 Lichess CSV ingestion populates Green Tier (2000+ Elo) & passes 6-phase chess.js
    seed_mod = _load_seed_module()
    p6_green_csv = tmp_path / "lichess_p6_green_sample.csv"
    p6_green_csv.write_text(
        "PuzzleId,FEN,Moves,Rating,RatingDeviation,Popularity,NbPlays,Themes,GameUrl\n"
        "P6GR0001,2r3k1/5ppp/p7/8/8/7P/3R1PP1/4R1K1 b - - 0 28,"
        "a6a5 e1e8 c8e8 d2d8,2120,45,96,1100,deflection backRankMate,https://lichess.org/p6gr\n",
        encoding="utf-8",
    )
    seeded_dir = tmp_path / "seeded_p6_green_v1"
    write_fn = getattr(seed_mod, "write_catalog_bundles")
    seeded = write_fn(seeded_dir, lichess_csv=p6_green_csv)
    assert any(
        isinstance(ex, ExamExerciseSpec)
        and ex.source == "lichess_cc0"
        and ex.source_puzzle_id == "P6GR0001"
        and ex.color_tier == "Green"
        for ex in seeded.exercises
    )
    cross_check_fn = getattr(seed_mod, "cross_check_with_chessjs")
    assert cross_check_fn(seeded_dir) == []
    assert cross_check_fn(DEFAULT_STATIC_CATALOG_DIR) == []
