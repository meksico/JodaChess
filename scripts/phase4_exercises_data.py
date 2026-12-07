"""Verified Phase 4 Imbalance exercise bank (24 modules, 277 distinct-FEN items, #62)."""

from __future__ import annotations

from typing import Any

from phase4_tier12_data import get_phase4_tier12_seeds
from phase4_tier34_data import get_phase4_tier34_seeds

from jodachess.domain.catalog_schemas import (
    BoardDimensions,
    ExercisesPhase4CatalogFile,
    ImbalanceExerciseSpec,
    ImbalancePlanOption,
    ImbalanceTaggerConfig,
    LocalizedText,
    PlayerColor,
    PuzzleSolutionTree,
    SandboxConfig,
)


def _turn_of(fen: str) -> PlayerColor:
    """Extract side-to-move ('w' or 'b') from a standard FEN string."""
    return "b" if fen.split()[1] == "b" else "w"


def _build_exercise_from_seed(seed: dict[str, Any]) -> ImbalanceExerciseSpec:
    """Convert one verified Phase 4 seed dictionary into an ImbalanceExerciseSpec."""
    kind = str(seed["kind"])
    module_id = str(seed["module_id"])
    idx = int(seed["idx"])
    fen = str(seed["fen"])
    rating = int(seed["rating"])
    tags = [str(tag) for tag in seed["tags"]]
    prompt = LocalizedText(en=str(seed["en_prompt"]), uk=str(seed["uk_prompt"]))
    exercise_id = f"ex_{module_id}_{idx:03d}"

    if kind == "tagger":
        is_diag = bool(seed.get("is_diagnostic", False))
        en_hint = seed.get("en_hint")
        uk_hint = seed.get("uk_hint")
        hint = (
            LocalizedText(en=str(en_hint), uk=str(uk_hint))
            if (not is_diag and en_hint is not None and uk_hint is not None)
            else None
        )
        plan_options = [
            ImbalancePlanOption(
                option_id=str(plan["option_id"]),
                label=LocalizedText(en=str(plan["en_label"]), uk=str(plan["uk_label"])),
                explanation=LocalizedText(en=str(plan["en_exp"]), uk=str(plan["uk_exp"])),
                is_correct=bool(plan["is_correct"]),
                candidate_uci=str(plan["candidate_uci"]),
                refutation_uci=[str(move) for move in plan["refutation_uci"]],
            )
            for plan in seed["plans"]
        ]
        return ImbalanceExerciseSpec(
            exercise_id=exercise_id,
            module_id=module_id,
            phase_id="phase_4",
            mode="IMBALANCE_TAGGER",
            source="jodachess_original",
            fen=fen,
            player_color=_turn_of(fen),
            theme_tags=tags,
            rating_band=rating,
            prompt=prompt,
            hint_text=hint,
            time_limit_sec=60,
            is_diagnostic=is_diag,
            imbalance_config=ImbalanceTaggerConfig(
                primary_imbalances=seed["imbalances"],
                favored_side=seed["favored_side"],
                plan_options=plan_options,
                key_squares=[str(sq) for sq in seed["key_squares"]],
                tactical_safety_uci=[str(uci) for uci in seed["safety_ucis"]],
            ),
        )

    if kind == "sandbox":
        is_diag = bool(seed.get("is_diagnostic", False))
        return ImbalanceExerciseSpec(
            exercise_id=exercise_id,
            module_id=module_id,
            phase_id="phase_4",
            mode="SANDBOX_DRILL",
            source="jodachess_original",
            fen=fen,
            player_color=_turn_of(fen),
            theme_tags=tags,
            rating_band=rating,
            prompt=prompt,
            hint_text=None,
            time_limit_sec=180,
            is_diagnostic=is_diag,
            sandbox_config=SandboxConfig(
                engine_type="standard_8x8",
                board_dimensions=BoardDimensions(files=8, ranks=8),
                bot_level=int(seed["bot_level"]),
                win_condition=seed["win_condition"],
                par_moves=18,
                max_moves_limit=35,
            ),
        )

    if kind == "puzzle":
        hint = LocalizedText(en=str(seed["en_hint"]), uk=str(seed["uk_hint"]))
        return ImbalanceExerciseSpec(
            exercise_id=exercise_id,
            module_id=module_id,
            phase_id="phase_4",
            mode="PUZZLE_GUIDED",
            source="jodachess_original",
            fen=fen,
            player_color=_turn_of(fen),
            theme_tags=tags,
            rating_band=rating,
            prompt=prompt,
            hint_text=hint,
            time_limit_sec=60,
            is_diagnostic=False,
            solution_tree=PuzzleSolutionTree(
                uci_moves=[str(uci) for uci in seed["solution"]],
                alt_winning_moves=[str(uci) for uci in seed["alt_moves"]],
                max_points=10,
            ),
        )

    raise ValueError(f"Unsupported Phase 4 seed kind '{kind}' in '{exercise_id}'")


def build_phase4_exercises(catalog_revision: str) -> ExercisesPhase4CatalogFile:
    """Build all 277 validated, globally distinct-FEN Phase 4 exercises across 24 modules."""
    seeds = [*get_phase4_tier12_seeds(), *get_phase4_tier34_seeds()]
    exercises = [_build_exercise_from_seed(seed) for seed in seeds]
    return ExercisesPhase4CatalogFile(
        catalog_revision=catalog_revision,
        exercises=exercises,
    )
