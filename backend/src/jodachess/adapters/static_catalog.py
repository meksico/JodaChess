"""Static JSON curriculum catalog adapter with per-phase lazy caching (REQ-CURR-001 / #84)."""

from __future__ import annotations

import logging
import threading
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
    load_core_catalog_metadata,
    load_curriculum_catalog_from_dir,
    load_phase_exercises_from_dir,
    load_phase_lessons_from_dir,
)
from jodachess.domain.exceptions import AdapterConfigurationError

DEFAULT_STATIC_CATALOG_DIR: Path = (
    Path(__file__).resolve().parent.parent / "catalog" / "v1"
)

_ALL_PHASE_IDS: tuple[str, ...] = (
    "phase_1",
    "phase_2",
    "phase_3",
    "phase_4",
    "phase_5",
    "phase_6",
)
_PHASE6_TIERS: tuple[YusupovColorTier, ...] = ("Orange", "Blue", "Green")
_EXERCISE_PREFIX_TO_PHASE: tuple[tuple[str, str], ...] = (
    ("ex_mg_", "phase_1"),
    ("ex_st_", "phase_2"),
    ("ex_eg_", "phase_3"),
    ("ex_im_", "phase_4"),
    ("ex_wp_", "phase_5"),
    ("ex_yu_", "phase_6"),
)


def _infer_phase_for_exercise_id(exercise_id: str) -> str | None:
    """Infer owning phaseId from canonical exerciseId prefixes for O(1) lazy lookups."""
    for prefix, phase_id in _EXERCISE_PREFIX_TO_PHASE:
        if exercise_id.startswith(prefix):
            return phase_id
    return None


def _resolve_phase6_tier_for_module(module: Module) -> YusupovColorTier | None:
    """Return canonical Phase 6 color tier when module.sub_tier is Orange/Blue/Green."""
    if module.phase_id == "phase_6" and module.sub_tier in _PHASE6_TIERS:
        return module.sub_tier  # type: ignore[return-value]
    return None


class StaticJsonCatalogAdapter:
    """CatalogPort backed by static JSON bundles with thread-safe per-phase lazy caching.

    Cold start loads only core metadata (`phases.json`, `modules.json`, `badges.json`)
    and hashes raw bundle bytes for deterministic ETag (<40ms, <2 MiB traced heap, 0 DB
    reads). Heavy per-phase lesson and exercise pools (`exercises_p1..p6_*.json`) are
    parsed lazily on first access and cached in memory per phase (and per Orange/Blue/Green
    tier for Phase 6) so Cloud Run steady-state RSS stays well below 512 MiB (#84).
    """

    def __init__(
        self,
        *,
        catalog_dir: Path | None = None,
        catalog: CurriculumCatalog | None = None,
        lazy: bool = True,
    ) -> None:
        """Initialize catalog metadata eagerly and configure per-phase lazy pool caches."""
        logger = logging.getLogger("jodachess")
        self._lock = threading.RLock()
        self._catalog_dir: Path | None = None
        self._full_catalog: CurriculumCatalog | None = None
        self._loaded_lesson_phases: set[str] = set()
        self._loaded_exercise_phases: set[str] = set()
        self._loaded_phase6_tiers: set[YusupovColorTier] = set()
        self._lessons_by_module: dict[str, tuple[LessonBlock, ...]] = {}
        self._exercises_by_module: dict[str, tuple[ExerciseItem, ...]] = {}
        self._exercises_by_id: dict[str, ExerciseItem] = {}
        self._phase_views: dict[tuple[str, str | None], CurriculumCatalog] = {}

        if catalog is not None:
            self._init_from_full_catalog(catalog)
            return

        resolved_dir: Path | None = None
        if catalog_dir is not None:
            resolved_dir = catalog_dir
        elif (DEFAULT_STATIC_CATALOG_DIR / "phases.json").is_file():
            resolved_dir = DEFAULT_STATIC_CATALOG_DIR

        if resolved_dir is None:
            logger.info(
                "Static catalog directory '%s' not yet seeded; loading built-in bootstrap catalog.",
                DEFAULT_STATIC_CATALOG_DIR,
            )
            self._init_from_full_catalog(build_bootstrap_catalog())
            return

        self._catalog_dir = resolved_dir
        if not lazy:
            self._init_from_full_catalog(load_curriculum_catalog_from_dir(resolved_dir))
            return

        self._meta_catalog: CurriculumCatalog = load_core_catalog_metadata(resolved_dir)

    def _init_from_full_catalog(self, catalog: CurriculumCatalog) -> None:
        """Populate adapter caches directly from a pre-built CurriculumCatalog."""
        self._meta_catalog = catalog
        self._full_catalog = catalog
        self._lessons_by_module = dict(catalog.lessons_by_module)
        self._exercises_by_module = dict(catalog.exercises_by_module)
        self._exercises_by_id = dict(catalog.exercises_by_id)
        self._loaded_lesson_phases = {phase.phase_id for phase in catalog.phases}
        self._loaded_exercise_phases = {phase.phase_id for phase in catalog.phases}
        self._loaded_phase6_tiers = set(_PHASE6_TIERS)

    def _ensure_phase_lessons_loaded(self, phase_id: str) -> None:
        """Lazily load and cache only the lesson bundle covering phase_id."""
        with self._lock:
            if phase_id in self._loaded_lesson_phases or self._catalog_dir is None:
                return
            grouped = load_phase_lessons_from_dir(
                self._catalog_dir,
                phase_id,
                self._meta_catalog.modules_by_id,
            )
            self._lessons_by_module.update(grouped)
            if phase_id in {"phase_1", "phase_2"}:
                self._loaded_lesson_phases.update({"phase_1", "phase_2"})
            else:
                self._loaded_lesson_phases.add(phase_id)

    def _ensure_phase_exercises_loaded(
        self,
        phase_id: str,
        *,
        color_tier: YusupovColorTier | None = None,
    ) -> None:
        """Lazily load and cache only the exercise bundle(s) for phase_id / color_tier."""
        with self._lock:
            if self._catalog_dir is None:
                return
            if phase_id == "phase_6" and color_tier is not None:
                if color_tier in self._loaded_phase6_tiers:
                    return
                by_mod, by_id = load_phase_exercises_from_dir(
                    self._catalog_dir,
                    "phase_6",
                    self._meta_catalog.modules_by_id,
                    color_tier=color_tier,
                )
                self._merge_exercise_indexes(by_mod, by_id)
                self._loaded_phase6_tiers.add(color_tier)
                if self._loaded_phase6_tiers.issuperset(_PHASE6_TIERS):
                    self._loaded_exercise_phases.add("phase_6")
                return

            if phase_id in self._loaded_exercise_phases:
                return

            if phase_id == "phase_6":
                for tier in _PHASE6_TIERS:
                    if tier in self._loaded_phase6_tiers:
                        continue
                    by_mod, by_id = load_phase_exercises_from_dir(
                        self._catalog_dir,
                        "phase_6",
                        self._meta_catalog.modules_by_id,
                        color_tier=tier,
                    )
                    self._merge_exercise_indexes(by_mod, by_id)
                    self._loaded_phase6_tiers.add(tier)
                self._loaded_exercise_phases.add("phase_6")
                return

            by_mod, by_id = load_phase_exercises_from_dir(
                self._catalog_dir,
                phase_id,
                self._meta_catalog.modules_by_id,
            )
            self._merge_exercise_indexes(by_mod, by_id)
            self._loaded_exercise_phases.add(phase_id)

    def _merge_exercise_indexes(
        self,
        by_module: dict[str, tuple[ExerciseItem, ...]],
        by_id: dict[str, ExerciseItem],
    ) -> None:
        """Merge newly loaded phase exercise indexes while guarding duplicate IDs."""
        for ex_id, ex in by_id.items():
            existing = self._exercises_by_id.get(ex_id)
            if existing is not None and existing != ex:
                raise AdapterConfigurationError(
                    f"Duplicate exerciseId '{ex_id}' across static catalog bundles."
                )
        self._exercises_by_id.update(by_id)
        self._exercises_by_module.update(by_module)

    def get_metadata_catalog(self) -> CurriculumCatalog:
        """Return lightweight metadata catalog (phases, modules, badges, ETag; 0 exercises)."""
        return self._meta_catalog

    def get_phase_catalog(
        self,
        phase_id: str,
        *,
        color_tier: YusupovColorTier | None = None,
    ) -> CurriculumCatalog:
        """Return a cached CurriculumCatalog view populated strictly for phase_id / color_tier."""
        with self._lock:
            if self._full_catalog is not None:
                return self._full_catalog
            tier_key: YusupovColorTier | None = color_tier if phase_id == "phase_6" else None
            cache_key = (phase_id, tier_key)
            cached_view = self._phase_views.get(cache_key)
            if cached_view is not None:
                return cached_view

            self._ensure_phase_lessons_loaded(phase_id)
            self._ensure_phase_exercises_loaded(phase_id, color_tier=tier_key)

            phase_modules = self._meta_catalog.modules_by_phase.get(phase_id, ())
            scoped_modules = (
                tuple(mod for mod in phase_modules if mod.sub_tier == tier_key)
                if tier_key is not None
                else phase_modules
            )
            lessons_by_mod = {
                mod.module_id: self._lessons_by_module[mod.module_id]
                for mod in phase_modules
                if mod.module_id in self._lessons_by_module
            }
            ordered_lessons = tuple(
                lesson
                for mod in phase_modules
                for lesson in lessons_by_mod.get(mod.module_id, ())
            )
            exercises_by_mod = {
                mod.module_id: self._exercises_by_module[mod.module_id]
                for mod in scoped_modules
                if mod.module_id in self._exercises_by_module
            }
            ordered_exercises = tuple(
                ex
                for mod in scoped_modules
                for ex in exercises_by_mod.get(mod.module_id, ())
            )
            exercises_by_id = {ex.exercise_id: ex for ex in ordered_exercises}

            view = CurriculumCatalog(
                schema_version=self._meta_catalog.schema_version,
                catalog_revision=self._meta_catalog.catalog_revision,
                etag=self._meta_catalog.etag,
                phases=self._meta_catalog.phases,
                modules=self._meta_catalog.modules,
                lessons=ordered_lessons,
                exercises=ordered_exercises,
                badges=self._meta_catalog.badges,
                phases_by_id=self._meta_catalog.phases_by_id,
                modules_by_id=self._meta_catalog.modules_by_id,
                modules_by_phase=self._meta_catalog.modules_by_phase,
                lessons_by_module=lessons_by_mod,
                exercises_by_module=exercises_by_mod,
                exercises_by_id=exercises_by_id,
                badges_by_id=self._meta_catalog.badges_by_id,
                loaded_bundles=self._meta_catalog.loaded_bundles,
            )
            self._phase_views[cache_key] = view
            return view

    def get_catalog(self) -> CurriculumCatalog:
        """Materialize and cache the full CurriculumCatalog reusing already-loaded phases."""
        with self._lock:
            if self._full_catalog is not None:
                return self._full_catalog
            for phase in self._meta_catalog.phases:
                self._ensure_phase_lessons_loaded(phase.phase_id)
                self._ensure_phase_exercises_loaded(phase.phase_id)

            ordered_lessons = tuple(
                lesson
                for mod in self._meta_catalog.modules
                for lesson in self._lessons_by_module.get(mod.module_id, ())
            )
            ordered_exercises = tuple(
                ex
                for mod in self._meta_catalog.modules
                for ex in self._exercises_by_module.get(mod.module_id, ())
            )
            self._full_catalog = CurriculumCatalog(
                schema_version=self._meta_catalog.schema_version,
                catalog_revision=self._meta_catalog.catalog_revision,
                etag=self._meta_catalog.etag,
                phases=self._meta_catalog.phases,
                modules=self._meta_catalog.modules,
                lessons=ordered_lessons,
                exercises=ordered_exercises,
                badges=self._meta_catalog.badges,
                phases_by_id=self._meta_catalog.phases_by_id,
                modules_by_id=self._meta_catalog.modules_by_id,
                modules_by_phase=self._meta_catalog.modules_by_phase,
                lessons_by_module=dict(self._lessons_by_module),
                exercises_by_module=dict(self._exercises_by_module),
                exercises_by_id=dict(self._exercises_by_id),
                badges_by_id=self._meta_catalog.badges_by_id,
                loaded_bundles=self._meta_catalog.loaded_bundles,
            )
            return self._full_catalog

    def cached_lesson_phases(self) -> tuple[str, ...]:
        """Return ordered phaseIds whose lesson bundles are currently cached in RAM."""
        with self._lock:
            return tuple(pid for pid in _ALL_PHASE_IDS if pid in self._loaded_lesson_phases)

    def cached_exercise_phases(self) -> tuple[str, ...]:
        """Return ordered phaseIds whose full exercise pools are currently cached in RAM."""
        with self._lock:
            return tuple(pid for pid in _ALL_PHASE_IDS if pid in self._loaded_exercise_phases)

    def cached_phase6_tiers(self) -> tuple[YusupovColorTier, ...]:
        """Return ordered Phase 6 color tiers currently cached in RAM."""
        with self._lock:
            return tuple(tier for tier in _PHASE6_TIERS if tier in self._loaded_phase6_tiers)

    def clear_phase_caches(self) -> None:
        """Evict lazily loaded lesson/exercise pools while retaining core metadata."""
        with self._lock:
            if self._catalog_dir is None:
                return
            self._full_catalog = None
            self._loaded_lesson_phases.clear()
            self._loaded_exercise_phases.clear()
            self._loaded_phase6_tiers.clear()
            self._lessons_by_module.clear()
            self._exercises_by_module.clear()
            self._exercises_by_id.clear()
            self._phase_views.clear()

    def list_phases(self) -> tuple[CurriculumPhase, ...]:
        """Return all curriculum phases ordered 1..6."""
        return self._meta_catalog.phases

    def get_phase(self, phase_id: str) -> CurriculumPhase | None:
        """Return a single phase specification by phaseId or None."""
        return self._meta_catalog.phases_by_id.get(phase_id)

    def list_modules(self, phase_id: str | None = None) -> tuple[Module, ...]:
        """Return all modules, optionally scoped to a single phaseId."""
        if phase_id is None:
            return self._meta_catalog.modules
        return self._meta_catalog.modules_by_phase.get(phase_id, ())

    def get_module(self, module_id: str) -> Module | None:
        """Return a single module specification by moduleId or None."""
        return self._meta_catalog.modules_by_id.get(module_id)

    def get_lessons(self, module_id: str) -> tuple[LessonBlock, ...]:
        """Return ordered bilingual lessons for moduleId (loads only owning phase)."""
        mod = self._meta_catalog.modules_by_id.get(module_id)
        if mod is None:
            return ()
        self._ensure_phase_lessons_loaded(mod.phase_id)
        return self._lessons_by_module.get(module_id, ())

    def get_exercises(self, module_id: str) -> tuple[ExerciseItem, ...]:
        """Return exercise pool entries for moduleId (loads only owning phase/tier)."""
        mod = self._meta_catalog.modules_by_id.get(module_id)
        if mod is None:
            return ()
        tier = _resolve_phase6_tier_for_module(mod)
        self._ensure_phase_exercises_loaded(mod.phase_id, color_tier=tier)
        return self._exercises_by_module.get(module_id, ())

    def get_exercise(self, exercise_id: str) -> ExerciseItem | None:
        """Return a single exercise specification by exerciseId using lazy phase lookup."""
        with self._lock:
            cached = self._exercises_by_id.get(exercise_id)
            if cached is not None:
                return cached
            inferred_phase = _infer_phase_for_exercise_id(exercise_id)
            if inferred_phase is not None:
                self._ensure_phase_exercises_loaded(inferred_phase)
                cached = self._exercises_by_id.get(exercise_id)
                if cached is not None:
                    return cached
            for phase in self._meta_catalog.phases:
                if phase.phase_id in self._loaded_exercise_phases:
                    continue
                self._ensure_phase_exercises_loaded(phase.phase_id)
                cached = self._exercises_by_id.get(exercise_id)
                if cached is not None:
                    return cached
            return None

    def list_badges(self) -> tuple[AchievementDefinition, ...]:
        """Return all accredited achievement badge definitions."""
        return self._meta_catalog.badges

    def etag(self) -> str:
        """Return the deterministic ETag digest for the catalog without loading pools."""
        return self._meta_catalog.etag

    def loaded_bundles(self) -> tuple[str, ...]:
        """Return the ordered list of static JSON bundle filenames discovered at startup."""
        return self._meta_catalog.loaded_bundles

    def get_module_exercise_modes(self, module_id: str) -> tuple[ExerciseMode, ...]:
        """Return ordered unique exercise modes present for moduleId (hybrid-aware)."""
        exercises = self.get_exercises(module_id)
        seen: list[ExerciseMode] = []
        for ex in exercises:
            if ex.mode not in seen:
                seen.append(ex.mode)
        if not seen:
            mod = self._meta_catalog.modules_by_id.get(module_id)
            if mod is not None:
                return (mod.primary_mode, *mod.secondary_modes)
        return tuple(seen)

    def is_hybrid_module(self, module_id: str) -> bool:
        """Return True when moduleId spans multiple distinct exercise modes."""
        return len(self.get_module_exercise_modes(module_id)) > 1

    def list_phase_lessons(self, phase_id: str) -> tuple[LessonBlock, ...]:
        """Return all ordered bilingual lessons belonging to phaseId."""
        self._ensure_phase_lessons_loaded(phase_id)
        return tuple(
            lesson
            for mod in self._meta_catalog.modules_by_phase.get(phase_id, ())
            for lesson in self._lessons_by_module.get(mod.module_id, ())
        )

    def list_phase_exercises(self, phase_id: str) -> tuple[ExerciseItem, ...]:
        """Return all exercises belonging to phaseId in catalog order."""
        self._ensure_phase_exercises_loaded(phase_id)
        return tuple(
            ex
            for mod in self._meta_catalog.modules_by_phase.get(phase_id, ())
            for ex in self._exercises_by_module.get(mod.module_id, ())
        )

    def list_woodpecker_core_deck(
        self,
        batch: WoodpeckerBatch | None = None,
    ) -> tuple[WoodpeckerExerciseSpec, ...]:
        """Return the ordered 700-puzzle Woodpecker core deck (loads only Phase 5, #70)."""
        phase5_catalog = self.get_phase_catalog("phase_5")
        return phase5_catalog.list_woodpecker_core_deck(batch=batch)

    def list_woodpecker_transfer_exercises(
        self,
        module_id: str | None = None,
    ) -> tuple[WoodpeckerExerciseSpec, ...]:
        """Return unseen Phase 5 transfer/checkpoint/conversion items (loads only Phase 5)."""
        phase5_catalog = self.get_phase_catalog("phase_5")
        return phase5_catalog.list_woodpecker_transfer_exercises(module_id=module_id)

    def list_phase6_exams(
        self,
        *,
        color_tier: YusupovColorTier | None = None,
        book_number: int | None = None,
    ) -> tuple[ExamExerciseSpec, ...]:
        """Return ordered Phase 6 LESSON_EXAM items (loads only requested color tier)."""
        phase6_catalog = self.get_phase_catalog("phase_6", color_tier=color_tier)
        return phase6_catalog.list_phase6_exams(
            color_tier=color_tier,
            book_number=book_number,
        )
