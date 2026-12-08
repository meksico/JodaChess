"""Static JSON catalog contract specs & JSON Schema registry (v0.2.0–v0.4.0)."""

from __future__ import annotations

import re
from typing import Any, Literal

from pydantic import BaseModel, Field, field_validator, model_validator

from jodachess.domain.models import ArrowHint, _CamelModel

CatalogSchemaVersion = Literal["v1"]
ReleaseTag = Literal["v0.2.0", "v0.3.0", "v0.4.0"]
PedagogySystem = Literal[
    "MINIGAMES",
    "STEPS",
    "ENDGAMES",
    "IMBALANCES",
    "WOODPECKER",
    "YUSUPOV",
]
ModuleSubTier = Literal[
    "Intro",
    "Core",
    "Mastery",
    "Gate",
    "Orange",
    "Blue",
    "Green",
]
LessonContentType = Literal[
    "CONCEPT_CARD",
    "ANNOTATED_GAME",
    "IMBALANCE_GUIDE",
]
ExerciseMode = Literal[
    "SANDBOX_DRILL",
    "PUZZLE_GUIDED",
    "PUZZLE_DIAGNOSTIC",
    "WOODPECKER_ITEM",
    "IMBALANCE_TAGGER",
    "LESSON_EXAM",
]
Phase3ExerciseMode = Literal[
    "SANDBOX_DRILL",
    "PUZZLE_GUIDED",
    "PUZZLE_DIAGNOSTIC",
]
Phase4ExerciseMode = Literal[
    "IMBALANCE_TAGGER",
    "PUZZLE_GUIDED",
    "PUZZLE_DIAGNOSTIC",
    "SANDBOX_DRILL",
]
Phase5ExerciseMode = Literal[
    "WOODPECKER_ITEM",
    "PUZZLE_GUIDED",
    "PUZZLE_DIAGNOSTIC",
    "SANDBOX_DRILL",
]
PlayerColor = Literal["w", "b"]
FavoredSide = Literal["w", "b", "equal"]
EndgameCategory = Literal[
    "pawn",
    "rook",
    "minor_piece",
    "queen",
    "theoretical_draw",
    "conversion",
]
ImbalanceCategory = Literal[
    "superior_minor_piece",
    "pawn_structure",
    "space",
    "material",
    "control_of_key_files_squares",
    "lead_in_development",
    "initiative",
    "king_safety",
]
WoodpeckerBatch = Literal["A", "B", "C", "transfer"]
YusupovColorTier = Literal["Orange", "Blue", "Green"]
VariantEngineType = Literal[
    "standard_8x8",
    "kingless_pawns",
    "rook_gem_maze",
    "advancing_pawns",
    "queen_vs_pawns",
    "rooks_vs_pawns",
    "micro_6x6",
    "half_board_4x8",
]
SandboxWinCondition = Literal[
    "checkmate",
    "promotion",
    "collect_gems",
    "eliminate_all",
    "survive_moves",
    "zero_hang_win",
    "hold_draw",
]
GateRuleType = Literal[
    "none",
    "min_score",
    "consecutive_clears",
    "diagnostic_accuracy",
    "exam_points",
    "woodpecker_sprint",
]
BadgeFamily = Literal[
    "PHASE_GATE",
    "COGNITIVE_SKILL",
    "CONTINUITY_PROCESS",
    "STREAK_CADENCE",
]
BadgeTierRank = Literal["BRONZE", "SILVER", "GOLD", "MASTER"]
ExerciseSource = Literal["lichess_cc0", "jodachess_original"]

_UCI_MOVE_RE: re.Pattern[str] = re.compile(r"^[a-h][1-8][a-h][1-8][qrbn]?$")
_SQUARE_RE: re.Pattern[str] = re.compile(r"^[a-h][1-8]$")
_BOARD_MASK_ITEM_RE: re.Pattern[str] = re.compile(r"^[a-h]([1-8])?$")
_PHASE_ID_RE: re.Pattern[str] = re.compile(r"^phase_[1-6]$")
_BADGE_ID_RE: re.Pattern[str] = re.compile(r"^ACH-(PH|CG|PR|ST)-0[1-8]$")


def _validate_uci_list(moves: list[str], field_name: str) -> list[str]:
    """Ensure every move string follows canonical UCI notation."""
    for move in moves:
        if not _UCI_MOVE_RE.match(move):
            raise ValueError(f"Invalid UCI move '{move}' in {field_name}")
    return moves


def _validate_squares(squares: list[str], field_name: str) -> list[str]:
    """Ensure every square coordinate is a valid a1..h8 square."""
    for sq in squares:
        if not _SQUARE_RE.match(sq):
            raise ValueError(f"Invalid board square '{sq}' in {field_name}")
    return squares


class LocalizedText(_CamelModel):
    """Mandatory bilingual EN/UK text container (RULE-LANG)."""

    en: str = Field(min_length=1)
    uk: str = Field(min_length=1)

    @field_validator("en", "uk")
    @classmethod
    def _must_not_be_blank(cls, value: str) -> str:
        """Reject whitespace-only translations."""
        cleaned = value.strip()
        if not cleaned:
            raise ValueError("Localized text must not be empty or whitespace")
        return cleaned


class EloBand(_CamelModel):
    """Target Elo rating band for a curriculum phase."""

    min: int = Field(ge=0, le=3000)
    max: int = Field(ge=0, le=3000)

    @model_validator(mode="after")
    def _validate_bounds(self) -> EloBand:
        """Verify upper Elo bound is greater than or equal to lower bound."""
        if self.max < self.min:
            raise ValueError("EloBand.max must be >= EloBand.min")
        return self


class SkillWeights5D(_CamelModel):
    """Canonical 5D cognitive skill weights summing to 1.00."""

    material: float = Field(ge=0.0, le=1.0)
    tactics: float = Field(ge=0.0, le=1.0)
    calculation: float = Field(ge=0.0, le=1.0)
    king_safety: float = Field(ge=0.0, le=1.0, alias="kingSafety")
    tempo: float = Field(ge=0.0, le=1.0)

    @model_validator(mode="after")
    def _validate_sum(self) -> SkillWeights5D:
        """Enforce that all 5 canonical weights sum to 1.00 (+/- 0.001)."""
        total = (
            self.material
            + self.tactics
            + self.calculation
            + self.king_safety
            + self.tempo
        )
        if abs(total - 1.0) > 0.001:
            raise ValueError(
                f"SkillWeights5D must sum to 1.0 (got {total:.4f})"
            )
        return self


class StarRubric(_CamelModel):
    """100-point to 0..3-star mastery thresholds."""

    one_star_min: int = Field(default=60, ge=1, le=98, alias="oneStarMin")
    two_star_min: int = Field(default=75, ge=2, le=99, alias="twoStarMin")
    three_star_min: int = Field(default=90, ge=3, le=100, alias="threeStarMin")

    @model_validator(mode="after")
    def _validate_thresholds(self) -> StarRubric:
        """Ensure star thresholds are strictly ascending."""
        if not (self.one_star_min < self.two_star_min < self.three_star_min):
            raise ValueError(
                "StarRubric thresholds must satisfy oneStarMin < twoStarMin < threeStarMin"
            )
        return self


class GateRule(_CamelModel):
    """Phase unlock or module exit gate specification."""

    rule_type: GateRuleType = Field(alias="ruleType")
    required_module_id: str | None = Field(default=None, alias="requiredModuleId")
    min_score_100: int | None = Field(default=None, ge=0, le=100, alias="minScore100")
    min_accuracy_pct: float | None = Field(
        default=None,
        ge=0.0,
        le=100.0,
        alias="minAccuracyPct",
    )
    consecutive_clears: int | None = Field(
        default=None,
        ge=1,
        alias="consecutiveClears",
    )
    max_hints_allowed: int | None = Field(
        default=None,
        ge=0,
        alias="maxHintsAllowed",
    )
    time_limit_sec: int | None = Field(default=None, ge=1, alias="timeLimitSec")
    cooldown_days_on_partial: int | None = Field(
        default=None,
        ge=0,
        alias="cooldownDaysOnPartial",
    )
    min_exam_points: int | None = Field(
        default=None,
        ge=1,
        le=24,
        alias="minExamPoints",
    )
    partial_min_exam_points: int | None = Field(
        default=None,
        ge=1,
        le=23,
        alias="partialMinExamPoints",
    )
    reset_block_module_ids: list[str] = Field(
        default_factory=list,
        alias="resetBlockModuleIds",
    )
    star_rubric: StarRubric = Field(default_factory=StarRubric, alias="starRubric")

    @model_validator(mode="after")
    def _validate_exam_gate_bounds(self) -> GateRule:
        """Ensure Yusupov partial exam threshold is strictly below pass threshold."""
        if (
            self.min_exam_points is not None
            and self.partial_min_exam_points is not None
            and self.partial_min_exam_points >= self.min_exam_points
        ):
            raise ValueError(
                "GateRule.partialMinExamPoints must be < GateRule.minExamPoints"
            )
        if len(set(self.reset_block_module_ids)) != len(self.reset_block_module_ids):
            raise ValueError("GateRule.resetBlockModuleIds must not contain duplicates")
        return self


class CurriculumPhaseSpec(_CamelModel):
    """Single curriculum phase entry inside phases.json."""

    phase_id: str = Field(alias="phaseId")
    order: int = Field(ge=1, le=6)
    pedagogy_system: PedagogySystem = Field(alias="pedagogySystem")
    title: LocalizedText
    summary: LocalizedText
    target_elo_band: EloBand = Field(alias="targetEloBand")
    playable_in_release: ReleaseTag = Field(alias="playableInRelease")
    unlock_gate: GateRule = Field(alias="unlockGate")

    @field_validator("phase_id")
    @classmethod
    def _validate_phase_id(cls, value: str) -> str:
        """Enforce canonical phase_1..phase_6 identifier."""
        if not _PHASE_ID_RE.match(value):
            raise ValueError(f"Invalid phaseId '{value}'; expected phase_1..phase_6")
        return value


class PhasesCatalogFile(_CamelModel):
    """Root contract for catalog/v1/phases.json."""

    schema_version: CatalogSchemaVersion = Field(default="v1", alias="schemaVersion")
    catalog_revision: str = Field(min_length=1, alias="catalogRevision")
    phases: list[CurriculumPhaseSpec] = Field(min_length=1, max_length=6)

    @model_validator(mode="after")
    def _validate_unique_ordered_phases(self) -> PhasesCatalogFile:
        """Ensure phaseIds are unique and orders are strictly sequential 1..N."""
        seen_ids: set[str] = set()
        orders: list[int] = []
        for phase in self.phases:
            if phase.phase_id in seen_ids:
                raise ValueError(f"Duplicate phaseId '{phase.phase_id}' in phases.json")
            seen_ids.add(phase.phase_id)
            orders.append(phase.order)
        expected_orders = list(range(1, len(self.phases) + 1))
        if sorted(orders) != expected_orders:
            raise ValueError(
                f"Phase orders must be sequential {expected_orders}, got {orders}"
            )
        return self


class ModuleSpec(_CamelModel):
    """Single curriculum module entry inside modules.json."""

    module_id: str = Field(min_length=3, alias="moduleId")
    code: str = Field(min_length=3)
    phase_id: str = Field(alias="phaseId")
    tier_code: str = Field(min_length=3, alias="tierCode")
    order: int = Field(ge=1)
    title: LocalizedText
    objective: LocalizedText
    sub_tier: ModuleSubTier = Field(alias="subTier")
    playable_in_release: ReleaseTag = Field(alias="playableInRelease")
    primary_mode: ExerciseMode = Field(alias="primaryMode")
    secondary_modes: list[ExerciseMode] = Field(
        default_factory=list,
        alias="secondaryModes",
    )
    is_diagnostic_mix: bool = Field(default=False, alias="isDiagnosticMix")
    hints_enabled: bool = Field(default=True, alias="hintsEnabled")
    session_draw_count: int = Field(ge=1, alias="sessionDrawCount")
    pool_size: int = Field(ge=1, alias="poolSize")
    skill_weights: SkillWeights5D = Field(alias="skillWeights")
    exit_gate: GateRule = Field(alias="exitGate")

    @field_validator("phase_id")
    @classmethod
    def _validate_phase_id(cls, value: str) -> str:
        """Enforce canonical phase_1..phase_6 reference."""
        if not _PHASE_ID_RE.match(value):
            raise ValueError(f"Invalid phaseId '{value}' in module")
        return value

    @model_validator(mode="after")
    def _validate_module_invariants(self) -> ModuleSpec:
        """Check pool size, diagnostic mix hint lockout, and hybrid secondary modes."""
        if self.pool_size < self.session_draw_count:
            raise ValueError(
                "ModuleSpec.poolSize must be >= ModuleSpec.sessionDrawCount"
            )
        if self.is_diagnostic_mix and self.hints_enabled:
            raise ValueError(
                "Diagnostic mix modules (isDiagnosticMix=True) must set hintsEnabled=False"
            )
        if len(set(self.secondary_modes)) != len(self.secondary_modes):
            raise ValueError("ModuleSpec.secondaryModes must not contain duplicates")
        if self.primary_mode in self.secondary_modes:
            raise ValueError(
                "ModuleSpec.secondaryModes must not repeat ModuleSpec.primaryMode"
            )
        return self


class ModulesCatalogFile(_CamelModel):
    """Root contract for catalog/v1/modules.json."""

    schema_version: CatalogSchemaVersion = Field(default="v1", alias="schemaVersion")
    catalog_revision: str = Field(min_length=1, alias="catalogRevision")
    modules: list[ModuleSpec] = Field(min_length=1)

    @model_validator(mode="after")
    def _validate_unique_modules(self) -> ModulesCatalogFile:
        """Ensure moduleId and code values are globally unique."""
        seen_ids: set[str] = set()
        seen_codes: set[str] = set()
        for mod in self.modules:
            if mod.module_id in seen_ids:
                raise ValueError(f"Duplicate moduleId '{mod.module_id}' in modules.json")
            if mod.code in seen_codes:
                raise ValueError(f"Duplicate module code '{mod.code}' in modules.json")
            seen_ids.add(mod.module_id)
            seen_codes.add(mod.code)
        return self


class LessonBoardState(_CamelModel):
    """Interactive lesson board position, highlights, and arrows."""

    initial_fen: str = Field(min_length=5, alias="initialFen")
    pgn_line: str = Field(default="", alias="pgnLine")
    highlights: list[str] = Field(default_factory=list)
    arrows: list[ArrowHint] = Field(default_factory=list)

    @field_validator("highlights")
    @classmethod
    def _validate_highlights(cls, value: list[str]) -> list[str]:
        """Validate highlight coordinates."""
        return _validate_squares(value, "highlights")


class LessonMicroCheck(_CamelModel):
    """Optional 1-move interactive check embedded inside a lesson card."""

    prompt: LocalizedText
    valid_uci_moves: list[str] = Field(min_length=1, alias="validUciMoves")
    success_note: LocalizedText = Field(alias="successNote")
    hint_note: LocalizedText = Field(alias="hintNote")

    @field_validator("valid_uci_moves")
    @classmethod
    def _validate_moves(cls, value: list[str]) -> list[str]:
        """Validate UCI move strings."""
        return _validate_uci_list(value, "validUciMoves")


class LessonBlockSpec(_CamelModel):
    """Single bilingual lesson card inside lessons_p1_p2.json."""

    lesson_id: str = Field(min_length=3, alias="lessonId")
    module_id: str = Field(min_length=3, alias="moduleId")
    phase_id: str = Field(alias="phaseId")
    order: int = Field(ge=1)
    content_type: LessonContentType = Field(alias="contentType")
    title: LocalizedText
    body_markdown: LocalizedText = Field(alias="bodyMarkdown")
    board_state: LessonBoardState = Field(alias="boardState")
    micro_check: LessonMicroCheck | None = Field(default=None, alias="microCheck")

    @field_validator("phase_id")
    @classmethod
    def _validate_phase_id(cls, value: str) -> str:
        """Enforce canonical phase_1..phase_6 reference."""
        if not _PHASE_ID_RE.match(value):
            raise ValueError(f"Invalid phaseId '{value}' in lesson")
        return value


class LessonsCatalogFile(_CamelModel):
    """Root contract for catalog/v1/lessons_*.json bundles."""

    schema_version: CatalogSchemaVersion = Field(default="v1", alias="schemaVersion")
    catalog_revision: str = Field(min_length=1, alias="catalogRevision")
    lessons: list[LessonBlockSpec] = Field(min_length=1)

    @model_validator(mode="after")
    def _validate_unique_lessons(self) -> LessonsCatalogFile:
        """Ensure lessonId values are unique."""
        seen: set[str] = set()
        for lesson in self.lessons:
            if lesson.lesson_id in seen:
                raise ValueError(
                    f"Duplicate lessonId '{lesson.lesson_id}' in lessons catalog"
                )
            seen.add(lesson.lesson_id)
        return self


class BoardDimensions(_CamelModel):
    """Board grid dimensions for Phase 1 standard and variant mini-games."""

    files: int = Field(ge=4, le=8)
    ranks: int = Field(ge=4, le=8)


class SandboxConfig(_CamelModel):
    """Dual-rule Phase 1 Mini-Game drill configuration."""

    engine_type: VariantEngineType = Field(alias="engineType")
    board_dimensions: BoardDimensions = Field(alias="boardDimensions")
    bot_level: int = Field(ge=1, le=8, alias="botLevel")
    win_condition: SandboxWinCondition = Field(alias="winCondition")
    par_moves: int | None = Field(default=None, ge=1, alias="parMoves")
    max_moves_limit: int | None = Field(default=None, ge=1, alias="maxMovesLimit")
    board_mask: list[str] = Field(default_factory=list, alias="boardMask")
    gem_squares: list[str] = Field(default_factory=list, alias="gemSquares")
    mine_squares: list[str] = Field(default_factory=list, alias="mineSquares")
    scripted_opponent_moves: list[str] = Field(
        default_factory=list,
        alias="scriptedOpponentMoves",
    )
    draw_eval_band_cp: int | None = Field(
        default=None,
        ge=10,
        le=200,
        alias="drawEvalBandCp",
    )
    draw_survive_moves: int | None = Field(
        default=None,
        ge=5,
        le=100,
        alias="drawSurviveMoves",
    )
    randomize_orientation: bool = Field(
        default=False,
        alias="randomizeOrientation",
    )

    @field_validator("gem_squares", "mine_squares")
    @classmethod
    def _validate_coords(cls, value: list[str]) -> list[str]:
        """Validate gem and mine square coordinates."""
        return _validate_squares(value, "sandbox squares")

    @field_validator("board_mask")
    @classmethod
    def _validate_board_mask(cls, value: list[str]) -> list[str]:
        """Validate file letters (a..h) or square coordinates (a1..h8)."""
        for item in value:
            if not _BOARD_MASK_ITEM_RE.match(item):
                raise ValueError(f"Invalid boardMask item '{item}'")
        return value

    @field_validator("scripted_opponent_moves")
    @classmethod
    def _validate_scripted_moves(cls, value: list[str]) -> list[str]:
        """Validate scripted opponent UCI moves."""
        return _validate_uci_list(value, "scriptedOpponentMoves")

    @model_validator(mode="after")
    def _validate_move_limits(self) -> SandboxConfig:
        """Ensure parMoves does not exceed maxMovesLimit when both are set."""
        if (
            self.par_moves is not None
            and self.max_moves_limit is not None
            and self.par_moves > self.max_moves_limit
        ):
            raise ValueError("SandboxConfig.parMoves must be <= maxMovesLimit")
        return self


class Phase1ExerciseSpec(_CamelModel):
    """Single Phase 1 Mini-Game drill inside exercises_p1.json."""

    exercise_id: str = Field(min_length=3, alias="exerciseId")
    module_id: str = Field(min_length=3, alias="moduleId")
    phase_id: Literal["phase_1"] = Field(default="phase_1", alias="phaseId")
    mode: Literal["SANDBOX_DRILL"] = "SANDBOX_DRILL"
    fen: str = Field(min_length=5)
    player_color: PlayerColor = Field(default="w", alias="playerColor")
    theme_tags: list[str] = Field(default_factory=list, alias="themeTags")
    rating_band: int = Field(default=600, ge=400, le=2600, alias="ratingBand")
    prompt: LocalizedText
    sandbox_config: SandboxConfig = Field(alias="sandboxConfig")


class ExercisesPhase1CatalogFile(_CamelModel):
    """Root contract for catalog/v1/exercises_p1.json."""

    schema_version: CatalogSchemaVersion = Field(default="v1", alias="schemaVersion")
    catalog_revision: str = Field(min_length=1, alias="catalogRevision")
    exercises: list[Phase1ExerciseSpec] = Field(min_length=1)

    @model_validator(mode="after")
    def _validate_unique_exercises(self) -> ExercisesPhase1CatalogFile:
        """Ensure exerciseId values are unique."""
        seen: set[str] = set()
        for ex in self.exercises:
            if ex.exercise_id in seen:
                raise ValueError(
                    f"Duplicate exerciseId '{ex.exercise_id}' in exercises_p1.json"
                )
            seen.add(ex.exercise_id)
        return self


class PuzzleSolutionTree(_CamelModel):
    """Multi-ply UCI solution tree for Phase 2 Steps Method puzzles."""

    uci_moves: list[str] = Field(min_length=1, alias="uciMoves")
    alt_winning_moves: list[str] = Field(default_factory=list, alias="altWinningMoves")
    max_points: int = Field(default=10, ge=1, le=100, alias="maxPoints")
    remedial_module_id: str | None = Field(default=None, alias="remedialModuleId")

    @field_validator("uci_moves")
    @classmethod
    def _validate_main_line(cls, value: list[str]) -> list[str]:
        """Validate primary UCI solution sequence."""
        return _validate_uci_list(value, "uciMoves")

    @field_validator("alt_winning_moves")
    @classmethod
    def _validate_alt_lines(cls, value: list[str]) -> list[str]:
        """Validate alternative winning UCI moves."""
        return _validate_uci_list(value, "altWinningMoves")


class Phase2ExerciseSpec(_CamelModel):
    """Single Phase 2 Steps Method puzzle inside exercises_p2.json."""

    exercise_id: str = Field(min_length=3, alias="exerciseId")
    module_id: str = Field(min_length=3, alias="moduleId")
    phase_id: Literal["phase_2"] = Field(default="phase_2", alias="phaseId")
    mode: Literal["PUZZLE_GUIDED", "PUZZLE_DIAGNOSTIC"]
    source: ExerciseSource = "lichess_cc0"
    source_puzzle_id: str | None = Field(default=None, alias="sourcePuzzleId")
    fen: str = Field(min_length=10)
    player_color: PlayerColor = Field(alias="playerColor")
    theme_tags: list[str] = Field(min_length=1, alias="themeTags")
    rating_band: int = Field(ge=600, le=2600, alias="ratingBand")
    prompt: LocalizedText
    hint_text: LocalizedText | None = Field(default=None, alias="hintText")
    time_limit_sec: int | None = Field(default=None, ge=5, alias="timeLimitSec")
    solution_tree: PuzzleSolutionTree = Field(alias="solutionTree")


class ExercisesPhase2CatalogFile(_CamelModel):
    """Root contract for catalog/v1/exercises_p2.json."""

    schema_version: CatalogSchemaVersion = Field(default="v1", alias="schemaVersion")
    catalog_revision: str = Field(min_length=1, alias="catalogRevision")
    exercises: list[Phase2ExerciseSpec] = Field(min_length=1)

    @model_validator(mode="after")
    def _validate_unique_exercises(self) -> ExercisesPhase2CatalogFile:
        """Ensure exerciseId values are unique."""
        seen: set[str] = set()
        for ex in self.exercises:
            if ex.exercise_id in seen:
                raise ValueError(
                    f"Duplicate exerciseId '{ex.exercise_id}' in exercises_p2.json"
                )
            seen.add(ex.exercise_id)
        return self


class Phase3ExerciseSpec(_CamelModel):
    """Single Phase 3 Endgame exercise (SANDBOX_DRILL or PUZZLE_*) in exercises_p3.json."""

    exercise_id: str = Field(min_length=3, alias="exerciseId")
    module_id: str = Field(min_length=3, alias="moduleId")
    phase_id: Literal["phase_3"] = Field(default="phase_3", alias="phaseId")
    mode: Phase3ExerciseMode
    source: ExerciseSource = "jodachess_original"
    source_puzzle_id: str | None = Field(default=None, alias="sourcePuzzleId")
    fen: str = Field(min_length=10)
    player_color: PlayerColor = Field(default="w", alias="playerColor")
    theme_tags: list[str] = Field(min_length=1, alias="themeTags")
    rating_band: int = Field(ge=800, le=2600, alias="ratingBand")
    prompt: LocalizedText
    hint_text: LocalizedText | None = Field(default=None, alias="hintText")
    time_limit_sec: int | None = Field(default=None, ge=5, alias="timeLimitSec")
    endgame_category: EndgameCategory | None = Field(
        default=None,
        alias="endgameCategory",
    )
    sandbox_config: SandboxConfig | None = Field(default=None, alias="sandboxConfig")
    solution_tree: PuzzleSolutionTree | None = Field(default=None, alias="solutionTree")

    @model_validator(mode="after")
    def _validate_mode_payload(self) -> Phase3ExerciseSpec:
        """Enforce mode-specific sandboxConfig vs solutionTree and diagnostic lockout."""
        if self.mode == "SANDBOX_DRILL":
            if self.sandbox_config is None:
                raise ValueError(
                    "Phase3ExerciseSpec with mode='SANDBOX_DRILL' requires sandboxConfig"
                )
            if self.solution_tree is not None:
                raise ValueError(
                    "Phase3ExerciseSpec with mode='SANDBOX_DRILL' must omit solutionTree"
                )
        else:
            if self.solution_tree is None:
                raise ValueError(
                    f"Phase3ExerciseSpec with mode='{self.mode}' requires solutionTree"
                )
            if self.sandbox_config is not None:
                raise ValueError(
                    f"Phase3ExerciseSpec with mode='{self.mode}' must omit sandboxConfig"
                )
            if self.mode == "PUZZLE_DIAGNOSTIC" and self.hint_text is not None:
                raise ValueError(
                    "Phase3ExerciseSpec with mode='PUZZLE_DIAGNOSTIC' must omit hintText"
                )
        return self


class ExercisesPhase3CatalogFile(_CamelModel):
    """Root contract for catalog/v1/exercises_p3.json."""

    schema_version: CatalogSchemaVersion = Field(default="v1", alias="schemaVersion")
    catalog_revision: str = Field(min_length=1, alias="catalogRevision")
    exercises: list[Phase3ExerciseSpec] = Field(min_length=1)

    @model_validator(mode="after")
    def _validate_unique_exercises(self) -> ExercisesPhase3CatalogFile:
        """Ensure exerciseId values are unique."""
        seen: set[str] = set()
        for ex in self.exercises:
            if ex.exercise_id in seen:
                raise ValueError(
                    f"Duplicate exerciseId '{ex.exercise_id}' in exercises_p3.json"
                )
            seen.add(ex.exercise_id)
        return self


class ImbalancePlanOption(_CamelModel):
    """Single candidate strategic plan inside an IMBALANCE_TAGGER exercise."""

    option_id: str = Field(min_length=1, alias="optionId")
    label: LocalizedText
    explanation: LocalizedText
    is_correct: bool = Field(alias="isCorrect")
    candidate_uci: str | None = Field(default=None, alias="candidateUci")
    refutation_uci: list[str] = Field(default_factory=list, alias="refutationUci")

    @field_validator("candidate_uci")
    @classmethod
    def _validate_candidate_uci(cls, value: str | None) -> str | None:
        """Validate optional candidate UCI move."""
        if value is not None and not _UCI_MOVE_RE.match(value):
            raise ValueError(f"Invalid UCI move '{value}' in candidateUci")
        return value

    @field_validator("refutation_uci")
    @classmethod
    def _validate_refutation_uci(cls, value: list[str]) -> list[str]:
        """Validate optional tactical refutation UCI sequence."""
        return _validate_uci_list(value, "refutationUci")


class ImbalanceTaggerConfig(_CamelModel):
    """Ground-truth imbalance evaluation & plan options for Phase 4."""

    primary_imbalances: list[ImbalanceCategory] = Field(
        min_length=1,
        max_length=2,
        alias="primaryImbalances",
    )
    favored_side: FavoredSide = Field(alias="favoredSide")
    plan_options: list[ImbalancePlanOption] = Field(
        min_length=2,
        max_length=4,
        alias="planOptions",
    )
    key_squares: list[str] = Field(default_factory=list, alias="keySquares")
    tactical_safety_uci: list[str] = Field(
        default_factory=list,
        alias="tacticalSafetyUci",
    )

    @field_validator("key_squares")
    @classmethod
    def _validate_key_squares(cls, value: list[str]) -> list[str]:
        """Validate strategic key square coordinates."""
        return _validate_squares(value, "keySquares")

    @field_validator("tactical_safety_uci")
    @classmethod
    def _validate_safety_moves(cls, value: list[str]) -> list[str]:
        """Validate optional tactical safety UCI moves."""
        return _validate_uci_list(value, "tacticalSafetyUci")

    @model_validator(mode="after")
    def _validate_imbalance_invariants(self) -> ImbalanceTaggerConfig:
        """Ensure unique primaryImbalances, unique optionIds, and >=1 correct plan."""
        if len(set(self.primary_imbalances)) != len(self.primary_imbalances):
            raise ValueError(
                "ImbalanceTaggerConfig.primaryImbalances must not contain duplicates"
            )
        option_ids = [opt.option_id for opt in self.plan_options]
        if len(set(option_ids)) != len(option_ids):
            raise ValueError("ImbalanceTaggerConfig.planOptions optionIds must be unique")
        if not any(opt.is_correct for opt in self.plan_options):
            raise ValueError(
                "ImbalanceTaggerConfig.planOptions must include at least one correct option"
            )
        return self


class ImbalanceExerciseSpec(_CamelModel):
    """Single Phase 4 Imbalance-Based Thinking exercise in exercises_p4.json."""

    exercise_id: str = Field(min_length=3, alias="exerciseId")
    module_id: str = Field(min_length=3, alias="moduleId")
    phase_id: Literal["phase_4"] = Field(default="phase_4", alias="phaseId")
    mode: Phase4ExerciseMode = "IMBALANCE_TAGGER"
    source: ExerciseSource = "jodachess_original"
    source_puzzle_id: str | None = Field(default=None, alias="sourcePuzzleId")
    fen: str = Field(min_length=10)
    player_color: PlayerColor = Field(default="w", alias="playerColor")
    theme_tags: list[str] = Field(min_length=1, alias="themeTags")
    rating_band: int = Field(ge=1100, le=2600, alias="ratingBand")
    prompt: LocalizedText
    hint_text: LocalizedText | None = Field(default=None, alias="hintText")
    time_limit_sec: int | None = Field(default=60, ge=5, alias="timeLimitSec")
    is_diagnostic: bool = Field(default=False, alias="isDiagnostic")
    imbalance_config: ImbalanceTaggerConfig | None = Field(
        default=None,
        alias="imbalanceConfig",
    )
    sandbox_config: SandboxConfig | None = Field(default=None, alias="sandboxConfig")
    solution_tree: PuzzleSolutionTree | None = Field(default=None, alias="solutionTree")

    @model_validator(mode="after")
    def _validate_mode_payload(self) -> ImbalanceExerciseSpec:
        """Enforce mode-specific payload contracts and diagnostic hint lockout."""
        if self.mode == "IMBALANCE_TAGGER":
            if self.imbalance_config is None:
                raise ValueError(
                    "ImbalanceExerciseSpec with mode='IMBALANCE_TAGGER' requires "
                    "imbalanceConfig"
                )
            if self.sandbox_config is not None:
                raise ValueError(
                    "ImbalanceExerciseSpec with mode='IMBALANCE_TAGGER' must omit "
                    "sandboxConfig"
                )
        elif self.mode == "SANDBOX_DRILL":
            if self.sandbox_config is None:
                raise ValueError(
                    "ImbalanceExerciseSpec with mode='SANDBOX_DRILL' requires sandboxConfig"
                )
            if self.solution_tree is not None or self.imbalance_config is not None:
                raise ValueError(
                    "ImbalanceExerciseSpec with mode='SANDBOX_DRILL' must omit "
                    "solutionTree and imbalanceConfig"
                )
        else:
            if self.solution_tree is None:
                raise ValueError(
                    f"ImbalanceExerciseSpec with mode='{self.mode}' requires solutionTree"
                )
            if self.sandbox_config is not None:
                raise ValueError(
                    f"ImbalanceExerciseSpec with mode='{self.mode}' must omit sandboxConfig"
                )
        if (self.mode == "PUZZLE_DIAGNOSTIC" or self.is_diagnostic) and (
            self.hint_text is not None
        ):
            raise ValueError(
                "Diagnostic ImbalanceExerciseSpec items must omit hintText"
            )
        return self


class ExercisesPhase4CatalogFile(_CamelModel):
    """Root contract for catalog/v1/exercises_p4.json."""

    schema_version: CatalogSchemaVersion = Field(default="v1", alias="schemaVersion")
    catalog_revision: str = Field(min_length=1, alias="catalogRevision")
    exercises: list[ImbalanceExerciseSpec] = Field(min_length=1)

    @model_validator(mode="after")
    def _validate_unique_exercises(self) -> ExercisesPhase4CatalogFile:
        """Ensure exerciseId values are unique."""
        seen: set[str] = set()
        for ex in self.exercises:
            if ex.exercise_id in seen:
                raise ValueError(
                    f"Duplicate exerciseId '{ex.exercise_id}' in exercises_p4.json"
                )
            seen.add(ex.exercise_id)
        return self


class WoodpeckerExerciseSpec(_CamelModel):
    """Single Phase 5 Woodpecker Method core deck or transfer exercise in exercises_p5.json."""

    exercise_id: str = Field(min_length=3, alias="exerciseId")
    module_id: str = Field(min_length=3, alias="moduleId")
    phase_id: Literal["phase_5"] = Field(default="phase_5", alias="phaseId")
    mode: Phase5ExerciseMode = "WOODPECKER_ITEM"
    source: ExerciseSource = "lichess_cc0"
    source_puzzle_id: str | None = Field(default=None, alias="sourcePuzzleId")
    fen: str = Field(min_length=10)
    player_color: PlayerColor = Field(alias="playerColor")
    theme_tags: list[str] = Field(min_length=1, alias="themeTags")
    rating_band: int = Field(ge=1000, le=2600, alias="ratingBand")
    batch: WoodpeckerBatch = "A"
    deck_index: int | None = Field(default=None, ge=1, le=700, alias="deckIndex")
    par_time_sec: int = Field(default=30, ge=3, le=600, alias="parTimeSec")
    prompt: LocalizedText
    hint_text: LocalizedText | None = Field(default=None, alias="hintText")
    time_limit_sec: int | None = Field(default=None, ge=5, alias="timeLimitSec")
    solution_tree: PuzzleSolutionTree | None = Field(default=None, alias="solutionTree")
    sandbox_config: SandboxConfig | None = Field(default=None, alias="sandboxConfig")

    @model_validator(mode="after")
    def _validate_woodpecker_payload(self) -> WoodpeckerExerciseSpec:
        """Enforce deckIndex on core batches, mode payloads, and diagnostic lockout."""
        if self.mode == "SANDBOX_DRILL":
            if self.sandbox_config is None:
                raise ValueError(
                    "WoodpeckerExerciseSpec with mode='SANDBOX_DRILL' requires sandboxConfig"
                )
            if self.solution_tree is not None:
                raise ValueError(
                    "WoodpeckerExerciseSpec with mode='SANDBOX_DRILL' must omit solutionTree"
                )
        else:
            if self.solution_tree is None:
                raise ValueError(
                    f"WoodpeckerExerciseSpec with mode='{self.mode}' requires solutionTree"
                )
            if self.sandbox_config is not None:
                raise ValueError(
                    f"WoodpeckerExerciseSpec with mode='{self.mode}' must omit sandboxConfig"
                )
            if self.mode == "PUZZLE_DIAGNOSTIC" and self.hint_text is not None:
                raise ValueError(
                    "WoodpeckerExerciseSpec with mode='PUZZLE_DIAGNOSTIC' must omit hintText"
                )
        if self.mode == "WOODPECKER_ITEM" and self.batch in {"A", "B", "C"}:
            if self.deck_index is None:
                raise ValueError(
                    "Core batch WoodpeckerExerciseSpec (batch A/B/C) requires deckIndex 1..700"
                )
        return self


class ExercisesPhase5CatalogFile(_CamelModel):
    """Root contract for catalog/v1/exercises_p5.json."""

    schema_version: CatalogSchemaVersion = Field(default="v1", alias="schemaVersion")
    catalog_revision: str = Field(min_length=1, alias="catalogRevision")
    exercises: list[WoodpeckerExerciseSpec] = Field(min_length=1)

    @model_validator(mode="after")
    def _validate_unique_exercises_and_deck(self) -> ExercisesPhase5CatalogFile:
        """Ensure exerciseId and non-null deckIndex values are unique."""
        seen_ids: set[str] = set()
        seen_deck: set[int] = set()
        for ex in self.exercises:
            if ex.exercise_id in seen_ids:
                raise ValueError(
                    f"Duplicate exerciseId '{ex.exercise_id}' in exercises_p5.json"
                )
            seen_ids.add(ex.exercise_id)
            if ex.deck_index is not None:
                if ex.deck_index in seen_deck:
                    raise ValueError(
                        f"Duplicate deckIndex {ex.deck_index} in exercises_p5.json"
                    )
                seen_deck.add(ex.deck_index)
        return self


class ExamPartialCreditLine(_CamelModel):
    """Alternative line earning partial credit inside a Yusupov LESSON_EXAM item."""

    uci_moves: list[str] = Field(min_length=1, alias="uciMoves")
    awarded_points: int = Field(ge=1, le=2, alias="awardedPoints")
    note: LocalizedText

    @field_validator("uci_moves")
    @classmethod
    def _validate_partial_moves(cls, value: list[str]) -> list[str]:
        """Validate UCI move strings on partial-credit variations."""
        return _validate_uci_list(value, "uciMoves")


class ExamExerciseSpec(_CamelModel):
    """Single Phase 6 Soviet/Yusupov 24-pt LESSON_EXAM item in exercises_p6_*.json."""

    exercise_id: str = Field(min_length=3, alias="exerciseId")
    module_id: str = Field(min_length=3, alias="moduleId")
    phase_id: Literal["phase_6"] = Field(default="phase_6", alias="phaseId")
    mode: Literal["LESSON_EXAM"] = "LESSON_EXAM"
    source: ExerciseSource = "lichess_cc0"
    source_puzzle_id: str | None = Field(default=None, alias="sourcePuzzleId")
    color_tier: YusupovColorTier = Field(alias="colorTier")
    book_number: int = Field(ge=1, le=9, alias="bookNumber")
    exam_slot: int = Field(ge=1, le=24, alias="examSlot")
    fen: str = Field(min_length=10)
    player_color: PlayerColor = Field(alias="playerColor")
    theme_tags: list[str] = Field(min_length=1, alias="themeTags")
    rating_band: int = Field(ge=1400, le=2600, alias="ratingBand")
    max_points: Literal[1, 2] = Field(default=2, alias="maxPoints")
    prompt: LocalizedText
    time_limit_sec: int | None = Field(default=None, ge=30, alias="timeLimitSec")
    solution_tree: PuzzleSolutionTree = Field(alias="solutionTree")
    partial_credit_lines: list[ExamPartialCreditLine] = Field(
        default_factory=list,
        alias="partialCreditLines",
    )

    @model_validator(mode="after")
    def _validate_exam_scoring(self) -> ExamExerciseSpec:
        """Keep solutionTree.maxPoints synced and partial credit strictly below maxPoints."""
        if self.solution_tree.max_points != self.max_points:
            raise ValueError(
                "ExamExerciseSpec.solutionTree.maxPoints must equal ExamExerciseSpec.maxPoints"
            )
        for line in self.partial_credit_lines:
            if line.awarded_points >= self.max_points:
                raise ValueError(
                    "ExamPartialCreditLine.awardedPoints must be < ExamExerciseSpec.maxPoints"
                )
        return self


class ExercisesPhase6CatalogFile(_CamelModel):
    """Root contract for catalog/v1/exercises_p6_{orange,blue,green}.json."""

    schema_version: CatalogSchemaVersion = Field(default="v1", alias="schemaVersion")
    catalog_revision: str = Field(min_length=1, alias="catalogRevision")
    color_tier: YusupovColorTier = Field(alias="colorTier")
    exercises: list[ExamExerciseSpec] = Field(min_length=1)

    @model_validator(mode="after")
    def _validate_unique_exam_items(self) -> ExercisesPhase6CatalogFile:
        """Enforce unique exerciseId, tier homogeneity, and unique (moduleId, examSlot)."""
        seen_ids: set[str] = set()
        seen_slots: set[tuple[str, int]] = set()
        for ex in self.exercises:
            if ex.exercise_id in seen_ids:
                raise ValueError(
                    f"Duplicate exerciseId '{ex.exercise_id}' in exercises_p6 catalog"
                )
            seen_ids.add(ex.exercise_id)
            if ex.color_tier != self.color_tier:
                raise ValueError(
                    f"Exercise '{ex.exercise_id}' colorTier '{ex.color_tier}' does not match "
                    f"bundle colorTier '{self.color_tier}'"
                )
            slot_key = (ex.module_id, ex.exam_slot)
            if slot_key in seen_slots:
                raise ValueError(
                    f"Duplicate examSlot {ex.exam_slot} for module '{ex.module_id}'"
                )
            seen_slots.add(slot_key)
        return self


class AchievementDefinitionSpec(_CamelModel):
    """Single accredited achievement badge inside badges.json."""

    badge_id: str = Field(alias="badgeId")
    family: BadgeFamily
    tier_rank: BadgeTierRank = Field(alias="tierRank")
    order: int = Field(ge=1, le=32)
    title: LocalizedText
    description: LocalizedText
    criteria_code: str = Field(min_length=3, alias="criteriaCode")
    target_threshold: float = Field(gt=0.0, alias="targetThreshold")
    playable_in_release: ReleaseTag = Field(alias="playableInRelease")
    icon_key: str = Field(min_length=2, alias="iconKey")

    @field_validator("badge_id")
    @classmethod
    def _validate_badge_id(cls, value: str) -> str:
        """Enforce ACH-(PH|CG|PR|ST)-01..08 naming convention."""
        if not _BADGE_ID_RE.match(value):
            raise ValueError(
                f"Invalid badgeId '{value}'; expected ACH-(PH|CG|PR|ST)-01..08"
            )
        return value


class BadgesCatalogFile(_CamelModel):
    """Root contract for catalog/v1/badges.json."""

    schema_version: CatalogSchemaVersion = Field(default="v1", alias="schemaVersion")
    catalog_revision: str = Field(min_length=1, alias="catalogRevision")
    badges: list[AchievementDefinitionSpec] = Field(min_length=1, max_length=32)

    @model_validator(mode="after")
    def _validate_unique_badges(self) -> BadgesCatalogFile:
        """Ensure badgeId and order values are unique across badges.json."""
        seen_ids: set[str] = set()
        seen_orders: set[int] = set()
        for badge in self.badges:
            if badge.badge_id in seen_ids:
                raise ValueError(f"Duplicate badgeId '{badge.badge_id}' in badges.json")
            if badge.order in seen_orders:
                raise ValueError(f"Duplicate badge order {badge.order} in badges.json")
            seen_ids.add(badge.badge_id)
            seen_orders.add(badge.order)
        return self


CATALOG_SCHEMA_MODELS: dict[str, type[BaseModel]] = {
    "phases": PhasesCatalogFile,
    "modules": ModulesCatalogFile,
    "lessons_p1_p2": LessonsCatalogFile,
    "lessons": LessonsCatalogFile,
    "exercises_p1": ExercisesPhase1CatalogFile,
    "exercises_p2": ExercisesPhase2CatalogFile,
    "exercises_p3": ExercisesPhase3CatalogFile,
    "exercises_p4": ExercisesPhase4CatalogFile,
    "exercises_p5": ExercisesPhase5CatalogFile,
    "exercises_p6": ExercisesPhase6CatalogFile,
    "badges": BadgesCatalogFile,
}


def export_catalog_json_schemas() -> dict[str, dict[str, Any]]:
    """Generate draft-2020-12 JSON Schema definitions for all static catalog bundles."""
    schemas: dict[str, dict[str, Any]] = {}
    for name, model_cls in CATALOG_SCHEMA_MODELS.items():
        schema = model_cls.model_json_schema(by_alias=True)
        schema["$schema"] = "https://json-schema.org/draft/2020-12/schema"
        schema["$id"] = f"https://jodachess.app/schemas/catalog/v1/{name}.schema.json"
        schemas[name] = schema
    return schemas
