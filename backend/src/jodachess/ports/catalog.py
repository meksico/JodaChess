"""Immutable static curriculum catalog port contract (#35, REQ-CURR-001)."""

from __future__ import annotations

from typing import Protocol

from jodachess.domain.curriculum_catalog import (
    AchievementDefinition,
    CurriculumCatalog,
    CurriculumPhase,
    ExerciseItem,
    LessonBlock,
    Module,
)


class CatalogPort(Protocol):
    """Port abstracting read-only access to the versioned curriculum catalog."""

    def get_catalog(self) -> CurriculumCatalog:
        """Return the full immutable indexed CurriculumCatalog."""
        ...

    def list_phases(self) -> tuple[CurriculumPhase, ...]:
        """Return all curriculum phases ordered 1..6."""
        ...

    def get_phase(self, phase_id: str) -> CurriculumPhase | None:
        """Return a single phase specification by phaseId or None."""
        ...

    def list_modules(self, phase_id: str | None = None) -> tuple[Module, ...]:
        """Return all modules, optionally scoped to a single phaseId."""
        ...

    def get_module(self, module_id: str) -> Module | None:
        """Return a single module specification by moduleId or None."""
        ...

    def get_lessons(self, module_id: str) -> tuple[LessonBlock, ...]:
        """Return ordered bilingual lessons for moduleId."""
        ...

    def get_exercises(self, module_id: str) -> tuple[ExerciseItem, ...]:
        """Return exercise pool entries for moduleId."""
        ...

    def get_exercise(self, exercise_id: str) -> ExerciseItem | None:
        """Return a single exercise specification by exerciseId or None."""
        ...

    def list_badges(self) -> tuple[AchievementDefinition, ...]:
        """Return all accredited achievement badge definitions."""
        ...

    def etag(self) -> str:
        """Return the deterministic ETag digest for the loaded catalog."""
        ...
