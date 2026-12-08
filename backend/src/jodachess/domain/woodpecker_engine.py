"""Deterministic Woodpecker Method 7-cycle compression engine (#69, REQ-WP-001)."""

from __future__ import annotations

import math
from collections.abc import Iterable, Mapping, Sequence
from dataclasses import dataclass
from datetime import datetime, timedelta, timezone

from jodachess.domain.exceptions import InvalidQueryError
from jodachess.domain.models import (
    WoodpeckerBatchCreateRequest,
    WoodpeckerBatchResponse,
    WoodpeckerCycleRecord,
    WoodpeckerCyclesListResponse,
    WoodpeckerCycleStatus,
    WoodpeckerPuzzleAttempt,
    WoodpeckerWindowSpec,
)

WOODPECKER_TOTAL_CYCLES: int = 7
WOODPECKER_DEFAULT_DECK_SIZE: int = 700
WOODPECKER_BOTTLENECK_TOP_PCT: float = 0.15
WOODPECKER_MAX_BOTTLENECK_IDS: int = 150
WOODPECKER_BLIND_GUESS_MS_THRESHOLD: int = 1500
WOODPECKER_BLIND_GUESS_STREAK_ALERT: int = 3
WOODPECKER_OUTLIER_MS_THRESHOLD: int = 15_000
WOODPECKER_SINGLE_DAY_MIN_ACCURACY_PCT: float = 85.0

WOODPECKER_TARGET_WINDOW_HOURS: Mapping[int, int] = {
    1: 672,  # 28 days
    2: 336,  # 14 days
    3: 168,  # 7 days
    4: 84,   # 3.5 days
    5: 48,   # 48 hours
    6: 24,   # 24 hours (Single-Day Sprint)
    7: 6,    # 6 hours (Final Peak Single-Day Sprint)
}

WOODPECKER_TARGET_ACCURACY_PCT: Mapping[int, float] = {
    1: 75.0,
    2: 80.0,
    3: 80.0,
    4: 80.0,
    5: 83.0,
    6: 85.0,
    7: 85.0,
}


@dataclass(frozen=True)
class WoodpeckerBatchPlan:
    """Pure domain plan returned by plan_woodpecker_batch for storage execution."""

    cycle: WoodpeckerCycleRecord
    response: WoodpeckerBatchResponse
    should_write: bool


def format_woodpecker_doc_id(uid: str, cycle_number: int) -> str:
    """Return canonical Firestore doc ID `{uid}__c{cycleNumber}` (REQ-WP-001)."""
    validated = validate_cycle_number(cycle_number)
    return f"{uid}__c{validated}"


def validate_cycle_number(cycle_number: int) -> int:
    """Validate that cycle_number is an integer between 1 and 7 inclusive."""
    if isinstance(cycle_number, bool) or cycle_number not in WOODPECKER_TARGET_WINDOW_HOURS:
        raise InvalidQueryError(
            f"Invalid cycleNumber '{cycle_number}'. Must be an integer between 1 and 7."
        )
    return cycle_number


def get_target_window_hours(cycle_number: int) -> int:
    """Return the compression window ceiling in hours for Cycles 1..7."""
    validated = validate_cycle_number(cycle_number)
    return WOODPECKER_TARGET_WINDOW_HOURS[validated]


def get_window_compression_factor(cycle_number: int) -> float:
    """Return compression multiplier relative to Cycle 1's 672h baseline window."""
    target_hours = get_target_window_hours(cycle_number)
    return round(WOODPECKER_TARGET_WINDOW_HOURS[1] / target_hours, 2)


def list_window_specs() -> list[WoodpeckerWindowSpec]:
    """Return static compression window specifications for Cycles 1..7."""
    return [
        WoodpeckerWindowSpec(
            cycle_number=cycle_num,
            target_window_hours=WOODPECKER_TARGET_WINDOW_HOURS[cycle_num],
            target_accuracy_pct=WOODPECKER_TARGET_ACCURACY_PCT[cycle_num],
            window_compression_factor=get_window_compression_factor(cycle_num),
        )
        for cycle_num in range(1, WOODPECKER_TOTAL_CYCLES + 1)
    ]


def parse_utc_iso_timestamp(iso_str: str) -> datetime:
    """Parse an ISO-8601 UTC timestamp string into an aware UTC datetime."""
    cleaned = iso_str.strip()
    if cleaned.endswith("Z"):
        cleaned = f"{cleaned[:-1]}+00:00"
    parsed = datetime.fromisoformat(cleaned)
    if parsed.tzinfo is None:
        return parsed.replace(tzinfo=timezone.utc)
    return parsed.astimezone(timezone.utc)


def format_utc_iso_timestamp(dt: datetime) -> str:
    """Format an aware UTC datetime as canonical ISO-8601 `...Z`."""
    utc_dt = dt.astimezone(timezone.utc) if dt.tzinfo else dt.replace(tzinfo=timezone.utc)
    return utc_dt.strftime("%Y-%m-%dT%H:%M:%SZ")


def compute_window_deadline(started_at: str, target_window_hours: int) -> tuple[str, datetime]:
    """Compute the UTC ISO-8601 deadline and datetime for a cycle start time."""
    started_dt = parse_utc_iso_timestamp(started_at)
    deadline_dt = started_dt + timedelta(hours=target_window_hours)
    return format_utc_iso_timestamp(deadline_dt), deadline_dt


def compute_accuracy_pct(correct_count: int, completed_count: int) -> float:
    """Compute cycle accuracy percentage rounded to 1 decimal place."""
    if completed_count <= 0:
        return 0.0
    return round(100.0 * correct_count / completed_count, 1)


def compute_avg_solve_time_sec(active_elapsed_sec: int, completed_count: int) -> float:
    """Compute average active solving seconds per completed puzzle."""
    if completed_count <= 0 or active_elapsed_sec <= 0:
        return 0.0
    return round(active_elapsed_sec / completed_count, 2)


def compute_speed_compression_ratio(
    cycle_number: int,
    avg_solve_time_sec: float,
    cycle1_baseline_avg_sec: float | None,
) -> float | None:
    """Compute solving-speed compression multiplier relative to Cycle 1 baseline."""
    if avg_solve_time_sec <= 0.0:
        return None
    if cycle_number == 1:
        return 1.0
    if cycle1_baseline_avg_sec is None or cycle1_baseline_avg_sec <= 0.0:
        return None
    return round(cycle1_baseline_avg_sec / avg_solve_time_sec, 2)


def is_attempt_first_try_correct(attempt: WoodpeckerPuzzleAttempt) -> bool:
    """Return True when the puzzle was solved cleanly on the first attempt."""
    return attempt.solved and attempt.first_try


def is_attempt_blind_guess(attempt: WoodpeckerPuzzleAttempt) -> bool:
    """Detect blind-guessing spam (<1.5s wrong move or explicit client flag)."""
    if attempt.blind_guess_flagged:
        return True
    had_mistake = (not is_attempt_first_try_correct(attempt)) or (
        attempt.wrong_moves_count > 0
    )
    return had_mistake and attempt.time_spent_ms < WOODPECKER_BLIND_GUESS_MS_THRESHOLD


def extract_bottleneck_ids(
    exercise_timings_ms: Mapping[str, int],
    missed_exercise_ids: Iterable[str],
    *,
    top_pct: float = WOODPECKER_BOTTLENECK_TOP_PCT,
    max_ids: int = WOODPECKER_MAX_BOTTLENECK_IDS,
) -> list[str]:
    """Extract slowest 15% + missed exerciseIds (deterministic, capped <= 150)."""
    if max_ids <= 0:
        return []
    unique_missed = set(missed_exercise_ids)
    ordered_missed = sorted(
        unique_missed,
        key=lambda eid: (-exercise_timings_ms.get(eid, 0), eid),
    )

    total_timed = len(exercise_timings_ms)
    slow_count = math.ceil(total_timed * top_pct) if total_timed > 0 and top_pct > 0 else 0
    slowest_ids = [
        eid
        for eid, _ in sorted(
            exercise_timings_ms.items(),
            key=lambda pair: (-pair[1], pair[0]),
        )[:slow_count]
    ]

    merged: list[str] = []
    seen: set[str] = set()
    for eid in ordered_missed:
        if eid not in seen:
            merged.append(eid)
            seen.add(eid)
            if len(merged) >= max_ids:
                return merged
    for eid in slowest_ids:
        if eid not in seen:
            merged.append(eid)
            seen.add(eid)
            if len(merged) >= max_ids:
                return merged
    return merged


def resolve_bottleneck_priority_ids(
    stored_cycles: Sequence[WoodpeckerCycleRecord],
    *,
    module_id: str,
) -> list[str]:
    """Return ordered live Bottleneck Queue IDs for WP-5.2.2 or WP-5.3.3 (#72)."""
    ordered = sorted(stored_cycles, key=lambda item: item.cycle_number, reverse=True)
    source = next(
        (
            item
            for item in ordered
            if item.exercise_timings_ms or item.missed_exercise_ids or item.bottleneck_ids
        ),
        None,
    )
    if source is None:
        return []

    timings = source.exercise_timings_ms
    if module_id == "wp_5_3_3":
        outliers = [
            eid
            for eid, ms in sorted(
                timings.items(),
                key=lambda pair: (-pair[1], pair[0]),
            )
            if ms > WOODPECKER_OUTLIER_MS_THRESHOLD
        ]
        missed = sorted(
            set(source.missed_exercise_ids),
            key=lambda eid: (-timings.get(eid, 0), eid),
        )
        merged: list[str] = []
        seen: set[str] = set()
        for eid in (*outliers, *missed):
            if eid not in seen:
                merged.append(eid)
                seen.add(eid)
                if len(merged) >= WOODPECKER_MAX_BOTTLENECK_IDS:
                    break
        return merged

    extracted = extract_bottleneck_ids(timings, source.missed_exercise_ids)
    if extracted:
        return extracted
    return list(source.bottleneck_ids[:WOODPECKER_MAX_BOTTLENECK_IDS])


def _resolve_cycle1_baseline(
    cycle1: WoodpeckerCycleRecord | None,
) -> tuple[float | None, float | None]:
    """Extract (avg_solve_time_sec, accuracy_pct) baseline from Cycle 1 when available."""
    if cycle1 is None or cycle1.completed_count <= 0:
        return None, None
    avg_sec = (
        cycle1.avg_solve_time_sec
        if cycle1.avg_solve_time_sec > 0.0
        else compute_avg_solve_time_sec(cycle1.active_elapsed_sec, cycle1.completed_count)
    )
    return (avg_sec if avg_sec > 0.0 else None), cycle1.accuracy_pct


def project_woodpecker_cycle(
    cycle: WoodpeckerCycleRecord,
    *,
    now_utc: datetime,
    cycle1_baseline_avg_sec: float | None = None,
) -> WoodpeckerCycleRecord:
    """Project live deadline countdown, expiration status, and speed ratio (0 writes)."""
    target_hours = get_target_window_hours(cycle.cycle_number)
    deadline_iso, deadline_dt = compute_window_deadline(cycle.started_at, target_hours)
    remaining_sec = max(0, int((deadline_dt - now_utc).total_seconds()))

    projected_status: WoodpeckerCycleStatus = cycle.status
    if projected_status == "in_progress" and now_utc > deadline_dt:
        projected_status = "expired"
        remaining_sec = 0
    elif projected_status == "completed":
        remaining_sec = 0

    avg_sec = compute_avg_solve_time_sec(cycle.active_elapsed_sec, cycle.completed_count)
    speed_ratio = compute_speed_compression_ratio(
        cycle.cycle_number,
        avg_sec,
        cycle1_baseline_avg_sec,
    )
    return cycle.model_copy(
        update={
            "status": projected_status,
            "target_window_hours": target_hours,
            "avg_solve_time_sec": avg_sec,
            "speed_compression_ratio": speed_ratio,
            "window_deadline_at": deadline_iso,
            "window_remaining_sec": remaining_sec,
        }
    )


def plan_woodpecker_batch(
    *,
    uid: str,
    cycle_number: int,
    request: WoodpeckerBatchCreateRequest,
    existing_cycle: WoodpeckerCycleRecord | None,
    cycle1_cycle: WoodpeckerCycleRecord | None,
    now_iso: str,
) -> WoodpeckerBatchPlan:
    """Evaluate a batched Woodpecker checkpoint idempotently without I/O side effects."""
    validated_cycle = validate_cycle_number(cycle_number)
    target_hours = get_target_window_hours(validated_cycle)
    compression_factor = get_window_compression_factor(validated_cycle)
    now_utc = parse_utc_iso_timestamp(now_iso)
    cycle1_avg_sec, cycle1_acc_pct = _resolve_cycle1_baseline(
        None if validated_cycle == 1 else cycle1_cycle
    )

    # 1. Idempotent replay check (0 writes) — applies before state guards.
    if (
        existing_cycle is not None
        and not request.reset_cycle
        and (
            request.batch_id == existing_cycle.last_batch_id
            or request.batch_id in existing_cycle.processed_batch_ids
        )
    ):
        projected = project_woodpecker_cycle(
            existing_cycle,
            now_utc=now_utc,
            cycle1_baseline_avg_sec=cycle1_avg_sec,
        )
        batch_correct = sum(1 for item in request.attempts if is_attempt_first_try_correct(item))
        batch_blind = sum(1 for item in request.attempts if is_attempt_blind_guess(item))
        acc_delta = (
            round(projected.accuracy_pct - cycle1_acc_pct, 1)
            if cycle1_acc_pct is not None
            else None
        )
        return WoodpeckerBatchPlan(
            cycle=projected,
            response=WoodpeckerBatchResponse(
                cycle=projected,
                batch_id=request.batch_id,
                idempotent_replay=True,
                accepted_attempts_count=0,
                duplicate_exercises_skipped=len(request.attempts),
                batch_correct_count=batch_correct,
                batch_accuracy_pct=compute_accuracy_pct(batch_correct, len(request.attempts)),
                blind_guess_detected_in_batch=batch_blind,
                blind_guess_warning=False,
                cycle_completed_now=False,
                cycle_expired_now=False,
                window_compression_factor=compression_factor,
                accuracy_delta_vs_cycle1=acc_delta,
                recorded_at=projected.updated_at,
            ),
            should_write=False,
        )

    # 2. Initialize or validate existing cycle state.
    if existing_cycle is None or request.reset_cycle:
        base_started_at = now_iso
        deck_size = request.deck_size
        completed_count = 0
        correct_count = 0
        active_elapsed_sec = 0
        batch_checkpoints_count = 0
        processed_batch_ids: list[str] = []
        missed_ids: set[str] = set()
        timings_ms: dict[str, int] = {}
        blind_guess_count = 0
    else:
        if existing_cycle.status == "completed":
            raise InvalidQueryError(
                f"Woodpecker cycle {validated_cycle} is already completed; "
                "pass resetCycle=true to start a new run."
            )
        if existing_cycle.status == "expired":
            raise InvalidQueryError(
                f"Woodpecker cycle {validated_cycle} has expired; "
                "pass resetCycle=true to restart the compression window."
            )
        if request.deck_size != existing_cycle.deck_size:
            raise InvalidQueryError(
                f"Woodpecker cycle {validated_cycle} is locked to deckSize="
                f"{existing_cycle.deck_size} (got {request.deck_size})."
            )
        base_started_at = existing_cycle.started_at
        deck_size = existing_cycle.deck_size
        completed_count = existing_cycle.completed_count
        correct_count = existing_cycle.correct_count
        active_elapsed_sec = existing_cycle.active_elapsed_sec
        batch_checkpoints_count = existing_cycle.batch_checkpoints_count
        processed_batch_ids = list(existing_cycle.processed_batch_ids)
        missed_ids = set(existing_cycle.missed_exercise_ids)
        timings_ms = dict(existing_cycle.exercise_timings_ms)
        blind_guess_count = existing_cycle.blind_guess_count

    # 3. Filter duplicate exerciseIds already recorded in this cycle & enforce deckSize cap.
    new_attempts: list[WoodpeckerPuzzleAttempt] = []
    duplicates_skipped = 0
    for attempt in request.attempts:
        if attempt.exercise_id in timings_ms:
            duplicates_skipped += 1
            continue
        new_attempts.append(attempt)

    remaining_slots = deck_size - completed_count
    if len(new_attempts) > remaining_slots:
        raise InvalidQueryError(
            f"Batch contains {len(new_attempts)} new attempts, exceeding remaining "
            f"deck capacity ({remaining_slots} of {deck_size})."
        )

    # 4. Score batch attempts, blind-guess streaks, and timing telemetry.
    batch_correct = 0
    batch_blind = 0
    max_blind_streak = 0
    cur_blind_streak = 0
    batch_time_ms = 0

    for attempt in new_attempts:
        first_try_ok = is_attempt_first_try_correct(attempt)
        blind_guess = is_attempt_blind_guess(attempt)
        timings_ms[attempt.exercise_id] = attempt.time_spent_ms
        batch_time_ms += attempt.time_spent_ms
        if first_try_ok:
            batch_correct += 1
        else:
            missed_ids.add(attempt.exercise_id)
        if blind_guess:
            batch_blind += 1
            cur_blind_streak += 1
            if cur_blind_streak > max_blind_streak:
                max_blind_streak = cur_blind_streak
        else:
            cur_blind_streak = 0

    completed_count += len(new_attempts)
    correct_count += batch_correct
    blind_guess_count += batch_blind
    batch_elapsed_sec = (
        request.active_elapsed_sec
        if request.active_elapsed_sec is not None
        else round(batch_time_ms / 1000)
    )
    active_elapsed_sec += batch_elapsed_sec
    batch_checkpoints_count += 1
    if request.batch_id not in processed_batch_ids:
        processed_batch_ids.append(request.batch_id)

    accuracy_pct = compute_accuracy_pct(correct_count, completed_count)
    avg_solve_time_sec = compute_avg_solve_time_sec(active_elapsed_sec, completed_count)
    speed_ratio = compute_speed_compression_ratio(
        validated_cycle,
        avg_solve_time_sec,
        cycle1_avg_sec,
    )
    bottleneck_ids = extract_bottleneck_ids(timings_ms, missed_ids)

    deadline_iso, deadline_dt = compute_window_deadline(base_started_at, target_hours)
    is_expired = now_utc > deadline_dt
    cycle_completed_now = False
    cycle_expired_now = False
    completed_at: str | None = None

    if is_expired:
        status_value: WoodpeckerCycleStatus = "expired"
        cycle_expired_now = True
        remaining_sec = 0
    elif completed_count >= deck_size:
        status_value = "completed"
        cycle_completed_now = True
        completed_at = now_iso
        remaining_sec = 0
    else:
        status_value = "in_progress"
        remaining_sec = max(0, int((deadline_dt - now_utc).total_seconds()))

    updated_cycle = WoodpeckerCycleRecord(
        id=format_woodpecker_doc_id(uid, validated_cycle),
        uid=uid,
        cycle_number=validated_cycle,
        status=status_value,
        deck_size=deck_size,
        completed_count=completed_count,
        correct_count=correct_count,
        accuracy_pct=accuracy_pct,
        target_window_hours=target_hours,
        active_elapsed_sec=active_elapsed_sec,
        batch_checkpoints_count=batch_checkpoints_count,
        bottleneck_ids=bottleneck_ids,
        started_at=base_started_at,
        completed_at=completed_at,
        updated_at=now_iso,
        last_batch_id=request.batch_id,
        processed_batch_ids=processed_batch_ids,
        missed_exercise_ids=sorted(missed_ids),
        exercise_timings_ms=timings_ms,
        blind_guess_count=blind_guess_count,
        avg_solve_time_sec=avg_solve_time_sec,
        speed_compression_ratio=speed_ratio,
        window_deadline_at=deadline_iso,
        window_remaining_sec=remaining_sec,
    )

    acc_delta = (
        round(accuracy_pct - cycle1_acc_pct, 1)
        if cycle1_acc_pct is not None
        else None
    )
    blind_warning = max_blind_streak >= WOODPECKER_BLIND_GUESS_STREAK_ALERT

    response = WoodpeckerBatchResponse(
        cycle=updated_cycle,
        batch_id=request.batch_id,
        idempotent_replay=False,
        accepted_attempts_count=len(new_attempts),
        duplicate_exercises_skipped=duplicates_skipped,
        batch_correct_count=batch_correct,
        batch_accuracy_pct=compute_accuracy_pct(batch_correct, len(new_attempts)),
        blind_guess_detected_in_batch=batch_blind,
        blind_guess_warning=blind_warning,
        cycle_completed_now=cycle_completed_now,
        cycle_expired_now=cycle_expired_now,
        window_compression_factor=compression_factor,
        accuracy_delta_vs_cycle1=acc_delta,
        recorded_at=now_iso,
    )
    return WoodpeckerBatchPlan(cycle=updated_cycle, response=response, should_write=True)


def is_single_day_sprint_verified(
    stored_cycles: Sequence[WoodpeckerCycleRecord],
) -> bool:
    """Return True when Cycle 6 or 7 is completed with >=85% accuracy (REQ-WP-004)."""
    return any(
        item.cycle_number in {6, 7}
        and item.status == "completed"
        and item.accuracy_pct >= WOODPECKER_SINGLE_DAY_MIN_ACCURACY_PCT
        for item in stored_cycles
    )


def build_woodpecker_cycles_list_response(
    stored_cycles: Sequence[WoodpeckerCycleRecord],
    *,
    now_utc: datetime,
) -> WoodpeckerCyclesListResponse:
    """Build projected GET /api/woodpecker/cycles summary ordered cycleNumber DESC."""
    cycle1 = next((item for item in stored_cycles if item.cycle_number == 1), None)
    cycle1_avg_sec, _ = _resolve_cycle1_baseline(cycle1)

    projected = [
        project_woodpecker_cycle(
            item,
            now_utc=now_utc,
            cycle1_baseline_avg_sec=cycle1_avg_sec,
        )
        for item in stored_cycles
    ]
    projected.sort(key=lambda item: item.cycle_number, reverse=True)

    active_cycle = next(
        (item.cycle_number for item in projected if item.status == "in_progress"),
        None,
    )
    completed_cycles = [item for item in projected if item.status == "completed"]
    latest_completed = completed_cycles[0].cycle_number if completed_cycles else None

    if active_cycle is not None:
        recommended_next = active_cycle
    elif latest_completed is not None:
        recommended_next = min(WOODPECKER_TOTAL_CYCLES, latest_completed + 1)
    else:
        recommended_next = 1

    bottleneck_queue_ids: list[str] = []
    for item in projected:
        if item.bottleneck_ids:
            bottleneck_queue_ids = list(item.bottleneck_ids)
            break

    ratios = [
        item.speed_compression_ratio
        for item in projected
        if item.speed_compression_ratio is not None
    ]
    best_ratio = max(ratios) if ratios else None

    single_day_verified = is_single_day_sprint_verified(projected)

    return WoodpeckerCyclesListResponse(
        cycles=projected,
        active_cycle_number=active_cycle,
        latest_completed_cycle_number=latest_completed,
        recommended_next_cycle_number=recommended_next,
        total_cycles=WOODPECKER_TOTAL_CYCLES,
        target_windows=list_window_specs(),
        bottleneck_queue_ids=bottleneck_queue_ids,
        cycle1_baseline_avg_sec=cycle1_avg_sec,
        best_speed_compression_ratio=best_ratio,
        single_day_sprint_verified=single_day_verified,
    )
