"""Deterministic curriculum scoring, progression gates, and Mistake Vault rules (#35)."""

from __future__ import annotations

from collections.abc import Mapping, Sequence, Set as AbstractSet
from dataclasses import dataclass
from datetime import datetime, timedelta, timezone

from jodachess.domain.catalog_schemas import (
    Phase2ExerciseSpec,
    ReleaseTag,
    StarRubric,
)
from jodachess.domain.curriculum_catalog import (
    WOODPECKER_BOTTLENECK_MODULE_IDS,
    WOODPECKER_FULL_DECK_MODULE_IDS,
    CurriculumCatalog,
    CurriculumPhase,
    CurriculumPhasesResponse,
    CurriculumPhaseSummary,
    ExerciseItem,
    Module,
    ModuleWithProgress,
)
from jodachess.domain.exceptions import (
    ForbiddenError,
    InvalidQueryError,
    NotFoundError,
)
from jodachess.domain.models import (
    CurriculumExerciseAttempt,
    CurriculumSessionCreateRequest,
    CurriculumSessionResponse,
    ModuleProgressStatus,
    UserAchievementRecord,
    UserExerciseState,
    UserModuleProgress,
)

DEFAULT_SLOW_SOLVE_MS: int = 45_000
SLOW_TIME_LIMIT_RATIO: float = 0.85
MISTAKE_VAULT_GRADUATION_STREAK: int = 2
MISTAKE_VAULT_REVIEW_HOURS_MISS: int = 24
MISTAKE_VAULT_REVIEW_HOURS_SLOW: int = 48
MISTAKE_VAULT_REVIEW_HOURS_RECOVERY: int = 72
PHASE_4_DUAL_GATE_BADGE_ID: str = "ACH-PH-04"
PHASE_4_DUAL_GATE_MOVE12_REQUIRED: float = 10.0
PHASE_5_SINGLE_DAY_GATE_MODULE_ID: str = "wp_5_3_6"
PHASE_5_TRANSFER_BOSS_MODULE_ID: str = "wp_5_4_6"
SUPPORTED_RELEASE_TAGS: tuple[ReleaseTag, ...] = ("v0.2.0", "v0.3.0", "v0.4.0")
ACTIVE_PLAYABLE_RELEASES: frozenset[ReleaseTag] = frozenset({"v0.2.0", "v0.3.0"})


def is_phase_5_single_day_verified(
    progress_by_module: Mapping[str, UserModuleProgress],
    *,
    woodpecker_single_day_verified: bool = False,
) -> bool:
    """Return True when Cycle 6/7 >=85% is verified via woodpecker_cycles or WP-5.3.6 (#73)."""
    if woodpecker_single_day_verified:
        return True
    single_day_prog = progress_by_module.get(PHASE_5_SINGLE_DAY_GATE_MODULE_ID)
    return single_day_prog is not None and single_day_prog.status == "mastered"


def is_release_playable(
    release: ReleaseTag,
    active_releases: AbstractSet[ReleaseTag] = ACTIVE_PLAYABLE_RELEASES,
) -> bool:
    """Return True when a phase, module, or badge release tag is active (#50)."""
    return release in active_releases


def ordered_active_releases(
    active_releases: AbstractSet[ReleaseTag] = ACTIVE_PLAYABLE_RELEASES,
) -> list[ReleaseTag]:
    """Return active release tags in canonical semantic release order."""
    return [tag for tag in SUPPORTED_RELEASE_TAGS if tag in active_releases]


@dataclass(frozen=True)
class SessionScoreMetrics:
    """Deterministic score, star count, accuracy, and remedial hints for a session."""

    score_100: int
    stars: int
    accuracy_pct: float
    total_hints_used: int
    remedial_module_ids: tuple[str, ...]


@dataclass(frozen=True)
class GateDecision:
    """Evaluated exit-gate outcome and resulting UserModuleProgress transitions."""

    passed_gate: bool
    session_cleared: bool
    next_status: ModuleProgressStatus
    next_streak: int
    best_streak: int
    cooldown_until: str | None
    gate_reason: str


@dataclass(frozen=True)
class SessionEvaluationPlan:
    """Computed writes and response payload for POST /api/curriculum/sessions."""

    response: CurriculumSessionResponse
    progress_writes: tuple[UserModuleProgress, ...]
    exercise_writes: tuple[UserExerciseState, ...]
    metrics: SessionScoreMetrics | None = None
    decision: GateDecision | None = None


def _parse_iso_utc(ts: str) -> datetime:
    """Parse a UTC ISO-8601 timestamp string into an aware UTC datetime."""
    cleaned = ts.strip()
    if cleaned.endswith("Z"):
        cleaned = f"{cleaned[:-1]}+00:00"
    dt = datetime.fromisoformat(cleaned)
    if dt.tzinfo is None:
        return dt.replace(tzinfo=timezone.utc)
    return dt.astimezone(timezone.utc)


def _format_iso_utc(dt: datetime) -> str:
    """Format a UTC datetime in canonical ISO-8601 Z notation."""
    utc_dt = dt.astimezone(timezone.utc)
    if utc_dt.microsecond > 0:
        return utc_dt.strftime("%Y-%m-%dT%H:%M:%S.%fZ")
    return utc_dt.strftime("%Y-%m-%dT%H:%M:%SZ")


def _add_hours_iso(base_iso: str, hours: int) -> str:
    """Return a UTC ISO-8601 timestamp offset by a positive number of hours."""
    return _format_iso_utc(_parse_iso_utc(base_iso) + timedelta(hours=hours))


def _add_days_iso(base_iso: str, days: int) -> str:
    """Return a UTC ISO-8601 timestamp offset by a positive number of days."""
    return _format_iso_utc(_parse_iso_utc(base_iso) + timedelta(days=days))


def compute_stars(score_100: int, rubric: StarRubric) -> int:
    """Map a 0..100 score onto 0..3 stars using the module's StarRubric (REQ-CURR-003)."""
    if score_100 >= rubric.three_star_min:
        return 3
    if score_100 >= rubric.two_star_min:
        return 2
    if score_100 >= rubric.one_star_min:
        return 1
    return 0


def _score_single_attempt(attempt: CurriculumExerciseAttempt) -> int:
    """Compute a 0..100 score for one exercise attempt under the default rubric."""
    if not attempt.solved or attempt.timed_out:
        return 0
    raw = 100
    raw -= 15 * attempt.mistakes_count
    raw -= 10 * attempt.hints_used
    if attempt.blundered:
        raw -= 10
    if (
        attempt.par_moves is not None
        and attempt.moves_played is not None
        and attempt.moves_played > attempt.par_moves
    ):
        raw -= min(25, 5 * (attempt.moves_played - attempt.par_moves))
    return max(35, min(100, raw))


def compute_session_metrics(
    module: Module,
    request: CurriculumSessionCreateRequest,
    catalog: CurriculumCatalog,
) -> SessionScoreMetrics:
    """Compute deterministic 100-pt score, 0..3 stars, accuracy, and remedial links."""
    attempts = request.attempts
    total = len(attempts)
    solved_count = sum(1 for item in attempts if item.solved and not item.timed_out)
    accuracy_pct = round((100.0 * solved_count) / total, 2)

    attempt_hints = sum(item.hints_used for item in attempts)
    total_hints = max(request.hints_used or 0, attempt_hints)

    has_explicit_points = all(item.points_earned is not None for item in attempts)
    if has_explicit_points:
        earned_sum = 0
        max_sum = 0
        for item in attempts:
            earned = item.points_earned or 0
            item_max = item.max_points
            if item_max is None:
                catalog_ex = catalog.exercises_by_id.get(item.exercise_id)
                if isinstance(catalog_ex, Phase2ExerciseSpec):
                    item_max = catalog_ex.solution_tree.max_points
                else:
                    item_max = 10
            earned_sum += min(earned, item_max)
            max_sum += item_max
        score_100 = (
            max(0, min(100, int(round((100.0 * earned_sum) / max_sum))))
            if max_sum > 0
            else 0
        )
    else:
        item_scores = [_score_single_attempt(item) for item in attempts]
        score_100 = max(0, min(100, int(round(sum(item_scores) / total))))

    stars = compute_stars(score_100, module.exit_gate.star_rubric)

    remedial_ids: list[str] = []
    seen_remedial: set[str] = set()
    for item in attempts:
        if item.solved and not item.timed_out and item.mistakes_count == 0:
            continue
        catalog_ex = catalog.exercises_by_id.get(item.exercise_id)
        if isinstance(catalog_ex, Phase2ExerciseSpec):
            rem = catalog_ex.solution_tree.remedial_module_id
            if rem is not None and rem not in seen_remedial:
                seen_remedial.add(rem)
                remedial_ids.append(rem)

    return SessionScoreMetrics(
        score_100=score_100,
        stars=stars,
        accuracy_pct=accuracy_pct,
        total_hints_used=total_hints,
        remedial_module_ids=tuple(remedial_ids),
    )


def evaluate_exit_gate(
    module: Module,
    metrics: SessionScoreMetrics,
    previous: UserModuleProgress | None,
    duration_sec: int,
    now_iso: str,
    attempts: Sequence[CurriculumExerciseAttempt] | None = None,
) -> GateDecision:
    """Evaluate a module's exit gate and compute streak, status, and cooldown transitions."""
    gate = module.exit_gate
    rubric = gate.star_rubric
    prev_streak = previous.current_streak if previous is not None else 0
    prev_best_streak = previous.best_streak if previous is not None else 0
    already_mastered = previous is not None and previous.status == "mastered"

    max_hints = gate.max_hints_allowed
    if module.is_diagnostic_mix and max_hints is None:
        max_hints = 0

    if max_hints is not None and metrics.total_hints_used > max_hints:
        next_status: ModuleProgressStatus = "mastered" if already_mastered else "in_progress"
        return GateDecision(
            passed_gate=False,
            session_cleared=False,
            next_status=next_status,
            next_streak=0,
            best_streak=prev_best_streak,
            cooldown_until=None,
            gate_reason=(
                f"Exceeded hint limit ({metrics.total_hints_used} used, max {max_hints})."
            ),
        )

    if gate.time_limit_sec is not None and duration_sec > gate.time_limit_sec:
        next_status = "mastered" if already_mastered else "in_progress"
        return GateDecision(
            passed_gate=False,
            session_cleared=False,
            next_status=next_status,
            next_streak=0,
            best_streak=prev_best_streak,
            cooldown_until=None,
            gate_reason=(
                f"Exceeded time limit ({duration_sec}s > {gate.time_limit_sec}s)."
            ),
        )

    min_score = (
        gate.min_score_100
        if gate.min_score_100 is not None
        else rubric.one_star_min
    )
    session_cleared = True
    reason = "Exit gate mastered."

    if (
        gate.rule_type == "consecutive_clears"
        and attempts is not None
        and len(attempts) > 1
    ):
        # Multi-round streak gates (e.g., EG-3.3.6 6-round Lucena & Philidor trial, #59):
        # Track consecutive solved rounds in order and reset to 0 on any failed round.
        required_clears = gate.consecutive_clears if gate.consecutive_clears is not None else 1
        running_streak = prev_streak
        peak_streak = prev_best_streak
        for item in attempts:
            if item.solved and not item.timed_out:
                running_streak += 1
                peak_streak = max(peak_streak, running_streak)
            else:
                running_streak = 0

        score_ok = metrics.score_100 >= min_score
        acc_ok = (
            gate.min_accuracy_pct is None
            or metrics.accuracy_pct >= gate.min_accuracy_pct
        )
        if running_streak >= required_clears and score_ok and acc_ok:
            return GateDecision(
                passed_gate=True,
                session_cleared=True,
                next_status="mastered",
                next_streak=running_streak,
                best_streak=peak_streak,
                cooldown_until=None,
                gate_reason=(
                    f"Cleared {running_streak}/{required_clears} consecutive rounds."
                ),
            )
        next_status = "mastered" if already_mastered else "in_progress"
        if running_streak == 0:
            return GateDecision(
                passed_gate=False,
                session_cleared=False,
                next_status=next_status,
                next_streak=0,
                best_streak=peak_streak,
                cooldown_until=None,
                gate_reason=(
                    f"Streak reset after failed round (best {peak_streak}/{required_clears})."
                ),
            )
        if not score_ok:
            return GateDecision(
                passed_gate=False,
                session_cleared=False,
                next_status=next_status,
                next_streak=0,
                best_streak=peak_streak,
                cooldown_until=None,
                gate_reason=(
                    f"Score {metrics.score_100} below clear threshold ({min_score})."
                ),
            )
        if not acc_ok and gate.min_accuracy_pct is not None:
            return GateDecision(
                passed_gate=False,
                session_cleared=False,
                next_status=next_status,
                next_streak=0,
                best_streak=peak_streak,
                cooldown_until=None,
                gate_reason=(
                    f"Accuracy {metrics.accuracy_pct:.1f}% below required "
                    f"{gate.min_accuracy_pct:.1f}%."
                ),
            )
        return GateDecision(
            passed_gate=False,
            session_cleared=True,
            next_status=next_status,
            next_streak=running_streak,
            best_streak=peak_streak,
            cooldown_until=None,
            gate_reason=(
                f"Clear streak {running_streak}/{required_clears} toward mastery gate."
            ),
        )

    if gate.rule_type == "none":
        session_cleared = metrics.score_100 >= rubric.one_star_min
        if not session_cleared:
            reason = (
                f"Score {metrics.score_100} below 1-star threshold ({rubric.one_star_min})."
            )
    elif gate.rule_type == "min_score":
        session_cleared = metrics.score_100 >= min_score
        if not session_cleared:
            reason = f"Score {metrics.score_100} below required minimum ({min_score})."
    elif gate.rule_type == "consecutive_clears":
        score_ok = metrics.score_100 >= min_score
        acc_ok = (
            gate.min_accuracy_pct is None
            or metrics.accuracy_pct >= gate.min_accuracy_pct
        )
        session_cleared = score_ok and acc_ok
        if not score_ok:
            reason = f"Score {metrics.score_100} below clear threshold ({min_score})."
        elif not acc_ok:
            reason = (
                f"Accuracy {metrics.accuracy_pct:.1f}% below required "
                f"{gate.min_accuracy_pct:.1f}%."
            )
    elif gate.rule_type == "diagnostic_accuracy":
        min_acc = gate.min_accuracy_pct if gate.min_accuracy_pct is not None else 80.0
        score_ok = gate.min_score_100 is None or metrics.score_100 >= gate.min_score_100
        acc_ok = metrics.accuracy_pct >= min_acc
        session_cleared = score_ok and acc_ok
        if not acc_ok:
            reason = (
                f"Diagnostic accuracy {metrics.accuracy_pct:.1f}% below {min_acc:.1f}%."
            )
        elif not score_ok:
            reason = f"Score {metrics.score_100} below minimum ({gate.min_score_100})."
    elif gate.rule_type == "exam_points":
        target_score = gate.min_score_100 if gate.min_score_100 is not None else 70
        session_cleared = metrics.score_100 >= target_score
        if not session_cleared:
            cooldown_days = gate.cooldown_days_on_partial
            if (
                not already_mastered
                and cooldown_days is not None
                and cooldown_days > 0
                and metrics.score_100 >= 50
            ):
                return GateDecision(
                    passed_gate=False,
                    session_cleared=False,
                    next_status="cooldown",
                    next_streak=0,
                    best_streak=prev_best_streak,
                    cooldown_until=_add_days_iso(now_iso, cooldown_days),
                    gate_reason=(
                        f"Partial exam score ({metrics.score_100}); "
                        f"{cooldown_days}-day cooldown applied."
                    ),
                )
            reason = f"Exam score {metrics.score_100} below passing threshold ({target_score})."
    elif gate.rule_type == "woodpecker_sprint":
        min_acc = gate.min_accuracy_pct if gate.min_accuracy_pct is not None else 85.0
        session_cleared = metrics.accuracy_pct >= min_acc
        if not session_cleared:
            reason = (
                f"Sprint accuracy {metrics.accuracy_pct:.1f}% below {min_acc:.1f}%."
            )

    if not session_cleared:
        next_status = "mastered" if already_mastered else "in_progress"
        return GateDecision(
            passed_gate=False,
            session_cleared=False,
            next_status=next_status,
            next_streak=0,
            best_streak=prev_best_streak,
            cooldown_until=None,
            gate_reason=reason,
        )

    next_streak = prev_streak + 1
    best_streak = max(prev_best_streak, next_streak)
    required_clears = (
        gate.consecutive_clears
        if gate.rule_type == "consecutive_clears" and gate.consecutive_clears is not None
        else 1
    )
    if next_streak >= required_clears:
        return GateDecision(
            passed_gate=True,
            session_cleared=True,
            next_status="mastered",
            next_streak=next_streak,
            best_streak=best_streak,
            cooldown_until=None,
            gate_reason=(
                f"Cleared {next_streak}/{required_clears} consecutive runs."
                if required_clears > 1
                else "Exit gate mastered."
            ),
        )

    next_status = "mastered" if already_mastered else "in_progress"
    return GateDecision(
        passed_gate=False,
        session_cleared=True,
        next_status=next_status,
        next_streak=next_streak,
        best_streak=best_streak,
        cooldown_until=None,
        gate_reason=f"Clear streak {next_streak}/{required_clears} toward mastery gate.",
    )


def is_phase_unlocked(
    phase: CurriculumPhase,
    catalog: CurriculumCatalog,
    progress_by_module: Mapping[str, UserModuleProgress],
    *,
    achievements_by_id: Mapping[str, UserAchievementRecord] | None = None,
    woodpecker_single_day_verified: bool = False,
) -> bool:
    """Return True when a phase is unlocked under its unlockGate (0 writes)."""
    if phase.order == 1 or phase.unlock_gate.rule_type == "none":
        return True
    req_mod_id = phase.unlock_gate.required_module_id
    if req_mod_id is not None:
        req_progress = progress_by_module.get(req_mod_id)
        if req_progress is None or req_progress.status != "mastered":
            return False
        # Phase 5 dual gate (#65, REQ-IMB-003, REQ-GAM-003):
        # Requires BOTH IM-4.4.6 (>=80% mastered) AND 10 Move-12 Rapid audits (ACH-PH-04).
        if phase.phase_id == "phase_5" and achievements_by_id is not None:
            ph04 = achievements_by_id.get(PHASE_4_DUAL_GATE_BADGE_ID)
            if ph04 is None:
                return False
            return ph04.unlocked or ph04.progress_value >= PHASE_4_DUAL_GATE_MOVE12_REQUIRED
        # Phase 6 graduation gate (#73, REQ-WP-004, REQ-GAM-003):
        # Requires BOTH WP-5.4.6 (26/30 unseen boss) AND verified Cycle 6/7 >=85%.
        if phase.phase_id == "phase_6":
            return is_phase_5_single_day_verified(
                progress_by_module,
                woodpecker_single_day_verified=woodpecker_single_day_verified,
            )
        return True

    prev_phase = next(
        (item for item in catalog.phases if item.order == phase.order - 1),
        None,
    )
    if prev_phase is None:
        return True
    prev_modules = catalog.modules_by_phase.get(prev_phase.phase_id, ())
    if not prev_modules:
        return False
    last_prev_mod = prev_modules[-1]
    last_progress = progress_by_module.get(last_prev_mod.module_id)
    return last_progress is not None and last_progress.status == "mastered"


def resolve_effective_module_progress(
    uid: str,
    module: Module,
    catalog: CurriculumCatalog,
    progress_by_module: Mapping[str, UserModuleProgress],
    *,
    achievements_by_id: Mapping[str, UserAchievementRecord] | None = None,
    woodpecker_single_day_verified: bool = False,
) -> UserModuleProgress:
    """Synthesize effective module status (locked/unlocked/etc.) without DB writes."""
    stored = progress_by_module.get(module.module_id)
    if stored is not None and stored.status != "locked":
        return stored

    phase = catalog.phases_by_id[module.phase_id]
    phase_unlocked = is_phase_unlocked(
        phase,
        catalog,
        progress_by_module,
        achievements_by_id=achievements_by_id,
        woodpecker_single_day_verified=woodpecker_single_day_verified,
    )
    effective_status: ModuleProgressStatus = "locked"
    if phase_unlocked:
        phase_modules = catalog.modules_by_phase.get(phase.phase_id, ())
        if phase_modules and phase_modules[0].module_id == module.module_id:
            effective_status = "unlocked"
        else:
            for idx, candidate in enumerate(phase_modules):
                if candidate.module_id == module.module_id and idx > 0:
                    prev_mod = phase_modules[idx - 1]
                    prev_progress = progress_by_module.get(prev_mod.module_id)
                    if prev_progress is not None and prev_progress.status == "mastered":
                        effective_status = "unlocked"
                    break

    # REQ-WP-004 (#73): WP-5.4.6 Unseen Transfer Boss requires verified Cycle 6/7 >=85%.
    if (
        module.module_id == PHASE_5_TRANSFER_BOSS_MODULE_ID
        and effective_status == "unlocked"
        and not is_phase_5_single_day_verified(
            progress_by_module,
            woodpecker_single_day_verified=woodpecker_single_day_verified,
        )
    ):
        effective_status = "locked"

    if stored is not None:
        if effective_status != stored.status:
            return stored.model_copy(update={"status": effective_status})
        return stored

    return UserModuleProgress(
        uid=uid,
        module_id=module.module_id,
        phase_id=module.phase_id,
        status=effective_status,
    )


def build_curriculum_phases_response(
    uid: str,
    catalog: CurriculumCatalog,
    stored_progress: Sequence[UserModuleProgress],
    *,
    phase_id_filter: str | None = None,
    active_releases: AbstractSet[ReleaseTag] = ACTIVE_PLAYABLE_RELEASES,
    stored_achievements: Sequence[UserAchievementRecord] | None = None,
    woodpecker_single_day_verified: bool = False,
) -> CurriculumPhasesResponse:
    """Combine immutable static phases/modules with user progress (0 catalog reads)."""
    if phase_id_filter is not None and phase_id_filter not in catalog.phases_by_id:
        raise NotFoundError(f"Curriculum phase '{phase_id_filter}' was not found.")

    progress_by_module = {item.module_id: item for item in stored_progress}
    achievements_by_id = (
        {item.badge_id: item for item in stored_achievements}
        if stored_achievements is not None
        else None
    )
    summaries: list[CurriculumPhaseSummary] = []

    for phase in catalog.phases:
        if phase_id_filter is not None and phase.phase_id != phase_id_filter:
            continue
        phase_unlocked = is_phase_unlocked(
            phase,
            catalog,
            progress_by_module,
            achievements_by_id=achievements_by_id,
            woodpecker_single_day_verified=woodpecker_single_day_verified,
        )
        phase_modules = catalog.modules_by_phase.get(phase.phase_id, ())
        module_entries: list[ModuleWithProgress] = []
        playable_count = 0
        mastered_count = 0
        earned_stars = 0

        for mod in phase_modules:
            effective = resolve_effective_module_progress(
                uid,
                mod,
                catalog,
                progress_by_module,
                achievements_by_id=achievements_by_id,
                woodpecker_single_day_verified=woodpecker_single_day_verified,
            )
            if is_release_playable(mod.playable_in_release, active_releases):
                playable_count += 1
            if effective.status == "mastered":
                mastered_count += 1
            earned_stars += effective.stars
            module_entries.append(ModuleWithProgress(module=mod, progress=effective))

        summaries.append(
            CurriculumPhaseSummary(
                phase=phase,
                unlocked=phase_unlocked,
                total_modules=len(phase_modules),
                playable_modules=playable_count,
                mastered_modules=mastered_count,
                earned_stars=earned_stars,
                max_stars=playable_count * 3,
                modules=module_entries,
            )
        )

    return CurriculumPhasesResponse(
        schema_version=catalog.schema_version,
        catalog_revision=catalog.catalog_revision,
        etag=catalog.etag,
        active_releases=ordered_active_releases(active_releases),
        phases=summaries,
    )


def draw_module_exercises(
    module: Module,
    catalog: CurriculumCatalog,
    vault_states: Sequence[UserExerciseState],
    *,
    draw_count: int | None = None,
    priority_exercise_ids: Sequence[str] = (),
) -> tuple[list[ExerciseItem], list[str]]:
    """Draw a module's session exercise list, prioritizing live bottleneck & Mistake Vault items."""
    pool: tuple[ExerciseItem, ...] = catalog.exercises_by_module.get(module.module_id, ())
    if not pool and module.module_id in WOODPECKER_FULL_DECK_MODULE_IDS:
        pool = catalog.list_woodpecker_core_deck()
    elif not pool and module.module_id in WOODPECKER_BOTTLENECK_MODULE_IDS:
        # Default fallback order prioritizes higher-difficulty core deck items (Batch C -> B -> A)
        core_deck = catalog.list_woodpecker_core_deck()
        pool = tuple(
            sorted(core_deck, key=lambda ex: (-ex.rating_band, ex.deck_index or 0))
        )
    if not pool:
        return [], []
    target_count = min(
        draw_count if draw_count is not None else module.session_draw_count,
        len(pool),
    )

    pool_by_id = {ex.exercise_id: ex for ex in pool}
    selected: list[ExerciseItem] = []
    seen: set[str] = set()
    vault_selected_ids: list[str] = []

    for ex_id in priority_exercise_ids:
        if len(selected) >= target_count:
            break
        ex = pool_by_id.get(ex_id)
        if ex is not None and ex.exercise_id not in seen:
            selected.append(ex)
            seen.add(ex.exercise_id)

    for state in vault_states:
        if len(selected) >= target_count:
            break
        if not state.in_mistake_vault or state.module_id != module.module_id:
            continue
        ex = pool_by_id.get(state.exercise_id)
        if ex is not None and ex.exercise_id not in seen:
            selected.append(ex)
            seen.add(ex.exercise_id)
            vault_selected_ids.append(ex.exercise_id)

    for ex in pool:
        if len(selected) >= target_count:
            break
        if ex.exercise_id not in seen:
            selected.append(ex)
            seen.add(ex.exercise_id)

    return selected, vault_selected_ids


def is_slow_attempt(
    attempt: CurriculumExerciseAttempt,
    exercise: ExerciseItem | None,
) -> bool:
    """Determine whether an exercise solve exceeded its slow-solve threshold."""
    if attempt.timed_out:
        return True
    if (
        isinstance(exercise, Phase2ExerciseSpec)
        and exercise.time_limit_sec is not None
    ):
        threshold_ms = int(exercise.time_limit_sec * 1000 * SLOW_TIME_LIMIT_RATIO)
        return attempt.solve_time_ms >= threshold_ms
    return attempt.solve_time_ms >= DEFAULT_SLOW_SOLVE_MS


def find_vault_lookup_candidates(
    attempts: Sequence[CurriculumExerciseAttempt],
    catalog: CurriculumCatalog,
    loaded_exercise_ids: set[str],
) -> list[str]:
    """Identify missed/slow/flagged exerciseIds not yet loaded from active Mistake Vault."""
    candidates: list[str] = []
    seen: set[str] = set(loaded_exercise_ids)
    for attempt in attempts:
        if attempt.exercise_id in seen:
            continue
        exercise = catalog.exercises_by_id.get(attempt.exercise_id)
        missed = (
            (not attempt.solved)
            or attempt.mistakes_count > 0
            or attempt.blundered
            or attempt.timed_out
        )
        if missed or is_slow_attempt(attempt, exercise) or attempt.flagged_for_vault:
            seen.add(attempt.exercise_id)
            candidates.append(attempt.exercise_id)
    return candidates


def evaluate_exercise_vault_updates(
    uid: str,
    module_id: str,
    attempts: Sequence[CurriculumExerciseAttempt],
    catalog: CurriculumCatalog,
    existing_vault_by_id: Mapping[str, UserExerciseState],
    now_iso: str,
) -> list[UserExerciseState]:
    """Compute Mistake Vault writes ONLY for missed, slow, flagged, or in-vault items."""
    working_states: dict[str, UserExerciseState] = dict(existing_vault_by_id)
    updated_order: list[str] = []
    seen_updated: set[str] = set()

    for attempt in attempts:
        exercise = catalog.exercises_by_id.get(attempt.exercise_id)
        prev = working_states.get(attempt.exercise_id)
        already_in_vault = prev is not None and prev.in_mistake_vault
        missed = (
            (not attempt.solved)
            or attempt.mistakes_count > 0
            or attempt.blundered
            or attempt.timed_out
        )
        slow = is_slow_attempt(attempt, exercise)
        flagged = attempt.flagged_for_vault

        # Cost-saving write gate (#35 / REQ-CURR-003 / REQ-NFR-001):
        # Clean fast solves not currently in Mistake Vault incur ZERO Firestore writes.
        if not missed and not slow and not flagged and not already_in_vault:
            continue

        prev_attempts = prev.attempts_count if prev is not None else 0
        prev_solved = prev.solved_count if prev is not None else 0
        prev_blunders = prev.blunder_count if prev is not None else 0
        prev_avg_ms = prev.avg_solve_time_ms if prev is not None else 0
        prev_streak = prev.streak_count if prev is not None else 0

        new_attempts = prev_attempts + 1
        solved_cleanly = attempt.solved and not attempt.timed_out
        new_solved = prev_solved + (1 if solved_cleanly else 0)
        new_blunders = prev_blunders + (
            1 if (not attempt.solved or attempt.blundered) else 0
        )
        new_avg_ms = (
            attempt.solve_time_ms
            if prev_attempts == 0
            else int(round(((prev_avg_ms * prev_attempts) + attempt.solve_time_ms) / new_attempts))
        )

        if missed:
            new_streak = 0
            in_vault = True
            next_review_at: str | None = _add_hours_iso(
                now_iso,
                MISTAKE_VAULT_REVIEW_HOURS_MISS,
            )
        elif slow or flagged:
            new_streak = 0 if flagged else (prev_streak + 1 if solved_cleanly else 0)
            in_vault = True
            next_review_at = _add_hours_iso(
                now_iso,
                MISTAKE_VAULT_REVIEW_HOURS_SLOW,
            )
        else:
            # Clean, fast solve on an item already in the Mistake Vault.
            new_streak = prev_streak + 1
            if new_streak >= MISTAKE_VAULT_GRADUATION_STREAK:
                in_vault = False
                next_review_at = None
            else:
                in_vault = True
                next_review_at = _add_hours_iso(
                    now_iso,
                    MISTAKE_VAULT_REVIEW_HOURS_RECOVERY,
                )

        updated = UserExerciseState(
            uid=uid,
            exercise_id=attempt.exercise_id,
            module_id=module_id,
            attempts_count=new_attempts,
            solved_count=new_solved,
            blunder_count=new_blunders,
            avg_solve_time_ms=max(0, new_avg_ms),
            streak_count=new_streak,
            in_mistake_vault=in_vault,
            last_attempt_at=now_iso,
            next_review_at=next_review_at,
        )
        working_states[attempt.exercise_id] = updated
        if attempt.exercise_id not in seen_updated:
            seen_updated.add(attempt.exercise_id)
            updated_order.append(attempt.exercise_id)

    return [working_states[eid] for eid in updated_order]


def _validate_session_attempts_against_catalog(
    module: Module,
    attempts: Sequence[CurriculumExerciseAttempt],
    catalog: CurriculumCatalog,
) -> None:
    """Ensure submitted exerciseIds belong to the target module's pool."""
    module_pool = catalog.exercises_by_module.get(module.module_id, ())
    pool_ids = {ex.exercise_id for ex in module_pool}
    for attempt in attempts:
        existing_ex = catalog.exercises_by_id.get(attempt.exercise_id)
        if existing_ex is not None and existing_ex.module_id != module.module_id:
            raise InvalidQueryError(
                f"Exercise '{attempt.exercise_id}' belongs to module "
                f"'{existing_ex.module_id}', not '{module.module_id}'."
            )
        if pool_ids and attempt.exercise_id not in pool_ids:
            raise InvalidQueryError(
                f"Exercise '{attempt.exercise_id}' is not part of module '{module.module_id}'."
            )


def plan_curriculum_session(
    *,
    uid: str,
    request: CurriculumSessionCreateRequest,
    catalog: CurriculumCatalog,
    stored_progress: Sequence[UserModuleProgress],
    existing_vault_states: Sequence[UserExerciseState],
    now_iso: str,
    active_releases: AbstractSet[ReleaseTag] = ACTIVE_PLAYABLE_RELEASES,
    stored_achievements: Sequence[UserAchievementRecord] | None = None,
    woodpecker_single_day_verified: bool = False,
) -> SessionEvaluationPlan:
    """Validate, score, dedupe, and plan minimal writes for POST /api/curriculum/sessions."""
    module = catalog.modules_by_id.get(request.module_id)
    if module is None:
        raise NotFoundError(f"Curriculum module '{request.module_id}' was not found.")
    if not is_release_playable(module.playable_in_release, active_releases):
        raise ForbiddenError(
            f"Curriculum module '{module.module_id}' is scheduled for "
            f"{module.playable_in_release} and is not yet playable."
        )

    _validate_session_attempts_against_catalog(module, request.attempts, catalog)

    progress_by_module: dict[str, UserModuleProgress] = {
        item.module_id: item for item in stored_progress
    }
    achievements_by_id = (
        {item.badge_id: item for item in stored_achievements}
        if stored_achievements is not None
        else None
    )
    stored_current = progress_by_module.get(module.module_id)
    effective_current = resolve_effective_module_progress(
        uid,
        module,
        catalog,
        progress_by_module,
        achievements_by_id=achievements_by_id,
        woodpecker_single_day_verified=woodpecker_single_day_verified,
    )

    # Idempotent replay guard (#35, REQ-CURR-003): zero duplicate writes or counter inflation.
    if (
        stored_current is not None
        and stored_current.last_session_id == request.session_id
    ):
        metrics = compute_session_metrics(module, request, catalog)
        passed_gate = stored_current.status == "mastered"
        response = CurriculumSessionResponse(
            session_id=request.session_id,
            module_id=module.module_id,
            phase_id=module.phase_id,
            idempotent_replay=True,
            score_100=metrics.score_100,
            stars=metrics.stars,
            accuracy_pct=metrics.accuracy_pct,
            passed_gate=passed_gate,
            gate_reason="Idempotent session replay (no duplicate state writes).",
            progress=stored_current,
            unlocked_module_ids=[],
            unlocked_phase_ids=[],
            mistake_vault_updated=[],
            remedial_module_ids=list(metrics.remedial_module_ids),
            recorded_at=stored_current.updated_at or now_iso,
        )
        return SessionEvaluationPlan(
            response=response,
            progress_writes=(),
            exercise_writes=(),
        )

    # REQ-WP-004 (#73): WP-5.4.6 requires verified Cycle 6/7 >=85% even if manually unlocked.
    if module.module_id == PHASE_5_TRANSFER_BOSS_MODULE_ID and not is_phase_5_single_day_verified(
        progress_by_module,
        woodpecker_single_day_verified=woodpecker_single_day_verified,
    ):
        raise ForbiddenError(
            "Curriculum module 'wp_5_4_6' is locked until a single-day Cycle 6 or 7 "
            "Woodpecker sprint (>=85%) is verified."
        )

    if effective_current.status == "locked":
        raise ForbiddenError(
            f"Curriculum module '{module.module_id}' is locked until prior gates are cleared."
        )
    if (
        effective_current.status == "cooldown"
        and effective_current.cooldown_until is not None
        and _parse_iso_utc(effective_current.cooldown_until) > _parse_iso_utc(now_iso)
    ):
        raise ForbiddenError(
            f"Curriculum module '{module.module_id}' is in cooldown until "
            f"{effective_current.cooldown_until}."
        )

    metrics = compute_session_metrics(module, request, catalog)
    decision = evaluate_exit_gate(
        module,
        metrics,
        stored_current,
        request.duration_sec,
        now_iso,
        attempts=request.attempts,
    )

    prev_best_score = stored_current.best_score_100 if stored_current is not None else 0
    prev_stars = stored_current.stars if stored_current is not None else 0
    prev_attempts = stored_current.attempts_count if stored_current is not None else 0
    prev_completed_at = (
        stored_current.completed_at if stored_current is not None else None
    )
    completed_at = (
        prev_completed_at
        if prev_completed_at is not None
        else (now_iso if decision.next_status == "mastered" else None)
    )

    updated_current = UserModuleProgress(
        uid=uid,
        module_id=module.module_id,
        phase_id=module.phase_id,
        status=decision.next_status,
        best_score_100=max(prev_best_score, metrics.score_100),
        stars=max(prev_stars, metrics.stars),
        current_streak=decision.next_streak,
        best_streak=decision.best_streak,
        attempts_count=prev_attempts + 1,
        last_session_id=request.session_id,
        cooldown_until=decision.cooldown_until,
        completed_at=completed_at,
        updated_at=now_iso,
    )

    before_unlocked_phases = {
        phase.phase_id
        for phase in catalog.phases
        if is_phase_unlocked(
            phase,
            catalog,
            progress_by_module,
            achievements_by_id=achievements_by_id,
            woodpecker_single_day_verified=woodpecker_single_day_verified,
        )
    }
    before_unlocked_modules = {
        mod.module_id
        for mod in catalog.modules
        if resolve_effective_module_progress(
            uid,
            mod,
            catalog,
            progress_by_module,
            achievements_by_id=achievements_by_id,
            woodpecker_single_day_verified=woodpecker_single_day_verified,
        ).status
        != "locked"
    }

    after_progress_map = dict(progress_by_module)
    after_progress_map[module.module_id] = updated_current

    unlocked_phase_ids: list[str] = []
    for phase in catalog.phases:
        if phase.phase_id in before_unlocked_phases:
            continue
        if is_phase_unlocked(
            phase,
            catalog,
            after_progress_map,
            achievements_by_id=achievements_by_id,
            woodpecker_single_day_verified=woodpecker_single_day_verified,
        ):
            unlocked_phase_ids.append(phase.phase_id)

    progress_writes: list[UserModuleProgress] = [updated_current]
    unlocked_module_ids: list[str] = []
    for candidate in catalog.modules:
        if candidate.module_id == module.module_id:
            continue
        if candidate.module_id in before_unlocked_modules:
            continue
        after_eff = resolve_effective_module_progress(
            uid,
            candidate,
            catalog,
            after_progress_map,
            achievements_by_id=achievements_by_id,
            woodpecker_single_day_verified=woodpecker_single_day_verified,
        )
        if after_eff.status == "unlocked":
            unlocked_module_ids.append(candidate.module_id)
            if is_release_playable(candidate.playable_in_release, active_releases):
                progress_writes.append(
                    after_eff.model_copy(update={"updated_at": now_iso})
                )

    existing_vault_by_id = {item.exercise_id: item for item in existing_vault_states}
    vault_updates = evaluate_exercise_vault_updates(
        uid=uid,
        module_id=module.module_id,
        attempts=request.attempts,
        catalog=catalog,
        existing_vault_by_id=existing_vault_by_id,
        now_iso=now_iso,
    )

    response = CurriculumSessionResponse(
        session_id=request.session_id,
        module_id=module.module_id,
        phase_id=module.phase_id,
        idempotent_replay=False,
        score_100=metrics.score_100,
        stars=metrics.stars,
        accuracy_pct=metrics.accuracy_pct,
        passed_gate=decision.passed_gate,
        gate_reason=decision.gate_reason,
        progress=updated_current,
        unlocked_module_ids=unlocked_module_ids,
        unlocked_phase_ids=unlocked_phase_ids,
        mistake_vault_updated=vault_updates,
        remedial_module_ids=list(metrics.remedial_module_ids),
        recorded_at=now_iso,
    )
    return SessionEvaluationPlan(
        response=response,
        progress_writes=tuple(progress_writes),
        exercise_writes=tuple(vault_updates),
        metrics=metrics,
        decision=decision,
    )
