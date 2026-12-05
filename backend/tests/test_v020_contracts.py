"""Contract tests for v0.2.0 Firestore indexes and static JSON catalog schemas."""

from __future__ import annotations

import json
from pathlib import Path

import pytest
from pydantic import ValidationError

from jodachess.domain.catalog_schemas import (
    CATALOG_SCHEMA_MODELS,
    BadgesCatalogFile,
    ExercisesPhase1CatalogFile,
    ExercisesPhase2CatalogFile,
    LessonsCatalogFile,
    ModulesCatalogFile,
    PhasesCatalogFile,
    SkillWeights5D,
    export_catalog_json_schemas,
)

REPO_ROOT: Path = Path(__file__).resolve().parents[2]
INDEXES_PATH: Path = REPO_ROOT / "firestore.indexes.json"
SCHEMAS_DIR: Path = REPO_ROOT / "backend" / "src" / "jodachess" / "catalog" / "schemas"


def test_firestore_indexes_manifest_has_all_six_composite_indexes() -> None:
    """Verify firestore.indexes.json defines all 6 required composite indexes cleanly."""
    assert INDEXES_PATH.is_file(), "firestore.indexes.json must exist at repo root"
    raw = json.loads(INDEXES_PATH.read_text(encoding="utf-8"))
    assert "indexes" in raw and isinstance(raw["indexes"], list)
    assert "fieldOverrides" in raw and isinstance(raw["fieldOverrides"], list)

    indexes = raw["indexes"]
    assert len(indexes) == 6

    signatures: set[tuple[str, tuple[tuple[str, str], ...]]] = set()
    for entry in indexes:
        assert entry["queryScope"] == "COLLECTION"
        fields = entry["fields"]
        assert len(fields) >= 2, "Composite indexes must contain at least 2 fields"
        field_sig: list[tuple[str, str]] = []
        for field in fields:
            assert field["order"] in {"ASCENDING", "DESCENDING"}
            field_sig.append((field["fieldPath"], field["order"]))
        sig = (entry["collectionGroup"], tuple(field_sig))
        assert sig not in signatures, f"Duplicate composite index: {sig}"
        signatures.add(sig)

    expected = {
        ("games", (("uid", "ASCENDING"), ("createdAt", "DESCENDING"))),
        (
            "user_module_progress",
            (("uid", "ASCENDING"), ("phaseId", "ASCENDING"), ("updatedAt", "DESCENDING")),
        ),
        (
            "user_exercise_states",
            (
                ("uid", "ASCENDING"),
                ("inMistakeVault", "ASCENDING"),
                ("nextReviewAt", "ASCENDING"),
            ),
        ),
        ("feedback_events", (("createdAt", "DESCENDING"), ("__name__", "ASCENDING"))),
        (
            "feedback_events",
            (
                ("reaction", "ASCENDING"),
                ("createdAt", "DESCENDING"),
                ("__name__", "ASCENDING"),
            ),
        ),
        ("pulses", (("createdAt", "DESCENDING"), ("__name__", "ASCENDING"))),
    }
    assert signatures == expected


def test_committed_catalog_json_schemas_match_pydantic_models() -> None:
    """Ensure all 6 exported *.schema.json files are present and stay synced."""
    expected_schemas = export_catalog_json_schemas()
    assert set(expected_schemas.keys()) == {
        "phases",
        "modules",
        "lessons_p1_p2",
        "exercises_p1",
        "exercises_p2",
        "badges",
    }
    assert set(CATALOG_SCHEMA_MODELS.keys()) == set(expected_schemas.keys())

    for name, expected in expected_schemas.items():
        schema_file = SCHEMAS_DIR / f"{name}.schema.json"
        assert schema_file.is_file(), f"Missing committed schema file: {schema_file}"
        actual = json.loads(schema_file.read_text(encoding="utf-8"))
        assert actual == expected, f"Schema drift detected in {schema_file.name}"
        assert actual["$schema"] == "https://json-schema.org/draft/2020-12/schema"


def test_phases_catalog_contract_validates_and_rejects_bad_order() -> None:
    """Validate PhasesCatalogFile happy path, bilingual requirement, and sequential order."""
    valid = PhasesCatalogFile.model_validate(
        {
            "schemaVersion": "v1",
            "catalogRevision": "2026-12-05.1",
            "phases": [
                {
                    "phaseId": "phase_1",
                    "order": 1,
                    "pedagogySystem": "MINIGAMES",
                    "title": {"en": "Phase 1: Mini-Games", "uk": "Етап 1: Міні-ігри"},
                    "summary": {
                        "en": "Master piece movement and zero-hang play.",
                        "uk": "Опануйте ходи фігур та гру без зівків.",
                    },
                    "targetEloBand": {"min": 0, "max": 800},
                    "playableInRelease": "v0.2.0",
                    "unlockGate": {"ruleType": "none"},
                }
            ],
        }
    )
    assert valid.phases[0].phase_id == "phase_1"

    with pytest.raises(ValidationError):
        PhasesCatalogFile.model_validate(
            {
                "catalogRevision": "2026-12-05.1",
                "phases": [
                    {
                        "phaseId": "phase_2",
                        "order": 2,
                        "pedagogySystem": "STEPS",
                        "title": {"en": "Steps", "uk": "Кроки"},
                        "summary": {"en": "Tactics", "uk": "Тактика"},
                        "targetEloBand": {"min": 800, "max": 1200},
                        "playableInRelease": "v0.2.0",
                        "unlockGate": {"ruleType": "min_score", "minScore100": 60},
                    }
                ],
            }
        )


def test_modules_catalog_enforces_5d_weights_and_diagnostic_lockout() -> None:
    """Verify SkillWeights5D sum == 1.0, poolSize >= drawCount, and diagnostic hints=False."""
    base_module = {
        "moduleId": "st_2_4_6",
        "code": "ST-2.4.6",
        "phaseId": "phase_2",
        "tierCode": "2.4",
        "order": 24,
        "title": {"en": "Step 3 Diagnostic Mix", "uk": "Діагностичний мікс Кроку 3"},
        "objective": {"en": "Score 80%+ with zero hints.", "uk": "Наберіть 80%+ без підказок."},
        "subTier": "Gate",
        "playableInRelease": "v0.2.0",
        "primaryMode": "PUZZLE_DIAGNOSTIC",
        "isDiagnosticMix": True,
        "hintsEnabled": False,
        "sessionDrawCount": 20,
        "poolSize": 40,
        "skillWeights": {
            "material": 0.20,
            "tactics": 0.35,
            "calculation": 0.25,
            "kingSafety": 0.10,
            "tempo": 0.10,
        },
        "exitGate": {
            "ruleType": "diagnostic_accuracy",
            "minAccuracyPct": 80.0,
            "maxHintsAllowed": 0,
            "timeLimitSec": 900,
        },
    }
    catalog = ModulesCatalogFile.model_validate(
        {"catalogRevision": "2026-12-05.1", "modules": [base_module]}
    )
    assert catalog.modules[0].code == "ST-2.4.6"

    with pytest.raises(ValidationError):
        SkillWeights5D.model_validate(
            {
                "material": 0.50,
                "tactics": 0.30,
                "calculation": 0.10,
                "kingSafety": 0.05,
                "tempo": 0.01,
            }
        )

    bad_diag = {**base_module, "hintsEnabled": True}
    with pytest.raises(ValidationError):
        ModulesCatalogFile.model_validate(
            {"catalogRevision": "2026-12-05.1", "modules": [bad_diag]}
        )

    bad_pool = {**base_module, "poolSize": 10}
    with pytest.raises(ValidationError):
        ModulesCatalogFile.model_validate(
            {"catalogRevision": "2026-12-05.1", "modules": [bad_pool]}
        )


def test_lessons_exercises_and_badges_contracts() -> None:
    """Validate lessons_p1_p2, exercises_p1, exercises_p2, and badges contracts."""
    lessons = LessonsCatalogFile.model_validate(
        {
            "catalogRevision": "2026-12-05.1",
            "lessons": [
                {
                    "lessonId": "les_mg_1_1_1_a",
                    "moduleId": "mg_1_1_1",
                    "phaseId": "phase_1",
                    "order": 1,
                    "contentType": "CONCEPT_CARD",
                    "title": {"en": "Pawn Breakthrough", "uk": "Прорив пішаків"},
                    "bodyMarkdown": {
                        "en": "Push passed pawns with support.",
                        "uk": "Просувайте прохідних пішаків з підтримкою.",
                    },
                    "boardState": {
                        "initialFen": "8/pppppppp/8/8/8/8/PPPPPPPP/8 w - - 0 1",
                        "highlights": ["e2", "e4"],
                        "arrows": [{"from": "e2", "to": "e4", "color": "green"}],
                    },
                    "microCheck": {
                        "prompt": {"en": "Advance the e-pawn.", "uk": "Посуньте пішака e."},
                        "validUciMoves": ["e2e4"],
                        "successNote": {"en": "Nice push!", "uk": "Чудовий хід!"},
                        "hintNote": {"en": "Try e2 to e4.", "uk": "Спробуйте e2 на e4."},
                    },
                }
            ],
        }
    )
    assert lessons.lessons[0].lesson_id == "les_mg_1_1_1_a"

    p1 = ExercisesPhase1CatalogFile.model_validate(
        {
            "catalogRevision": "2026-12-05.1",
            "exercises": [
                {
                    "exerciseId": "ex_mg_1_1_3_01",
                    "moduleId": "mg_1_1_3",
                    "fen": "8/8/8/8/8/8/8/R7 w - - 0 1",
                    "prompt": {
                        "en": "Collect all gems without touching mines.",
                        "uk": "Зберіть усі самоцвіти, оминаючи міни.",
                    },
                    "sandboxConfig": {
                        "engineType": "rook_gem_maze",
                        "boardDimensions": {"files": 8, "ranks": 8},
                        "botLevel": 1,
                        "winCondition": "collect_gems",
                        "parMoves": 5,
                        "maxMovesLimit": 8,
                        "gemSquares": ["a8", "h8"],
                        "mineSquares": ["d8"],
                    },
                }
            ],
        }
    )
    assert p1.exercises[0].sandbox_config.engine_type == "rook_gem_maze"

    p2 = ExercisesPhase2CatalogFile.model_validate(
        {
            "catalogRevision": "2026-12-05.1",
            "exercises": [
                {
                    "exerciseId": "ex_st_2_1_1_001",
                    "moduleId": "st_2_1_1",
                    "mode": "PUZZLE_GUIDED",
                    "source": "lichess_cc0",
                    "sourcePuzzleId": "00sHx",
                    "fen": "6k1/5ppp/8/4r3/2N5/8/5PPP/6K1 w - - 0 1",
                    "playerColor": "w",
                    "themeTags": ["hangingPiece"],
                    "ratingBand": 850,
                    "prompt": {
                        "en": "Capture the undefended rook.",
                        "uk": "Заберіть незахищену туру.",
                    },
                    "solutionTree": {
                        "uciMoves": ["c4e5"],
                        "maxPoints": 10,
                    },
                }
            ],
        }
    )
    assert p2.exercises[0].solution_tree.uci_moves == ["c4e5"]

    badges = BadgesCatalogFile.model_validate(
        {
            "catalogRevision": "2026-12-05.1",
            "badges": [
                {
                    "badgeId": "ACH-PH-01",
                    "family": "PHASE_GATE",
                    "tierRank": "BRONZE",
                    "order": 1,
                    "title": {"en": "Zero-Hang Graduate", "uk": "Випускник без зівків"},
                    "description": {
                        "en": "Clear MG-1.4.6 three times in a row.",
                        "uk": "Пройдіть MG-1.4.6 тричі поспіль.",
                    },
                    "criteriaCode": "phase_1_exit_gate",
                    "targetThreshold": 3.0,
                    "playableInRelease": "v0.2.0",
                    "iconKey": "shield_bronze",
                }
            ],
        }
    )
    assert badges.badges[0].badge_id == "ACH-PH-01"

    with pytest.raises(ValidationError):
        BadgesCatalogFile.model_validate(
            {
                "catalogRevision": "2026-12-05.1",
                "badges": [
                    {
                        "badgeId": "INVALID-01",
                        "family": "PHASE_GATE",
                        "tierRank": "BRONZE",
                        "order": 1,
                        "title": {"en": "Bad", "uk": "Погано"},
                        "description": {"en": "Bad", "uk": "Погано"},
                        "criteriaCode": "bad_rule",
                        "targetThreshold": 1.0,
                        "playableInRelease": "v0.2.0",
                        "iconKey": "x1",
                    }
                ],
            }
        )

    with pytest.raises(ValidationError):
        LessonsCatalogFile.model_validate(
            {
                "catalogRevision": "2026-12-05.1",
                "lessons": [
                    {
                        "lessonId": "les_bad_lang",
                        "moduleId": "mg_1_1_1",
                        "phaseId": "phase_1",
                        "order": 1,
                        "contentType": "CONCEPT_CARD",
                        "title": {"en": "Valid EN", "uk": "   "},
                        "bodyMarkdown": {"en": "Body", "uk": "Тіло"},
                        "boardState": {
                            "initialFen": "8/8/8/8/8/8/8/8 w - - 0 1",
                        },
                    }
                ],
            }
        )
