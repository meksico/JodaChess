"""Deterministic timezone-aware streak engine evaluating STRK-01..08 (#43, REQ-GAM-001)."""

from __future__ import annotations

from collections.abc import Mapping, Sequence
from dataclasses import dataclass
from datetime import date, datetime, timedelta, timezone
from zoneinfo import ZoneInfo, ZoneInfoNotFoundError

from pydantic import BaseModel, ConfigDict, Field

from jodachess.domain.catalog_schemas import (
    BadgeFamily,
    BadgeTierRank,
    LocalizedText,
    ReleaseTag,
)
from jodachess.domain.curriculum_catalog import CurriculumCatalog, Module
from jodachess.domain.models import (
    CurriculumSessionCreateRequest,
    DailyActivityBucket,
    GameRecord,
    RecentGameTelemetry,
    Scores5D,
    Scores5DSum,
    SelfReviewPayload,
    StreakDeltaSummary,
    UserAchievementRecord,
    UserProfile,
    UserStreakState,
    WeeklyLoopRatio,
    canonicalize_iana_timezone,
)
from jodachess.domain.progression_gate import GateDecision, SessionScoreMetrics

LOGICAL_DAY_CUTOFF_HOUR: int = 4
SHIELD_EARN_INTERVAL_DAYS: int = 7
MAX_BANKED_SHIELDS: int = 2
SHIELD_ROLLING_WINDOW_DAYS: int = 14
STREAK_MILESTONE_FLOORS: tuple[int, ...] = (0, 7, 14, 30, 60)
REBOUND_WINDOW_DAYS: int = 7
REBOUND_REQUIRED_DAYS: int = 5
DAILY_BUCKETS_RETENTION_DAYS: int = 30
ROLLING_CADENCE_DAYS: int = 7
MAX_RECENT_GAME_RESULTS: int = 10

CADENCE_CURRICULUM_MIN_PCT: float = 40.0
CADENCE_CURRICULUM_MAX_PCT: float = 60.0
CADENCE_RAPID_MIN_PCT: float = 20.0
CADENCE_RAPID_MAX_PCT: float = 40.0
CADENCE_REVIEW_MIN_PCT: float = 10.0
CADENCE_REVIEW_MAX_PCT: float = 30.0

FATIGUE_SOFT_WARNING_MIN: int = 60
RAPID_VALID_TIME_CONTROLS: frozenset[str] = frozenset({"15+10", "10+5"})
RAPID_MIN_MOVES: int = 30
RAPID_MIN_RESIGN_MOVE: int = 15
RAPID_MAX_VOID_DISCONNECTS_PER_WEEK: int = 1

SELF_REVIEW_MIN_WORDS: int = 200
SELF_REVIEW_MIN_VARIATIONS: int = 3


class _GamificationModel(BaseModel):
    """Base model supporting camelCase JSON serialization for gamification payloads."""

    model_config = ConfigDict(populate_by_name=True)


class AchievementSummaryItem(_GamificationModel):
    """Static catalog badge merged with per-user progress for GET /api/gamification/summary."""

    badge_id: str = Field(alias="badgeId")
    family: BadgeFamily
    tier_rank: BadgeTierRank = Field(alias="tierRank")
    order: int = Field(ge=1, le=32)
    title: LocalizedText
    description: LocalizedText
    criteria_code: str = Field(alias="criteriaCode")
    target_threshold: float = Field(gt=0.0, alias="targetThreshold")
    playable_in_release: ReleaseTag = Field(alias="playableInRelease")
    icon_key: str = Field(alias="iconKey")
    progress_value: float = Field(default=0.0, ge=0.0, alias="progressValue")
    unlocked: bool = False
    unlocked_at: str | None = Field(default=None, alias="unlockedAt")


class GamificationSummaryResponse(_GamificationModel):
    """Response contract for GET /api/gamification/summary (#43, REQ-GAM-001)."""

    uid: str
    logical_date: str = Field(alias="logicalDate")
    timezone: str
    rest_days: list[int] = Field(alias="restDays")
    daily_goal_min: int = Field(alias="dailyGoalMin")
    fatigue_cap_min: int = Field(alias="fatigueCapMin")
    streak: UserStreakState
    achievements: list[AchievementSummaryItem]
    unlocked_count: int = Field(ge=0, alias="unlockedCount")
    total_badges: int = Field(ge=0, alias="totalBadges")


@dataclass(frozen=True)
class RapidGameEvaluation:
    """Deterministic STRK-07 evaluation result for a completed game."""

    is_rapid_candidate: bool
    valid: bool
    void_disconnect_forgiven: bool
    next_void_week: str | None
    next_void_count: int
    reason: str


@dataclass(frozen=True)
class SelfReviewEvaluation:
    """Deterministic STRK-08 evaluation result for an unassisted post-game self-review."""

    valid: bool
    word_count: int
    variation_count: int
    completed_before_engine: bool
    reason: str


@dataclass(frozen=True)
class _GapAdvanceResult:
    """Outcome of advancing elapsed calendar days through logical_date - 1."""

    state: UserStreakState
    shields_consumed: int
    soft_reset_applied: bool


def parse_utc_iso(ts: str) -> datetime:
    """Parse an ISO-8601 timestamp string into a timezone-aware UTC datetime."""
    cleaned = ts.strip()
    if cleaned.endswith("Z"):
        cleaned = f"{cleaned[:-1]}+00:00"
    dt = datetime.fromisoformat(cleaned)
    if dt.tzinfo is None:
        return dt.replace(tzinfo=timezone.utc)
    return dt.astimezone(timezone.utc)


def format_utc_iso(dt: datetime) -> str:
    """Format an aware datetime as canonical UTC ISO-8601 Z string."""
    utc_dt = dt.astimezone(timezone.utc)
    if utc_dt.microsecond > 0:
        return utc_dt.strftime("%Y-%m-%dT%H:%M:%S.%fZ")
    return utc_dt.strftime("%Y-%m-%dT%H:%M:%SZ")


def resolve_zone_info(tz_name: str) -> ZoneInfo:
    """Resolve an IANA timezone name (canonicalizing legacy aliases) with UTC fallback."""
    canonical = canonicalize_iana_timezone(tz_name) if tz_name else ""
    target = canonical or "UTC"
    try:
        return ZoneInfo(target)
    except (ZoneInfoNotFoundError, ValueError, KeyError):
        return ZoneInfo("UTC")


def resolve_logical_date(now_utc: datetime, tz_name: str) -> date:
    """Compute logical training date using the 03:59 local cutoff (04:00 boundary).

    Uses wall-clock hour comparison after converting to ZoneInfo(tz_name) so DST
    spring-forward and fall-back transitions never shift the 03:59 / 04:00 boundary.
    """
    aware_utc = (
        now_utc.replace(tzinfo=timezone.utc)
        if now_utc.tzinfo is None
        else now_utc.astimezone(timezone.utc)
    )
    local_dt = aware_utc.astimezone(resolve_zone_info(tz_name))
    if local_dt.hour < LOGICAL_DAY_CUTOFF_HOUR:
        return local_dt.date() - timedelta(days=1)
    return local_dt.date()


def format_iso_week(day: date) -> str:
    """Format a date as canonical ISO-8601 week key YYYY-Www."""
    iso_year, iso_week, _ = day.isocalendar()
    return f"{iso_year}-W{iso_week:02d}"


def _parse_local_date(raw: str | None) -> date | None:
    """Parse a YYYY-MM-DD local date string or return None if invalid/absent."""
    if not raw or not isinstance(raw, str):
        return None
    try:
        return date.fromisoformat(raw.strip())
    except ValueError:
        return None


def _iso_week_distance(prev_week: str | None, current_day: date) -> int | None:
    """Compute whole ISO-week difference between prev_week and current_day."""
    if not prev_week or "-W" not in prev_week:
        return None
    year_str, _, week_str = prev_week.partition("-W")
    try:
        prev_monday = date.fromisocalendar(int(year_str), int(week_str), 1)
    except ValueError:
        return None
    cur_year, cur_week, _ = current_day.isocalendar()
    cur_monday = date.fromisocalendar(cur_year, cur_week, 1)
    return (cur_monday - prev_monday).days // 7


def create_initial_streak_state(uid: str, now_iso: str = "") -> UserStreakState:
    """Synthesize a clean zero-state UserStreakState for first-time readers."""
    return UserStreakState(uid=uid, updated_at=now_iso)


def is_day_qualified(bucket: DailyActivityBucket) -> bool:
    """Evaluate STRK-01 OR rule: >=1 lesson/module OR >=10 calibrated puzzles @ >=70%."""
    if bucket.lessons_completed >= 1:
        return True
    if (
        bucket.calibrated_puzzles_solved >= 10
        and bucket.calibrated_puzzles_correct * 10 >= bucket.calibrated_puzzles_solved * 7
    ):
        return True
    return False


def compute_soft_reset_floor(current_streak: int) -> int:
    """Return nearest protected milestone floor in {0, 7, 14, 30, 60} (STRK-04)."""
    if current_streak <= 0:
        return 0
    return max(floor for floor in STREAK_MILESTONE_FLOORS if floor <= current_streak)


def _bucket_total_minutes(bucket: DailyActivityBucket) -> int:
    """Return total active minutes logged in a DailyActivityBucket."""
    return bucket.curriculum_min + bucket.rapid_min + bucket.review_min


def _duration_sec_to_minutes(duration_sec: int) -> int:
    """Convert elapsed duration seconds to integer active minutes (0 stays 0)."""
    if duration_sec <= 0:
        return 0
    return max(1, int(round(duration_sec / 60.0)))


def _prune_shield_dates(
    shield_dates: Sequence[str],
    reference_date: date,
) -> list[str]:
    """Keep only shield grants earned within the rolling 14-day window (max 2)."""
    valid: list[tuple[date, str]] = []
    for item in shield_dates:
        parsed = _parse_local_date(item)
        if parsed is None:
            continue
        age_days = (reference_date - parsed).days
        if 0 <= age_days <= SHIELD_ROLLING_WINDOW_DAYS:
            valid.append((parsed, parsed.isoformat()))
    valid.sort(key=lambda pair: pair[0])
    return [iso for _, iso in valid[-MAX_BANKED_SHIELDS:]]


def _sync_shield_bank(
    shield_dates: Sequence[str],
    available_count: int,
    reference_date: date,
) -> tuple[list[str], int]:
    """Synchronize shieldEarnedDates and streakShieldsAvailable against 14d window."""
    if shield_dates:
        pruned = _prune_shield_dates(shield_dates, reference_date)
        return pruned, min(MAX_BANKED_SHIELDS, len(pruned))
    return [], max(0, min(MAX_BANKED_SHIELDS, available_count))


def _grant_shield(
    shield_dates: Sequence[str],
    available_count: int,
    earned_on: date,
) -> tuple[list[str], int, bool]:
    """Award +1 shield in the rolling 14-day window capped at MAX_BANKED_SHIELDS."""
    pruned, current_avail = _sync_shield_bank(shield_dates, available_count, earned_on)
    iso = earned_on.isoformat()
    if pruned:
        updated = sorted([*pruned, iso])[-MAX_BANKED_SHIELDS:]
        return updated, min(MAX_BANKED_SHIELDS, len(updated)), True
    if current_avail > 0:
        # Preserve legacy count when shield_dates was not populated, plus new grant.
        new_count = min(MAX_BANKED_SHIELDS, current_avail + 1)
        backfilled = [iso] * new_count
        return backfilled, new_count, True
    return [iso], 1, True


def _consume_shield(
    shield_dates: Sequence[str],
    available_count: int,
    on_date: date,
) -> tuple[list[str], int, bool]:
    """Auto-consume the oldest valid shield on a missed non-rest day (STRK-02)."""
    pruned, current_avail = _sync_shield_bank(shield_dates, available_count, on_date)
    if pruned:
        remaining = pruned[1:]
        return remaining, len(remaining), True
    if current_avail > 0:
        return [], current_avail - 1, True
    return [], 0, False


def _prune_daily_buckets(
    buckets: Mapping[str, DailyActivityBucket],
    logical_date: date,
) -> dict[str, DailyActivityBucket]:
    """Retain at most the rolling last 30 logical days of dailyBuckets."""
    cutoff = logical_date - timedelta(days=DAILY_BUCKETS_RETENTION_DAYS - 1)
    pruned: dict[str, DailyActivityBucket] = {}
    for key in sorted(buckets.keys()):
        parsed = _parse_local_date(key)
        if parsed is None:
            continue
        if cutoff <= parsed <= logical_date:
            pruned[key] = buckets[key].model_copy(deep=True)
    return pruned


def evaluate_rapid_game_validity(
    game: GameRecord,
    state: UserStreakState,
    logical_date: date,
) -> RapidGameEvaluation:
    """Evaluate STRK-07 Rapid validity: 15+10/10+5, >=30 moves, no resign <15, 1 void/wk."""
    tc = (game.time_control or "").strip()
    is_rapid_tc = tc in RAPID_VALID_TIME_CONTROLS
    is_rapid_candidate = game.mode == "rapid_training" or is_rapid_tc

    current_week = format_iso_week(logical_date)
    prev_void_count = (
        state.void_disconnect_count_in_week
        if state.void_disconnect_iso_week == current_week
        else 0
    )

    if not is_rapid_candidate:
        return RapidGameEvaluation(
            is_rapid_candidate=False,
            valid=False,
            void_disconnect_forgiven=False,
            next_void_week=state.void_disconnect_iso_week,
            next_void_count=state.void_disconnect_count_in_week,
            reason="Non-rapid game mode.",
        )

    if not is_rapid_tc:
        return RapidGameEvaluation(
            is_rapid_candidate=True,
            valid=False,
            void_disconnect_forgiven=False,
            next_void_week=current_week,
            next_void_count=prev_void_count,
            reason=f"Unsupported Rapid time control '{tc}'; expected 15+10 or 10+5.",
        )

    if game.void_disconnect:
        if prev_void_count < RAPID_MAX_VOID_DISCONNECTS_PER_WEEK:
            return RapidGameEvaluation(
                is_rapid_candidate=True,
                valid=False,
                void_disconnect_forgiven=True,
                next_void_week=current_week,
                next_void_count=prev_void_count + 1,
                reason="Void disconnect forgiven (1/week STRK-07 allowance).",
            )
        return RapidGameEvaluation(
            is_rapid_candidate=True,
            valid=False,
            void_disconnect_forgiven=False,
            next_void_week=current_week,
            next_void_count=prev_void_count + 1,
            reason="Exceeded weekly void disconnect allowance (STRK-07).",
        )

    if game.resigned_at_move is not None and game.resigned_at_move < RAPID_MIN_RESIGN_MOVE:
        return RapidGameEvaluation(
            is_rapid_candidate=True,
            valid=False,
            void_disconnect_forgiven=False,
            next_void_week=current_week,
            next_void_count=prev_void_count,
            reason=f"Early resignation on move {game.resigned_at_move} (< 15).",
        )

    if game.moves_count < RAPID_MIN_MOVES:
        return RapidGameEvaluation(
            is_rapid_candidate=True,
            valid=False,
            void_disconnect_forgiven=False,
            next_void_week=current_week,
            next_void_count=prev_void_count,
            reason=f"Rapid game had {game.moves_count} moves (< 30 required).",
        )

    return RapidGameEvaluation(
        is_rapid_candidate=True,
        valid=True,
        void_disconnect_forgiven=False,
        next_void_week=current_week,
        next_void_count=prev_void_count,
        reason="Valid Rapid training game (STRK-07).",
    )


def evaluate_self_review(
    self_review: SelfReviewPayload | None,
) -> SelfReviewEvaluation:
    """Evaluate STRK-08: completedBeforeEngine AND (>=200 words OR >=3 variations)."""
    if self_review is None:
        return SelfReviewEvaluation(
            valid=False,
            word_count=0,
            variation_count=0,
            completed_before_engine=False,
            reason="No self-review submitted.",
        )

    notes_words = len(self_review.unassisted_notes.split()) if self_review.unassisted_notes else 0
    effective_words = max(self_review.word_count, notes_words)
    variations = self_review.variation_count

    if not self_review.completed_before_engine:
        return SelfReviewEvaluation(
            valid=False,
            word_count=effective_words,
            variation_count=variations,
            completed_before_engine=False,
            reason="Self-review must be completed before opening the engine (STRK-08).",
        )

    if effective_words >= SELF_REVIEW_MIN_WORDS or variations >= SELF_REVIEW_MIN_VARIATIONS:
        return SelfReviewEvaluation(
            valid=True,
            word_count=effective_words,
            variation_count=variations,
            completed_before_engine=True,
            reason="Valid unassisted self-review (STRK-08).",
        )

    return SelfReviewEvaluation(
        valid=False,
        word_count=effective_words,
        variation_count=variations,
        completed_before_engine=True,
        reason=(
            f"Self-review needs >= {SELF_REVIEW_MIN_WORDS} words or "
            f">= {SELF_REVIEW_MIN_VARIATIONS} variations before engine."
        ),
    )


def compute_weekly_loop_ratio(
    daily_buckets: Mapping[str, DailyActivityBucket],
    *,
    logical_date: date,
    active_phase_id: str,
    distinct_phases_touched: Sequence[str],
    valid_rapid_games_count: int,
) -> WeeklyLoopRatio:
    """Compute rolling 7-day 50/30/20 active-minute cadence + Phase 1 grace (STRK-05)."""
    curr_min = 0
    rapid_min = 0
    review_min = 0
    for offset in range(ROLLING_CADENCE_DAYS):
        day_key = (logical_date - timedelta(days=offset)).isoformat()
        bucket = daily_buckets.get(day_key)
        if bucket is None:
            continue
        curr_min += bucket.curriculum_min
        rapid_min += bucket.rapid_min
        review_min += bucket.review_min

    total_min = curr_min + rapid_min + review_min
    touched_non_p1 = any(phase != "phase_1" for phase in distinct_phases_touched)
    phase1_grace = (
        active_phase_id == "phase_1"
        and not touched_non_p1
        and valid_rapid_games_count < 1
    )

    if total_min <= 0:
        return WeeklyLoopRatio(
            curriculum_pct=0.0,
            rapid_pct=0.0,
            review_pct=0.0,
            balanced=False,
            phase1_grace_active=phase1_grace,
            total_active_minutes_7d=0,
        )

    curr_pct = round((100.0 * curr_min) / total_min, 1)
    rapid_pct = round((100.0 * rapid_min) / total_min, 1)
    review_pct = round((100.0 * review_min) / total_min, 1)

    strict_balanced = (
        CADENCE_CURRICULUM_MIN_PCT <= curr_pct <= CADENCE_CURRICULUM_MAX_PCT
        and CADENCE_RAPID_MIN_PCT <= rapid_pct <= CADENCE_RAPID_MAX_PCT
        and CADENCE_REVIEW_MIN_PCT <= review_pct <= CADENCE_REVIEW_MAX_PCT
    )
    balanced = strict_balanced or (phase1_grace and curr_min > 0)

    return WeeklyLoopRatio(
        curriculum_pct=curr_pct,
        rapid_pct=rapid_pct,
        review_pct=review_pct,
        balanced=balanced,
        phase1_grace_active=phase1_grace,
        total_active_minutes_7d=total_min,
    )


def _update_weekly_cadence_streak(
    *,
    ratio: WeeklyLoopRatio,
    current_streak: int,
    last_cadence_week: str | None,
    logical_date: date,
) -> tuple[int, str | None]:
    """Update weeklyCadenceStreak deterministically per ISO week."""
    current_week = format_iso_week(logical_date)
    week_dist = _iso_week_distance(last_cadence_week, logical_date)

    if ratio.balanced:
        if last_cadence_week is None:
            return 1, current_week
        if last_cadence_week == current_week:
            return max(1, current_streak), current_week
        if week_dist == 1:
            return current_streak + 1, current_week
        return 1, current_week

    if week_dist is not None and week_dist > 1:
        return 0, last_cadence_week
    return current_streak, last_cadence_week


def _advance_elapsed_days(
    state: UserStreakState,
    *,
    logical_date: date,
    rest_days: Sequence[int],
) -> _GapAdvanceResult:
    """Finalize all past local days up to logical_date - 1 (STRK-02, STRK-03, STRK-04)."""
    rest_set = set(rest_days)
    last_qualified = _parse_local_date(state.last_qualified_local_date)
    last_evaluated = _parse_local_date(state.last_evaluated_local_date)

    current_streak = state.current_daily_streak
    shields_dates = list(state.shield_earned_dates)
    shields_avail = state.streak_shields_available
    shields_consumed_run = state.shields_consumed_in_run
    paused_peak = state.paused_peak_streak
    rebound_active = state.rebound_week_active
    rebound_days = state.rebound_qualified_days
    rebound_start = _parse_local_date(state.rebound_window_start_date)

    shields_consumed_now = 0
    soft_reset_applied = False

    anchor: date | None = None
    if last_evaluated is not None and last_qualified is not None:
        anchor = max(last_evaluated, last_qualified)
    elif last_evaluated is not None:
        anchor = last_evaluated
    elif last_qualified is not None:
        anchor = last_qualified

    yesterday = logical_date - timedelta(days=1)
    if anchor is not None and anchor < yesterday:
        day = anchor + timedelta(days=1)
        while day <= yesterday:
            # Expire Rebound Week if the 7-day recovery window elapsed before this day.
            if rebound_active and rebound_start is not None:
                window_end = rebound_start + timedelta(days=REBOUND_WINDOW_DAYS - 1)
                if day > window_end:
                    rebound_active = False
                    rebound_days = 0
                    paused_peak = 0
                    rebound_start = None

            day_bucket = state.daily_buckets.get(day.isoformat())
            day_was_qualified = day_bucket is not None and day_bucket.qualified
            if day_was_qualified:
                day += timedelta(days=1)
                continue

            if day.weekday() in rest_set:
                # STRK-03: Scheduled rest day freezes streak without consuming a shield.
                day += timedelta(days=1)
                continue

            if rebound_active and rebound_start is not None:
                # Inside active 7-day Rebound Week: preserve rebound window & pausedPeakStreak.
                shields_dates, shields_avail = _sync_shield_bank(
                    shields_dates,
                    shields_avail,
                    day,
                )
                if current_streak > 0:
                    shields_dates, shields_avail, used = _consume_shield(
                        shields_dates,
                        shields_avail,
                        day,
                    )
                    if used:
                        shields_consumed_now += 1
                        shields_consumed_run += 1
                    else:
                        current_streak = compute_soft_reset_floor(current_streak)
                day += timedelta(days=1)
                continue

            if current_streak > 0:
                shields_dates, shields_avail, used = _consume_shield(
                    shields_dates,
                    shields_avail,
                    day,
                )
                if used:
                    shields_consumed_now += 1
                    shields_consumed_run += 1
                else:
                    # STRK-04: Soft reset to nearest milestone floor + activate Rebound Week
                    # only when streak actually drops below its current value.
                    floor = compute_soft_reset_floor(current_streak)
                    if floor < current_streak:
                        paused_peak = current_streak
                        current_streak = floor
                        rebound_active = True
                        rebound_days = 0
                        rebound_start = day + timedelta(days=1)
                        shields_consumed_run = 0
                        soft_reset_applied = True

            day += timedelta(days=1)

        last_evaluated = yesterday

    # Check Rebound Week expiration as of logical_date itself.
    if rebound_active and rebound_start is not None:
        window_end = rebound_start + timedelta(days=REBOUND_WINDOW_DAYS - 1)
        if logical_date > window_end:
            rebound_active = False
            rebound_days = 0
            paused_peak = 0
            rebound_start = None

    # Prune expired shields against the rolling 14-day window as of logical_date.
    shields_dates, shields_avail = _sync_shield_bank(
        shields_dates,
        shields_avail,
        logical_date,
    )

    updated = state.model_copy(
        update={
            "current_daily_streak": current_streak,
            "streak_shields_available": shields_avail,
            "shields_consumed_in_run": shields_consumed_run,
            "shield_earned_dates": shields_dates,
            "paused_peak_streak": paused_peak,
            "rebound_week_active": rebound_active,
            "rebound_qualified_days": rebound_days,
            "rebound_window_start_date": (
                rebound_start.isoformat() if rebound_start is not None else None
            ),
            "last_evaluated_local_date": (
                last_evaluated.isoformat() if last_evaluated is not None else None
            ),
        }
    )
    return _GapAdvanceResult(
        state=updated,
        shields_consumed=shields_consumed_now,
        soft_reset_applied=soft_reset_applied,
    )


def _refresh_derived_fields(
    state: UserStreakState,
    user_profile: UserProfile,
    *,
    logical_date: date,
) -> UserStreakState:
    """Recompute rolling 30d buckets, today's fatigue flags, and 50/30/20 ratio."""
    pruned_buckets = _prune_daily_buckets(state.daily_buckets, logical_date)
    today_key = logical_date.isoformat()
    today_bucket = pruned_buckets.get(today_key, DailyActivityBucket())
    today_min = _bucket_total_minutes(today_bucket)

    fatigue_cap = user_profile.settings.fatigue_cap_min
    warning_threshold = min(FATIGUE_SOFT_WARNING_MIN, fatigue_cap)
    fatigue_warning = today_min >= warning_threshold
    fatigue_cap_reached = today_min >= fatigue_cap

    ratio = compute_weekly_loop_ratio(
        pruned_buckets,
        logical_date=logical_date,
        active_phase_id=user_profile.active_phase_id,
        distinct_phases_touched=state.distinct_phases_touched,
        valid_rapid_games_count=state.valid_rapid_games_count,
    )
    cadence_streak, last_cadence_week = _update_weekly_cadence_streak(
        ratio=ratio,
        current_streak=state.weekly_cadence_streak,
        last_cadence_week=state.last_cadence_iso_week,
        logical_date=logical_date,
    )

    return state.model_copy(
        update={
            "daily_buckets": pruned_buckets,
            "daily_active_minutes_today": today_min,
            "fatigue_warning_active": fatigue_warning,
            "fatigue_cap_reached_today": fatigue_cap_reached,
            "weekly_loop_ratio": ratio,
            "weekly_cadence_streak": cadence_streak,
            "last_cadence_iso_week": last_cadence_week,
        }
    )


def project_streak_state(
    stored: UserStreakState | None,
    user_profile: UserProfile,
    *,
    now_utc: datetime,
) -> tuple[UserStreakState, date]:
    """Return a read-only up-to-date projection of UserStreakState (zero DB writes)."""
    base = (
        stored.model_copy(deep=True)
        if stored is not None
        else create_initial_streak_state(user_profile.uid)
    )
    logical_date = resolve_logical_date(now_utc, user_profile.settings.timezone)
    gap = _advance_elapsed_days(
        base,
        logical_date=logical_date,
        rest_days=user_profile.settings.rest_days,
    )
    projected = _refresh_derived_fields(
        gap.state,
        user_profile,
        logical_date=logical_date,
    )
    return projected, logical_date


def _apply_day_qualification(
    state: UserStreakState,
    *,
    logical_date: date,
) -> tuple[UserStreakState, bool, bool]:
    """Record a newly qualified logical day and return (state, shield_earned, rebound_restored)."""
    organic_streak = state.current_daily_streak + 1
    current_streak = organic_streak
    total_active_days = state.total_active_days + 1
    rebound_active = state.rebound_week_active
    rebound_days = state.rebound_qualified_days
    paused_peak = state.paused_peak_streak
    rebound_restored_count = state.rebound_restored_count
    rebound_window_start = state.rebound_window_start_date
    rebound_restored = False

    if rebound_active:
        rebound_days = min(REBOUND_REQUIRED_DAYS, rebound_days + 1)
        if rebound_days >= REBOUND_REQUIRED_DAYS:
            current_streak = max(current_streak, paused_peak)
            rebound_active = False
            rebound_days = 0
            paused_peak = 0
            rebound_window_start = None
            rebound_restored_count += 1
            rebound_restored = True

    longest_streak = max(state.longest_daily_streak, current_streak)

    shield_dates = list(state.shield_earned_dates)
    shields_avail = state.streak_shields_available
    shield_earned = False
    if organic_streak > 0 and organic_streak % SHIELD_EARN_INTERVAL_DAYS == 0:
        shield_dates, shields_avail, shield_earned = _grant_shield(
            shield_dates,
            shields_avail,
            logical_date,
        )

    updated = state.model_copy(
        update={
            "current_daily_streak": current_streak,
            "longest_daily_streak": longest_streak,
            "total_active_days": total_active_days,
            "streak_shields_available": shields_avail,
            "shield_earned_dates": shield_dates,
            "paused_peak_streak": paused_peak,
            "rebound_week_active": rebound_active,
            "rebound_qualified_days": rebound_days,
            "rebound_window_start_date": rebound_window_start,
            "rebound_restored_count": rebound_restored_count,
            "last_qualified_local_date": logical_date.isoformat(),
        }
    )
    return updated, shield_earned, rebound_restored


def apply_curriculum_session_to_streak(
    stored: UserStreakState | None,
    user_profile: UserProfile,
    *,
    module: Module,
    request: CurriculumSessionCreateRequest,
    metrics: SessionScoreMetrics,
    decision: GateDecision,
    now_utc: datetime,
) -> tuple[UserStreakState, StreakDeltaSummary]:
    """Evaluate STRK-01..06 on a non-replay curriculum session completion."""
    _ = metrics
    now_iso = format_utc_iso(now_utc)
    base = (
        stored.model_copy(deep=True)
        if stored is not None
        else create_initial_streak_state(user_profile.uid, now_iso)
    )
    logical_date = resolve_logical_date(now_utc, user_profile.settings.timezone)
    date_key = logical_date.isoformat()

    gap = _advance_elapsed_days(
        base,
        logical_date=logical_date,
        rest_days=user_profile.settings.rest_days,
    )
    working = gap.state

    buckets = dict(working.daily_buckets)
    today_bucket = buckets.get(date_key, DailyActivityBucket()).model_copy(deep=True)

    is_woodpecker_sprint = (
        request.session_type == "woodpecker_sprint"
        or module.exit_gate.rule_type == "woodpecker_sprint"
    )
    prev_today_min = _bucket_total_minutes(today_bucket)
    fatigue_cap = user_profile.settings.fatigue_cap_min
    credit_frozen = (prev_today_min >= fatigue_cap) and (not is_woodpecker_sprint)

    session_min = _duration_sec_to_minutes(request.duration_sec)
    today_bucket.curriculum_min += session_min
    if is_woodpecker_sprint:
        today_bucket.woodpecker_sprint_min += session_min

    distinct_phases = list(working.distinct_phases_touched)
    zero_hang = working.zero_hang_puzzle_streak
    best_zero_hang = working.best_zero_hang_puzzle_streak
    total_puzzles_solved = working.total_calibrated_puzzles_solved
    total_puzzles_correct = working.total_calibrated_puzzles_correct

    newly_qualified = False
    shield_earned = False
    rebound_restored = False

    if not credit_frozen:
        if module.phase_id not in distinct_phases:
            distinct_phases.append(module.phase_id)
            distinct_phases.sort()

        if module.primary_mode in {
            "PUZZLE_GUIDED",
            "PUZZLE_DIAGNOSTIC",
            "WOODPECKER_ITEM",
            "WOODPECKER_DRILL",
        }:
            attempted = len(request.attempts)
            correct = sum(
                1 for item in request.attempts if item.solved and not item.timed_out
            )
            today_bucket.calibrated_puzzles_solved += attempted
            today_bucket.calibrated_puzzles_correct += correct
            total_puzzles_solved += attempted
            total_puzzles_correct += correct

            for item in request.attempts:
                clean = (
                    item.solved
                    and not item.timed_out
                    and not item.blundered
                    and item.mistakes_count == 0
                )
                if clean:
                    zero_hang += 1
                    best_zero_hang = max(best_zero_hang, zero_hang)
                else:
                    zero_hang = 0

        if request.completed_lesson or decision.session_cleared or decision.passed_gate:
            today_bucket.lessons_completed += 1

        was_qualified = today_bucket.qualified
        if not was_qualified and is_day_qualified(today_bucket):
            today_bucket.qualified = True
            newly_qualified = True

    buckets[date_key] = today_bucket
    working = working.model_copy(
        update={
            "distinct_phases_touched": distinct_phases,
            "zero_hang_puzzle_streak": zero_hang,
            "best_zero_hang_puzzle_streak": best_zero_hang,
            "total_calibrated_puzzles_solved": total_puzzles_solved,
            "total_calibrated_puzzles_correct": total_puzzles_correct,
            "daily_buckets": buckets,
            "updated_at": now_iso,
        }
    )

    if newly_qualified:
        working, shield_earned, rebound_restored = _apply_day_qualification(
            working,
            logical_date=logical_date,
        )

    final_state = _refresh_derived_fields(
        working,
        user_profile,
        logical_date=logical_date,
    ).model_copy(update={"updated_at": now_iso})

    delta = StreakDeltaSummary(
        logical_date=date_key,
        qualified_today=final_state.daily_buckets.get(
            date_key,
            DailyActivityBucket(),
        ).qualified,
        newly_qualified_today=newly_qualified,
        current_daily_streak=final_state.current_daily_streak,
        longest_daily_streak=final_state.longest_daily_streak,
        streak_shields_available=final_state.streak_shields_available,
        shield_earned_today=shield_earned,
        shields_consumed_on_gap=gap.shields_consumed,
        soft_reset_applied=gap.soft_reset_applied,
        rebound_week_active=final_state.rebound_week_active,
        rebound_restored=rebound_restored,
        daily_active_minutes_today=final_state.daily_active_minutes_today,
        fatigue_warning_active=final_state.fatigue_warning_active,
        fatigue_cap_reached_today=final_state.fatigue_cap_reached_today,
        credit_frozen_by_fatigue=credit_frozen,
        woodpecker_sprint_exempt=is_woodpecker_sprint,
    )
    return final_state, delta


def _estimate_game_active_minutes(
    game: GameRecord,
    duration_sec: int | None,
) -> int:
    """Resolve active minutes for a saved game from explicit durationSec or move count."""
    if duration_sec is not None:
        return _duration_sec_to_minutes(duration_sec)
    if game.mode == "rapid_training":
        if game.moves_count <= 0:
            return 0
        return max(5, min(30, int(round(game.moves_count * 0.5))))
    if game.moves_count > 0:
        return max(1, min(15, int(round(game.moves_count * 0.3))))
    return 1 if game.pgn.strip() else 0


def _estimate_self_review_minutes(review_eval: SelfReviewEvaluation) -> int:
    """Estimate active self-review minutes for a valid STRK-08 submission."""
    if not review_eval.valid:
        return 0
    estimated = int(round(review_eval.word_count / 30.0)) + (review_eval.variation_count * 2)
    return max(5, min(30, estimated))


def _add_scores_5d(acc: Scores5DSum, scores: Scores5D) -> Scores5DSum:
    """Accumulate a game's 5D scores into a daily bucket Scores5DSum."""
    return Scores5DSum(
        material=acc.material + scores.material,
        tactics=acc.tactics + scores.tactics,
        calculation=acc.calculation + scores.calculation,
        king_safety=acc.king_safety + scores.king_safety,
        tempo=acc.tempo + scores.tempo,
    )


def apply_game_to_streak(
    stored: UserStreakState | None,
    user_profile: UserProfile,
    *,
    game: GameRecord,
    duration_sec: int | None,
    now_utc: datetime,
) -> tuple[UserStreakState, StreakDeltaSummary]:
    """Evaluate STRK-05..08 on a saved game (POST /api/games)."""
    now_iso = format_utc_iso(now_utc)
    base = (
        stored.model_copy(deep=True)
        if stored is not None
        else create_initial_streak_state(user_profile.uid, now_iso)
    )
    logical_date = resolve_logical_date(now_utc, user_profile.settings.timezone)
    date_key = logical_date.isoformat()

    gap = _advance_elapsed_days(
        base,
        logical_date=logical_date,
        rest_days=user_profile.settings.rest_days,
    )
    working = gap.state

    existing_entry = next(
        (item for item in working.recent_game_results if item.game_id == game.game_id),
        None,
    )
    is_duplicate_game = existing_entry is not None

    rapid_eval = evaluate_rapid_game_validity(game, working, logical_date)
    review_eval = evaluate_self_review(game.self_review)

    buckets = dict(working.daily_buckets)
    today_bucket = buckets.get(date_key, DailyActivityBucket()).model_copy(deep=True)
    prev_today_min = _bucket_total_minutes(today_bucket)
    fatigue_cap = user_profile.settings.fatigue_cap_min
    credit_frozen = prev_today_min >= fatigue_cap

    valid_rapid_count = working.valid_rapid_games_count
    valid_review_count = working.valid_self_reviews_count
    void_week = working.void_disconnect_iso_week
    void_count = working.void_disconnect_count_in_week

    if not is_duplicate_game:
        game_min = _estimate_game_active_minutes(game, duration_sec)
        if game.mode == "rapid_training" or rapid_eval.is_rapid_candidate:
            if rapid_eval.valid:
                today_bucket.rapid_min += game_min
        elif game.mode in {"etude", "sandbox"}:
            today_bucket.curriculum_min += game_min
        else:
            today_bucket.rapid_min += game_min

        if not credit_frozen:
            today_bucket.scores_5d_sum = _add_scores_5d(
                today_bucket.scores_5d_sum,
                game.scores_5d,
            )
            today_bucket.scores_5d_count += 1
            if rapid_eval.is_rapid_candidate:
                void_week = rapid_eval.next_void_week
                void_count = rapid_eval.next_void_count
            if rapid_eval.valid:
                valid_rapid_count += 1

    # Credit STRK-08 self-review once per game (supports post-game review attachment).
    review_already_credited = (
        existing_entry is not None and existing_entry.self_review_valid
    )
    if review_eval.valid and not review_already_credited:
        today_bucket.review_min += _estimate_self_review_minutes(review_eval)
        if not credit_frozen:
            valid_review_count += 1

    recent_results = [
        item for item in working.recent_game_results if item.game_id != game.game_id
    ]
    recent_results.append(
        RecentGameTelemetry(
            game_id=game.game_id,
            mode=game.mode,
            result=game.result,
            moves_count=game.moves_count,
            rapid_valid=(
                existing_entry.rapid_valid if is_duplicate_game else rapid_eval.valid
            ),
            self_review_valid=review_already_credited or review_eval.valid,
            void_disconnect=game.void_disconnect,
            void_disconnect_forgiven=(
                existing_entry.void_disconnect_forgiven
                if is_duplicate_game
                else rapid_eval.void_disconnect_forgiven
            ),
            saved_at=game.saved_at or now_iso,
        )
    )
    recent_results = recent_results[-MAX_RECENT_GAME_RESULTS:]

    buckets[date_key] = today_bucket
    working = working.model_copy(
        update={
            "valid_rapid_games_count": valid_rapid_count,
            "valid_self_reviews_count": valid_review_count,
            "void_disconnect_iso_week": void_week,
            "void_disconnect_count_in_week": void_count,
            "recent_game_results": recent_results,
            "daily_buckets": buckets,
            "updated_at": now_iso,
        }
    )

    final_state = _refresh_derived_fields(
        working,
        user_profile,
        logical_date=logical_date,
    ).model_copy(update={"updated_at": now_iso})

    delta = StreakDeltaSummary(
        logical_date=date_key,
        qualified_today=final_state.daily_buckets.get(
            date_key,
            DailyActivityBucket(),
        ).qualified,
        newly_qualified_today=False,
        current_daily_streak=final_state.current_daily_streak,
        longest_daily_streak=final_state.longest_daily_streak,
        streak_shields_available=final_state.streak_shields_available,
        shield_earned_today=False,
        shields_consumed_on_gap=gap.shields_consumed,
        soft_reset_applied=gap.soft_reset_applied,
        rebound_week_active=final_state.rebound_week_active,
        rebound_restored=False,
        daily_active_minutes_today=final_state.daily_active_minutes_today,
        fatigue_warning_active=final_state.fatigue_warning_active,
        fatigue_cap_reached_today=final_state.fatigue_cap_reached_today,
        credit_frozen_by_fatigue=credit_frozen,
        woodpecker_sprint_exempt=False,
        rapid_game_valid=rapid_eval.valid if rapid_eval.is_rapid_candidate else None,
        self_review_valid=review_eval.valid if game.self_review is not None else None,
    )
    return final_state, delta


def build_gamification_summary(
    user_profile: UserProfile,
    stored_streak: UserStreakState | None,
    stored_achievements: Sequence[UserAchievementRecord],
    catalog: CurriculumCatalog,
    *,
    now_utc: datetime,
) -> GamificationSummaryResponse:
    """Combine projected UserStreakState with static 32-badge catalog & stored progress."""
    projected_streak, logical_date = project_streak_state(
        stored_streak,
        user_profile,
        now_utc=now_utc,
    )
    ach_by_id: dict[str, UserAchievementRecord] = {
        rec.badge_id: rec for rec in stored_achievements
    }

    items: list[AchievementSummaryItem] = []
    unlocked_count = 0
    for badge in sorted(catalog.badges, key=lambda spec: spec.order):
        stored_rec = ach_by_id.get(badge.badge_id)
        unlocked = stored_rec.unlocked if stored_rec is not None else False
        if unlocked:
            unlocked_count += 1
        items.append(
            AchievementSummaryItem(
                badge_id=badge.badge_id,
                family=badge.family,
                tier_rank=badge.tier_rank,
                order=badge.order,
                title=badge.title,
                description=badge.description,
                criteria_code=badge.criteria_code,
                target_threshold=badge.target_threshold,
                playable_in_release=badge.playable_in_release,
                icon_key=badge.icon_key,
                progress_value=(
                    stored_rec.progress_value if stored_rec is not None else 0.0
                ),
                unlocked=unlocked,
                unlocked_at=stored_rec.unlocked_at if stored_rec is not None else None,
            )
        )

    return GamificationSummaryResponse(
        uid=user_profile.uid,
        logical_date=logical_date.isoformat(),
        timezone=user_profile.settings.timezone,
        rest_days=list(user_profile.settings.rest_days),
        daily_goal_min=user_profile.settings.daily_goal_min,
        fatigue_cap_min=user_profile.settings.fatigue_cap_min,
        streak=projected_streak,
        achievements=items,
        unlocked_count=unlocked_count,
        total_badges=len(items),
    )
