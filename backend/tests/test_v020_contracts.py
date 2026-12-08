"""Contract tests for v0.2.0–v0.4.0 Firestore indexes and static JSON catalog schemas."""

from __future__ import annotations

import json
from pathlib import Path

import pytest
from pydantic import ValidationError

from jodachess.domain.catalog_schemas import (
    CATALOG_SCHEMA_MODELS,
    BadgesCatalogFile,
    ExamExerciseSpec,
    ExercisesPhase1CatalogFile,
    ExercisesPhase2CatalogFile,
    ExercisesPhase3CatalogFile,
    ExercisesPhase4CatalogFile,
    ExercisesPhase5CatalogFile,
    ExercisesPhase6CatalogFile,
    GateRule,
    ImbalanceExerciseSpec,
    LessonsCatalogFile,
    ModulesCatalogFile,
    Phase3ExerciseSpec,
    PhasesCatalogFile,
    SkillWeights5D,
    WoodpeckerExerciseSpec,
    export_catalog_json_schemas,
)
from jodachess.domain.curriculum_catalog import (
    CurriculumModuleDetailResponse,
    build_bootstrap_catalog,
    build_curriculum_catalog,
    load_curriculum_catalog_from_dir,
)
from jodachess.domain.exceptions import AdapterConfigurationError
from jodachess.domain.models import UserModuleProgress

REPO_ROOT: Path = Path(__file__).resolve().parents[2]
INDEXES_PATH: Path = REPO_ROOT / "firestore.indexes.json"
SCHEMAS_DIR: Path = REPO_ROOT / "backend" / "src" / "jodachess" / "catalog" / "schemas"


def test_firestore_indexes_manifest_has_all_seven_composite_indexes() -> None:
    """Verify firestore.indexes.json defines all 7 required composite indexes cleanly."""
    assert INDEXES_PATH.is_file(), "firestore.indexes.json must exist at repo root"
    raw = json.loads(INDEXES_PATH.read_text(encoding="utf-8"))
    assert "indexes" in raw and isinstance(raw["indexes"], list)
    assert "fieldOverrides" in raw and isinstance(raw["fieldOverrides"], list)

    indexes = raw["indexes"]
    assert len(indexes) == 7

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
        ("woodpecker_cycles", (("uid", "ASCENDING"), ("cycleNumber", "DESCENDING"))),
    }
    assert signatures == expected


def test_committed_catalog_json_schemas_match_pydantic_models() -> None:
    """Ensure all 11 exported *.schema.json files are present and stay synced."""
    expected_schemas = export_catalog_json_schemas()
    assert set(expected_schemas.keys()) == {
        "phases",
        "modules",
        "lessons_p1_p2",
        "lessons",
        "exercises_p1",
        "exercises_p2",
        "exercises_p3",
        "exercises_p4",
        "exercises_p5",
        "exercises_p6",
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


def test_v030_v040_module_secondary_modes_and_exam_gate_invariants() -> None:
    """Validate ReleaseTag v0.4.0, hybrid secondaryModes, and Yusupov GateRule thresholds."""
    gate = GateRule.model_validate(
        {
            "ruleType": "exam_points",
            "minExamPoints": 17,
            "partialMinExamPoints": 13,
            "cooldownDaysOnPartial": 21,
            "resetBlockModuleIds": ["yu_6_1_1", "yu_6_1_2", "yu_6_1_3", "yu_6_1_4"],
        }
    )
    assert gate.min_exam_points == 17
    assert gate.partial_min_exam_points == 13

    with pytest.raises(ValidationError):
        GateRule.model_validate(
            {
                "ruleType": "exam_points",
                "minExamPoints": 17,
                "partialMinExamPoints": 17,
            }
        )

    hybrid_module = {
        "moduleId": "eg_3_4_6",
        "code": "EG-3.4.6",
        "phaseId": "phase_3",
        "tierCode": "3.4",
        "order": 24,
        "title": {"en": "Phase 3 Boss Gauntlet", "uk": "Фінальний іспит Етапу 3"},
        "objective": {"en": "Score 80%+ across 12 items.", "uk": "Наберіть 80%+ за 12 завдань."},
        "subTier": "Gate",
        "playableInRelease": "v0.3.0",
        "primaryMode": "PUZZLE_DIAGNOSTIC",
        "secondaryModes": ["SANDBOX_DRILL"],
        "isDiagnosticMix": True,
        "hintsEnabled": False,
        "sessionDrawCount": 12,
        "poolSize": 12,
        "skillWeights": {
            "material": 0.20,
            "tactics": 0.20,
            "calculation": 0.35,
            "kingSafety": 0.15,
            "tempo": 0.10,
        },
        "exitGate": {"ruleType": "diagnostic_accuracy", "minAccuracyPct": 80.0},
    }
    parsed = ModulesCatalogFile.model_validate(
        {"catalogRevision": "2026-12-06.1", "modules": [hybrid_module]}
    )
    assert parsed.modules[0].secondary_modes == ["SANDBOX_DRILL"]

    with pytest.raises(ValidationError):
        ModulesCatalogFile.model_validate(
            {
                "catalogRevision": "2026-12-06.1",
                "modules": [{**hybrid_module, "secondaryModes": ["PUZZLE_DIAGNOSTIC"]}],
            }
        )

    v04_module = {
        **hybrid_module,
        "moduleId": "yu_6_1_6",
        "code": "YU-6.1.6",
        "phaseId": "phase_6",
        "tierCode": "6.1",
        "subTier": "Orange",
        "playableInRelease": "v0.4.0",
        "primaryMode": "LESSON_EXAM",
        "secondaryModes": [],
    }
    parsed_v04 = ModulesCatalogFile.model_validate(
        {"catalogRevision": "2026-12-06.1", "modules": [v04_module]}
    )
    assert parsed_v04.modules[0].playable_in_release == "v0.4.0"


def test_phase3_endgame_hold_draw_and_hybrid_contracts() -> None:
    """Validate Phase3ExerciseSpec hold_draw sparring and diagnostic puzzle invariants."""
    bundle = ExercisesPhase3CatalogFile.model_validate(
        {
            "catalogRevision": "2026-12-06.1",
            "exercises": [
                {
                    "exerciseId": "ex_eg_3_3_6_01",
                    "moduleId": "eg_3_3_6",
                    "mode": "SANDBOX_DRILL",
                    "fen": "4k3/8/4K3/4P3/8/8/5r2/4R3 b - - 0 1",
                    "playerColor": "b",
                    "themeTags": ["philidorDefense", "rookEndgame"],
                    "ratingBand": 1350,
                    "endgameCategory": "theoretical_draw",
                    "prompt": {
                        "en": "Hold the theoretical Philidor draw against Lv6.",
                        "uk": "Утримайте теоретичну нічию Філідора проти Lv6.",
                    },
                    "sandboxConfig": {
                        "engineType": "standard_8x8",
                        "boardDimensions": {"files": 8, "ranks": 8},
                        "botLevel": 6,
                        "winCondition": "hold_draw",
                        "drawEvalBandCp": 50,
                        "drawSurviveMoves": 20,
                        "randomizeOrientation": True,
                    },
                },
                {
                    "exerciseId": "ex_eg_3_4_6_01",
                    "moduleId": "eg_3_4_6",
                    "mode": "PUZZLE_DIAGNOSTIC",
                    "source": "lichess_cc0",
                    "fen": "8/8/4k3/8/4K3/4P3/8/8 w - - 0 1",
                    "playerColor": "w",
                    "themeTags": ["opposition"],
                    "ratingBand": 1250,
                    "endgameCategory": "pawn",
                    "prompt": {
                        "en": "Seize direct opposition.",
                        "uk": "Захопіть пряму опозицію.",
                    },
                    "solutionTree": {"uciMoves": ["e4d4"], "maxPoints": 10},
                },
            ],
        }
    )
    assert bundle.exercises[0].sandbox_config is not None
    assert bundle.exercises[0].sandbox_config.win_condition == "hold_draw"
    assert bundle.exercises[0].sandbox_config.draw_eval_band_cp == 50

    with pytest.raises(ValidationError):
        Phase3ExerciseSpec.model_validate(
            {
                "exerciseId": "ex_eg_bad_diag",
                "moduleId": "eg_3_4_6",
                "mode": "PUZZLE_DIAGNOSTIC",
                "fen": "8/8/4k3/8/4K3/4P3/8/8 w - - 0 1",
                "themeTags": ["opposition"],
                "ratingBand": 1250,
                "prompt": {"en": "Win.", "uk": "Виграйте."},
                "hintText": {"en": "Forbidden hint.", "uk": "Заборонена підказка."},
                "solutionTree": {"uciMoves": ["e4d4"], "maxPoints": 10},
            }
        )

    with pytest.raises(ValidationError):
        Phase3ExerciseSpec.model_validate(
            {
                "exerciseId": "ex_eg_missing_cfg",
                "moduleId": "eg_3_3_6",
                "mode": "SANDBOX_DRILL",
                "fen": "8/8/4k3/8/4K3/4P3/8/8 w - - 0 1",
                "themeTags": ["opposition"],
                "ratingBand": 1250,
                "prompt": {"en": "Hold draw.", "uk": "Утримайте нічию."},
            }
        )


def test_phase4_imbalance_exercise_spec_contracts() -> None:
    """Validate ImbalanceExerciseSpec 7-imbalance config and rejection cases."""
    bundle = ExercisesPhase4CatalogFile.model_validate(
        {
            "catalogRevision": "2026-12-06.1",
            "exercises": [
                {
                    "exerciseId": "ex_im_4_1_1_01",
                    "moduleId": "im_4_1_1",
                    "mode": "IMBALANCE_TAGGER",
                    "fen": "r2q1rk1/pp2bppp/2n1pn2/3p4/3P1B2/2N1PN2/PP2BPPP/R2Q1RK1 w - - 0 1",
                    "playerColor": "w",
                    "themeTags": ["goodKnightVsBadBishop", "pawnStructure"],
                    "ratingBand": 1450,
                    "prompt": {
                        "en": "Identify the top 2 imbalances and winning plan.",
                        "uk": "Визначте 2 головні дисбаланси та план гри.",
                    },
                    "imbalanceConfig": {
                        "primaryImbalances": [
                            "superior_minor_piece",
                            "pawn_structure",
                        ],
                        "favoredSide": "w",
                        "keySquares": ["c5", "e5"],
                        "tacticalSafetyUci": ["f3e5"],
                        "planOptions": [
                            {
                                "optionId": "plan_a",
                                "label": {
                                    "en": "Plant Knight on e5 and control c-file",
                                    "uk": "Поставити коня на e5 і контролювати лінію c",
                                },
                                "explanation": {
                                    "en": "Exploits the e5 outpost cleanly.",
                                    "uk": "Ефективно використовує форпост e5.",
                                },
                                "isCorrect": True,
                                "candidateUci": "f3e5",
                            },
                            {
                                "optionId": "plan_b",
                                "label": {
                                    "en": "Push g4 immediately",
                                    "uk": "Негайно штовхнути g4",
                                },
                                "explanation": {
                                    "en": "Weakens king safety needlessly.",
                                    "uk": "Безпідставно послаблює короля.",
                                },
                                "isCorrect": False,
                                "candidateUci": "g2g4",
                                "refutationUci": ["f6g4"],
                            },
                        ],
                    },
                }
            ],
        }
    )
    assert isinstance(bundle.exercises[0], ImbalanceExerciseSpec)
    assert bundle.exercises[0].imbalance_config is not None
    assert bundle.exercises[0].imbalance_config.favored_side == "w"

    with pytest.raises(ValidationError):
        ImbalanceExerciseSpec.model_validate(
            {
                "exerciseId": "ex_im_bad_dup",
                "moduleId": "im_4_1_1",
                "mode": "IMBALANCE_TAGGER",
                "fen": "r2q1rk1/pp2bppp/2n1pn2/3p4/3P1B2/2N1PN2/PP2BPPP/R2Q1RK1 w - - 0 1",
                "themeTags": ["space"],
                "ratingBand": 1450,
                "prompt": {"en": "Tag imbalances.", "uk": "Оцініть дисбаланси."},
                "imbalanceConfig": {
                    "primaryImbalances": ["space", "space"],
                    "favoredSide": "equal",
                    "planOptions": [
                        {
                            "optionId": "a",
                            "label": {"en": "A", "uk": "А"},
                            "explanation": {"en": "A", "uk": "А"},
                            "isCorrect": True,
                        },
                        {
                            "optionId": "b",
                            "label": {"en": "B", "uk": "Б"},
                            "explanation": {"en": "B", "uk": "Б"},
                            "isCorrect": False,
                        },
                    ],
                },
            }
        )


def test_phase5_woodpecker_and_phase6_exam_contracts() -> None:
    """Validate WoodpeckerExerciseSpec deckIndex uniqueness and ExamExerciseSpec partial credit."""
    p5 = ExercisesPhase5CatalogFile.model_validate(
        {
            "catalogRevision": "2026-12-06.1",
            "exercises": [
                {
                    "exerciseId": "ex_wp_core_001",
                    "moduleId": "wp_5_1_1",
                    "mode": "WOODPECKER_ITEM",
                    "fen": "r3k3/5pp1/8/3N4/8/8/5PPP/6K1 w - - 0 1",
                    "playerColor": "w",
                    "themeTags": ["fork"],
                    "ratingBand": 1500,
                    "batch": "A",
                    "deckIndex": 1,
                    "parTimeSec": 25,
                    "prompt": {"en": "Find the winning tactic.", "uk": "Знайдіть тактику."},
                    "solutionTree": {"uciMoves": ["d5c7"], "maxPoints": 10},
                },
                {
                    "exerciseId": "ex_wp_transfer_01",
                    "moduleId": "wp_5_4_6",
                    "mode": "PUZZLE_DIAGNOSTIC",
                    "fen": "6k1/r4ppp/8/8/8/8/5PPP/4R1K1 w - - 0 1",
                    "playerColor": "w",
                    "themeTags": ["backRankMate"],
                    "ratingBand": 1650,
                    "batch": "transfer",
                    "parTimeSec": 20,
                    "prompt": {"en": "Solve under clock.", "uk": "Розв'яжіть на час."},
                    "solutionTree": {"uciMoves": ["e1e8"], "maxPoints": 10},
                },
            ],
        }
    )
    assert isinstance(p5.exercises[0], WoodpeckerExerciseSpec)
    assert p5.exercises[0].deck_index == 1

    with pytest.raises(ValidationError):
        ExercisesPhase5CatalogFile.model_validate(
            {
                "catalogRevision": "2026-12-06.1",
                "exercises": [
                    {
                        "exerciseId": "ex_wp_missing_idx",
                        "moduleId": "wp_5_1_1",
                        "mode": "WOODPECKER_ITEM",
                        "fen": "r3k3/5pp1/8/3N4/8/8/5PPP/6K1 w - - 0 1",
                        "playerColor": "w",
                        "themeTags": ["fork"],
                        "ratingBand": 1500,
                        "batch": "A",
                        "prompt": {"en": "Solve.", "uk": "Розв'яжіть."},
                        "solutionTree": {"uciMoves": ["d5c7"], "maxPoints": 10},
                    }
                ],
            }
        )

    p6 = ExercisesPhase6CatalogFile.model_validate(
        {
            "catalogRevision": "2026-12-06.1",
            "colorTier": "Orange",
            "exercises": [
                {
                    "exerciseId": "ex_yu_6_1_1_01",
                    "moduleId": "yu_6_1_1",
                    "colorTier": "Orange",
                    "bookNumber": 1,
                    "examSlot": 1,
                    "fen": "6k1/r4ppp/8/8/8/8/5PPP/4R1K1 w - - 0 1",
                    "playerColor": "w",
                    "themeTags": ["matingMotif"],
                    "ratingBand": 1700,
                    "maxPoints": 2,
                    "prompt": {"en": "Calculate forced mate.", "uk": "Порахуйте форсований мат."},
                    "solutionTree": {"uciMoves": ["e1e8"], "maxPoints": 2},
                    "partialCreditLines": [
                        {
                            "uciMoves": ["e1e7"],
                            "awardedPoints": 1,
                            "note": {
                                "en": "Wins material but misses forced mate.",
                                "uk": "Виграє матеріал, але пропускає мат.",
                            },
                        }
                    ],
                }
            ],
        }
    )
    assert isinstance(p6.exercises[0], ExamExerciseSpec)
    assert p6.exercises[0].partial_credit_lines[0].awarded_points == 1

    with pytest.raises(ValidationError):
        ExamExerciseSpec.model_validate(
            {
                "exerciseId": "ex_yu_bad_partial",
                "moduleId": "yu_6_1_1",
                "colorTier": "Orange",
                "bookNumber": 1,
                "examSlot": 2,
                "fen": "6k1/r4ppp/8/8/8/8/5PPP/4R1K1 w - - 0 1",
                "playerColor": "w",
                "themeTags": ["matingMotif"],
                "ratingBand": 1700,
                "maxPoints": 1,
                "prompt": {"en": "Find mate.", "uk": "Знайдіть мат."},
                "solutionTree": {"uciMoves": ["e1e8"], "maxPoints": 1},
                "partialCreditLines": [
                    {
                        "uciMoves": ["e1e7"],
                        "awardedPoints": 1,
                        "note": {"en": "Invalid equal points.", "uk": "Некоректні бали."},
                    }
                ],
            }
        )


def test_curriculum_catalog_hybrid_union_and_optional_phase3_6_loading(
    tmp_path: Path,
) -> None:
    """Verify hybrid multi-mode union round-tripping and optional Phase 3-6 bundle loading."""
    base = build_bootstrap_catalog()
    p3_mod = base.modules_by_id["eg_3_1_1"].model_copy(
        update={"secondary_modes": ["PUZZLE_DIAGNOSTIC"]}
    )
    modules_file = ModulesCatalogFile(
        catalog_revision=base.catalog_revision,
        modules=[
            *[m for m in base.modules if m.module_id != "eg_3_1_1"],
            p3_mod,
        ],
    )
    exercises_p3 = ExercisesPhase3CatalogFile.model_validate(
        {
            "catalogRevision": base.catalog_revision,
            "exercises": [
                {
                    "exerciseId": "ex_eg_3_1_1_diag",
                    "moduleId": "eg_3_1_1",
                    "mode": "PUZZLE_DIAGNOSTIC",
                    "fen": "8/8/4k3/8/4K3/4P3/8/8 w - - 0 1",
                    "playerColor": "w",
                    "themeTags": ["opposition"],
                    "ratingBand": 1200,
                    "prompt": {"en": "Take opposition.", "uk": "Візьміть опозицію."},
                    "solutionTree": {"uciMoves": ["e4d4"], "maxPoints": 10},
                },
                {
                    "exerciseId": "ex_eg_3_1_1_hold",
                    "moduleId": "eg_3_1_1",
                    "mode": "SANDBOX_DRILL",
                    "fen": "4k3/8/4K3/4P3/8/8/5r2/4R3 b - - 0 1",
                    "playerColor": "b",
                    "themeTags": ["holdDraw"],
                    "ratingBand": 1250,
                    "prompt": {"en": "Hold the draw.", "uk": "Утримайте нічию."},
                    "sandboxConfig": {
                        "engineType": "standard_8x8",
                        "boardDimensions": {"files": 8, "ranks": 8},
                        "botLevel": 6,
                        "winCondition": "hold_draw",
                        "drawEvalBandCp": 50,
                        "drawSurviveMoves": 20,
                    },
                },
            ],
        }
    )

    p1_ex = [ex for ex in base.exercises if ex.phase_id == "phase_1"]
    p2_ex = [ex for ex in base.exercises if ex.phase_id == "phase_2"]

    # Write required + optional exercises_p3.json into tmp_path and load from disk
    (tmp_path / "phases.json").write_text(
        PhasesCatalogFile(
            catalog_revision=base.catalog_revision,
            phases=list(base.phases),
        ).model_dump_json(by_alias=True),
        encoding="utf-8",
    )
    (tmp_path / "modules.json").write_text(
        modules_file.model_dump_json(by_alias=True),
        encoding="utf-8",
    )
    (tmp_path / "lessons_p1_p2.json").write_text(
        LessonsCatalogFile(
            catalog_revision=base.catalog_revision,
            lessons=list(base.lessons),
        ).model_dump_json(by_alias=True),
        encoding="utf-8",
    )
    (tmp_path / "exercises_p1.json").write_text(
        ExercisesPhase1CatalogFile(
            catalog_revision=base.catalog_revision,
            exercises=p1_ex,
        ).model_dump_json(by_alias=True),
        encoding="utf-8",
    )
    (tmp_path / "exercises_p2.json").write_text(
        ExercisesPhase2CatalogFile(
            catalog_revision=base.catalog_revision,
            exercises=p2_ex,
        ).model_dump_json(by_alias=True),
        encoding="utf-8",
    )
    (tmp_path / "exercises_p3.json").write_text(
        exercises_p3.model_dump_json(by_alias=True),
        encoding="utf-8",
    )
    (tmp_path / "badges.json").write_text(
        BadgesCatalogFile(
            catalog_revision=base.catalog_revision,
            badges=list(base.badges),
        ).model_dump_json(by_alias=True),
        encoding="utf-8",
    )

    loaded = load_curriculum_catalog_from_dir(tmp_path)
    assert loaded.is_hybrid_module("eg_3_1_1") is True
    assert loaded.get_module_exercise_modes("eg_3_1_1") == (
        "PUZZLE_DIAGNOSTIC",
        "SANDBOX_DRILL",
    )

    detail = CurriculumModuleDetailResponse(
        catalog_revision=loaded.catalog_revision,
        phase=loaded.phases_by_id["phase_3"],
        module=loaded.modules_by_id["eg_3_1_1"],
        progress=UserModuleProgress(
            id="u1__eg_3_1_1",
            uid="u1",
            module_id="eg_3_1_1",
            phase_id="phase_3",
            status="unlocked",
            updated_at="2026-12-06T12:00:00Z",
        ),
        exercises=list(loaded.exercises_by_module["eg_3_1_1"]),
    )
    round_tripped = CurriculumModuleDetailResponse.model_validate(
        detail.model_dump(by_alias=True)
    )
    assert len(round_tripped.exercises) == 2
    assert all(isinstance(ex, Phase3ExerciseSpec) for ex in round_tripped.exercises)
    assert [ex.mode for ex in round_tripped.exercises] == [
        "PUZZLE_DIAGNOSTIC",
        "SANDBOX_DRILL",
    ]

    # Verify unknown resetBlockModuleIds triggers AdapterConfigurationError
    bad_reset_mod = p3_mod.model_copy(
        update={
            "exit_gate": GateRule(
                rule_type="exam_points",
                min_exam_points=17,
                partial_min_exam_points=13,
                reset_block_module_ids=["nonexistent_mod"],
            )
        }
    )
    with pytest.raises(AdapterConfigurationError, match="resetBlockModuleIds"):
        build_curriculum_catalog(
            phases_file=PhasesCatalogFile(
                catalog_revision=base.catalog_revision,
                phases=list(base.phases),
            ),
            modules_file=ModulesCatalogFile(
                catalog_revision=base.catalog_revision,
                modules=[
                    *[m for m in base.modules if m.module_id != "eg_3_1_1"],
                    bad_reset_mod,
                ],
            ),
            lessons_file=LessonsCatalogFile(
                catalog_revision=base.catalog_revision,
                lessons=list(base.lessons),
            ),
            exercises_p1_file=ExercisesPhase1CatalogFile(
                catalog_revision=base.catalog_revision,
                exercises=p1_ex,
            ),
            exercises_p2_file=ExercisesPhase2CatalogFile(
                catalog_revision=base.catalog_revision,
                exercises=p2_ex,
            ),
            badges_file=BadgesCatalogFile(
                catalog_revision=base.catalog_revision,
                badges=list(base.badges),
            ),
        )
