"""Automated verification suite for Story #36 static JSON catalog & seed pipeline."""

from __future__ import annotations

import importlib.util
import sys
from pathlib import Path

import pytest

from jodachess.adapters.static_catalog import (
    DEFAULT_STATIC_CATALOG_DIR,
    StaticJsonCatalogAdapter,
)
from jodachess.domain.catalog_schemas import Phase1ExerciseSpec, Phase2ExerciseSpec
from jodachess.domain.catalog_validator import (
    validate_catalog,
    validate_catalog_directory,
    validate_standard_fen_and_uci_line,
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
    assert len(catalog.lessons) == 48
    assert len(catalog.exercises) == 128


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
