"""Curriculum domain catalog models, loader, and cross-file integrity checks (#35)."""

from __future__ import annotations

import hashlib
import json
from dataclasses import dataclass
from pathlib import Path
from typing import TypeVar

from pydantic import BaseModel, Field, ValidationError

from jodachess.domain.catalog_schemas import (
    AchievementDefinitionSpec,
    BadgesCatalogFile,
    BoardDimensions,
    CurriculumPhaseSpec,
    EloBand,
    ExamExerciseSpec,
    ExerciseMode,
    ExercisesPhase1CatalogFile,
    ExercisesPhase2CatalogFile,
    ExercisesPhase3CatalogFile,
    ExercisesPhase4CatalogFile,
    ExercisesPhase5CatalogFile,
    ExercisesPhase6CatalogFile,
    GateRule,
    ImbalanceExerciseSpec,
    LessonBlockSpec,
    LessonBoardState,
    LessonMicroCheck,
    LessonsCatalogFile,
    LocalizedText,
    ModulesCatalogFile,
    ModuleSpec,
    Phase1ExerciseSpec,
    Phase2ExerciseSpec,
    Phase3ExerciseSpec,
    PhasesCatalogFile,
    PuzzleSolutionTree,
    ReleaseTag,
    SandboxConfig,
    SkillWeights5D,
    WoodpeckerExerciseSpec,
    YusupovColorTier,
)
from jodachess.domain.exceptions import AdapterConfigurationError
from jodachess.domain.models import (
    ArrowHint,
    UserExerciseState,
    UserModuleProgress,
    _CamelModel,
)

# Canonical domain names referenced by REQ-CURR-001 / REQ-CURR-004 / Stories #35 & #49.
CurriculumPhase = CurriculumPhaseSpec
Module = ModuleSpec
LessonBlock = LessonBlockSpec
ExerciseItem = (
    Phase1ExerciseSpec
    | Phase2ExerciseSpec
    | Phase3ExerciseSpec
    | ImbalanceExerciseSpec
    | WoodpeckerExerciseSpec
    | ExamExerciseSpec
)
AchievementDefinition = AchievementDefinitionSpec

CATALOG_BUNDLE_FILENAMES: tuple[str, ...] = (
    "phases.json",
    "modules.json",
    "lessons_p1_p2.json",
    "exercises_p1.json",
    "exercises_p2.json",
    "badges.json",
)
OPTIONAL_LESSON_BUNDLE_FILENAMES: tuple[str, ...] = (
    "lessons_p3.json",
    "lessons_p4.json",
    "lessons_p5.json",
    "lessons_p6.json",
)
OPTIONAL_PHASE6_EXERCISE_FILENAMES: tuple[str, ...] = (
    "exercises_p6_orange.json",
    "exercises_p6_blue.json",
    "exercises_p6_green.json",
)
OPTIONAL_CATALOG_BUNDLE_FILENAMES: tuple[str, ...] = (
    "lessons_p3.json",
    "exercises_p3.json",
    "lessons_p4.json",
    "exercises_p4.json",
    "lessons_p5.json",
    "exercises_p5.json",
    "lessons_p6.json",
    "exercises_p6_orange.json",
    "exercises_p6_blue.json",
    "exercises_p6_green.json",
)
WOODPECKER_CORE_BATCH_MODULE_IDS: dict[str, str] = {
    "A": "wp_5_1_3",
    "B": "wp_5_1_4",
    "C": "wp_5_1_5",
}
WOODPECKER_FULL_DECK_MODULE_IDS: frozenset[str] = frozenset(
    {
        "wp_5_2_1",
        "wp_5_2_3",
        "wp_5_2_4",
        "wp_5_3_1",
        "wp_5_3_2",
        "wp_5_3_4",
        "wp_5_3_6",
    }
)
WOODPECKER_BOTTLENECK_MODULE_IDS: frozenset[str] = frozenset(
    {
        "wp_5_2_2",
        "wp_5_3_3",
    }
)

_ModelT = TypeVar("_ModelT", bound=BaseModel)


class ModuleWithProgress(_CamelModel):
    """Static module specification paired with the user's effective progress state."""

    module: ModuleSpec
    progress: UserModuleProgress


class CurriculumPhaseSummary(_CamelModel):
    """Curriculum phase with aggregate progress stats and ordered child modules."""

    phase: CurriculumPhaseSpec
    unlocked: bool
    total_modules: int = Field(ge=0, alias="totalModules")
    playable_modules: int = Field(ge=0, alias="playableModules")
    mastered_modules: int = Field(ge=0, alias="masteredModules")
    earned_stars: int = Field(ge=0, alias="earnedStars")
    max_stars: int = Field(ge=0, alias="maxStars")
    modules: list[ModuleWithProgress] = Field(default_factory=list)


class CurriculumPhasesResponse(_CamelModel):
    """Response contract for GET /api/curriculum/phases (#35, #50, REQ-CURR-001/004)."""

    schema_version: str = Field(default="v1", alias="schemaVersion")
    catalog_revision: str = Field(alias="catalogRevision")
    etag: str
    active_releases: list[ReleaseTag] = Field(
        default_factory=lambda: ["v0.2.0", "v0.3.0"],
        alias="activeReleases",
    )
    phases: list[CurriculumPhaseSummary]


class CurriculumModuleDetailResponse(_CamelModel):
    """Response contract for GET /api/curriculum/modules/{moduleId} (#35, #49)."""

    catalog_revision: str = Field(alias="catalogRevision")
    phase: CurriculumPhaseSpec
    module: ModuleSpec
    progress: UserModuleProgress
    lessons: list[LessonBlockSpec] = Field(default_factory=list)
    exercises: list[ExerciseItem] = Field(default_factory=list)
    mistake_vault_exercise_ids: list[str] = Field(
        default_factory=list,
        alias="mistakeVaultExerciseIds",
    )


class MistakeVaultItem(_CamelModel):
    """Single Mistake Vault re-drill entry enriched from the static catalog."""

    state: UserExerciseState
    exercise: ExerciseItem | None = None
    module_title: LocalizedText | None = Field(default=None, alias="moduleTitle")


class MistakeVaultResponse(_CamelModel):
    """Response contract for GET /api/curriculum/mistake-vault (#35, REQ-CURR-003)."""

    total: int = Field(ge=0)
    limit: int = Field(ge=1, le=100)
    items: list[MistakeVaultItem] = Field(default_factory=list)


@dataclass(frozen=True)
class CurriculumCatalog:
    """Immutable, indexed in-memory curriculum catalog (0 Firestore reads, REQ-NFR-001)."""

    schema_version: str
    catalog_revision: str
    etag: str
    phases: tuple[CurriculumPhase, ...]
    modules: tuple[Module, ...]
    lessons: tuple[LessonBlock, ...]
    exercises: tuple[ExerciseItem, ...]
    badges: tuple[AchievementDefinition, ...]
    phases_by_id: dict[str, CurriculumPhase]
    modules_by_id: dict[str, Module]
    modules_by_phase: dict[str, tuple[Module, ...]]
    lessons_by_module: dict[str, tuple[LessonBlock, ...]]
    exercises_by_module: dict[str, tuple[ExerciseItem, ...]]
    exercises_by_id: dict[str, ExerciseItem]
    badges_by_id: dict[str, AchievementDefinition]
    loaded_bundles: tuple[str, ...] = ()

    def get_module_exercise_modes(self, module_id: str) -> tuple[ExerciseMode, ...]:
        """Return ordered unique exercise modes present in module_id (hybrid-aware)."""
        seen: list[ExerciseMode] = []
        for ex in self.exercises_by_module.get(module_id, ()):
            if ex.mode not in seen:
                seen.append(ex.mode)
        if not seen:
            mod = self.modules_by_id.get(module_id)
            if mod is not None:
                return (mod.primary_mode, *mod.secondary_modes)
        return tuple(seen)

    def is_hybrid_module(self, module_id: str) -> bool:
        """Return True when module_id spans multiple distinct exercise modes."""
        return len(self.get_module_exercise_modes(module_id)) > 1

    def list_phase_lessons(self, phase_id: str) -> tuple[LessonBlock, ...]:
        """Return all ordered bilingual lessons belonging to phase_id."""
        return tuple(lesson for lesson in self.lessons if lesson.phase_id == phase_id)

    def list_phase_exercises(self, phase_id: str) -> tuple[ExerciseItem, ...]:
        """Return all exercises belonging to phase_id in catalog order."""
        return tuple(ex for ex in self.exercises if ex.phase_id == phase_id)

    def list_woodpecker_core_deck(
        self,
        batch: str | None = None,
    ) -> tuple[WoodpeckerExerciseSpec, ...]:
        """Return the ordered 700-puzzle Woodpecker core deck (deckIndex 1..700, #70)."""
        deck = [
            ex
            for ex in self.exercises
            if isinstance(ex, WoodpeckerExerciseSpec)
            and ex.deck_index is not None
            and ex.batch in {"A", "B", "C"}
            and (batch is None or ex.batch == batch)
        ]
        deck.sort(key=lambda item: item.deck_index or 0)
        return tuple(deck)

    def list_woodpecker_transfer_exercises(
        self,
        module_id: str | None = None,
    ) -> tuple[WoodpeckerExerciseSpec, ...]:
        """Return unseen Phase 5 transfer/checkpoint/conversion exercises (#70)."""
        return tuple(
            ex
            for ex in self.exercises
            if isinstance(ex, WoodpeckerExerciseSpec)
            and ex.batch == "transfer"
            and (module_id is None or ex.module_id == module_id)
        )

    def list_phase6_exams(
        self,
        *,
        color_tier: YusupovColorTier | None = None,
        book_number: int | None = None,
    ) -> tuple[ExamExerciseSpec, ...]:
        """Return ordered Phase 6 LESSON_EXAM exercises filtered by tier/book (#78)."""
        items = [
            ex
            for ex in self.exercises
            if isinstance(ex, ExamExerciseSpec)
            and (color_tier is None or ex.color_tier == color_tier)
            and (book_number is None or ex.book_number == book_number)
        ]
        items.sort(
            key=lambda item: (
                item.book_number,
                self.modules_by_id[item.module_id].order,
                item.exam_slot,
            )
        )
        return tuple(items)


def compute_dir_bundle_etag(
    catalog_dir: Path,
    schema_version: str,
    catalog_revision: str,
    bundle_filenames: tuple[str, ...],
) -> str:
    """Compute a fast, zero-parse deterministic ETag over raw static JSON bundle bytes (#84)."""
    hasher = hashlib.sha256()
    hasher.update(schema_version.encode("utf-8"))
    hasher.update(b"\x1f")
    hasher.update(catalog_revision.encode("utf-8"))
    for filename in bundle_filenames:
        bundle_path = catalog_dir / filename
        if not bundle_path.is_file():
            raise AdapterConfigurationError(f"Missing static catalog bundle: {bundle_path}")
        try:
            raw_bytes = bundle_path.read_bytes()
        except OSError as exc:
            raise AdapterConfigurationError(
                f"Failed to read static catalog JSON '{filename}': {exc}"
            ) from exc
        hasher.update(b"\x1e")
        hasher.update(filename.encode("utf-8"))
        hasher.update(b":")
        hasher.update(raw_bytes)
    digest = hasher.hexdigest()[:16]
    return f'"{schema_version}-{digest}"'


def _compute_catalog_etag(
    schema_version: str,
    catalog_revision: str,
    phases: tuple[CurriculumPhase, ...],
    modules: tuple[Module, ...],
    lessons: tuple[LessonBlock, ...],
    exercises: tuple[ExerciseItem, ...],
    badges: tuple[AchievementDefinition, ...],
) -> str:
    """Compute a deterministic quoted ETag digest via Rust-backed JSON streaming (#79)."""
    hasher = hashlib.sha256()
    hasher.update(schema_version.encode("utf-8"))
    hasher.update(b"\x1f")
    hasher.update(catalog_revision.encode("utf-8"))
    sections: tuple[tuple[bytes, tuple[BaseModel, ...]], ...] = (
        (b"\x1ephases:", phases),
        (b"\x1emodules:", modules),
        (b"\x1elessons:", lessons),
        (b"\x1eexercises:", exercises),
        (b"\x1ebadges:", badges),
    )
    for marker, items in sections:
        hasher.update(marker)
        for item in items:
            hasher.update(item.model_dump_json(by_alias=True).encode("utf-8"))
            hasher.update(b"\n")
    digest = hasher.hexdigest()[:16]
    return f'"{schema_version}-{digest}"'


def build_curriculum_catalog(
    *,
    phases_file: PhasesCatalogFile,
    modules_file: ModulesCatalogFile,
    lessons_file: LessonsCatalogFile,
    exercises_p1_file: ExercisesPhase1CatalogFile,
    exercises_p2_file: ExercisesPhase2CatalogFile,
    badges_file: BadgesCatalogFile,
    extra_lesson_files: tuple[LessonsCatalogFile, ...] = (),
    exercises_p3_file: ExercisesPhase3CatalogFile | None = None,
    exercises_p4_file: ExercisesPhase4CatalogFile | None = None,
    exercises_p5_file: ExercisesPhase5CatalogFile | None = None,
    exercises_p6_files: tuple[ExercisesPhase6CatalogFile, ...] = (),
    loaded_bundles: tuple[str, ...] = (),
    etag_override: str | None = None,
) -> CurriculumCatalog:
    """Validate cross-file referential integrity and build indexed CurriculumCatalog."""
    ordered_phases = tuple(sorted(phases_file.phases, key=lambda item: item.order))
    phases_by_id = {phase.phase_id: phase for phase in ordered_phases}
    phase_order_map = {phase.phase_id: phase.order for phase in ordered_phases}

    for mod in modules_file.modules:
        if mod.phase_id not in phases_by_id:
            raise AdapterConfigurationError(
                f"Module '{mod.module_id}' references unknown phaseId '{mod.phase_id}'."
            )

    ordered_modules = tuple(
        sorted(
            modules_file.modules,
            key=lambda item: (phase_order_map[item.phase_id], item.order, item.module_id),
        )
    )
    modules_by_id = {mod.module_id: mod for mod in ordered_modules}

    for phase in ordered_phases:
        req_mod = phase.unlock_gate.required_module_id
        if req_mod is not None and req_mod not in modules_by_id:
            raise AdapterConfigurationError(
                f"Phase '{phase.phase_id}' unlockGate references unknown moduleId '{req_mod}'."
            )

    for mod in ordered_modules:
        req_mod = mod.exit_gate.required_module_id
        if req_mod is not None and req_mod not in modules_by_id:
            raise AdapterConfigurationError(
                f"Module '{mod.module_id}' exitGate references unknown moduleId '{req_mod}'."
            )
        for reset_mod in mod.exit_gate.reset_block_module_ids:
            if reset_mod not in modules_by_id:
                raise AdapterConfigurationError(
                    f"Module '{mod.module_id}' exitGate resetBlockModuleIds references "
                    f"unknown moduleId '{reset_mod}'."
                )

    modules_by_phase_lists: dict[str, list[Module]] = {
        phase.phase_id: [] for phase in ordered_phases
    }
    for mod in ordered_modules:
        modules_by_phase_lists[mod.phase_id].append(mod)
    modules_by_phase = {
        pid: tuple(mods) for pid, mods in modules_by_phase_lists.items()
    }

    lessons_by_module_lists: dict[str, list[LessonBlock]] = {}
    seen_lesson_ids: set[str] = set()
    all_lesson_files: tuple[LessonsCatalogFile, ...] = (lessons_file, *extra_lesson_files)
    for l_file in all_lesson_files:
        for lesson in l_file.lessons:
            if lesson.lesson_id in seen_lesson_ids:
                raise AdapterConfigurationError(
                    f"Duplicate lessonId '{lesson.lesson_id}' across static catalog bundles."
                )
            seen_lesson_ids.add(lesson.lesson_id)
            target_mod = modules_by_id.get(lesson.module_id)
            if target_mod is None:
                raise AdapterConfigurationError(
                    f"Lesson '{lesson.lesson_id}' references unknown "
                    f"moduleId '{lesson.module_id}'."
                )
            if lesson.phase_id != target_mod.phase_id:
                raise AdapterConfigurationError(
                    f"Lesson '{lesson.lesson_id}' phaseId '{lesson.phase_id}' does not match "
                    f"module '{target_mod.module_id}' phaseId '{target_mod.phase_id}'."
                )
            lessons_by_module_lists.setdefault(lesson.module_id, []).append(lesson)
    lessons_by_module = {
        mid: tuple(sorted(items, key=lambda item: (item.order, item.lesson_id)))
        for mid, items in lessons_by_module_lists.items()
    }
    ordered_lessons = tuple(
        lesson
        for mod in ordered_modules
        for lesson in lessons_by_module.get(mod.module_id, ())
    )

    all_exercises: list[ExerciseItem] = []
    exercises_by_id: dict[str, ExerciseItem] = {}
    exercises_by_module_lists: dict[str, list[ExerciseItem]] = {}
    combined_exercises: list[ExerciseItem] = [
        *exercises_p1_file.exercises,
        *exercises_p2_file.exercises,
    ]
    if exercises_p3_file is not None:
        combined_exercises.extend(exercises_p3_file.exercises)
    if exercises_p4_file is not None:
        combined_exercises.extend(exercises_p4_file.exercises)
    if exercises_p5_file is not None:
        combined_exercises.extend(exercises_p5_file.exercises)
    for p6_file in exercises_p6_files:
        combined_exercises.extend(p6_file.exercises)

    for ex in combined_exercises:
        if ex.exercise_id in exercises_by_id:
            raise AdapterConfigurationError(
                f"Duplicate exerciseId '{ex.exercise_id}' across static catalog bundles."
            )
        target_mod = modules_by_id.get(ex.module_id)
        if target_mod is None:
            raise AdapterConfigurationError(
                f"Exercise '{ex.exercise_id}' references unknown moduleId '{ex.module_id}'."
            )
        if ex.phase_id != target_mod.phase_id:
            raise AdapterConfigurationError(
                f"Exercise '{ex.exercise_id}' phaseId '{ex.phase_id}' does not match "
                f"module '{target_mod.module_id}' phaseId '{target_mod.phase_id}'."
            )
        allowed_modes = {target_mod.primary_mode, *target_mod.secondary_modes}
        if ex.mode not in allowed_modes:
            raise AdapterConfigurationError(
                f"Exercise '{ex.exercise_id}' mode '{ex.mode}' is not declared on "
                f"module '{target_mod.module_id}' ({sorted(allowed_modes)})."
            )
        if isinstance(ex, ExamExerciseSpec) and ex.color_tier != target_mod.sub_tier:
            raise AdapterConfigurationError(
                f"Exercise '{ex.exercise_id}' colorTier '{ex.color_tier}' does not match "
                f"module '{target_mod.module_id}' subTier '{target_mod.sub_tier}'."
            )
        solution_tree = getattr(ex, "solution_tree", None)
        if isinstance(solution_tree, PuzzleSolutionTree):
            remedial_id = solution_tree.remedial_module_id
            if remedial_id is not None and remedial_id not in modules_by_id:
                raise AdapterConfigurationError(
                    f"Exercise '{ex.exercise_id}' remedialModuleId '{remedial_id}' not found."
                )
        exercises_by_id[ex.exercise_id] = ex
        all_exercises.append(ex)
        exercises_by_module_lists.setdefault(ex.module_id, []).append(ex)

    exercises_by_module = {
        mid: tuple(
            sorted(items, key=lambda item: item.exam_slot)
            if items and all(isinstance(item, ExamExerciseSpec) for item in items)
            else items
        )
        for mid, items in exercises_by_module_lists.items()
    }
    ordered_badges = tuple(sorted(badges_file.badges, key=lambda item: item.order))
    badges_by_id = {badge.badge_id: badge for badge in ordered_badges}

    etag = (
        etag_override
        if etag_override is not None
        else _compute_catalog_etag(
            phases_file.schema_version,
            phases_file.catalog_revision,
            ordered_phases,
            ordered_modules,
            ordered_lessons,
            tuple(all_exercises),
            ordered_badges,
        )
    )
    return CurriculumCatalog(
        schema_version=phases_file.schema_version,
        catalog_revision=phases_file.catalog_revision,
        etag=etag,
        phases=ordered_phases,
        modules=ordered_modules,
        lessons=ordered_lessons,
        exercises=tuple(all_exercises),
        badges=ordered_badges,
        phases_by_id=phases_by_id,
        modules_by_id=modules_by_id,
        modules_by_phase=modules_by_phase,
        lessons_by_module=lessons_by_module,
        exercises_by_module=exercises_by_module,
        exercises_by_id=exercises_by_id,
        badges_by_id=badges_by_id,
        loaded_bundles=loaded_bundles,
    )


def _load_json_model(path: Path, model_cls: type[_ModelT]) -> _ModelT:
    """Read and Pydantic-validate a single static catalog JSON file via Rust parser (#79)."""
    if not path.is_file():
        raise AdapterConfigurationError(f"Missing static catalog bundle: {path}")
    try:
        raw_bytes = path.read_bytes()
    except OSError as exc:
        raise AdapterConfigurationError(
            f"Failed to read static catalog JSON '{path.name}': {exc}"
        ) from exc
    try:
        return model_cls.model_validate_json(raw_bytes)
    except ValidationError as exc:
        raise AdapterConfigurationError(
            f"Schema validation failed for static catalog '{path.name}': {exc}"
        ) from exc


def discover_catalog_bundles(catalog_dir: Path) -> tuple[str, ...]:
    """Validate required catalog bundles exist and return ordered present filenames (#84)."""
    if not catalog_dir.is_dir():
        raise AdapterConfigurationError(
            f"Static catalog directory does not exist: {catalog_dir}"
        )
    discovered: list[str] = []
    for filename in CATALOG_BUNDLE_FILENAMES:
        bundle_path = catalog_dir / filename
        if not bundle_path.is_file():
            raise AdapterConfigurationError(f"Missing static catalog bundle: {bundle_path}")
        discovered.append(filename)
    for filename in OPTIONAL_LESSON_BUNDLE_FILENAMES:
        if (catalog_dir / filename).is_file():
            discovered.append(filename)
    for filename in ("exercises_p3.json", "exercises_p4.json", "exercises_p5.json"):
        if (catalog_dir / filename).is_file():
            discovered.append(filename)
    for filename in OPTIONAL_PHASE6_EXERCISE_FILENAMES:
        if (catalog_dir / filename).is_file():
            discovered.append(filename)
    return tuple(discovered)


def load_core_catalog_metadata(catalog_dir: Path) -> CurriculumCatalog:
    """Load only phases, modules, badges, and fast directory ETag without exercise pools (#84)."""
    bundle_filenames = discover_catalog_bundles(catalog_dir)
    phases_file = _load_json_model(catalog_dir / "phases.json", PhasesCatalogFile)
    modules_file = _load_json_model(catalog_dir / "modules.json", ModulesCatalogFile)
    badges_file = _load_json_model(catalog_dir / "badges.json", BadgesCatalogFile)

    ordered_phases = tuple(sorted(phases_file.phases, key=lambda item: item.order))
    phases_by_id = {phase.phase_id: phase for phase in ordered_phases}
    phase_order_map = {phase.phase_id: phase.order for phase in ordered_phases}

    for mod in modules_file.modules:
        if mod.phase_id not in phases_by_id:
            raise AdapterConfigurationError(
                f"Module '{mod.module_id}' references unknown phaseId '{mod.phase_id}'."
            )

    ordered_modules = tuple(
        sorted(
            modules_file.modules,
            key=lambda item: (phase_order_map[item.phase_id], item.order, item.module_id),
        )
    )
    modules_by_id = {mod.module_id: mod for mod in ordered_modules}

    for phase in ordered_phases:
        req_mod = phase.unlock_gate.required_module_id
        if req_mod is not None and req_mod not in modules_by_id:
            raise AdapterConfigurationError(
                f"Phase '{phase.phase_id}' unlockGate references unknown moduleId '{req_mod}'."
            )

    for mod in ordered_modules:
        req_mod = mod.exit_gate.required_module_id
        if req_mod is not None and req_mod not in modules_by_id:
            raise AdapterConfigurationError(
                f"Module '{mod.module_id}' exitGate references unknown moduleId '{req_mod}'."
            )
        for reset_mod in mod.exit_gate.reset_block_module_ids:
            if reset_mod not in modules_by_id:
                raise AdapterConfigurationError(
                    f"Module '{mod.module_id}' exitGate resetBlockModuleIds references "
                    f"unknown moduleId '{reset_mod}'."
                )

    modules_by_phase_lists: dict[str, list[Module]] = {
        phase.phase_id: [] for phase in ordered_phases
    }
    for mod in ordered_modules:
        modules_by_phase_lists[mod.phase_id].append(mod)
    modules_by_phase = {
        pid: tuple(mods) for pid, mods in modules_by_phase_lists.items()
    }

    ordered_badges = tuple(sorted(badges_file.badges, key=lambda item: item.order))
    badges_by_id = {badge.badge_id: badge for badge in ordered_badges}
    etag = compute_dir_bundle_etag(
        catalog_dir,
        phases_file.schema_version,
        phases_file.catalog_revision,
        bundle_filenames,
    )
    return CurriculumCatalog(
        schema_version=phases_file.schema_version,
        catalog_revision=phases_file.catalog_revision,
        etag=etag,
        phases=ordered_phases,
        modules=ordered_modules,
        lessons=(),
        exercises=(),
        badges=ordered_badges,
        phases_by_id=phases_by_id,
        modules_by_id=modules_by_id,
        modules_by_phase=modules_by_phase,
        lessons_by_module={},
        exercises_by_module={},
        exercises_by_id={},
        badges_by_id=badges_by_id,
        loaded_bundles=bundle_filenames,
    )


def validate_and_index_lessons(
    lessons: list[LessonBlock],
    modules_by_id: dict[str, Module],
) -> dict[str, tuple[LessonBlock, ...]]:
    """Validate lesson referential integrity and group ordered lessons by moduleId (#84)."""
    grouped: dict[str, list[LessonBlock]] = {}
    seen_ids: set[str] = set()
    for lesson in lessons:
        if lesson.lesson_id in seen_ids:
            raise AdapterConfigurationError(
                f"Duplicate lessonId '{lesson.lesson_id}' across static catalog bundles."
            )
        seen_ids.add(lesson.lesson_id)
        target_mod = modules_by_id.get(lesson.module_id)
        if target_mod is None:
            raise AdapterConfigurationError(
                f"Lesson '{lesson.lesson_id}' references unknown moduleId '{lesson.module_id}'."
            )
        if lesson.phase_id != target_mod.phase_id:
            raise AdapterConfigurationError(
                f"Lesson '{lesson.lesson_id}' phaseId '{lesson.phase_id}' does not match "
                f"module '{target_mod.module_id}' phaseId '{target_mod.phase_id}'."
            )
        grouped.setdefault(lesson.module_id, []).append(lesson)
    return {
        mid: tuple(sorted(items, key=lambda item: (item.order, item.lesson_id)))
        for mid, items in grouped.items()
    }


def validate_and_index_exercises(
    exercises: list[ExerciseItem],
    modules_by_id: dict[str, Module],
) -> tuple[dict[str, tuple[ExerciseItem, ...]], dict[str, ExerciseItem]]:
    """Validate exercise referential integrity and index by moduleId and exerciseId (#84)."""
    by_id: dict[str, ExerciseItem] = {}
    by_module_lists: dict[str, list[ExerciseItem]] = {}
    for ex in exercises:
        if ex.exercise_id in by_id:
            raise AdapterConfigurationError(
                f"Duplicate exerciseId '{ex.exercise_id}' across static catalog bundles."
            )
        target_mod = modules_by_id.get(ex.module_id)
        if target_mod is None:
            raise AdapterConfigurationError(
                f"Exercise '{ex.exercise_id}' references unknown moduleId '{ex.module_id}'."
            )
        if ex.phase_id != target_mod.phase_id:
            raise AdapterConfigurationError(
                f"Exercise '{ex.exercise_id}' phaseId '{ex.phase_id}' does not match "
                f"module '{target_mod.module_id}' phaseId '{target_mod.phase_id}'."
            )
        allowed_modes = {target_mod.primary_mode, *target_mod.secondary_modes}
        if ex.mode not in allowed_modes:
            raise AdapterConfigurationError(
                f"Exercise '{ex.exercise_id}' mode '{ex.mode}' is not declared on "
                f"module '{target_mod.module_id}' ({sorted(allowed_modes)})."
            )
        if isinstance(ex, ExamExerciseSpec) and ex.color_tier != target_mod.sub_tier:
            raise AdapterConfigurationError(
                f"Exercise '{ex.exercise_id}' colorTier '{ex.color_tier}' does not match "
                f"module '{target_mod.module_id}' subTier '{target_mod.sub_tier}'."
            )
        solution_tree = getattr(ex, "solution_tree", None)
        if isinstance(solution_tree, PuzzleSolutionTree):
            remedial_id = solution_tree.remedial_module_id
            if remedial_id is not None and remedial_id not in modules_by_id:
                raise AdapterConfigurationError(
                    f"Exercise '{ex.exercise_id}' remedialModuleId '{remedial_id}' not found."
                )
        by_id[ex.exercise_id] = ex
        by_module_lists.setdefault(ex.module_id, []).append(ex)

    by_module = {
        mid: tuple(
            sorted(items, key=lambda item: item.exam_slot)
            if items and all(isinstance(item, ExamExerciseSpec) for item in items)
            else items
        )
        for mid, items in by_module_lists.items()
    }
    return by_module, by_id


def load_phase_lessons_from_dir(
    catalog_dir: Path,
    phase_id: str,
    modules_by_id: dict[str, Module],
) -> dict[str, tuple[LessonBlock, ...]]:
    """Lazily load and validate only the lesson bundle covering phase_id (#84)."""
    filename_map: dict[str, str] = {
        "phase_1": "lessons_p1_p2.json",
        "phase_2": "lessons_p1_p2.json",
        "phase_3": "lessons_p3.json",
        "phase_4": "lessons_p4.json",
        "phase_5": "lessons_p5.json",
        "phase_6": "lessons_p6.json",
    }
    filename = filename_map.get(phase_id)
    if filename is None:
        return {}
    bundle_path = catalog_dir / filename
    if not bundle_path.is_file():
        if filename in CATALOG_BUNDLE_FILENAMES:
            raise AdapterConfigurationError(f"Missing static catalog bundle: {bundle_path}")
        return {}
    lessons_file = _load_json_model(bundle_path, LessonsCatalogFile)
    return validate_and_index_lessons(list(lessons_file.lessons), modules_by_id)


def load_phase_exercises_from_dir(
    catalog_dir: Path,
    phase_id: str,
    modules_by_id: dict[str, Module],
    *,
    color_tier: YusupovColorTier | None = None,
) -> tuple[dict[str, tuple[ExerciseItem, ...]], dict[str, ExerciseItem]]:
    """Lazily load and validate only the exercise bundle(s) for phase_id / color_tier (#84)."""
    exercises: list[ExerciseItem] = []
    if phase_id == "phase_1":
        loaded = _load_json_model(
            catalog_dir / "exercises_p1.json",
            ExercisesPhase1CatalogFile,
        )
        exercises.extend(loaded.exercises)
    elif phase_id == "phase_2":
        loaded = _load_json_model(
            catalog_dir / "exercises_p2.json",
            ExercisesPhase2CatalogFile,
        )
        exercises.extend(loaded.exercises)
    elif phase_id == "phase_3":
        p3_path = catalog_dir / "exercises_p3.json"
        if p3_path.is_file():
            exercises.extend(_load_json_model(p3_path, ExercisesPhase3CatalogFile).exercises)
    elif phase_id == "phase_4":
        p4_path = catalog_dir / "exercises_p4.json"
        if p4_path.is_file():
            exercises.extend(_load_json_model(p4_path, ExercisesPhase4CatalogFile).exercises)
    elif phase_id == "phase_5":
        p5_path = catalog_dir / "exercises_p5.json"
        if p5_path.is_file():
            exercises.extend(_load_json_model(p5_path, ExercisesPhase5CatalogFile).exercises)
    elif phase_id == "phase_6":
        tier_files: dict[YusupovColorTier, str] = {
            "Orange": "exercises_p6_orange.json",
            "Blue": "exercises_p6_blue.json",
            "Green": "exercises_p6_green.json",
        }
        selected_filenames = (
            (tier_files[color_tier],)
            if color_tier is not None
            else OPTIONAL_PHASE6_EXERCISE_FILENAMES
        )
        for filename in selected_filenames:
            p6_path = catalog_dir / filename
            if p6_path.is_file():
                exercises.extend(_load_json_model(p6_path, ExercisesPhase6CatalogFile).exercises)
    return validate_and_index_exercises(exercises, modules_by_id)


def load_curriculum_catalog_from_dir(catalog_dir: Path) -> CurriculumCatalog:
    """Load, schema-validate, and cross-check required + present optional JSON bundles."""
    if not catalog_dir.is_dir():
        raise AdapterConfigurationError(
            f"Static catalog directory does not exist: {catalog_dir}"
        )
    phases_file = _load_json_model(catalog_dir / "phases.json", PhasesCatalogFile)
    modules_file = _load_json_model(catalog_dir / "modules.json", ModulesCatalogFile)
    lessons_file = _load_json_model(catalog_dir / "lessons_p1_p2.json", LessonsCatalogFile)
    exercises_p1_file = _load_json_model(
        catalog_dir / "exercises_p1.json",
        ExercisesPhase1CatalogFile,
    )
    exercises_p2_file = _load_json_model(
        catalog_dir / "exercises_p2.json",
        ExercisesPhase2CatalogFile,
    )
    badges_file = _load_json_model(catalog_dir / "badges.json", BadgesCatalogFile)
    loaded_bundles: list[str] = list(CATALOG_BUNDLE_FILENAMES)

    extra_lesson_files_list: list[LessonsCatalogFile] = []
    for filename in OPTIONAL_LESSON_BUNDLE_FILENAMES:
        lesson_path = catalog_dir / filename
        if lesson_path.is_file():
            extra_lesson_files_list.append(
                _load_json_model(lesson_path, LessonsCatalogFile)
            )
            loaded_bundles.append(filename)
    extra_lesson_files = tuple(extra_lesson_files_list)

    exercises_p3_path = catalog_dir / "exercises_p3.json"
    exercises_p3_file: ExercisesPhase3CatalogFile | None = None
    if exercises_p3_path.is_file():
        exercises_p3_file = _load_json_model(
            exercises_p3_path,
            ExercisesPhase3CatalogFile,
        )
        loaded_bundles.append("exercises_p3.json")

    exercises_p4_path = catalog_dir / "exercises_p4.json"
    exercises_p4_file: ExercisesPhase4CatalogFile | None = None
    if exercises_p4_path.is_file():
        exercises_p4_file = _load_json_model(
            exercises_p4_path,
            ExercisesPhase4CatalogFile,
        )
        loaded_bundles.append("exercises_p4.json")

    exercises_p5_path = catalog_dir / "exercises_p5.json"
    exercises_p5_file: ExercisesPhase5CatalogFile | None = None
    if exercises_p5_path.is_file():
        exercises_p5_file = _load_json_model(
            exercises_p5_path,
            ExercisesPhase5CatalogFile,
        )
        loaded_bundles.append("exercises_p5.json")

    exercises_p6_files_list: list[ExercisesPhase6CatalogFile] = []
    for filename in OPTIONAL_PHASE6_EXERCISE_FILENAMES:
        p6_path = catalog_dir / filename
        if p6_path.is_file():
            exercises_p6_files_list.append(
                _load_json_model(p6_path, ExercisesPhase6CatalogFile)
            )
            loaded_bundles.append(filename)
    exercises_p6_files = tuple(exercises_p6_files_list)

    bundle_tuple = tuple(loaded_bundles)
    dir_etag = compute_dir_bundle_etag(
        catalog_dir,
        phases_file.schema_version,
        phases_file.catalog_revision,
        bundle_tuple,
    )
    return build_curriculum_catalog(
        phases_file=phases_file,
        modules_file=modules_file,
        lessons_file=lessons_file,
        exercises_p1_file=exercises_p1_file,
        exercises_p2_file=exercises_p2_file,
        badges_file=badges_file,
        extra_lesson_files=extra_lesson_files,
        exercises_p3_file=exercises_p3_file,
        exercises_p4_file=exercises_p4_file,
        exercises_p5_file=exercises_p5_file,
        exercises_p6_files=exercises_p6_files,
        loaded_bundles=bundle_tuple,
        etag_override=dir_etag,
    )


def build_bootstrap_catalog() -> CurriculumCatalog:
    """Build a schema-valid bilingual EN/UK bootstrap catalog prior to #36 full seeding."""
    revision = "2026-12-05.bootstrap"
    phases_file = PhasesCatalogFile(
        catalog_revision=revision,
        phases=[
            CurriculumPhaseSpec(
                phase_id="phase_1",
                order=1,
                pedagogy_system="MINIGAMES",
                title=LocalizedText(en="Phase 1: Mini-Games", uk="Етап 1: Міні-ігри"),
                summary=LocalizedText(
                    en="Master piece movement, safe captures, and zero-hang sparring.",
                    uk="Опануйте ходи фігур, безпечні взяття та гру без зівків.",
                ),
                target_elo_band=EloBand(min=0, max=800),
                playable_in_release="v0.2.0",
                unlock_gate=GateRule(rule_type="none"),
            ),
            CurriculumPhaseSpec(
                phase_id="phase_2",
                order=2,
                pedagogy_system="STEPS",
                title=LocalizedText(en="Phase 2: Steps Method", uk="Етап 2: Метод Кроків"),
                summary=LocalizedText(
                    en="Build sharp tactical vision through guided and diagnostic puzzles.",
                    uk="Розвивайте тактичне бачення у керованих та діагностичних задачах.",
                ),
                target_elo_band=EloBand(min=800, max=1200),
                playable_in_release="v0.2.0",
                unlock_gate=GateRule(
                    rule_type="consecutive_clears",
                    required_module_id="mg_1_4_6",
                    consecutive_clears=3,
                ),
            ),
            CurriculumPhaseSpec(
                phase_id="phase_3",
                order=3,
                pedagogy_system="ENDGAMES",
                title=LocalizedText(en="Phase 3: Endgames", uk="Етап 3: Ендшпілі"),
                summary=LocalizedText(
                    en="Convert winning endgames cleanly (queued for v0.3.0).",
                    uk="Впевнено реалізуйте виграшні ендшпілі (заплановано на v0.3.0).",
                ),
                target_elo_band=EloBand(min=1200, max=1500),
                playable_in_release="v0.3.0",
                unlock_gate=GateRule(
                    rule_type="diagnostic_accuracy",
                    required_module_id="st_2_4_6",
                    min_accuracy_pct=80.0,
                ),
            ),
            CurriculumPhaseSpec(
                phase_id="phase_4",
                order=4,
                pedagogy_system="IMBALANCES",
                title=LocalizedText(en="Phase 4: Imbalances", uk="Етап 4: Дисбаланси"),
                summary=LocalizedText(
                    en="Form concrete plans from structural imbalances (v0.3.0).",
                    uk="Будуйте плани на основі позиційних дисбалансів (v0.3.0).",
                ),
                target_elo_band=EloBand(min=1500, max=1750),
                playable_in_release="v0.3.0",
                unlock_gate=GateRule(rule_type="min_score", min_score_100=75),
            ),
            CurriculumPhaseSpec(
                phase_id="phase_5",
                order=5,
                pedagogy_system="WOODPECKER",
                title=LocalizedText(en="Phase 5: Woodpecker", uk="Етап 5: Метод Вудпекера"),
                summary=LocalizedText(
                    en="Compress tactical pattern recognition across timed cycles (v0.4.0).",
                    uk="Прискорюйте впізнавання тактики у стислих циклах (v0.4.0).",
                ),
                target_elo_band=EloBand(min=1750, max=2000),
                playable_in_release="v0.4.0",
                unlock_gate=GateRule(rule_type="woodpecker_sprint", min_accuracy_pct=85.0),
            ),
            CurriculumPhaseSpec(
                phase_id="phase_6",
                order=6,
                pedagogy_system="YUSUPOV",
                title=LocalizedText(en="Phase 6: Mastery Exams", uk="Етап 6: Іспити майстерності"),
                summary=LocalizedText(
                    en="Structured 24-point exam mastery curriculum (v0.4.0).",
                    uk="Структуровані 24-бальні іспити майстерності (v0.4.0).",
                ),
                target_elo_band=EloBand(min=2000, max=2200),
                playable_in_release="v0.4.0",
                unlock_gate=GateRule(rule_type="exam_points", min_score_100=70),
            ),
        ],
    )

    modules_file = ModulesCatalogFile(
        catalog_revision=revision,
        modules=[
            ModuleSpec(
                module_id="mg_1_1_1",
                code="MG-1.1.1",
                phase_id="phase_1",
                tier_code="1.1",
                order=1,
                title=LocalizedText(en="Pawn Breakthrough", uk="Прорив пішаків"),
                objective=LocalizedText(
                    en="Promote a pawn safely while guarding your squares.",
                    uk="Проведіть пішака у ферзі, контролюючи безпеку полів.",
                ),
                sub_tier="Intro",
                playable_in_release="v0.2.0",
                primary_mode="SANDBOX_DRILL",
                is_diagnostic_mix=False,
                hints_enabled=True,
                session_draw_count=1,
                pool_size=1,
                skill_weights=SkillWeights5D(
                    material=0.35,
                    tactics=0.20,
                    calculation=0.15,
                    king_safety=0.10,
                    tempo=0.20,
                ),
                exit_gate=GateRule(rule_type="min_score", min_score_100=60),
            ),
            ModuleSpec(
                module_id="mg_1_4_6",
                code="MG-1.4.6",
                phase_id="phase_1",
                tier_code="1.4",
                order=2,
                title=LocalizedText(en="Zero-Hang Boss Gate", uk="Фінальний іспит без зівків"),
                objective=LocalizedText(
                    en="Win 3 consecutive drills without hanging pieces.",
                    uk="Виграйте 3 вправи поспіль без жодного зівка.",
                ),
                sub_tier="Gate",
                playable_in_release="v0.2.0",
                primary_mode="SANDBOX_DRILL",
                is_diagnostic_mix=False,
                hints_enabled=True,
                session_draw_count=1,
                pool_size=1,
                skill_weights=SkillWeights5D(
                    material=0.30,
                    tactics=0.25,
                    calculation=0.15,
                    king_safety=0.20,
                    tempo=0.10,
                ),
                exit_gate=GateRule(
                    rule_type="consecutive_clears",
                    min_score_100=75,
                    consecutive_clears=3,
                ),
            ),
            ModuleSpec(
                module_id="st_2_1_1",
                code="ST-2.1.1",
                phase_id="phase_2",
                tier_code="2.1",
                order=1,
                title=LocalizedText(en="Free Captures & Hanging Pieces", uk="Безкоштовні взяття"),
                objective=LocalizedText(
                    en="Spot and capture undefended opponent pieces reliably.",
                    uk="Знаходьте та забирайте незахищені фігури суперника.",
                ),
                sub_tier="Intro",
                playable_in_release="v0.2.0",
                primary_mode="PUZZLE_GUIDED",
                is_diagnostic_mix=False,
                hints_enabled=True,
                session_draw_count=2,
                pool_size=2,
                skill_weights=SkillWeights5D(
                    material=0.30,
                    tactics=0.40,
                    calculation=0.15,
                    king_safety=0.05,
                    tempo=0.10,
                ),
                exit_gate=GateRule(rule_type="min_score", min_score_100=75),
            ),
            ModuleSpec(
                module_id="st_2_4_6",
                code="ST-2.4.6",
                phase_id="phase_2",
                tier_code="2.4",
                order=2,
                title=LocalizedText(
                    en="Phase 2 Diagnostic Mix",
                    uk="Діагностичний мікс Етапу 2",
                ),
                objective=LocalizedText(
                    en="Solve unlabeled tactical puzzles at 80%+ with zero hints.",
                    uk="Розв'яжіть мікс задач без підказок з точністю 80%+.",
                ),
                sub_tier="Gate",
                playable_in_release="v0.2.0",
                primary_mode="PUZZLE_DIAGNOSTIC",
                is_diagnostic_mix=True,
                hints_enabled=False,
                session_draw_count=2,
                pool_size=2,
                skill_weights=SkillWeights5D(
                    material=0.20,
                    tactics=0.35,
                    calculation=0.25,
                    king_safety=0.10,
                    tempo=0.10,
                ),
                exit_gate=GateRule(
                    rule_type="diagnostic_accuracy",
                    min_accuracy_pct=80.0,
                    max_hints_allowed=0,
                    time_limit_sec=900,
                ),
            ),
            ModuleSpec(
                module_id="eg_3_1_1",
                code="EG-3.1.1",
                phase_id="phase_3",
                tier_code="3.1",
                order=1,
                title=LocalizedText(en="King & Pawn Opposition", uk="Опозиція королів"),
                objective=LocalizedText(
                    en="Master direct opposition in king-and-pawn endgames (v0.3.0).",
                    uk="Опануйте пряму опозицію у пішаковому ендшпілі (v0.3.0).",
                ),
                sub_tier="Intro",
                playable_in_release="v0.3.0",
                primary_mode="SANDBOX_DRILL",
                is_diagnostic_mix=False,
                hints_enabled=True,
                session_draw_count=1,
                pool_size=1,
                skill_weights=SkillWeights5D(
                    material=0.15,
                    tactics=0.10,
                    calculation=0.45,
                    king_safety=0.20,
                    tempo=0.10,
                ),
                exit_gate=GateRule(rule_type="min_score", min_score_100=75),
            ),
            ModuleSpec(
                module_id="wp_5_1_1",
                code="WP-5.1.1",
                phase_id="phase_5",
                tier_code="5.1",
                order=1,
                title=LocalizedText(
                    en="The Woodpecker Protocol & System-1 Encoding",
                    uk="Протокол Вудпекера та кодування Системи-1",
                ),
                objective=LocalizedText(
                    en="System-1 pattern encoding and cycle compression rules (v0.4.0).",
                    uk="Правила стиснення циклів і кодування Системи-1 (v0.4.0).",
                ),
                sub_tier="Intro",
                playable_in_release="v0.4.0",
                primary_mode="WOODPECKER_ITEM",
                is_diagnostic_mix=False,
                hints_enabled=False,
                session_draw_count=1,
                pool_size=1,
                skill_weights=SkillWeights5D(
                    material=0.20,
                    tactics=0.35,
                    calculation=0.35,
                    king_safety=0.0,
                    tempo=0.10,
                ),
                exit_gate=GateRule(rule_type="diagnostic_accuracy", min_accuracy_pct=80.0),
            ),
        ],
    )

    lessons_file = LessonsCatalogFile(
        catalog_revision=revision,
        lessons=[
            LessonBlockSpec(
                lesson_id="les_mg_1_1_1_a",
                module_id="mg_1_1_1",
                phase_id="phase_1",
                order=1,
                content_type="CONCEPT_CARD",
                title=LocalizedText(en="Creating a Passed Pawn", uk="Створення прохідного пішака"),
                body_markdown=LocalizedText(
                    en="Push supported pawns forward and look for captures that clear the file.",
                    uk="Просувайте підтриманих пішаків уперед та розчищайте вертикаль.",
                ),
                board_state=LessonBoardState(
                    initial_fen="4k3/ppp5/8/8/8/8/PPP5/4K3 w - - 0 1",
                    highlights=["b2", "b4"],
                    arrows=[ArrowHint(from_square="b2", to_square="b4", color="green")],
                ),
                micro_check=LessonMicroCheck(
                    prompt=LocalizedText(
                        en="Push the b-pawn two squares.",
                        uk="Посуньте b2 на b4.",
                    ),
                    valid_uci_moves=["b2b4"],
                    success_note=LocalizedText(en="Great start!", uk="Чудовий старт!"),
                    hint_note=LocalizedText(en="Move b2 to b4.", uk="Зіграйте b2-b4."),
                ),
            ),
            LessonBlockSpec(
                lesson_id="les_st_2_1_1_a",
                module_id="st_2_1_1",
                phase_id="phase_2",
                order=1,
                content_type="CONCEPT_CARD",
                title=LocalizedText(en="Spot Undefended Pieces", uk="Помічайте незахищені фігури"),
                body_markdown=LocalizedText(
                    en="Before moving, scan for opponent pieces with zero defenders.",
                    uk="Перед ходом перевіряйте фігури суперника без жодного захисника.",
                ),
                board_state=LessonBoardState(
                    initial_fen="6k1/5ppp/8/4r3/2N5/8/5PPP/6K1 w - - 0 1",
                    highlights=["e5"],
                    arrows=[ArrowHint(from_square="c4", to_square="e5", color="green")],
                ),
            ),
        ],
    )

    exercises_p1_file = ExercisesPhase1CatalogFile(
        catalog_revision=revision,
        exercises=[
            Phase1ExerciseSpec(
                exercise_id="ex_mg_1_1_1_01",
                module_id="mg_1_1_1",
                fen="4k3/ppp5/8/8/8/8/PPP5/4K3 w - - 0 1",
                player_color="w",
                theme_tags=["pawnRace"],
                rating_band=600,
                prompt=LocalizedText(
                    en="Promote a pawn before Black breaks through.",
                    uk="Проведіть пішака раніше за суперника.",
                ),
                sandbox_config=SandboxConfig(
                    engine_type="standard_8x8",
                    board_dimensions=BoardDimensions(files=8, ranks=8),
                    bot_level=1,
                    win_condition="promotion",
                    par_moves=8,
                    max_moves_limit=20,
                ),
            ),
            Phase1ExerciseSpec(
                exercise_id="ex_mg_1_4_6_01",
                module_id="mg_1_4_6",
                fen="rnbqkbnr/pppppppp/8/8/8/8/PPPPPPPP/RNBQKBNR w KQkq - 0 1",
                player_color="w",
                theme_tags=["zeroHang"],
                rating_band=800,
                prompt=LocalizedText(
                    en="Defeat Lv3 without hanging pieces.",
                    uk="Переможіть бота Lv3 без зівків.",
                ),
                sandbox_config=SandboxConfig(
                    engine_type="standard_8x8",
                    board_dimensions=BoardDimensions(files=8, ranks=8),
                    bot_level=3,
                    win_condition="zero_hang_win",
                ),
            ),
        ],
    )

    exercises_p2_file = ExercisesPhase2CatalogFile(
        catalog_revision=revision,
        exercises=[
            Phase2ExerciseSpec(
                exercise_id="ex_st_2_1_1_001",
                module_id="st_2_1_1",
                mode="PUZZLE_GUIDED",
                source="jodachess_original",
                fen="6k1/5ppp/8/4r3/2N5/8/5PPP/6K1 w - - 0 1",
                player_color="w",
                theme_tags=["hangingPiece"],
                rating_band=800,
                prompt=LocalizedText(
                    en="Capture the undefended rook.",
                    uk="Заберіть незахищену туру.",
                ),
                hint_text=LocalizedText(
                    en="Look at what your knight on c4 attacks.",
                    uk="Подивіться, що атакує ваш кінь на c4.",
                ),
                time_limit_sec=60,
                solution_tree=PuzzleSolutionTree(uci_moves=["c4e5"], max_points=10),
            ),
            Phase2ExerciseSpec(
                exercise_id="ex_st_2_1_1_002",
                module_id="st_2_1_1",
                mode="PUZZLE_GUIDED",
                source="jodachess_original",
                fen="6k1/r4ppp/8/8/8/8/5PPP/4R1K1 w - - 0 1",
                player_color="w",
                theme_tags=["backRankMate"],
                rating_band=850,
                prompt=LocalizedText(
                    en="Deliver back-rank checkmate in one.",
                    uk="Поставте мат на останній горизонталі в 1 хід.",
                ),
                time_limit_sec=60,
                solution_tree=PuzzleSolutionTree(uci_moves=["e1e8"], max_points=10),
            ),
            Phase2ExerciseSpec(
                exercise_id="ex_st_2_4_6_001",
                module_id="st_2_4_6",
                mode="PUZZLE_DIAGNOSTIC",
                source="jodachess_original",
                fen="r3k3/5pp1/8/3N4/8/8/5PPP/6K1 w - - 0 1",
                player_color="w",
                theme_tags=["fork"],
                rating_band=950,
                prompt=LocalizedText(
                    en="Find the winning tactic.",
                    uk="Знайдіть виграшну тактику.",
                ),
                time_limit_sec=45,
                solution_tree=PuzzleSolutionTree(
                    uci_moves=["d5c7"],
                    max_points=10,
                    remedial_module_id="st_2_1_1",
                ),
            ),
            Phase2ExerciseSpec(
                exercise_id="ex_st_2_4_6_002",
                module_id="st_2_4_6",
                mode="PUZZLE_DIAGNOSTIC",
                source="jodachess_original",
                fen="6k1/5ppp/2p1p3/3r4/6b1/4N3/3Q1PPP/6K1 w - - 0 1",
                player_color="w",
                theme_tags=["hangingPiece"],
                rating_band=950,
                prompt=LocalizedText(
                    en="Find the safe winning capture.",
                    uk="Знайдіть безпечне виграшне взяття.",
                ),
                time_limit_sec=45,
                solution_tree=PuzzleSolutionTree(
                    uci_moves=["e3g4"],
                    max_points=10,
                    remedial_module_id="st_2_1_1",
                ),
            ),
        ],
    )

    badges_file = BadgesCatalogFile(
        catalog_revision=revision,
        badges=[
            AchievementDefinitionSpec(
                badge_id="ACH-PH-01",
                family="PHASE_GATE",
                tier_rank="BRONZE",
                order=1,
                title=LocalizedText(en="Zero-Hang Graduate", uk="Випускник без зівків"),
                description=LocalizedText(
                    en="Clear MG-1.4.6 three times in a row.",
                    uk="Пройдіть MG-1.4.6 тричі поспіль.",
                ),
                criteria_code="phase_1_exit_gate",
                target_threshold=3.0,
                playable_in_release="v0.2.0",
                icon_key="shield_bronze",
            ),
        ],
    )

    return build_curriculum_catalog(
        phases_file=phases_file,
        modules_file=modules_file,
        lessons_file=lessons_file,
        exercises_p1_file=exercises_p1_file,
        exercises_p2_file=exercises_p2_file,
        badges_file=badges_file,
    )
