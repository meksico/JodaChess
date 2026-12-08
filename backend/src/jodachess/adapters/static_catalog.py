"""Static JSON curriculum catalog adapter (0 Firestore reads, REQ-CURR-001 / #35)."""

from __future__ import annotations

import logging
from pathlib import Path

from jodachess.domain.catalog_schemas import (
    ExamExerciseSpec,
    ExerciseMode,
    WoodpeckerBatch,
    WoodpeckerExerciseSpec,
    YusupovColorTier,
)
from jodachess.domain.curriculum_catalog import (
    AchievementDefinition,
    CurriculumCatalog,
    CurriculumPhase,
    ExerciseItem,
    LessonBlock,
    Module,
    build_bootstrap_catalog,
    load_curriculum_catalog_from_dir,
)

DEFAULT_STATIC_CATALOG_DIR: Path = (
    Path(__file__).resolve().parent.parent / "catalog" / "v1"
)


class StaticJsonCatalogAdapter:
    """In-memory CatalogPort loaded once at startup from versioned static JSON bundles."""

    def __init__(
        self,
        *,
        catalog_dir: Path | None = None,
        catalog: CurriculumCatalog | None = None,
    ) -> None:
        """Load and validate static catalog JSON bundles once (0 runtime disk/DB reads)."""
        logger = logging.getLogger("jodachess")
        if catalog is not None:
            self._catalog = catalog
            return

        if catalog_dir is not None:
            self._catalog = load_curriculum_catalog_from_dir(catalog_dir)
            return

        if (DEFAULT_STATIC_CATALOG_DIR / "phases.json").is_file():
            self._catalog = load_curriculum_catalog_from_dir(DEFAULT_STATIC_CATALOG_DIR)
        else:
            logger.info(
                "Static catalog directory '%s' not yet seeded; loading built-in bootstrap catalog.",
                DEFAULT_STATIC_CATALOG_DIR,
            )
            self._catalog = build_bootstrap_catalog()

    def get_catalog(self) -> CurriculumCatalog:
        """Return the full immutable indexed CurriculumCatalog."""
        return self._catalog

    def list_phases(self) -> tuple[CurriculumPhase, ...]:
        """Return all curriculum phases ordered 1..6."""
        return self._catalog.phases

    def get_phase(self, phase_id: str) -> CurriculumPhase | None:
        """Return a single phase specification by phaseId or None."""
        return self._catalog.phases_by_id.get(phase_id)

    def list_modules(self, phase_id: str | None = None) -> tuple[Module, ...]:
        """Return all modules, optionally scoped to a single phaseId."""
        if phase_id is None:
            return self._catalog.modules
        return self._catalog.modules_by_phase.get(phase_id, ())

    def get_module(self, module_id: str) -> Module | None:
        """Return a single module specification by moduleId or None."""
        return self._catalog.modules_by_id.get(module_id)

    def get_lessons(self, module_id: str) -> tuple[LessonBlock, ...]:
        """Return ordered bilingual lessons for moduleId."""
        return self._catalog.lessons_by_module.get(module_id, ())

    def get_exercises(self, module_id: str) -> tuple[ExerciseItem, ...]:
        """Return exercise pool entries for moduleId."""
        return self._catalog.exercises_by_module.get(module_id, ())

    def get_exercise(self, exercise_id: str) -> ExerciseItem | None:
        """Return a single exercise specification by exerciseId or None."""
        return self._catalog.exercises_by_id.get(exercise_id)

    def list_badges(self) -> tuple[AchievementDefinition, ...]:
        """Return all accredited achievement badge definitions."""
        return self._catalog.badges

    def etag(self) -> str:
        """Return the deterministic ETag digest for the loaded catalog."""
        return self._catalog.etag

    def loaded_bundles(self) -> tuple[str, ...]:
        """Return the ordered list of static JSON bundle filenames loaded at startup."""
        return self._catalog.loaded_bundles

    def get_module_exercise_modes(self, module_id: str) -> tuple[ExerciseMode, ...]:
        """Return ordered unique exercise modes present for moduleId (hybrid-aware)."""
        return self._catalog.get_module_exercise_modes(module_id)

    def is_hybrid_module(self, module_id: str) -> bool:
        """Return True when moduleId spans multiple exercise modes."""
        return self._catalog.is_hybrid_module(module_id)

    def list_phase_lessons(self, phase_id: str) -> tuple[LessonBlock, ...]:
        """Return all ordered bilingual lessons belonging to phaseId."""
        return self._catalog.list_phase_lessons(phase_id)

    def list_phase_exercises(self, phase_id: str) -> tuple[ExerciseItem, ...]:
        """Return all exercises belonging to phaseId in catalog order."""
        return self._catalog.list_phase_exercises(phase_id)

    def list_woodpecker_core_deck(
        self,
        batch: WoodpeckerBatch | None = None,
    ) -> tuple[WoodpeckerExerciseSpec, ...]:
        """Return the ordered 700-puzzle Woodpecker core deck (0 Firestore reads, #70)."""
        return self._catalog.list_woodpecker_core_deck(batch=batch)

    def list_woodpecker_transfer_exercises(
        self,
        module_id: str | None = None,
    ) -> tuple[WoodpeckerExerciseSpec, ...]:
        """Return unseen Phase 5 transfer/checkpoint/conversion items (0 Firestore reads)."""
        return self._catalog.list_woodpecker_transfer_exercises(module_id=module_id)

    def list_phase6_exams(
        self,
        *,
        color_tier: YusupovColorTier | None = None,
        book_number: int | None = None,
    ) -> tuple[ExamExerciseSpec, ...]:
        """Return ordered Phase 6 LESSON_EXAM items by color tier / book (0 Firestore reads)."""
        return self._catalog.list_phase6_exams(
            color_tier=color_tier,
            book_number=book_number,
        )
