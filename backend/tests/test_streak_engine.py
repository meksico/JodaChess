"""Unit & integration tests for Story #43: Streak Engine (STRK-01..08) & Gamification API."""

from __future__ import annotations

from datetime import date, datetime, timedelta, timezone

import pytest
from fastapi.testclient import TestClient

import jodachess.presentation.app as app_module
from jodachess.adapters.deterministic_coach import DeterministicCoachAdapter
from jodachess.adapters.dev_auth import DevAuthAdapter
from jodachess.adapters.firestore_storage import FirestoreStorageAdapter
from jodachess.adapters.memory_storage import InMemoryStorageAdapter
from jodachess.adapters.static_catalog import StaticJsonCatalogAdapter
from jodachess.config import Settings
from jodachess.domain.catalog_schemas import (
    GateRule,
    LocalizedText,
    SkillWeights5D,
    StarRubric,
)
from jodachess.domain.curriculum_catalog import Module
from jodachess.domain.models import (
    CurriculumExerciseAttempt,
    CurriculumSessionCreateRequest,
    DailyActivityBucket,
    GameRecord,
    Scores5D,
    SelfReviewPayload,
    UserAchievementRecord,
    UserProfile,
    UserSettings,
    UserStreakState,
)
from jodachess.domain.progression_gate import GateDecision, SessionScoreMetrics
from jodachess.domain.streak_engine import (
    apply_curriculum_session_to_streak,
    apply_game_to_streak,
    compute_soft_reset_floor,
    evaluate_rapid_game_validity,
    evaluate_self_review,
    is_day_qualified,
    project_streak_state,
    resolve_logical_date,
)
from jodachess.ports.storage import StoragePort
from jodachess.presentation.app import create_app
from jodachess.presentation.dependencies import AppContainer
from tests.test_firebase_and_firestore import _FakeFirestoreClient


def _make_user(
    *,
    uid: str = "dev-streak-tester",
    tz: str = "UTC",
    rest_days: list[int] | None = None,
    fatigue_cap_min: int = 90,
    active_phase_id: str = "phase_1",
) -> UserProfile:
    """Create a typed UserProfile fixture with customizable timezone/schedule."""
    return UserProfile(
        uid=uid,
        email="streak@jodachess.local",
        display_name="Streak Tester",
        is_admin=False,
        active_phase_id=active_phase_id,
        settings=UserSettings(
            timezone=tz,
            rest_days=rest_days if rest_days is not None else [6],
            daily_goal_min=20,
            fatigue_cap_min=fatigue_cap_min,
        ),
    )


def _make_module(
    *,
    module_id: str = "mg_1_1_1",
    phase_id: str = "phase_1",
    primary_mode: str = "SANDBOX_DRILL",
    rule_type: str = "min_score",
) -> Module:
    """Create a typed Module fixture for direct domain engine testing."""
    return Module(
        module_id=module_id,
        code="MG-1.1.1" if phase_id == "phase_1" else "ST-2.1.1",
        phase_id=phase_id,
        tier_code="1.1" if phase_id == "phase_1" else "2.1",
        order=1,
        title=LocalizedText(en="Test Module", uk="Тестовий модуль"),
        objective=LocalizedText(en="Test objective", uk="Тестова мета"),
        sub_tier="Core",
        playable_in_release="v0.2.0",
        primary_mode=primary_mode,  # type: ignore[arg-type]
        is_diagnostic_mix=False,
        hints_enabled=True,
        session_draw_count=1,
        pool_size=1,
        skill_weights=SkillWeights5D(
            material=0.4,
            tactics=0.2,
            calculation=0.2,
            king_safety=0.1,
            tempo=0.1,
        ),
        exit_gate=GateRule(
            rule_type=rule_type,  # type: ignore[arg-type]
            min_score_100=60,
            star_rubric=StarRubric(),
        ),
    )


def _make_cleared_session(
    *,
    session_id: str = "sess-000001",
    module_id: str = "mg_1_1_1",
    duration_sec: int = 900,
    completed_lesson: bool = True,
    session_type: str = "standard",
    attempts: list[CurriculumExerciseAttempt] | None = None,
) -> tuple[CurriculumSessionCreateRequest, SessionScoreMetrics, GateDecision]:
    """Create a passing curriculum session bundle for unit tests."""
    req = CurriculumSessionCreateRequest(
        session_id=session_id,
        module_id=module_id,
        attempts=attempts
        or [
            CurriculumExerciseAttempt(
                exercise_id="ex_mg_1_1_1_001",
                solved=True,
                solve_time_ms=8_000,
            )
        ],
        duration_sec=duration_sec,
        completed_lesson=completed_lesson,
        session_type=session_type,  # type: ignore[arg-type]
    )
    metrics = SessionScoreMetrics(
        score_100=95,
        stars=3,
        accuracy_pct=100.0,
        total_hints_used=0,
        remedial_module_ids=(),
    )
    decision = GateDecision(
        passed_gate=True,
        session_cleared=True,
        next_status="mastered",
        next_streak=1,
        best_streak=1,
        cooldown_until=None,
        gate_reason="Exit gate mastered.",
    )
    return req, metrics, decision


def _make_failed_puzzle_session(
    *,
    session_id: str,
    solved_count: int,
    total_count: int,
    duration_sec: int = 600,
    session_type: str = "standard",
) -> tuple[CurriculumSessionCreateRequest, SessionScoreMetrics, GateDecision]:
    """Create a puzzle session that fails the exit gate (testing STRK-01 OR branch)."""
    attempts = [
        CurriculumExerciseAttempt(
            exercise_id=f"ex_st_2_1_1_{idx:03d}",
            solved=idx < solved_count,
            mistakes_count=0 if idx < solved_count else 1,
            solve_time_ms=6_000,
        )
        for idx in range(total_count)
    ]
    req = CurriculumSessionCreateRequest(
        session_id=session_id,
        module_id="st_2_1_1",
        attempts=attempts,
        duration_sec=duration_sec,
        completed_lesson=False,
        session_type=session_type,  # type: ignore[arg-type]
    )
    acc = round(100.0 * solved_count / total_count, 2)
    metrics = SessionScoreMetrics(
        score_100=int(acc),
        stars=1 if acc >= 60 else 0,
        accuracy_pct=acc,
        total_hints_used=0,
        remedial_module_ids=(),
    )
    decision = GateDecision(
        passed_gate=False,
        session_cleared=False,
        next_status="in_progress",
        next_streak=0,
        best_streak=0,
        cooldown_until=None,
        gate_reason="Below gate threshold.",
    )
    return req, metrics, decision


def _make_game(
    *,
    game_id: str = "game-111111111111",
    mode: str = "rapid_training",
    time_control: str | None = "15+10",
    moves_count: int = 34,
    resigned_at_move: int | None = None,
    void_disconnect: bool = False,
    self_review: SelfReviewPayload | None = None,
    saved_at: str = "2026-12-06T12:00:00Z",
) -> GameRecord:
    """Build a GameRecord fixture for STRK-07 / STRK-08 tests."""
    return GameRecord(
        game_id=game_id,
        uid="dev-streak-tester",
        mode=mode,  # type: ignore[arg-type]
        level=3,
        time_control=time_control,
        result="win",
        moves_count=moves_count,
        resigned_at_move=resigned_at_move,
        void_disconnect=void_disconnect,
        pgn="1. e4 e5 2. Nf3 Nc6",
        scores_5d=Scores5D(
            material=85,
            tactics=82,
            calculation=78,
            king_safety=88,
            tempo=80,
        ),
        self_review=self_review,
        saved_at=saved_at,
    )


def _make_client(storage: StoragePort) -> TestClient:
    """Create a FastAPI TestClient wired with the real static v1 catalog."""
    settings = Settings()
    container = AppContainer(
        settings=settings,
        auth=DevAuthAdapter(),
        storage=storage,
        coach=DeterministicCoachAdapter(),
        catalog=StaticJsonCatalogAdapter(),
    )
    return TestClient(create_app(settings=settings, container=container))


def test_logical_date_0359_cutoff_and_dst_transitions() -> None:
    """03:59 local cutoff handles Europe/Kyiv, Pacific/Auckland & US DST spring/fall."""
    # Europe/Kyiv winter (UTC+2): 01:59:59Z = 03:59:59 EET -> previous day; 02:00:00Z = 04:00 EET
    assert resolve_logical_date(
        datetime(2026, 12, 6, 1, 59, 59, tzinfo=timezone.utc),
        "Europe/Kyiv",
    ) == date(2026, 12, 5)
    assert resolve_logical_date(
        datetime(2026, 12, 6, 2, 0, 0, tzinfo=timezone.utc),
        "Europe/Kyiv",
    ) == date(2026, 12, 6)

    # America/New_York DST spring-forward on 2026-03-08 (02:00 EST jumps to 03:00 EDT)
    # 06:59Z = 01:59 EST; 07:00Z = 03:00 EDT; 07:59:59Z = 03:59:59 EDT -> all 2026-03-07
    assert resolve_logical_date(
        datetime(2026, 3, 8, 6, 59, 0, tzinfo=timezone.utc),
        "America/New_York",
    ) == date(2026, 3, 7)
    assert resolve_logical_date(
        datetime(2026, 3, 8, 7, 0, 0, tzinfo=timezone.utc),
        "America/New_York",
    ) == date(2026, 3, 7)
    assert resolve_logical_date(
        datetime(2026, 3, 8, 7, 59, 59, tzinfo=timezone.utc),
        "America/New_York",
    ) == date(2026, 3, 7)
    # 08:00:00Z = 04:00:00 EDT -> 2026-03-08
    assert resolve_logical_date(
        datetime(2026, 3, 8, 8, 0, 0, tzinfo=timezone.utc),
        "America/New_York",
    ) == date(2026, 3, 8)

    # America/New_York DST fall-back on 2026-11-01 (01:00..01:59 repeats)
    # 05:30Z = 01:30 EDT (fold 0); 06:30Z = 01:30 EST (fold 1); 08:59:59Z = 03:59:59 EST
    assert resolve_logical_date(
        datetime(2026, 11, 1, 5, 30, 0, tzinfo=timezone.utc),
        "America/New_York",
    ) == date(2026, 10, 31)
    assert resolve_logical_date(
        datetime(2026, 11, 1, 6, 30, 0, tzinfo=timezone.utc),
        "America/New_York",
    ) == date(2026, 10, 31)
    assert resolve_logical_date(
        datetime(2026, 11, 1, 8, 59, 59, tzinfo=timezone.utc),
        "America/New_York",
    ) == date(2026, 10, 31)
    # 09:00:00Z = 04:00:00 EST -> 2026-11-01
    assert resolve_logical_date(
        datetime(2026, 11, 1, 9, 0, 0, tzinfo=timezone.utc),
        "America/New_York",
    ) == date(2026, 11, 1)

    # Invalid timezone string falls back safely to UTC
    assert resolve_logical_date(
        datetime(2026, 12, 6, 3, 59, 0, tzinfo=timezone.utc),
        "Invalid/Nowhere",
    ) == date(2026, 12, 5)


def test_legacy_iana_timezone_alias_resolves_logical_date_without_utc_fallback() -> None:
    """Legacy aliases like Europe/Kiev resolve to Kyiv (UTC+2 winter) rather than UTC."""
    assert resolve_logical_date(
        datetime(2026, 12, 6, 1, 59, 59, tzinfo=timezone.utc),
        "Europe/Kiev",
    ) == date(2026, 12, 5)
    assert resolve_logical_date(
        datetime(2026, 12, 6, 2, 0, 0, tzinfo=timezone.utc),
        "Europe/Kiev",
    ) == date(2026, 12, 6)


def test_strk01_or_rule_and_same_day_dedup() -> None:
    """STRK-01 qualifies via >=1 lesson/module OR >=10 calibrated puzzles at >=70%."""
    assert not is_day_qualified(DailyActivityBucket())
    assert is_day_qualified(DailyActivityBucket(lessons_completed=1))
    assert not is_day_qualified(
        DailyActivityBucket(calibrated_puzzles_solved=9, calibrated_puzzles_correct=9)
    )
    assert not is_day_qualified(
        DailyActivityBucket(calibrated_puzzles_solved=10, calibrated_puzzles_correct=6)
    )
    assert is_day_qualified(
        DailyActivityBucket(calibrated_puzzles_solved=10, calibrated_puzzles_correct=7)
    )

    user = _make_user(tz="UTC")
    p2_mod = _make_module(
        module_id="st_2_1_1",
        phase_id="phase_2",
        primary_mode="PUZZLE_GUIDED",
    )
    day_ts = datetime(2026, 12, 1, 12, 0, 0, tzinfo=timezone.utc)

    # First batch: 5/5 puzzles, gate not passed -> not yet 10 puzzles
    req1, m1, d1 = _make_failed_puzzle_session(
        session_id="sess-p2-001",
        solved_count=5,
        total_count=5,
    )
    state, delta1 = apply_curriculum_session_to_streak(
        None,
        user,
        module=p2_mod,
        request=req1,
        metrics=m1,
        decision=d1,
        now_utc=day_ts,
    )
    assert not delta1.qualified_today
    assert state.current_daily_streak == 0
    assert state.zero_hang_puzzle_streak == 5

    # Second batch same day: 2/5 puzzles -> cumulative 7/10 (70%) -> qualifies via OR rule!
    req2, m2, d2 = _make_failed_puzzle_session(
        session_id="sess-p2-002",
        solved_count=2,
        total_count=5,
    )
    state, delta2 = apply_curriculum_session_to_streak(
        state,
        user,
        module=p2_mod,
        request=req2,
        metrics=m2,
        decision=d2,
        now_utc=day_ts + timedelta(hours=1),
    )
    assert delta2.qualified_today
    assert delta2.newly_qualified_today
    assert state.current_daily_streak == 1
    assert state.total_active_days == 1
    assert state.zero_hang_puzzle_streak == 0
    assert state.best_zero_hang_puzzle_streak == 7

    # Third session same day does NOT double-increment streak
    req3, m3, d3 = _make_cleared_session(session_id="sess-p2-003", module_id="st_2_1_1")
    state, delta3 = apply_curriculum_session_to_streak(
        state,
        user,
        module=p2_mod,
        request=req3,
        metrics=m3,
        decision=d3,
        now_utc=day_ts + timedelta(hours=2),
    )
    assert delta3.qualified_today
    assert not delta3.newly_qualified_today
    assert state.current_daily_streak == 1
    assert state.total_active_days == 1


def test_strk02_shields_earning_cap_consumption_and_14d_expiry() -> None:
    """STRK-02 awards 1 shield per 7 qualified days (max 2), auto-consumes, expires >14d."""
    user = _make_user(tz="UTC", rest_days=[6])
    mod = _make_module()
    state: UserStreakState | None = None
    start = datetime(2026, 11, 2, 12, 0, 0, tzinfo=timezone.utc)  # Monday

    # Qualify 21 consecutive days: shield #1 on day 7, #2 on day 14, cap stays 2 on day 21
    for offset in range(21):
        req, metrics, decision = _make_cleared_session(
            session_id=f"sess-day-{offset:03d}",
        )
        state, delta = apply_curriculum_session_to_streak(
            state,
            user,
            module=mod,
            request=req,
            metrics=metrics,
            decision=decision,
            now_utc=start + timedelta(days=offset),
        )
        if offset == 6:
            assert delta.shield_earned_today
            assert state.streak_shields_available == 1
        elif offset == 13:
            assert delta.shield_earned_today
            assert state.streak_shields_available == 2
        elif offset == 20:
            assert delta.shield_earned_today
            assert state.streak_shields_available == 2
            assert len(state.shield_earned_dates) == 2

    assert state is not None
    assert state.current_daily_streak == 21
    assert state.longest_daily_streak == 21

    # Miss 2 non-rest days (day 21 Mon Nov 23, day 22 Tue Nov 24), return day 23 Wed Nov 25
    req_ret, m_ret, d_ret = _make_cleared_session(session_id="sess-return-001")
    state, delta_ret = apply_curriculum_session_to_streak(
        state,
        user,
        module=mod,
        request=req_ret,
        metrics=m_ret,
        decision=d_ret,
        now_utc=start + timedelta(days=23),
    )
    assert delta_ret.shields_consumed_on_gap == 2
    assert not delta_ret.soft_reset_applied
    assert state.streak_shields_available == 0
    assert state.shields_consumed_in_run == 2
    assert state.current_daily_streak == 22

    # Rolling 14-day expiry: shield earned 16 days before a missed day expires unused
    stale_state = UserStreakState(
        uid=user.uid,
        current_daily_streak=10,
        longest_daily_streak=10,
        total_active_days=10,
        streak_shields_available=1,
        shield_earned_dates=["2026-11-01"],
        last_qualified_local_date="2026-11-16",  # Monday
        last_evaluated_local_date="2026-11-16",
    )
    # Miss Tuesday 2026-11-17 (16 days after 2026-11-01 > 14d window), inspect Wed 2026-11-18
    projected, _ = project_streak_state(
        stale_state,
        user,
        now_utc=datetime(2026, 11, 18, 12, 0, 0, tzinfo=timezone.utc),
    )
    assert projected.streak_shields_available == 0
    assert projected.current_daily_streak == 7
    assert projected.rebound_week_active is True
    assert projected.paused_peak_streak == 10


def test_strk03_rest_days_freeze_streak_without_consuming_shields() -> None:
    """STRK-03 freezes streak across 1-2 user-selected rest days without shield drain."""
    # Configure Saturday (5) & Sunday (6) as rest days
    user = _make_user(tz="UTC", rest_days=[5, 6])
    mod = _make_module()
    # Friday 2026-12-04 qualified with 1 shield available
    friday_state = UserStreakState(
        uid=user.uid,
        current_daily_streak=7,
        longest_daily_streak=7,
        total_active_days=7,
        streak_shields_available=1,
        shield_earned_dates=["2026-12-04"],
        last_qualified_local_date="2026-12-04",
        last_evaluated_local_date="2026-12-04",
    )
    # Return on Monday 2026-12-07 after skipping Sat + Sun rest days
    req, metrics, decision = _make_cleared_session(session_id="sess-mon-001")
    updated, delta = apply_curriculum_session_to_streak(
        friday_state,
        user,
        module=mod,
        request=req,
        metrics=metrics,
        decision=decision,
        now_utc=datetime(2026, 12, 7, 12, 0, 0, tzinfo=timezone.utc),
    )
    assert delta.shields_consumed_on_gap == 0
    assert not delta.soft_reset_applied
    assert updated.streak_shields_available == 1
    assert updated.current_daily_streak == 8


def test_strk04_soft_reset_floors_and_rebound_week_recovery_and_expiry() -> None:
    """STRK-04 drops to {0,7,14,30,60}, restores pausedPeakStreak on 5/7 Rebound, or expires."""
    assert compute_soft_reset_floor(0) == 0
    assert compute_soft_reset_floor(5) == 0
    assert compute_soft_reset_floor(7) == 7
    assert compute_soft_reset_floor(13) == 7
    assert compute_soft_reset_floor(22) == 14
    assert compute_soft_reset_floor(45) == 30
    assert compute_soft_reset_floor(75) == 60

    user = _make_user(tz="UTC", rest_days=[6])
    mod = _make_module()
    # Streak 22 on Mon 2026-11-02 with 0 shields; misses Tue 2026-11-03
    state = UserStreakState(
        uid=user.uid,
        current_daily_streak=22,
        longest_daily_streak=22,
        total_active_days=22,
        streak_shields_available=0,
        last_qualified_local_date="2026-11-02",
        last_evaluated_local_date="2026-11-02",
    )

    # Qualify 5 of 7 days inside Rebound window [Nov 4 .. Nov 10], skipping Fri Nov 6!
    rebound_dates = [
        datetime(2026, 11, 4, 12, 0, tzinfo=timezone.utc),  # Day 1 (triggers soft reset -> 14)
        datetime(2026, 11, 5, 12, 0, tzinfo=timezone.utc),  # Day 2
        # Skip Fri 2026-11-06 (allowed inside 5-of-7 Rebound Week!)
        datetime(2026, 11, 7, 12, 0, tzinfo=timezone.utc),  # Day 3
        datetime(2026, 11, 8, 12, 0, tzinfo=timezone.utc),  # Day 4
        datetime(2026, 11, 9, 12, 0, tzinfo=timezone.utc),  # Day 5 -> restores 22!
    ]
    for idx, ts in enumerate(rebound_dates):
        req, metrics, decision = _make_cleared_session(session_id=f"sess-reb-{idx:03d}")
        state, delta = apply_curriculum_session_to_streak(
            state,
            user,
            module=mod,
            request=req,
            metrics=metrics,
            decision=decision,
            now_utc=ts,
        )
        if idx == 0:
            assert delta.soft_reset_applied
            assert state.rebound_week_active is True
            assert state.paused_peak_streak == 22
            assert state.current_daily_streak == 15
            assert state.rebound_qualified_days == 1
        elif idx == 4:
            assert delta.rebound_restored is True
            assert state.rebound_week_active is False
            assert state.paused_peak_streak == 0
            assert state.current_daily_streak == 22
            assert state.rebound_restored_count == 1

    # Verify Rebound Week expiry if <5 days qualified after 7 calendar days
    expiring = UserStreakState(
        uid=user.uid,
        current_daily_streak=14,
        longest_daily_streak=20,
        paused_peak_streak=20,
        rebound_week_active=True,
        rebound_qualified_days=3,
        rebound_window_start_date="2026-11-04",
        last_qualified_local_date="2026-11-08",
        last_evaluated_local_date="2026-11-08",
    )
    projected, _ = project_streak_state(
        expiring,
        user,
        now_utc=datetime(2026, 11, 12, 12, 0, tzinfo=timezone.utc),
    )
    assert projected.rebound_week_active is False
    assert projected.rebound_qualified_days == 0
    assert projected.paused_peak_streak == 0


def test_strk05_50_30_20_cadence_phase1_grace_and_30d_pruning() -> None:
    """STRK-05 applies Phase 1 novice grace, strict 50/30/20 after Phase 2/Rapid, & 30d prune."""
    p1_user = _make_user(tz="UTC", active_phase_id="phase_1")
    p1_mod = _make_module(module_id="mg_1_1_1", phase_id="phase_1")
    day1 = datetime(2026, 11, 30, 12, 0, tzinfo=timezone.utc)  # ISO W49

    # Phase 1 novice with 100% curriculum minutes -> Phase 1 grace active & balanced!
    req1, m1, d1 = _make_cleared_session(session_id="sess-grace-01", duration_sec=1800)
    state, _ = apply_curriculum_session_to_streak(
        None,
        p1_user,
        module=p1_mod,
        request=req1,
        metrics=m1,
        decision=d1,
        now_utc=day1,
    )
    assert state.weekly_loop_ratio.phase1_grace_active is True
    assert state.weekly_loop_ratio.curriculum_pct == 100.0
    assert state.weekly_loop_ratio.balanced is True
    assert state.weekly_cadence_streak == 1

    # Once user advances to Phase 2 (or plays a valid Rapid game), Phase 1 grace ends
    p2_user = _make_user(tz="UTC", active_phase_id="phase_2")
    p2_mod = _make_module(
        module_id="st_2_1_1",
        phase_id="phase_2",
        primary_mode="PUZZLE_GUIDED",
    )
    week2_day = datetime(2026, 12, 7, 12, 0, tzinfo=timezone.utc)  # ISO W50
    # Log 50 min curriculum (3000s) -> 100% curriculum, NOT balanced without Rapid + Review
    req2, m2, d2 = _make_cleared_session(
        session_id="sess-w50-curr",
        module_id="st_2_1_1",
        duration_sec=3000,
    )
    state, _ = apply_curriculum_session_to_streak(
        state,
        p2_user,
        module=p2_mod,
        request=req2,
        metrics=m2,
        decision=d2,
        now_utc=week2_day,
    )
    assert state.weekly_loop_ratio.phase1_grace_active is False
    assert state.weekly_loop_ratio.balanced is False
    assert state.weekly_cadence_streak == 1

    # Add 30 min valid Rapid game + valid STRK-08 self-review (~20 min via 500 words + 3 vars)
    # 500/30 = 16.6 -> 17 + 6 = 23 min -> 50 / 30 / 23 -> 48.5% / 29.1% / 22.3% (in 50/30/20!)
    review = SelfReviewPayload(
        unassisted_notes=" ".join(["analysis"] * 500),
        variation_count=3,
        completed_before_engine=True,
    )
    rapid_game = _make_game(
        game_id="game-aaaaaaaaaaaa",
        time_control="15+10",
        moves_count=36,
        self_review=review,
        saved_at="2026-12-08T12:00:00Z",
    )
    state, game_delta = apply_game_to_streak(
        state,
        p2_user,
        game=rapid_game,
        duration_sec=1800,
        now_utc=datetime(2026, 12, 8, 12, 0, tzinfo=timezone.utc),
    )
    assert game_delta.rapid_game_valid is True
    assert game_delta.self_review_valid is True
    assert state.weekly_loop_ratio.balanced is True
    assert state.weekly_cadence_streak == 2

    # Verify dailyBuckets prunes dates older than 30 local days
    old_bucket_state = state.model_copy(
        update={
            "daily_buckets": {
                **state.daily_buckets,
                "2026-10-01": DailyActivityBucket(curriculum_min=15, lessons_completed=1),
            }
        }
    )
    projected, _ = project_streak_state(
        old_bucket_state,
        p2_user,
        now_utc=datetime(2026, 12, 8, 12, 0, tzinfo=timezone.utc),
    )
    assert "2026-10-01" not in projected.daily_buckets
    assert "2026-12-08" in projected.daily_buckets


def test_strk06_fatigue_warning_cap_and_woodpecker_sprint_exemption() -> None:
    """STRK-06 warns at 60m, freezes credit after 90m, and exempts Woodpecker Cycle 6/7."""
    user = _make_user(tz="UTC", fatigue_cap_min=90)
    p2_mod = _make_module(
        module_id="st_2_1_1",
        phase_id="phase_2",
        primary_mode="PUZZLE_GUIDED",
    )
    day_ts = datetime(2026, 12, 6, 10, 0, tzinfo=timezone.utc)

    # Session 1: 60 min (3600s) -> soft warning active, cap NOT yet reached, credit allowed
    req1, m1, d1 = _make_failed_puzzle_session(
        session_id="sess-fat-001",
        solved_count=4,
        total_count=5,
        duration_sec=3600,
    )
    state, delta1 = apply_curriculum_session_to_streak(
        None,
        user,
        module=p2_mod,
        request=req1,
        metrics=m1,
        decision=d1,
        now_utc=day_ts,
    )
    assert delta1.daily_active_minutes_today == 60
    assert delta1.fatigue_warning_active is True
    assert delta1.fatigue_cap_reached_today is False
    assert delta1.credit_frozen_by_fatigue is False
    assert state.total_calibrated_puzzles_solved == 5

    # Session 2: +30 min (total 90m) -> started under cap so credited, now hits hard cap
    req2, m2, d2 = _make_failed_puzzle_session(
        session_id="sess-fat-002",
        solved_count=3,
        total_count=4,
        duration_sec=1800,
    )
    state, delta2 = apply_curriculum_session_to_streak(
        state,
        user,
        module=p2_mod,
        request=req2,
        metrics=m2,
        decision=d2,
        now_utc=day_ts + timedelta(hours=1),
    )
    assert delta2.daily_active_minutes_today == 90
    assert delta2.fatigue_cap_reached_today is True
    assert delta2.credit_frozen_by_fatigue is False
    assert state.total_calibrated_puzzles_solved == 9

    # Session 3 (standard): already at 90m -> credit FROZEN (day does NOT qualify!)
    req3, m3, d3 = _make_cleared_session(
        session_id="sess-fat-003",
        module_id="st_2_1_1",
        duration_sec=600,
    )
    state, delta3 = apply_curriculum_session_to_streak(
        state,
        user,
        module=p2_mod,
        request=req3,
        metrics=m3,
        decision=d3,
        now_utc=day_ts + timedelta(hours=2),
    )
    assert delta3.credit_frozen_by_fatigue is True
    assert delta3.woodpecker_sprint_exempt is False
    assert delta3.qualified_today is False
    assert state.current_daily_streak == 0
    assert state.total_calibrated_puzzles_solved == 9

    # Session 4 (Woodpecker Cycle 6/7 sprint): exempt from 90m cap -> full credit!
    req4, m4, d4 = _make_cleared_session(
        session_id="sess-fat-004",
        module_id="st_2_1_1",
        duration_sec=1200,
        session_type="woodpecker_sprint",
    )
    state, delta4 = apply_curriculum_session_to_streak(
        state,
        user,
        module=p2_mod,
        request=req4,
        metrics=m4,
        decision=d4,
        now_utc=day_ts + timedelta(hours=3),
    )
    assert delta4.woodpecker_sprint_exempt is True
    assert delta4.credit_frozen_by_fatigue is False
    assert delta4.qualified_today is True
    assert delta4.newly_qualified_today is True
    assert state.current_daily_streak == 1
    assert state.daily_buckets["2026-12-06"].woodpecker_sprint_min == 20


def test_strk07_rapid_validity_and_strk08_unassisted_self_review() -> None:
    """STRK-07 enforces Rapid rules + 1 void/wk; STRK-08 enforces before-engine review."""
    user = _make_user(tz="UTC")
    state = UserStreakState(uid=user.uid)
    day = date(2026, 12, 3)  # ISO 2026-W49

    # Valid 15+10 and 10+5 at exact boundaries (30 moves, resign at move 15)
    ev_ok = evaluate_rapid_game_validity(
        _make_game(time_control="10+5", moves_count=30, resigned_at_move=15),
        state,
        day,
    )
    assert ev_ok.valid is True

    # Invalid: <30 moves, resign <15, or blitz time control
    assert not evaluate_rapid_game_validity(
        _make_game(time_control="15+10", moves_count=29),
        state,
        day,
    ).valid
    assert not evaluate_rapid_game_validity(
        _make_game(time_control="15+10", moves_count=35, resigned_at_move=14),
        state,
        day,
    ).valid
    assert not evaluate_rapid_game_validity(
        _make_game(time_control="3+0", moves_count=40),
        state,
        day,
    ).valid

    # Void disconnect: 1st in ISO week forgiven, 2nd in same ISO week rejected, next week reset
    g_void1 = _make_game(game_id="game-000000000001", void_disconnect=True)
    state, d_v1 = apply_game_to_streak(
        state,
        user,
        game=g_void1,
        duration_sec=600,
        now_utc=datetime(2026, 12, 3, 12, 0, tzinfo=timezone.utc),
    )
    assert d_v1.rapid_game_valid is False
    assert state.recent_game_results[-1].void_disconnect_forgiven is True
    assert state.void_disconnect_count_in_week == 1

    g_void2 = _make_game(game_id="game-000000000002", void_disconnect=True)
    state, _ = apply_game_to_streak(
        state,
        user,
        game=g_void2,
        duration_sec=600,
        now_utc=datetime(2026, 12, 4, 12, 0, tzinfo=timezone.utc),
    )
    assert state.recent_game_results[-1].void_disconnect_forgiven is False
    assert state.void_disconnect_count_in_week == 2

    # Next ISO week (Monday 2026-12-07) resets void disconnect allowance
    g_void3 = _make_game(game_id="game-000000000003", void_disconnect=True)
    state, _ = apply_game_to_streak(
        state,
        user,
        game=g_void3,
        duration_sec=600,
        now_utc=datetime(2026, 12, 7, 12, 0, tzinfo=timezone.utc),
    )
    assert state.recent_game_results[-1].void_disconnect_forgiven is True
    assert state.void_disconnect_count_in_week == 1

    # STRK-08 self-review checks
    assert not evaluate_self_review(None).valid
    assert not evaluate_self_review(
        SelfReviewPayload(
            unassisted_notes=" ".join(["word"] * 250),
            variation_count=4,
            completed_before_engine=False,
        )
    ).valid
    assert not evaluate_self_review(
        SelfReviewPayload(
            unassisted_notes=" ".join(["word"] * 199),
            variation_count=2,
            completed_before_engine=True,
        )
    ).valid
    assert evaluate_self_review(
        SelfReviewPayload(
            unassisted_notes=" ".join(["word"] * 200),
            variation_count=0,
            completed_before_engine=True,
        )
    ).valid
    assert evaluate_self_review(
        SelfReviewPayload(
            unassisted_notes="Short notes with variations",
            variation_count=3,
            completed_before_engine=True,
        )
    ).valid


def _run_gamification_http_journey(
    client: TestClient,
    monkeypatch: pytest.MonkeyPatch,
) -> dict[str, object]:
    """Run an end-to-end multi-day HTTP streak & gamification summary journey."""
    headers = {"X-Dev-Email": "parity-streak@jodachess.local"}
    clock = {"now": "2026-12-01T10:00:00Z"}
    monkeypatch.setattr(app_module, "utc_now_iso", lambda: clock["now"])

    # 1. Cold GET /api/gamification/summary (0 writes, 32 badges hydrated from catalog)
    cold = client.get("/api/gamification/summary", headers=headers)
    assert cold.status_code == 200
    assert "X-Catalog-ETag" in cold.headers
    cold_body = cold.json()
    assert cold_body["totalBadges"] == 32
    assert cold_body["unlockedCount"] == 0
    assert cold_body["streak"]["currentDailyStreak"] == 0
    assert cold_body["logicalDate"] == "2026-12-01"

    # 2. Configure Europe/Kyiv timezone + Sunday rest day via PATCH /api/me
    patch_res = client.patch(
        "/api/me",
        headers=headers,
        json={"settings": {"timezone": "Europe/Kyiv", "restDays": [6]}},
    )
    assert patch_res.status_code == 200

    # 3. Day 1 session at 01:30Z (03:30 EET -> logicalDate 2026-11-30!)
    clock["now"] = "2026-12-01T01:30:00Z"
    mod1_detail = client.get("/api/curriculum/modules/mg_1_1_1", headers=headers).json()
    ex1_id = mod1_detail["exercises"][0]["exerciseId"]
    s1_payload = {
        "sessionId": "sess-http-day-01",
        "moduleId": "mg_1_1_1",
        "durationSec": 900,
        "completedLesson": True,
        "attempts": [
            {
                "exerciseId": ex1_id,
                "solved": True,
                "solveTimeMs": 5000,
            }
        ],
    }
    res_s1 = client.post("/api/curriculum/sessions", headers=headers, json=s1_payload)
    assert res_s1.status_code == 200
    s1_body = res_s1.json()
    assert s1_body["streakDelta"]["logicalDate"] == "2026-11-30"
    assert s1_body["streakDelta"]["qualifiedToday"] is True
    assert s1_body["streakDelta"]["currentDailyStreak"] == 1

    # 4. Replay exact same sessionId -> idempotent replay (streakDelta None, no double count)
    res_replay = client.post("/api/curriculum/sessions", headers=headers, json=s1_payload)
    assert res_replay.status_code == 200
    assert res_replay.json()["idempotentReplay"] is True
    assert res_replay.json()["streakDelta"] is None

    # 5. Day 2 session at 02:05Z (04:05 EET -> logicalDate 2026-12-01!)
    clock["now"] = "2026-12-01T02:05:00Z"
    mod2_detail = client.get("/api/curriculum/modules/mg_1_1_2", headers=headers).json()
    ex2_id = mod2_detail["exercises"][0]["exerciseId"]
    s2_payload = {
        "sessionId": "sess-http-day-02",
        "moduleId": "mg_1_1_2",
        "durationSec": 1200,
        "completedLesson": True,
        "attempts": [
            {
                "exerciseId": ex2_id,
                "solved": True,
                "solveTimeMs": 7000,
            }
        ],
    }
    res_s2 = client.post("/api/curriculum/sessions", headers=headers, json=s2_payload)
    assert res_s2.status_code == 200
    assert res_s2.json()["streakDelta"]["logicalDate"] == "2026-12-01"
    assert res_s2.json()["streakDelta"]["currentDailyStreak"] == 2

    # 6. Save a valid Rapid game + valid STRK-08 self-review
    game_res = client.post(
        "/api/games",
        headers=headers,
        json={
            "mode": "rapid_training",
            "level": 3,
            "timeControl": "15+10",
            "result": "win",
            "movesCount": 36,
            "durationSec": 1200,
            "pgn": "1. e4 e5 2. Nf3 Nc6",
            "scores5d": {
                "material": 88,
                "tactics": 84,
                "calculation": 80,
                "kingSafety": 90,
                "tempo": 82,
            },
            "selfReview": {
                "unassistedNotes": "Calculated rook endgame line before engine.",
                "variationCount": 3,
                "completedBeforeEngine": True,
            },
        },
    )
    assert game_res.status_code == 201
    game_body = game_res.json()
    assert game_body["streakDelta"]["rapidGameValid"] is True
    assert game_body["streakDelta"]["selfReviewValid"] is True

    # 7. Inspect GET /api/gamification/summary
    summary_res = client.get("/api/gamification/summary", headers=headers)
    assert summary_res.status_code == 200
    summary = summary_res.json()
    # Normalize dynamic timestamps/ids for cross-adapter equality
    summary["streak"]["updatedAt"] = "<ts>"
    for item in summary["streak"]["recentGameResults"]:
        item["gameId"] = "<gameId>"
        item["savedAt"] = "<ts>"
    return {
        "cold_total_badges": cold_body["totalBadges"],
        "s1_streak_delta": s1_body["streakDelta"],
        "s2_streak_delta": res_s2.json()["streakDelta"],
        "summary": summary,
    }


def test_gamification_summary_and_storage_parity_inmemory_vs_firestore(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """InMemoryStorageAdapter and FirestoreStorageAdapter achieve 100% streak/summary parity."""
    memory_storage = InMemoryStorageAdapter()
    memory_client = _make_client(memory_storage)
    memory_result = _run_gamification_http_journey(memory_client, monkeypatch)

    fake_fs = _FakeFirestoreClient()
    firestore_storage = FirestoreStorageAdapter(client=fake_fs)
    firestore_client = _make_client(firestore_storage)
    firestore_result = _run_gamification_http_journey(firestore_client, monkeypatch)

    assert memory_result == firestore_result
    summary = firestore_result["summary"]
    assert isinstance(summary, dict)
    streak = summary["streak"]
    assert streak["currentDailyStreak"] == 2
    assert streak["longestDailyStreak"] == 2
    assert streak["validRapidGamesCount"] == 1
    assert streak["validSelfReviewsCount"] == 1
    assert streak["distinctPhasesTouched"] == ["phase_1"]


def test_gamification_summary_zero_writes_and_firestore_bucket_pruning(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """GET /api/gamification/summary incurs 0 writes; Firestore upsert drops pruned 30d buckets."""
    fake_fs = _FakeFirestoreClient()
    storage = FirestoreStorageAdapter(client=fake_fs)
    client = _make_client(storage)
    headers = {"X-Dev-Email": "zero-write@jodachess.local"}
    monkeypatch.setattr(app_module, "utc_now_iso", lambda: "2026-12-06T12:00:00Z")

    # Seed one unlocked achievement to verify merging in GET /api/gamification/summary
    dev_uid = DevAuthAdapter().verify_token(None, "zero-write@jodachess.local").uid
    storage.upsert_achievement(
        UserAchievementRecord(
            uid=dev_uid,
            badge_id="ACH-ST-01",
            progress_value=3.0,
            target_threshold=3.0,
            unlocked=True,
            unlocked_at="2026-12-05T10:00:00Z",
        )
    )
    fake_fs.writes.clear()
    fake_fs.reads.clear()

    res = client.get("/api/gamification/summary", headers=headers)
    assert res.status_code == 200
    assert fake_fs.writes == {}
    assert "badges" not in fake_fs.reads
    body = res.json()
    assert body["totalBadges"] == 32
    assert body["unlockedCount"] == 1
    ach_st_01 = next(b for b in body["achievements"] if b["badgeId"] == "ACH-ST-01")
    assert ach_st_01["unlocked"] is True
    assert ach_st_01["progressValue"] == 3.0

    # Verify Firestore upsert_streak_state uses full replace (merge=False) so pruned keys vanish
    initial = UserStreakState(
        uid="uid-prune",
        daily_buckets={
            "2026-10-01": DailyActivityBucket(curriculum_min=15),
            "2026-12-06": DailyActivityBucket(curriculum_min=20),
        },
        updated_at="2026-12-06T12:00:00Z",
    )
    storage.upsert_streak_state(initial)
    pruned = initial.model_copy(
        update={
            "daily_buckets": {
                "2026-12-06": DailyActivityBucket(curriculum_min=20),
            }
        }
    )
    storage.upsert_streak_state(pruned)
    reloaded = storage.get_streak_state("uid-prune")
    assert reloaded is not None
    assert "2026-10-01" not in reloaded.daily_buckets
    assert "2026-12-06" in reloaded.daily_buckets
