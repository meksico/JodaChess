"""Deterministic 32-badge achievement evaluator for user_achievements (#44, REQ-GAM-002)."""

from __future__ import annotations

from collections.abc import Mapping, Sequence
from dataclasses import dataclass

from jodachess.domain.catalog_schemas import AchievementDefinitionSpec
from jodachess.domain.curriculum_catalog import CurriculumCatalog, Module
from jodachess.domain.models import (
    CurriculumSessionCreateRequest,
    GameRecord,
    LocalizedBadgeText,
    NewlyUnlockedBadge,
    StreakDeltaSummary,
    UserAchievementRecord,
    UserExerciseState,
    UserModuleProgress,
    UserProfile,
    UserStreakState,
)
from jodachess.domain.progression_gate import GateDecision, SessionScoreMetrics

PHASE_1_EXIT_MODULE_ID: str = "mg_1_4_6"
PHASE_2_EXIT_MODULE_ID: str = "st_2_4_6"
PHASE_3_TIER_2_GATE_MODULE_ID: str = "eg_3_2_6"
PHASE_3_LUCENA_PHILIDOR_MODULE_ID: str = "eg_3_3_6"
PHASE_3_EXIT_MODULE_ID: str = "eg_3_4_6"
PHASE_4_EXIT_MODULE_ID: str = "im_4_4_6"
PHASE_4_BADGE_ID: str = "ACH-PH-04"
PHASE_4_MOVE12_RAPID_REQUIRED: int = 10
PHASE_5_CYCLE_1_MODULE_ID: str = "wp_5_1_6"
PHASE_5_SINGLE_DAY_GATE_MODULE_ID: str = "wp_5_3_6"
PHASE_5_SPRINT_MODULE_ID: str = "wp_5_4_6"
PHASE_6_GRAND_GRAD_MODULE_ID: str = "yu_6_3_18"
PHASE_6_GRAND_GRAD_MIN_SCORE_100: int = 75
PHASE_6_ANNOTATED_GAMES_REQUIRED: int = 10

COGNITIVE_5D_THRESHOLD: int = 80
COGNITIVE_ALL_5D_THRESHOLD: int = 75
FLAWLESS_RAPID_MATERIAL_THRESHOLD: int = 95
DEDICATED_SCHOLAR_MIN_STARS: int = 2
CENTURION_MIN_ACCURACY_NUMERATOR: int = 7
CENTURION_MIN_ACCURACY_DENOMINATOR: int = 10

DEFAULT_TIMEZONE: str = "UTC"
DEFAULT_REST_DAYS: tuple[int, ...] = (6,)
HEALTHY_REST_BADGE_ID: str = "ACH-ST-08"

_SKILL_5D_CRITERIA_ATTRS: Mapping[str, str] = {
    "skill_material_80": "material",
    "skill_tactics_80": "tactics",
    "skill_calculation_80": "calculation",
    "skill_king_safety_80": "king_safety",
    "skill_tempo_80": "tempo",
}

_DAILY_STREAK_CRITERIA_CODES: frozenset[str] = frozenset(
    {
        "daily_streak_3",
        "daily_streak_7",
        "daily_streak_14",
        "daily_streak_30",
        "daily_streak_60",
    }
)

_WEEKLY_CADENCE_CRITERIA_CODES: frozenset[str] = frozenset(
    {
        "weekly_cadence_4",
        "weekly_cadence_12",
    }
)

SUPPORTED_CRITERIA_CODES: frozenset[str] = frozenset(
    {
        # PHASE_GATE (ACH-PH-01..08)
        "phase_1_exit_gate",
        "phase_2_exit_gate",
        "phase_3_tier_2_gate",
        "phase_4_exit_gate",
        "phase_3_exit_gate",
        "phase_5_cycle_1",
        "phase_5_sprint_gate",
        "phase_6_exit_gate",
        # COGNITIVE_SKILL (ACH-CG-01..08)
        "skill_material_80",
        "skill_tactics_80",
        "skill_calculation_80",
        "skill_king_safety_80",
        "skill_tempo_80",
        "skill_all_5d_75",
        "zero_hang_puzzle_streak",
        "flawless_rapid_game",
        # CONTINUITY_PROCESS (ACH-PR-01..08)
        "rapid_games_count",
        "unassisted_self_review",
        "mistake_vault_graduated",
        "rebound_week_restored",
        "rapid_games_10",
        "modules_mastered_25",
        "distinct_phases_touched",
        "calibrated_puzzles_100",
        # STREAK_CADENCE (ACH-ST-01..08)
        "daily_streak_3",
        "daily_streak_7",
        "daily_streak_14",
        "daily_streak_30",
        "daily_streak_60",
        "weekly_cadence_4",
        "weekly_cadence_12",
        "healthy_rest_configured",
    }
)


@dataclass(frozen=True)
class AchievementEvaluationResult:
    """Minimal user_achievements writes and newly unlocked badge toast payloads."""

    writes: tuple[UserAchievementRecord, ...]
    newly_unlocked: tuple[NewlyUnlockedBadge, ...]


def count_graduated_vault_exercises(
    previous_vault_states: Sequence[UserExerciseState],
    updated_vault_states: Sequence[UserExerciseState],
) -> int:
    """Count exercises that genuinely graduated from Mistake Vault (True -> False)."""
    prev_by_id = {state.exercise_id: state for state in previous_vault_states}
    graduated = 0
    for updated in updated_vault_states:
        prev = prev_by_id.get(updated.exercise_id)
        if prev is not None and prev.in_mistake_vault and not updated.in_mistake_vault:
            graduated += 1
    return graduated


def is_healthy_rest_configured(
    user_profile: UserProfile,
    *,
    explicitly_configured: bool = False,
) -> bool:
    """Check whether the player sustainably configured timezone and weekly rest day(s)."""
    settings = user_profile.settings
    has_valid_rest = 1 <= len(settings.rest_days) <= 2
    has_tz = bool(settings.timezone.strip())
    if not (has_valid_rest and has_tz):
        return False
    if explicitly_configured:
        return True
    customized_tz = settings.timezone.strip() != DEFAULT_TIMEZONE
    customized_rest = tuple(sorted(settings.rest_days)) != DEFAULT_REST_DAYS
    return customized_tz or customized_rest


def _build_unlocked_notice(
    spec: AchievementDefinitionSpec,
    unlocked_at: str,
) -> NewlyUnlockedBadge:
    """Build a hydrated bilingual toast notice from static catalog badge metadata."""
    return NewlyUnlockedBadge(
        badge_id=spec.badge_id,
        family=spec.family,
        tier_rank=spec.tier_rank,
        title=LocalizedBadgeText(en=spec.title.en, uk=spec.title.uk),
        description=LocalizedBadgeText(
            en=spec.description.en,
            uk=spec.description.uk,
        ),
        icon_key=spec.icon_key,
        unlocked_at=unlocked_at,
    )


def _reconcile_badge(
    *,
    uid: str,
    spec: AchievementDefinitionSpec,
    prev: UserAchievementRecord | None,
    candidate_progress: float,
    candidate_unlocked: bool,
    now_iso: str,
) -> tuple[UserAchievementRecord | None, NewlyUnlockedBadge | None]:
    """Reconcile badge progress monotonically and emit writes only on actual state delta.

    Cost invariant (#44, REQ-NFR-001): untouched badges (0 progress, locked) and
    unchanged or already-unlocked badges produce zero Firestore writes.
    """
    threshold = float(spec.target_threshold)
    prev_progress = prev.progress_value if prev is not None else 0.0
    prev_unlocked = prev.unlocked if prev is not None else False
    prev_unlocked_at = prev.unlocked_at if prev is not None else None

    if prev_unlocked:
        # Never regress an unlocked badge or overwrite its original unlock timestamp.
        final_progress = round(min(threshold, max(prev_progress, threshold)), 2)
        final_unlocked_at = prev_unlocked_at or now_iso
        if (
            prev is not None
            and abs(prev.progress_value - final_progress) < 1e-6
            and abs(prev.target_threshold - threshold) < 1e-6
            and prev.unlocked_at == final_unlocked_at
        ):
            return None, None
        return (
            UserAchievementRecord(
                uid=uid,
                badge_id=spec.badge_id,
                progress_value=final_progress,
                target_threshold=threshold,
                unlocked=True,
                unlocked_at=final_unlocked_at,
            ),
            None,
        )

    next_unlocked = candidate_unlocked
    clamped = max(0.0, min(threshold, candidate_progress))
    final_progress = threshold if next_unlocked else round(max(prev_progress, clamped), 2)
    if next_unlocked:
        final_progress = round(threshold, 2)

    if prev is None and final_progress <= 0.0 and not next_unlocked:
        return None, None

    if (
        prev is not None
        and abs(prev.progress_value - final_progress) < 1e-6
        and abs(prev.target_threshold - threshold) < 1e-6
        and prev.unlocked == next_unlocked
    ):
        return None, None

    unlocked_at = now_iso if next_unlocked else None
    record = UserAchievementRecord(
        uid=uid,
        badge_id=spec.badge_id,
        progress_value=final_progress,
        target_threshold=threshold,
        unlocked=next_unlocked,
        unlocked_at=unlocked_at,
    )
    notice = _build_unlocked_notice(spec, now_iso) if next_unlocked else None
    return record, notice


def _evaluate_shared_streak_and_process(
    *,
    spec: AchievementDefinitionSpec,
    user_profile: UserProfile,
    streak_state: UserStreakState,
    explicitly_configured_settings: bool = False,
) -> tuple[float, bool] | None:
    """Evaluate badges backed directly by UserStreakState and UserProfile settings."""
    code = spec.criteria_code
    threshold = float(spec.target_threshold)

    if code in _DAILY_STREAK_CRITERIA_CODES:
        best_daily = float(
            max(streak_state.current_daily_streak, streak_state.longest_daily_streak)
        )
        return best_daily, best_daily >= threshold

    if code in _WEEKLY_CADENCE_CRITERIA_CODES:
        cadence = float(streak_state.weekly_cadence_streak)
        return cadence, cadence >= threshold

    if code == "healthy_rest_configured":
        configured = is_healthy_rest_configured(
            user_profile,
            explicitly_configured=explicitly_configured_settings,
        )
        return (1.0, True) if configured else (0.0, False)

    if code == "zero_hang_puzzle_streak":
        best_zh = float(streak_state.best_zero_hang_puzzle_streak)
        return best_zh, best_zh >= threshold

    if code in {"rapid_games_count", "rapid_games_10"}:
        rapid = float(streak_state.valid_rapid_games_count)
        return rapid, rapid >= threshold

    if code == "unassisted_self_review":
        reviews = float(streak_state.valid_self_reviews_count)
        return reviews, reviews >= threshold

    if code == "rebound_week_restored":
        rebounds = float(streak_state.rebound_restored_count)
        return rebounds, rebounds >= threshold

    if code == "distinct_phases_touched":
        phases = float(len(streak_state.distinct_phases_touched))
        return phases, phases >= threshold

    if code == "calibrated_puzzles_100":
        solved = streak_state.total_calibrated_puzzles_solved
        correct = streak_state.total_calibrated_puzzles_correct
        # Anti-gaming (#44, REQ-GAM-002): 100 puzzles require >= 70% cumulative accuracy.
        accuracy_ok = solved > 0 and (
            correct * CENTURION_MIN_ACCURACY_DENOMINATOR
            >= solved * CENTURION_MIN_ACCURACY_NUMERATOR
        )
        if solved >= int(threshold) and accuracy_ok:
            return threshold, True
        if accuracy_ok:
            return min(threshold, float(solved)), False
        return min(threshold - 1.0, float(correct)), False

    return None


def _evaluate_phase_gate_on_session(
    *,
    spec: AchievementDefinitionSpec,
    prev: UserAchievementRecord | None,
    module: Module,
    metrics: SessionScoreMetrics,
    decision: GateDecision,
    progress_by_module: Mapping[str, UserModuleProgress],
    streak_state: UserStreakState,
    woodpecker_single_day_verified: bool = False,
) -> tuple[float, bool] | None:
    """Evaluate PHASE_GATE (ACH-PH-01..08) progress/unlock on curriculum sessions."""
    code = spec.criteria_code
    threshold = float(spec.target_threshold)

    if code == "phase_1_exit_gate":
        prog = progress_by_module.get(PHASE_1_EXIT_MODULE_ID)
        if prog is None:
            return 0.0, False
        if prog.status == "mastered" or prog.best_streak >= int(threshold):
            return threshold, True
        return float(prog.best_streak), False

    if code == "phase_2_exit_gate":
        prog = progress_by_module.get(PHASE_2_EXIT_MODULE_ID)
        if prog is not None and prog.status == "mastered":
            return threshold, True
        if module.module_id == PHASE_2_EXIT_MODULE_ID:
            # Anti-gaming (#44): hints disqualify ST-2.4.6 diagnostic badge progress.
            if metrics.total_hints_used > 0:
                return 0.0, False
            if decision.passed_gate:
                return threshold, True
            return min(threshold - 0.01, round(metrics.accuracy_pct, 2)), False
        return 0.0, False

    if code == "phase_3_tier_2_gate":
        prog = progress_by_module.get(PHASE_3_TIER_2_GATE_MODULE_ID)
        mastered = prog is not None and prog.status == "mastered"
        return (1.0, True) if mastered else (0.0, False)

    if code == "phase_4_exit_gate":
        # Requires BOTH im_4_4_6 synthesis gate mastered AND >= 10 Move-12 Rapid audits.
        prev_audits = prev.progress_value if prev is not None else 0.0
        prog = progress_by_module.get(PHASE_4_EXIT_MODULE_ID)
        gate_mastered = prog is not None and prog.status == "mastered"
        return prev_audits, (gate_mastered and prev_audits >= threshold)

    if code == "phase_3_exit_gate":
        # Option A alignment (#50, REQ-GAM-003): ACH-PH-05 tracks EG-3.3.6 6-round streak.
        prog = progress_by_module.get(PHASE_3_LUCENA_PHILIDOR_MODULE_ID)
        if prog is None:
            return 0.0, False
        if prog.status == "mastered" or prog.best_streak >= int(threshold):
            return threshold, True
        return float(prog.best_streak), False

    if code == "phase_5_cycle_1":
        prog = progress_by_module.get(PHASE_5_CYCLE_1_MODULE_ID)
        mastered = prog is not None and prog.status == "mastered"
        return (1.0, True) if mastered else (0.0, False)

    if code == "phase_5_sprint_gate":
        # Option A alignment (#50, #73, REQ-GAM-003, REQ-WP-004):
        # Requires BOTH verified Cycle 6/7 >=85% (wp_5_3_6 mastered OR woodpecker_cycles)
        # AND WP-5.4.6 Unseen Transfer Boss (26/30 >=85% in 10 min) mastered.
        single_day = progress_by_module.get(PHASE_5_SINGLE_DAY_GATE_MODULE_ID)
        transfer_boss = progress_by_module.get(PHASE_5_SPRINT_MODULE_ID)
        single_day_mastered = woodpecker_single_day_verified or (
            single_day is not None and single_day.status == "mastered"
        )
        boss_mastered = transfer_boss is not None and transfer_boss.status == "mastered"
        if single_day_mastered and boss_mastered:
            return threshold, True
        is_sprint_mod = (
            module.module_id
            in {PHASE_5_SINGLE_DAY_GATE_MODULE_ID, PHASE_5_SPRINT_MODULE_ID}
            or module.exit_gate.rule_type == "woodpecker_sprint"
        )
        if is_sprint_mod:
            if single_day_mastered or boss_mastered:
                partial = max(round(metrics.accuracy_pct, 2), round(threshold * 0.5, 2))
                return min(threshold - 0.01, partial), False
            return min(threshold - 0.01, round(metrics.accuracy_pct * 0.5, 2)), False
        if single_day_mastered or boss_mastered:
            return round(threshold * 0.5, 2), False
        return 0.0, False

    if code == "phase_6_exit_gate":
        # Option A alignment (#50, REQ-GAM-003): 54 modules + yu_6_3_18 >=18/24 + 10 reviews.
        mastered_p6 = sum(
            1
            for item in progress_by_module.values()
            if item.phase_id == "phase_6" and item.status == "mastered"
        )
        grand_prog = progress_by_module.get(PHASE_6_GRAND_GRAD_MODULE_ID)
        grand_ok = (
            grand_prog is not None
            and grand_prog.status == "mastered"
            and grand_prog.best_score_100 >= PHASE_6_GRAND_GRAD_MIN_SCORE_100
        )
        annotated_ok = (
            streak_state.valid_self_reviews_count >= PHASE_6_ANNOTATED_GAMES_REQUIRED
        )
        if mastered_p6 >= int(threshold) and grand_ok and annotated_ok:
            return threshold, True
        if mastered_p6 >= int(threshold):
            return max(0.0, threshold - 1.0), False
        return float(mastered_p6), False

    return None


def evaluate_curriculum_session_achievements(
    *,
    user_profile: UserProfile,
    catalog: CurriculumCatalog,
    module: Module,
    request: CurriculumSessionCreateRequest,
    metrics: SessionScoreMetrics,
    decision: GateDecision,
    all_progress: Sequence[UserModuleProgress],
    graduated_vault_count: int,
    streak_state: UserStreakState,
    streak_delta: StreakDeltaSummary,
    stored_achievements: Sequence[UserAchievementRecord],
    now_iso: str,
    woodpecker_single_day_verified: bool = False,
) -> AchievementEvaluationResult:
    """Evaluate all 32 badges after a non-replay POST /api/curriculum/sessions call."""
    _ = request
    # STRK-06 fatigue cap freezes daily badge credit (woodpecker_sprint is already exempt).
    if streak_delta.credit_frozen_by_fatigue:
        return AchievementEvaluationResult(writes=(), newly_unlocked=())

    stored_by_id: dict[str, UserAchievementRecord] = {
        item.badge_id: item for item in stored_achievements
    }
    progress_by_module: dict[str, UserModuleProgress] = {
        item.module_id: item for item in all_progress
    }
    mastered_2star_count = sum(
        1
        for item in progress_by_module.values()
        if item.status == "mastered" and item.stars >= DEDICATED_SCHOLAR_MIN_STARS
    )

    writes: list[UserAchievementRecord] = []
    newly_unlocked: list[NewlyUnlockedBadge] = []

    for spec in sorted(catalog.badges, key=lambda item: item.order):
        prev = stored_by_id.get(spec.badge_id)
        code = spec.criteria_code
        threshold = float(spec.target_threshold)

        evaluated = _evaluate_phase_gate_on_session(
            spec=spec,
            prev=prev,
            module=module,
            metrics=metrics,
            decision=decision,
            progress_by_module=progress_by_module,
            streak_state=streak_state,
            woodpecker_single_day_verified=woodpecker_single_day_verified,
        )
        if evaluated is None:
            evaluated = _evaluate_shared_streak_and_process(
                spec=spec,
                user_profile=user_profile,
                streak_state=streak_state,
            )
        if evaluated is None:
            if code == "mistake_vault_graduated":
                prev_val = prev.progress_value if prev is not None else 0.0
                next_val = prev_val + float(max(0, graduated_vault_count))
                evaluated = (next_val, next_val >= threshold)
            elif code == "modules_mastered_25":
                count_val = float(mastered_2star_count)
                evaluated = (count_val, count_val >= threshold)
            else:
                # Game-only cognitive badges (ACH-CG-01..06, 08) do not mutate on sessions.
                continue

        candidate_progress, candidate_unlocked = evaluated
        write_rec, notice = _reconcile_badge(
            uid=user_profile.uid,
            spec=spec,
            prev=prev,
            candidate_progress=candidate_progress,
            candidate_unlocked=candidate_unlocked,
            now_iso=now_iso,
        )
        if write_rec is not None:
            writes.append(write_rec)
        if notice is not None:
            newly_unlocked.append(notice)

    return AchievementEvaluationResult(
        writes=tuple(writes),
        newly_unlocked=tuple(newly_unlocked),
    )


def _is_rapid_game_valid_for_record(
    game: GameRecord,
    streak_state: UserStreakState,
    streak_delta: StreakDeltaSummary,
) -> bool:
    """Resolve whether this game (including re-submitted review attachment) is STRK-07 valid."""
    if streak_delta.rapid_game_valid is True:
        return True
    for entry in streak_state.recent_game_results:
        if entry.game_id == game.game_id:
            return entry.rapid_valid
    return False


def evaluate_game_achievements(
    *,
    user_profile: UserProfile,
    catalog: CurriculumCatalog,
    game: GameRecord,
    streak_state: UserStreakState,
    streak_delta: StreakDeltaSummary,
    stored_achievements: Sequence[UserAchievementRecord],
    now_iso: str,
    is_duplicate_game: bool = False,
    review_newly_attached: bool = False,
    phase4_exit_mastered: bool = False,
    phase6_exit_ready: bool = False,
) -> AchievementEvaluationResult:
    """Evaluate all 32 badges after a POST /api/games completion or self-review attach."""
    # STRK-06 fatigue cap freezes daily badge credit on fatigued games.
    if streak_delta.credit_frozen_by_fatigue:
        return AchievementEvaluationResult(writes=(), newly_unlocked=())

    stored_by_id: dict[str, UserAchievementRecord] = {
        item.badge_id: item for item in stored_achievements
    }
    cognitive_eligible = (not is_duplicate_game) and (not game.void_disconnect)
    rapid_valid = _is_rapid_game_valid_for_record(game, streak_state, streak_delta)
    qualifies_move12_audit = (
        rapid_valid
        and game.self_review is not None
        and game.self_review.completed_before_engine
        and any(tag.strip() for tag in game.self_review.move12_imbalances)
        and ((not is_duplicate_game) or review_newly_attached)
    )

    writes: list[UserAchievementRecord] = []
    newly_unlocked: list[NewlyUnlockedBadge] = []

    for spec in sorted(catalog.badges, key=lambda item: item.order):
        prev = stored_by_id.get(spec.badge_id)
        code = spec.criteria_code
        threshold = float(spec.target_threshold)

        evaluated: tuple[float, bool] | None = None

        if code in _SKILL_5D_CRITERIA_ATTRS:
            if not cognitive_eligible:
                continue
            dim_attr = _SKILL_5D_CRITERIA_ATTRS[code]
            dim_score = int(getattr(game.scores_5d, dim_attr))
            if dim_score < COGNITIVE_5D_THRESHOLD:
                continue
            prev_val = prev.progress_value if prev is not None else 0.0
            next_val = prev_val + 1.0
            evaluated = (next_val, next_val >= threshold)

        elif code == "skill_all_5d_75":
            if not cognitive_eligible:
                continue
            min_5d = min(
                game.scores_5d.material,
                game.scores_5d.tactics,
                game.scores_5d.calculation,
                game.scores_5d.king_safety,
                game.scores_5d.tempo,
            )
            evaluated = (float(min_5d), min_5d >= COGNITIVE_ALL_5D_THRESHOLD)

        elif code == "flawless_rapid_game":
            # Anti-gaming (#44): requires STRK-07 valid Rapid + win + material >= 95.
            if not (cognitive_eligible and rapid_valid and game.result == "win"):
                continue
            material = game.scores_5d.material
            evaluated = (
                float(material),
                material >= FLAWLESS_RAPID_MATERIAL_THRESHOLD,
            )

        elif code == "phase_4_exit_gate":
            if not qualifies_move12_audit:
                continue
            prev_val = prev.progress_value if prev is not None else 0.0
            next_val = min(threshold, prev_val + 1.0)
            evaluated = (next_val, phase4_exit_mastered and next_val >= threshold)

        elif code == "phase_6_exit_gate":
            if not (
                phase6_exit_ready
                and streak_state.valid_self_reviews_count
                >= PHASE_6_ANNOTATED_GAMES_REQUIRED
            ):
                continue
            evaluated = (threshold, True)

        else:
            evaluated = _evaluate_shared_streak_and_process(
                spec=spec,
                user_profile=user_profile,
                streak_state=streak_state,
            )

        if evaluated is None:
            continue

        candidate_progress, candidate_unlocked = evaluated
        write_rec, notice = _reconcile_badge(
            uid=user_profile.uid,
            spec=spec,
            prev=prev,
            candidate_progress=candidate_progress,
            candidate_unlocked=candidate_unlocked,
            now_iso=now_iso,
        )
        if write_rec is not None:
            writes.append(write_rec)
        if notice is not None:
            newly_unlocked.append(notice)

    return AchievementEvaluationResult(
        writes=tuple(writes),
        newly_unlocked=tuple(newly_unlocked),
    )


def evaluate_profile_settings_achievements(
    *,
    user_profile: UserProfile,
    catalog: CurriculumCatalog,
    existing_healthy_rest: UserAchievementRecord | None,
    settings_configured: bool,
    now_iso: str,
) -> AchievementEvaluationResult:
    """Evaluate ACH-ST-08 when timezone or restDays are saved via PATCH /api/me."""
    if not settings_configured:
        return AchievementEvaluationResult(writes=(), newly_unlocked=())
    spec = catalog.badges_by_id.get(HEALTHY_REST_BADGE_ID)
    if spec is None:
        return AchievementEvaluationResult(writes=(), newly_unlocked=())
    configured = is_healthy_rest_configured(
        user_profile,
        explicitly_configured=True,
    )
    write_rec, notice = _reconcile_badge(
        uid=user_profile.uid,
        spec=spec,
        prev=existing_healthy_rest,
        candidate_progress=1.0 if configured else 0.0,
        candidate_unlocked=configured,
        now_iso=now_iso,
    )
    return AchievementEvaluationResult(
        writes=(write_rec,) if write_rec is not None else (),
        newly_unlocked=(notice,) if notice is not None else (),
    )
