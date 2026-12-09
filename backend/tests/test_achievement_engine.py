"""Comprehensive pytest suite for the 32-badge evaluator & hooks (#44, REQ-GAM-002)."""

from __future__ import annotations

from collections.abc import Iterable, Mapping
from dataclasses import dataclass
from datetime import datetime, timedelta, timezone

import pytest
from fastapi.testclient import TestClient

import jodachess.presentation.app as app_module
from jodachess.adapters.firestore_storage import (
    USER_ACHIEVEMENTS_COLLECTION,
    FirestoreStorageAdapter,
)
from jodachess.adapters.memory_storage import InMemoryStorageAdapter
from jodachess.adapters.static_catalog import StaticJsonCatalogAdapter
from jodachess.config import Settings
from jodachess.domain.achievement_engine import (
    HEALTHY_REST_BADGE_ID,
    SUPPORTED_CRITERIA_CODES,
    count_graduated_vault_exercises,
    evaluate_curriculum_session_achievements,
    evaluate_game_achievements,
    evaluate_profile_settings_achievements,
)
from jodachess.domain.curriculum_catalog import CurriculumCatalog
from jodachess.domain.models import (
    CurriculumExerciseAttempt,
    CurriculumSessionCreateRequest,
    GameRecord,
    Scores5D,
    SelfReviewPayload,
    StreakDeltaSummary,
    UserAchievementRecord,
    UserExerciseState,
    UserModuleProgress,
    UserProfile,
    UserSettings,
    UserStreakState,
)
from jodachess.domain.progression_gate import GateDecision, SessionScoreMetrics
from jodachess.domain.streak_engine import (
    apply_curriculum_session_to_streak,
    build_gamification_summary,
    format_utc_iso,
)
from jodachess.presentation.app import create_app
from jodachess.presentation.dependencies import build_container

_CATALOG_ADAPTER = StaticJsonCatalogAdapter()


def _catalog() -> CurriculumCatalog:
    """Return the validated static v1 curriculum + 32-badge catalog."""
    return _CATALOG_ADAPTER.get_catalog()


def _user(
    uid: str = "dev-badge-tester",
    *,
    tz: str = "UTC",
    rest_days: list[int] | None = None,
    fatigue_cap_min: int = 90,
) -> UserProfile:
    """Construct a deterministic UserProfile fixture."""
    return UserProfile(
        uid=uid,
        email=f"{uid}@jodachess.local",
        display_name="Badge Tester",
        is_admin=False,
        settings=UserSettings(
            timezone=tz,
            rest_days=rest_days if rest_days is not None else [6],
            daily_goal_min=20,
            fatigue_cap_min=fatigue_cap_min,
        ),
    )


def _zero_delta(
    *,
    credit_frozen: bool = False,
    rapid_valid: bool | None = None,
) -> StreakDeltaSummary:
    """Construct a neutral StreakDeltaSummary for unit-level achievement tests."""
    return StreakDeltaSummary(
        logical_date="2026-12-06",
        qualified_today=True,
        newly_qualified_today=False,
        current_daily_streak=1,
        longest_daily_streak=1,
        streak_shields_available=0,
        daily_active_minutes_today=90 if credit_frozen else 15,
        fatigue_warning_active=credit_frozen,
        fatigue_cap_reached_today=credit_frozen,
        credit_frozen_by_fatigue=credit_frozen,
        rapid_game_valid=rapid_valid,
    )


def _make_game(
    game_id: str,
    *,
    uid: str = "dev-badge-tester",
    mode: str = "rapid_training",
    time_control: str | None = "15+10",
    result: str | None = "win",
    moves_count: int = 36,
    resigned_at_move: int | None = None,
    void_disconnect: bool = False,
    scores: tuple[int, int, int, int, int] = (70, 70, 70, 70, 70),
    self_review: SelfReviewPayload | None = None,
) -> GameRecord:
    """Construct a typed GameRecord fixture."""
    return GameRecord(
        game_id=game_id,
        uid=uid,
        mode=mode,  # type: ignore[arg-type]
        level=3,
        time_control=time_control,
        result=result,  # type: ignore[arg-type]
        moves_count=moves_count,
        resigned_at_move=resigned_at_move,
        void_disconnect=void_disconnect,
        pgn="1. e4 e5 2. Nf3 Nc6",
        scores_5d=Scores5D(
            material=scores[0],
            tactics=scores[1],
            calculation=scores[2],
            king_safety=scores[3],
            tempo=scores[4],
        ),
        self_review=self_review,
        saved_at="2026-12-06T12:00:00Z",
    )


def _build_client(
    *,
    include_v040: bool = False,
) -> tuple[TestClient, InMemoryStorageAdapter]:
    """Create a FastAPI TestClient wired to InMemoryStorageAdapter."""
    settings = Settings(
        auth_provider="dev",
        storage_provider="memory",
        coach_provider="deterministic",
        active_playable_releases=(
            frozenset({"v0.2.0", "v0.3.0", "v0.4.0"})
            if include_v040
            else frozenset({"v0.2.0", "v0.3.0"})
        ),
    )
    container = build_container(settings)
    assert isinstance(container.storage, InMemoryStorageAdapter)
    app = create_app(settings=settings, container=container)
    return TestClient(app), container.storage


def _seed_mastered_before(
    storage: InMemoryStorageAdapter,
    uid: str,
    target_module_id: str,
    *,
    stars: int = 3,
) -> None:
    """Mark all modules preceding target_module_id in the catalog as mastered."""
    catalog = _catalog()
    for mod in catalog.modules:
        if mod.module_id == target_module_id:
            break
        storage.upsert_module_progress(
            UserModuleProgress(
                uid=uid,
                module_id=mod.module_id,
                phase_id=mod.phase_id,
                status="mastered",
                best_score_100=95,
                stars=stars,
                current_streak=3,
                best_streak=3,
                attempts_count=1,
                completed_at="2026-12-01T10:00:00Z",
                updated_at="2026-12-01T10:00:00Z",
            )
        )


def test_catalog_32_badges_exact_criteria_bijection() -> None:
    """Every badge in badges.json maps 1:1 to a supported evaluator criteriaCode."""
    catalog = _catalog()
    assert len(catalog.badges) == 32
    catalog_codes = {badge.criteria_code for badge in catalog.badges}
    assert catalog_codes == SUPPORTED_CRITERIA_CODES
    families = {badge.family for badge in catalog.badges}
    assert families == {
        "PHASE_GATE",
        "COGNITIVE_SKILL",
        "CONTINUITY_PROCESS",
        "STREAK_CADENCE",
    }


def test_phase_gate_badges_ach_ph_01_to_08_and_anti_gaming() -> None:
    """Verify ACH-PH-01..08 unlocks, partial progress, and ST-2.4.6 zero-hint anti-gaming."""
    catalog = _catalog()
    user = _user()
    now_iso = "2026-12-06T12:00:00Z"
    streak = UserStreakState(uid=user.uid, current_daily_streak=1, longest_daily_streak=1)
    delta = _zero_delta()

    # ACH-PH-01: MG-1.4.6 requires 3 consecutive clears.
    mg_gate = catalog.modules_by_id["mg_1_4_6"]
    req_p1 = CurriculumSessionCreateRequest(
        session_id="sess-ph01-01",
        module_id="mg_1_4_6",
        attempts=[CurriculumExerciseAttempt(exercise_id="ex_mg_1_4_6_01", solved=True)],
        duration_sec=180,
    )
    metrics_pass = SessionScoreMetrics(
        score_100=95,
        stars=3,
        accuracy_pct=100.0,
        total_hints_used=0,
        remedial_module_ids=(),
    )
    prog_2_clears = UserModuleProgress(
        uid=user.uid,
        module_id="mg_1_4_6",
        phase_id="phase_1",
        status="in_progress",
        best_score_100=95,
        stars=3,
        current_streak=2,
        best_streak=2,
        attempts_count=2,
    )
    res_p1_partial = evaluate_curriculum_session_achievements(
        user_profile=user,
        catalog=catalog,
        module=mg_gate,
        request=req_p1,
        metrics=metrics_pass,
        decision=GateDecision(False, True, "in_progress", 2, 2, None, "2/3"),
        all_progress=[prog_2_clears],
        graduated_vault_count=0,
        streak_state=streak,
        streak_delta=delta,
        stored_achievements=[],
        now_iso=now_iso,
    )
    writes_by_id = {rec.badge_id: rec for rec in res_p1_partial.writes}
    assert writes_by_id["ACH-PH-01"].progress_value == 2.0
    assert writes_by_id["ACH-PH-01"].unlocked is False
    assert all(b.badge_id != "ACH-PH-01" for b in res_p1_partial.newly_unlocked)

    prog_3_clears = prog_2_clears.model_copy(
        update={"status": "mastered", "current_streak": 3, "best_streak": 3}
    )
    res_p1_unlock = evaluate_curriculum_session_achievements(
        user_profile=user,
        catalog=catalog,
        module=mg_gate,
        request=req_p1,
        metrics=metrics_pass,
        decision=GateDecision(True, True, "mastered", 3, 3, None, "3/3"),
        all_progress=[prog_3_clears],
        graduated_vault_count=0,
        streak_state=streak,
        streak_delta=delta,
        stored_achievements=list(res_p1_partial.writes),
        now_iso=now_iso,
    )
    assert any(b.badge_id == "ACH-PH-01" for b in res_p1_unlock.newly_unlocked)

    # ACH-PH-02: ST-2.4.6 anti-gaming — hints disqualify even at 100% accuracy.
    st_gate = catalog.modules_by_id["st_2_4_6"]
    req_p2 = CurriculumSessionCreateRequest(
        session_id="sess-ph02-01",
        module_id="st_2_4_6",
        attempts=[
            CurriculumExerciseAttempt(
                exercise_id="ex_st_2_4_6_01",
                solved=True,
                hints_used=1,
            )
        ],
        duration_sec=300,
    )
    res_p2_hinted = evaluate_curriculum_session_achievements(
        user_profile=user,
        catalog=catalog,
        module=st_gate,
        request=req_p2,
        metrics=SessionScoreMetrics(90, 3, 100.0, 1, ()),
        decision=GateDecision(False, False, "in_progress", 0, 0, None, "hints"),
        all_progress=[],
        graduated_vault_count=0,
        streak_state=streak,
        streak_delta=delta,
        stored_achievements=[],
        now_iso=now_iso,
    )
    assert all(rec.badge_id != "ACH-PH-02" for rec in res_p2_hinted.writes)

    # ACH-PH-02 clean 0-hint pass unlocks.
    prog_p2_mastered = UserModuleProgress(
        uid=user.uid,
        module_id="st_2_4_6",
        phase_id="phase_2",
        status="mastered",
        best_score_100=88,
        stars=2,
        current_streak=1,
        best_streak=1,
        attempts_count=1,
    )
    res_p2_clean = evaluate_curriculum_session_achievements(
        user_profile=user,
        catalog=catalog,
        module=st_gate,
        request=req_p2,
        metrics=SessionScoreMetrics(88, 2, 85.0, 0, ()),
        decision=GateDecision(True, True, "mastered", 1, 1, None, "passed"),
        all_progress=[prog_p2_mastered],
        graduated_vault_count=0,
        streak_state=streak,
        streak_delta=delta,
        stored_achievements=[],
        now_iso=now_iso,
    )
    assert any(b.badge_id == "ACH-PH-02" for b in res_p2_clean.newly_unlocked)

    # ACH-PH-05 Option A alignment (#50): eg_3_3_6 6-round Lucena & Philidor streak.
    # Mastering eg_3_4_6 alone must NOT unlock ACH-PH-05; partial 3/6 streak stays locked.
    eg_3_3_6_mod = catalog.modules_by_id["eg_3_3_6"]
    res_ph05_partial = evaluate_curriculum_session_achievements(
        user_profile=user,
        catalog=catalog,
        module=eg_3_3_6_mod,
        request=CurriculumSessionCreateRequest(
            session_id="sess-eg-336-partial",
            module_id="eg_3_3_6",
            attempts=[CurriculumExerciseAttempt(exercise_id="ex_eg_3_3_6_01", solved=True)],
            duration_sec=240,
        ),
        metrics=SessionScoreMetrics(95, 3, 100.0, 0, ()),
        decision=GateDecision(False, True, "in_progress", 3, 3, None, "3/6 streak"),
        all_progress=[
            UserModuleProgress(
                uid=user.uid,
                module_id="eg_3_4_6",
                phase_id="phase_3",
                status="mastered",
                stars=3,
                best_streak=3,
            ),
            UserModuleProgress(
                uid=user.uid,
                module_id="eg_3_3_6",
                phase_id="phase_3",
                status="in_progress",
                stars=3,
                current_streak=3,
                best_streak=3,
            ),
        ],
        graduated_vault_count=0,
        streak_state=streak,
        streak_delta=delta,
        stored_achievements=[],
        now_iso=now_iso,
    )
    ph05_partial_writes = {rec.badge_id: rec for rec in res_ph05_partial.writes}
    assert ph05_partial_writes["ACH-PH-05"].progress_value == 3.0
    assert ph05_partial_writes["ACH-PH-05"].unlocked is False

    # ACH-PH-03, ACH-PH-04, ACH-PH-05, ACH-PH-06, ACH-PH-07, ACH-PH-08 (Phase 3-6 gates).
    p3_p6_progress: list[UserModuleProgress] = [
        UserModuleProgress(
            uid=user.uid,
            module_id="eg_3_2_6",
            phase_id="phase_3",
            status="mastered",
            stars=3,
        ),
        UserModuleProgress(
            uid=user.uid,
            module_id="eg_3_3_6",
            phase_id="phase_3",
            status="mastered",
            stars=3,
            current_streak=6,
            best_streak=6,
        ),
        UserModuleProgress(
            uid=user.uid,
            module_id="im_4_4_6",
            phase_id="phase_4",
            status="mastered",
            stars=3,
        ),
        UserModuleProgress(
            uid=user.uid,
            module_id="wp_5_1_6",
            phase_id="phase_5",
            status="mastered",
            stars=3,
        ),
        UserModuleProgress(
            uid=user.uid,
            module_id="wp_5_3_6",
            phase_id="phase_5",
            status="mastered",
            stars=3,
        ),
        UserModuleProgress(
            uid=user.uid,
            module_id="wp_5_4_6",
            phase_id="phase_5",
            status="mastered",
            stars=3,
        ),
    ]
    for mod in catalog.modules_by_phase["phase_6"]:
        p3_p6_progress.append(
            UserModuleProgress(
                uid=user.uid,
                module_id=mod.module_id,
                phase_id="phase_6",
                status="mastered",
                best_score_100=80,
                stars=2,
            )
        )
    # Without 10 annotated Rapid games, ACH-PH-08 caps at 53/54 and stays locked.
    wp_sprint_mod = catalog.modules_by_id["wp_5_4_6"]
    res_ph08_blocked = evaluate_curriculum_session_achievements(
        user_profile=user,
        catalog=catalog,
        module=wp_sprint_mod,
        request=CurriculumSessionCreateRequest(
            session_id="sess-wp-sprint-no-reviews",
            module_id="wp_5_4_6",
            attempts=[CurriculumExerciseAttempt(exercise_id="ex_wp_01", solved=True)],
            duration_sec=480,
            session_type="woodpecker_sprint",
        ),
        metrics=SessionScoreMetrics(92, 3, 90.0, 0, ()),
        decision=GateDecision(True, True, "mastered", 1, 1, None, "sprint passed"),
        all_progress=p3_p6_progress,
        graduated_vault_count=0,
        streak_state=streak,
        streak_delta=delta.model_copy(update={"woodpecker_sprint_exempt": True}),
        stored_achievements=[],
        now_iso=now_iso,
    )
    ph08_blocked = {rec.badge_id: rec for rec in res_ph08_blocked.writes}["ACH-PH-08"]
    assert ph08_blocked.progress_value == 53.0
    assert ph08_blocked.unlocked is False

    # Pre-seed 10 Move-12 Rapid audits on ACH-PH-04 and 10 valid self-reviews for ACH-PH-08.
    seeded_ph04 = UserAchievementRecord(
        uid=user.uid,
        badge_id="ACH-PH-04",
        progress_value=10.0,
        target_threshold=10.0,
        unlocked=False,
    )
    streak_with_10_reviews = streak.model_copy(update={"valid_self_reviews_count": 10})
    res_p3_p6 = evaluate_curriculum_session_achievements(
        user_profile=user,
        catalog=catalog,
        module=wp_sprint_mod,
        request=CurriculumSessionCreateRequest(
            session_id="sess-wp-sprint",
            module_id="wp_5_4_6",
            attempts=[CurriculumExerciseAttempt(exercise_id="ex_wp_01", solved=True)],
            duration_sec=7200,
            session_type="woodpecker_sprint",
        ),
        metrics=SessionScoreMetrics(92, 3, 90.0, 0, ()),
        decision=GateDecision(True, True, "mastered", 1, 1, None, "sprint passed"),
        all_progress=p3_p6_progress,
        graduated_vault_count=0,
        streak_state=streak_with_10_reviews,
        streak_delta=delta.model_copy(update={"woodpecker_sprint_exempt": True}),
        stored_achievements=[seeded_ph04],
        now_iso=now_iso,
    )
    unlocked_ids = {item.badge_id for item in res_p3_p6.newly_unlocked}
    assert {
        "ACH-PH-03",
        "ACH-PH-04",
        "ACH-PH-05",
        "ACH-PH-06",
        "ACH-PH-07",
        "ACH-PH-08",
        "ACH-PR-06",
    }.issubset(unlocked_ids)


def test_cognitive_skill_badges_ach_cg_01_to_08_and_anti_gaming() -> None:
    """Verify ACH-CG-01..08 progress, unlock, void/duplicate guards, and Rapid win rule."""
    catalog = _catalog()
    user = _user()
    now_iso = "2026-12-06T12:00:00Z"
    streak = UserStreakState(
        uid=user.uid,
        best_zero_hang_puzzle_streak=20,
        valid_rapid_games_count=1,
    )
    stored: dict[str, UserAchievementRecord] = {}

    # Void-disconnected game with 100s MUST be rejected for cognitive badges.
    void_game = _make_game(
        "game-000000000001",
        void_disconnect=True,
        scores=(100, 100, 100, 100, 100),
    )
    res_void = evaluate_game_achievements(
        user_profile=user,
        catalog=catalog,
        game=void_game,
        streak_state=UserStreakState(uid=user.uid),
        streak_delta=_zero_delta(rapid_valid=False),
        stored_achievements=[],
        now_iso=now_iso,
    )
    assert res_void.writes == ()
    assert res_void.newly_unlocked == ()

    # 3 distinct games scoring 80+ on all 5D dimensions unlock ACH-CG-01..05 on game #3,
    # and ACH-CG-06 on game #1.
    for idx in range(1, 4):
        game = _make_game(
            f"game-00000000001{idx}",
            mode="sparring",
            time_control=None,
            result="win",
            moves_count=35,
            scores=(85, 82, 81, 80, 88),
        )
        res = evaluate_game_achievements(
            user_profile=user,
            catalog=catalog,
            game=game,
            streak_state=streak if idx == 3 else UserStreakState(uid=user.uid),
            streak_delta=_zero_delta(rapid_valid=None),
            stored_achievements=list(stored.values()),
            now_iso=now_iso,
        )
        for rec in res.writes:
            stored[rec.badge_id] = rec
        unlocked = {item.badge_id for item in res.newly_unlocked}
        if idx == 1:
            assert "ACH-CG-06" in unlocked
            assert "ACH-CG-01" not in unlocked
            # Duplicate re-submission of game #1 must NOT double-count ACH-CG-01..05.
            dup = evaluate_game_achievements(
                user_profile=user,
                catalog=catalog,
                game=game,
                streak_state=UserStreakState(uid=user.uid),
                streak_delta=_zero_delta(rapid_valid=None),
                stored_achievements=list(stored.values()),
                now_iso=now_iso,
                is_duplicate_game=True,
            )
            assert dup.writes == ()
        if idx == 3:
            assert {
                "ACH-CG-01",
                "ACH-CG-02",
                "ACH-CG-03",
                "ACH-CG-04",
                "ACH-CG-05",
                "ACH-CG-07",
            }.issubset(unlocked)

    # ACH-CG-08 anti-gaming: sparring win with material=98 does NOT unlock; Rapid loss does NOT.
    sparring_98 = _make_game(
        "game-000000000021",
        mode="sparring",
        time_control=None,
        result="win",
        moves_count=40,
        scores=(98, 70, 70, 70, 70),
    )
    res_spar = evaluate_game_achievements(
        user_profile=user,
        catalog=catalog,
        game=sparring_98,
        streak_state=streak,
        streak_delta=_zero_delta(rapid_valid=None),
        stored_achievements=list(stored.values()),
        now_iso=now_iso,
    )
    assert all(rec.badge_id != "ACH-CG-08" for rec in res_spar.writes)

    rapid_loss_98 = _make_game(
        "game-000000000022",
        mode="rapid_training",
        time_control="15+10",
        result="loss",
        moves_count=40,
        scores=(98, 70, 70, 70, 70),
    )
    res_loss = evaluate_game_achievements(
        user_profile=user,
        catalog=catalog,
        game=rapid_loss_98,
        streak_state=streak,
        streak_delta=_zero_delta(rapid_valid=True),
        stored_achievements=list(stored.values()),
        now_iso=now_iso,
    )
    assert all(rec.badge_id != "ACH-CG-08" for rec in res_loss.writes)

    # Rapid 30+ move win with material=95 unlocks ACH-CG-08.
    rapid_win_95 = _make_game(
        "game-000000000023",
        mode="rapid_training",
        time_control="15+10",
        result="win",
        moves_count=34,
        scores=(95, 70, 70, 70, 70),
    )
    res_win = evaluate_game_achievements(
        user_profile=user,
        catalog=catalog,
        game=rapid_win_95,
        streak_state=streak,
        streak_delta=_zero_delta(rapid_valid=True),
        stored_achievements=list(stored.values()),
        now_iso=now_iso,
    )
    assert any(b.badge_id == "ACH-CG-08" for b in res_win.newly_unlocked)


def test_continuity_process_and_streak_cadence_all_16_badges() -> None:
    """Verify ACH-PR-01..08 and ACH-ST-01..08 unlock conditions and anti-gaming guards."""
    catalog = _catalog()
    user = _user(tz="Europe/Kyiv", rest_days=[6])
    now_iso = "2026-12-06T12:00:00Z"
    mg_mod = catalog.modules_by_id["mg_1_1_1"]
    req = CurriculumSessionCreateRequest(
        session_id="sess-pr-st-01",
        module_id="mg_1_1_1",
        attempts=[CurriculumExerciseAttempt(exercise_id="ex_mg_1_1_1_01", solved=True)],
        duration_sec=300,
    )

    # Anti-gaming: 100 puzzles @ 69% accuracy MUST NOT unlock ACH-PR-08,
    # and 25 modules mastered at 1-star MUST NOT unlock ACH-PR-06.
    low_acc_streak = UserStreakState(
        uid=user.uid,
        total_calibrated_puzzles_solved=100,
        total_calibrated_puzzles_correct=69,
    )
    one_star_modules = [
        UserModuleProgress(
            uid=user.uid,
            module_id=mod.module_id,
            phase_id=mod.phase_id,
            status="mastered",
            stars=1,
        )
        for mod in catalog.modules[:25]
    ]
    res_blocked = evaluate_curriculum_session_achievements(
        user_profile=user,
        catalog=catalog,
        module=mg_mod,
        request=req,
        metrics=SessionScoreMetrics(65, 1, 70.0, 0, ()),
        decision=GateDecision(True, True, "mastered", 1, 1, None, "ok"),
        all_progress=one_star_modules,
        graduated_vault_count=0,
        streak_state=low_acc_streak,
        streak_delta=_zero_delta(),
        stored_achievements=[],
        now_iso=now_iso,
    )
    blocked_writes = {r.badge_id: r for r in res_blocked.writes}
    assert blocked_writes["ACH-PR-08"].unlocked is False
    assert blocked_writes["ACH-PR-08"].progress_value == 69.0
    assert "ACH-PR-06" not in blocked_writes

    # Now qualify all 16 Continuity/Process & Streak/Cadence badges cleanly.
    full_streak = UserStreakState(
        uid=user.uid,
        current_daily_streak=60,
        longest_daily_streak=60,
        weekly_cadence_streak=12,
        valid_rapid_games_count=10,
        valid_self_reviews_count=1,
        rebound_restored_count=1,
        distinct_phases_touched=["phase_1", "phase_2"],
        total_calibrated_puzzles_solved=100,
        total_calibrated_puzzles_correct=70,
    )
    two_star_modules = [
        UserModuleProgress(
            uid=user.uid,
            module_id=mod.module_id,
            phase_id=mod.phase_id,
            status="mastered",
            stars=2,
        )
        for mod in catalog.modules[:25]
    ]
    res_all = evaluate_curriculum_session_achievements(
        user_profile=user,
        catalog=catalog,
        module=mg_mod,
        request=req,
        metrics=SessionScoreMetrics(90, 3, 100.0, 0, ()),
        decision=GateDecision(True, True, "mastered", 1, 1, None, "ok"),
        all_progress=two_star_modules,
        graduated_vault_count=10,
        streak_state=full_streak,
        streak_delta=_zero_delta(),
        stored_achievements=[],
        now_iso=now_iso,
    )
    unlocked_ids = {item.badge_id for item in res_all.newly_unlocked}
    expected_16 = {
        "ACH-PR-01",
        "ACH-PR-02",
        "ACH-PR-03",
        "ACH-PR-04",
        "ACH-PR-05",
        "ACH-PR-06",
        "ACH-PR-07",
        "ACH-PR-08",
        "ACH-ST-01",
        "ACH-ST-02",
        "ACH-ST-03",
        "ACH-ST-04",
        "ACH-ST-05",
        "ACH-ST-06",
        "ACH-ST-07",
        "ACH-ST-08",
    }
    assert expected_16.issubset(unlocked_ids)

    # Zero-write stability invariant: re-evaluating after unlock emits 0 writes & 0 notices.
    res_stable = evaluate_curriculum_session_achievements(
        user_profile=user,
        catalog=catalog,
        module=mg_mod,
        request=req,
        metrics=SessionScoreMetrics(90, 3, 100.0, 0, ()),
        decision=GateDecision(True, True, "mastered", 1, 1, None, "ok"),
        all_progress=two_star_modules,
        graduated_vault_count=2,
        streak_state=full_streak,
        streak_delta=_zero_delta(),
        stored_achievements=list(res_all.writes),
        now_iso="2026-12-07T12:00:00Z",
    )
    assert res_stable.writes == ()
    assert res_stable.newly_unlocked == ()


def test_fatigue_cap_freezes_badge_credit_except_woodpecker_sprint() -> None:
    """STRK-06: >=90 min/day freezes badge unlocks on standard sessions, not Woodpecker sprints."""
    catalog = _catalog()
    user = _user()
    now_utc = datetime(2026, 12, 6, 15, 0, tzinfo=timezone.utc)
    now_iso = format_utc_iso(now_utc)
    mg_mod = catalog.modules_by_id["mg_1_1_1"]
    req = CurriculumSessionCreateRequest(
        session_id="sess-fatigue-01",
        module_id="mg_1_1_1",
        attempts=[CurriculumExerciseAttempt(exercise_id="ex_mg_1_1_1_01", solved=True)],
        duration_sec=5400,
    )
    metrics = SessionScoreMetrics(95, 3, 100.0, 0, ())
    decision = GateDecision(True, True, "mastered", 1, 1, None, "ok")

    # Fill 90 min today first.
    state_90, _ = apply_curriculum_session_to_streak(
        None,
        user,
        module=mg_mod,
        request=req,
        metrics=metrics,
        decision=decision,
        now_utc=now_utc,
    )
    assert state_90.fatigue_cap_reached_today is True

    # Next standard session at >=90 min is frozen -> zero badge writes or unlocks.
    state_frozen, delta_frozen = apply_curriculum_session_to_streak(
        state_90,
        user,
        module=mg_mod,
        request=req.model_copy(update={"session_id": "sess-fatigue-02", "duration_sec": 600}),
        metrics=metrics,
        decision=decision,
        now_utc=now_utc + timedelta(minutes=10),
    )
    assert delta_frozen.credit_frozen_by_fatigue is True
    frozen_res = evaluate_curriculum_session_achievements(
        user_profile=user,
        catalog=catalog,
        module=mg_mod,
        request=req,
        metrics=metrics,
        decision=decision,
        all_progress=[],
        graduated_vault_count=10,
        streak_state=state_frozen,
        streak_delta=delta_frozen,
        stored_achievements=[],
        now_iso=now_iso,
    )
    assert frozen_res.writes == ()
    assert frozen_res.newly_unlocked == ()

    # Woodpecker Cycle 6/7 sprint IS exempt from STRK-06 and unlocks ACH-PH-07.
    wp_mod = catalog.modules_by_id["wp_5_4_6"]
    wp_req = CurriculumSessionCreateRequest(
        session_id="sess-wp-exempt",
        module_id="wp_5_4_6",
        attempts=[CurriculumExerciseAttempt(exercise_id="ex_wp_01", solved=True)],
        duration_sec=3600,
        session_type="woodpecker_sprint",
    )
    state_wp, delta_wp = apply_curriculum_session_to_streak(
        state_90,
        user,
        module=wp_mod,
        request=wp_req,
        metrics=SessionScoreMetrics(92, 3, 90.0, 0, ()),
        decision=GateDecision(True, True, "mastered", 1, 1, None, "sprint ok"),
        now_utc=now_utc + timedelta(minutes=20),
    )
    assert delta_wp.credit_frozen_by_fatigue is False
    assert delta_wp.woodpecker_sprint_exempt is True
    wp_res = evaluate_curriculum_session_achievements(
        user_profile=user,
        catalog=catalog,
        module=wp_mod,
        request=wp_req,
        metrics=SessionScoreMetrics(92, 3, 90.0, 0, ()),
        decision=GateDecision(True, True, "mastered", 1, 1, None, "sprint ok"),
        all_progress=[
            UserModuleProgress(
                uid=user.uid,
                module_id="wp_5_3_6",
                phase_id="phase_5",
                status="mastered",
                stars=3,
            ),
            UserModuleProgress(
                uid=user.uid,
                module_id="wp_5_4_6",
                phase_id="phase_5",
                status="mastered",
                stars=3,
            ),
        ],
        graduated_vault_count=0,
        streak_state=state_wp,
        streak_delta=delta_wp,
        stored_achievements=[],
        now_iso=now_iso,
    )
    assert any(b.badge_id == "ACH-PH-07" for b in wp_res.newly_unlocked)


def test_http_session_game_patch_and_summary_end_to_end(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """Verify POST /api/curriculum/sessions, POST /api/games, PATCH /api/me & summary hooks."""
    client, storage = _build_client()
    headers = {"Authorization": "Bearer dev:badges@jodachess.local"}
    uid = client.get("/api/me", headers=headers).json()["uid"]

    # 1. PATCH /api/me configuring timezone & rest day unlocks ACH-ST-08 (1 doc written).
    patch_res = client.patch(
        "/api/me",
        headers=headers,
        json={"settings": {"timezone": "Europe/Kyiv", "restDays": [6]}},
    )
    assert patch_res.status_code == 200
    stored_after_patch = storage.list_achievements(uid)
    assert [rec.badge_id for rec in stored_after_patch] == [HEALTHY_REST_BADGE_ID]
    assert stored_after_patch[0].unlocked is True

    # 2. Seed prerequisites before mg_1_4_6 and clear it 3x consecutively -> unlocks ACH-PH-01.
    _seed_mastered_before(storage, uid, "mg_1_4_6", stars=3)
    catalog = _catalog()
    mg_ex_id = catalog.exercises_by_module["mg_1_4_6"][0].exercise_id

    for idx in range(1, 4):
        monkeypatch.setattr(
            app_module,
            "utc_now_iso",
            lambda day=idx: f"2026-12-0{day}T12:00:00Z",
        )
        res = client.post(
            "/api/curriculum/sessions",
            headers=headers,
            json={
                "sessionId": f"sess-mg-exit-0{idx}",
                "moduleId": "mg_1_4_6",
                "durationSec": 240,
                "attempts": [{"exerciseId": mg_ex_id, "solved": True, "solveTimeMs": 4000}],
            },
        )
        assert res.status_code == 200
        body = res.json()
        unlocked_ids = [b["badgeId"] for b in body["newlyUnlockedBadges"]]
        if idx < 3:
            assert "ACH-PH-01" not in unlocked_ids
        else:
            assert "ACH-PH-01" in unlocked_ids
            assert "ACH-ST-01" in unlocked_ids  # 3-day consecutive streak!
            ph01 = next(b for b in body["newlyUnlockedBadges"] if b["badgeId"] == "ACH-PH-01")
            assert ph01["title"]["en"] == "Zero-Hang Graduate"
            assert ph01["title"]["uk"] == "Випускник без зівків"
            assert ph01["iconKey"] == "shield_bronze"

    # Idempotent replay of session #3 MUST return empty newlyUnlockedBadges and zero writes.
    replay_res = client.post(
        "/api/curriculum/sessions",
        headers=headers,
        json={
            "sessionId": "sess-mg-exit-03",
            "moduleId": "mg_1_4_6",
            "durationSec": 240,
            "attempts": [{"exerciseId": mg_ex_id, "solved": True, "solveTimeMs": 4000}],
        },
    )
    assert replay_res.status_code == 200
    assert replay_res.json()["idempotentReplay"] is True
    assert replay_res.json()["newlyUnlockedBadges"] == []

    # 3. POST /api/games: first without selfReview, then re-attach valid STRK-08 selfReview.
    monkeypatch.setattr(app_module, "utc_now_iso", lambda: "2026-12-03T15:00:00Z")
    session_res = client.post(
        "/api/games/session",
        headers=headers,
        json={"mode": "rapid_training", "timeControl": "15+10", "level": 3},
    )
    game_id = session_res.json()["gameId"]

    game_res_1 = client.post(
        "/api/games",
        headers=headers,
        json={
            "gameId": game_id,
            "mode": "rapid_training",
            "level": 3,
            "timeControl": "15+10",
            "result": "win",
            "movesCount": 36,
            "pgn": "1. e4 e5 2. Nf3 Nc6",
            "scores5d": {
                "material": 96,
                "tactics": 82,
                "calculation": 78,
                "kingSafety": 80,
                "tempo": 76,
            },
            "durationSec": 900,
        },
    )
    assert game_res_1.status_code == 201
    unlocked_game_1 = {b["badgeId"] for b in game_res_1.json()["newlyUnlockedBadges"]}
    assert {"ACH-PR-01", "ACH-CG-06", "ACH-CG-08"}.issubset(unlocked_game_1)
    assert "ACH-PR-02" not in unlocked_game_1

    # Anti-gaming: selfReview AFTER engine (completedBeforeEngine=False) does NOT unlock ACH-PR-02.
    bad_review_res = client.post(
        "/api/games",
        headers=headers,
        json={
            "gameId": game_id,
            "mode": "rapid_training",
            "level": 3,
            "timeControl": "15+10",
            "result": "win",
            "movesCount": 36,
            "pgn": "1. e4 e5 2. Nf3 Nc6",
            "scores5d": {
                "material": 96,
                "tactics": 82,
                "calculation": 78,
                "kingSafety": 80,
                "tempo": 76,
            },
            "selfReview": {
                "unassistedNotes": "word " * 220,
                "wordCount": 220,
                "variationCount": 4,
                "completedBeforeEngine": False,
            },
        },
    )
    assert bad_review_res.status_code == 201
    assert bad_review_res.json()["newlyUnlockedBadges"] == []
    # Confirm duplicate POST did NOT increment ACH-CG-01 past 1.0!
    cg01_after_bad = storage.get_achievement(uid, "ACH-CG-01")
    assert cg01_after_bad is not None
    assert cg01_after_bad.progress_value == 1.0

    # Now attach a VALID unassisted self-review -> unlocks ACH-PR-02 without double-counting CG-01.
    good_review_res = client.post(
        "/api/games",
        headers=headers,
        json={
            "gameId": game_id,
            "mode": "rapid_training",
            "level": 3,
            "timeControl": "15+10",
            "result": "win",
            "movesCount": 36,
            "pgn": "1. e4 e5 2. Nf3 Nc6",
            "scores5d": {
                "material": 96,
                "tactics": 82,
                "calculation": 78,
                "kingSafety": 80,
                "tempo": 76,
            },
            "selfReview": {
                "unassistedNotes": "Calculated key lines before opening Stockfish.",
                "variationCount": 3,
                "move12Imbalances": ["pawn_structure"],
                "completedBeforeEngine": True,
            },
        },
    )
    assert good_review_res.status_code == 201
    unlocked_review = {b["badgeId"] for b in good_review_res.json()["newlyUnlockedBadges"]}
    assert unlocked_review == {"ACH-PR-02"}
    cg01_final = storage.get_achievement(uid, "ACH-CG-01")
    ph04_final = storage.get_achievement(uid, "ACH-PH-04")
    assert cg01_final is not None and cg01_final.progress_value == 1.0
    assert ph04_final is not None and ph04_final.progress_value == 1.0
    assert ph04_final.unlocked is False

    # 4. GET /api/gamification/summary merges all 32 catalog badges with persisted docs (0 writes).
    summary_res = client.get("/api/gamification/summary", headers=headers)
    assert summary_res.status_code == 200
    summary = summary_res.json()
    assert summary["totalBadges"] == 32
    assert len(summary["achievements"]) == 32
    # Verify only touched/unlocked badges were persisted (untouched badges NOT stored!).
    persisted_docs = storage.list_achievements(uid)
    assert len(persisted_docs) < 32
    assert all(rec.progress_value > 0.0 or rec.unlocked for rec in persisted_docs)
    summary_by_id = {item["badgeId"]: item for item in summary["achievements"]}
    assert summary_by_id["ACH-PH-01"]["unlocked"] is True
    assert summary_by_id["ACH-PR-02"]["unlocked"] is True
    assert summary_by_id["ACH-PH-08"]["unlocked"] is False
    assert summary_by_id["ACH-PH-08"]["progressValue"] == 0.0


def test_mistake_vault_graduation_increments_ach_pr_03_via_http() -> None:
    """Graduating a missed puzzle from Mistake Vault increments ACH-PR-03 incrementally."""
    client, storage = _build_client()
    headers = {"Authorization": "Bearer dev:vaultgrad@jodachess.local"}
    uid = client.get("/api/me", headers=headers).json()["uid"]
    catalog = _catalog()
    ex_id = catalog.exercises_by_module["mg_1_1_1"][0].exercise_id

    # Miss -> enters Mistake Vault.
    client.post(
        "/api/curriculum/sessions",
        headers=headers,
        json={
            "sessionId": "sess-mv-miss-01",
            "moduleId": "mg_1_1_1",
            "durationSec": 60,
            "attempts": [{"exerciseId": ex_id, "solved": False, "mistakesCount": 1}],
        },
    )
    assert storage.get_achievement(uid, "ACH-PR-03") is None

    # Clean solve #1 -> streak 1, still in Mistake Vault.
    client.post(
        "/api/curriculum/sessions",
        headers=headers,
        json={
            "sessionId": "sess-mv-clean-01",
            "moduleId": "mg_1_1_1",
            "durationSec": 60,
            "attempts": [{"exerciseId": ex_id, "solved": True, "solveTimeMs": 3000}],
        },
    )
    assert storage.get_achievement(uid, "ACH-PR-03") is None

    # Clean solve #2 -> graduates out of Mistake Vault -> ACH-PR-03 progresses to 1.0!
    client.post(
        "/api/curriculum/sessions",
        headers=headers,
        json={
            "sessionId": "sess-mv-clean-02",
            "moduleId": "mg_1_1_1",
            "durationSec": 60,
            "attempts": [{"exerciseId": ex_id, "solved": True, "solveTimeMs": 3000}],
        },
    )
    rec = storage.get_achievement(uid, "ACH-PR-03")
    assert rec is not None
    assert rec.progress_value == 1.0
    assert rec.unlocked is False

    # Pure helper check.
    prev_state = UserExerciseState(
        uid=uid,
        exercise_id=ex_id,
        module_id="mg_1_1_1",
        in_mistake_vault=True,
    )
    grad_state = prev_state.model_copy(update={"in_mistake_vault": False, "streak_count": 2})
    assert count_graduated_vault_exercises([prev_state], [grad_state]) == 1


@dataclass
class _FakeSnapshot:
    id: str
    data: dict[str, object] | None

    @property
    def exists(self) -> bool:
        """Return True when document exists in fake Firestore store."""
        return self.data is not None

    def to_dict(self) -> dict[str, object] | None:
        """Return shallow copy of stored document data."""
        return dict(self.data) if self.data is not None else None


class _FakeDocRef:
    def __init__(self, store: dict[str, dict[str, object]], doc_id: str) -> None:
        self._store = store
        self._doc_id = doc_id

    def get(self) -> _FakeSnapshot:
        """Fetch snapshot for this document."""
        return _FakeSnapshot(self._doc_id, self._store.get(self._doc_id))

    def set(self, document_data: Mapping[str, object], merge: bool = False) -> None:
        """Persist document with optional merge semantics."""
        if merge and self._doc_id in self._store:
            merged = dict(self._store[self._doc_id])
            merged.update(document_data)
            self._store[self._doc_id] = merged
        else:
            self._store[self._doc_id] = dict(document_data)


class _FakeCollection:
    def __init__(self, store: dict[str, dict[str, object]]) -> None:
        self._store = store

    def document(self, document_id: str) -> _FakeDocRef:
        """Return a reference to a single document."""
        return _FakeDocRef(self._store, document_id)

    def stream(self) -> Iterable[_FakeSnapshot]:
        """Iterate over all documents in this collection."""
        return [_FakeSnapshot(doc_id, data) for doc_id, data in self._store.items()]


class _FakeWriteBatch:
    def __init__(self) -> None:
        self._ops: list[tuple[_FakeDocRef, Mapping[str, object], bool]] = []
        self.committed: bool = False

    def set(
        self,
        reference: _FakeDocRef,
        document_data: Mapping[str, object],
        merge: bool = False,
    ) -> None:
        """Queue a merge/replace set operation inside this batch."""
        self._ops.append((reference, dict(document_data), merge))

    def commit(self) -> None:
        """Apply all queued batch writes atomically."""
        for ref, data, merge in self._ops:
            ref.set(data, merge=merge)
        self.committed = True


class _FakeFirestoreClient:
    def __init__(self, *, support_batch: bool = True) -> None:
        self.collections: dict[str, dict[str, dict[str, object]]] = {}
        self._support_batch = support_batch
        self.batch_commits: int = 0

    def collection(self, collection_path: str) -> _FakeCollection:
        """Return or initialize an in-memory collection dict."""
        store = self.collections.setdefault(collection_path, {})
        return _FakeCollection(store)

    def batch(self) -> _FakeWriteBatch:
        """Return a tracking write batch when batching is enabled."""
        if not self._support_batch:
            raise AssertionError("batch() should not be called when disabled")
        wb = _FakeWriteBatch()
        orig_commit = wb.commit

        def _commit_and_count() -> None:
            orig_commit()
            self.batch_commits += 1

        wb.commit = _commit_and_count  # type: ignore[method-assign]
        return wb


def test_firestore_and_memory_storage_achievement_parity_and_batching() -> None:
    """Verify get_achievement, upsert_achievements batching, and summary parity across adapters."""
    fake_client = _FakeFirestoreClient(support_batch=True)
    fs_adapter = FirestoreStorageAdapter(client=fake_client)
    mem_adapter = InMemoryStorageAdapter()

    records = [
        UserAchievementRecord(
            uid="u-parity",
            badge_id="ACH-PH-01",
            progress_value=3.0,
            target_threshold=3.0,
            unlocked=True,
            unlocked_at="2026-12-06T12:00:00Z",
        ),
        UserAchievementRecord(
            uid="u-parity",
            badge_id="ACH-CG-01",
            progress_value=2.0,
            target_threshold=3.0,
            unlocked=False,
            unlocked_at=None,
        ),
    ]
    fs_adapter.upsert_achievements(records)
    mem_adapter.upsert_achievements(records)

    assert fake_client.batch_commits == 1
    stored_raw = fake_client.collections[USER_ACHIEVEMENTS_COLLECTION]
    assert set(stored_raw.keys()) == {"u-parity__ACH-PH-01", "u-parity__ACH-CG-01"}

    assert fs_adapter.get_achievement("u-parity", "ACH-PH-01") == mem_adapter.get_achievement(
        "u-parity",
        "ACH-PH-01",
    )
    assert fs_adapter.get_achievement("u-parity", "ACH-PH-08") is None
    assert mem_adapter.get_achievement("u-parity", "ACH-PH-08") is None
    assert fs_adapter.list_achievements("u-parity") == mem_adapter.list_achievements("u-parity")

    # Summary merge matches identically on both adapters.
    catalog = _catalog()
    user = _user("u-parity")
    now_utc = datetime(2026, 12, 6, 12, 0, tzinfo=timezone.utc)
    fs_summary = build_gamification_summary(
        user,
        None,
        fs_adapter.list_achievements("u-parity"),
        catalog,
        now_utc=now_utc,
    )
    mem_summary = build_gamification_summary(
        user,
        None,
        mem_adapter.list_achievements("u-parity"),
        catalog,
        now_utc=now_utc,
    )
    assert fs_summary == mem_summary
    assert fs_summary.unlocked_count == 1
    assert fs_summary.total_badges == 32


def test_profile_settings_evaluator_handles_utc_explicit_save() -> None:
    """Explicit PATCH /api/me save unlocks ACH-ST-08 even for UTC + Sunday users."""
    catalog = _catalog()
    utc_user = _user(tz="UTC", rest_days=[6])
    res_first = evaluate_profile_settings_achievements(
        user_profile=utc_user,
        catalog=catalog,
        existing_healthy_rest=None,
        settings_configured=True,
        now_iso="2026-12-06T12:00:00Z",
    )
    assert len(res_first.writes) == 1
    assert res_first.writes[0].badge_id == HEALTHY_REST_BADGE_ID
    assert res_first.writes[0].unlocked is True
    assert len(res_first.newly_unlocked) == 1

    # Re-saving settings emits zero writes once already unlocked.
    res_second = evaluate_profile_settings_achievements(
        user_profile=utc_user,
        catalog=catalog,
        existing_healthy_rest=res_first.writes[0],
        settings_configured=True,
        now_iso="2026-12-07T12:00:00Z",
    )
    assert res_second.writes == ()
    assert res_second.newly_unlocked == ()


def test_ach_ph_04_dual_gate_rapid_first_then_im446_unlocks_phase5(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """Story #65: 10 Move-12 Rapid games first -> IM-4.4.6 >=80% unlocks ACH-PH-04 + phase_5."""
    client, storage = _build_client()
    headers = {"Authorization": "Bearer dev:move12-first@jodachess.org"}

    me = client.get("/api/me", headers=headers).json()
    uid = me["uid"]

    # Unlock Phase 4 and im_4_4_6 prerequisites directly so we can test the dual gate cleanly.
    for mod_id, phase_id in (
        ("mg_1_4_6", "phase_1"),
        ("st_2_4_6", "phase_2"),
        ("eg_3_4_6", "phase_3"),
        ("im_4_4_5", "phase_4"),
    ):
        storage.upsert_module_progress(
            UserModuleProgress(
                uid=uid,
                module_id=mod_id,
                phase_id=phase_id,
                status="mastered",
                best_score_100=100,
                stars=3,
                current_streak=3,
                best_streak=3,
                attempts_count=1,
            )
        )

    # Anti-gaming: whitespace-only move12Imbalances and <30 move Rapid games do NOT count.
    monkeypatch.setattr(app_module, "utc_now_iso", lambda: "2026-12-07T08:00:00Z")
    res_short = client.post(
        "/api/games",
        headers=headers,
        json={
            "mode": "rapid_training",
            "level": 4,
            "timeControl": "15+10",
            "result": "win",
            "movesCount": 14,
            "pgn": "1. e4 e5",
            "scores5d": {
                "material": 80,
                "tactics": 80,
                "calculation": 80,
                "kingSafety": 80,
                "tempo": 80,
            },
            "selfReview": {
                "unassistedNotes": "Short game",
                "variationCount": 3,
                "move12Imbalances": ["pawn_structure"],
                "completedBeforeEngine": True,
            },
            "durationSec": 300,
        },
    )
    assert res_short.status_code == 201
    assert storage.get_achievement(uid, "ACH-PH-04") is None

    res_blank_tags = client.post(
        "/api/games",
        headers=headers,
        json={
            "mode": "rapid_training",
            "level": 4,
            "timeControl": "15+10",
            "result": "win",
            "movesCount": 34,
            "pgn": "1. e4 e5",
            "scores5d": {
                "material": 80,
                "tactics": 80,
                "calculation": 80,
                "kingSafety": 80,
                "tempo": 80,
            },
            "selfReview": {
                "unassistedNotes": "Blank imbalance tags",
                "variationCount": 3,
                "move12Imbalances": ["   "],
                "completedBeforeEngine": True,
            },
            "durationSec": 300,
        },
    )
    assert res_blank_tags.status_code == 201
    assert storage.get_achievement(uid, "ACH-PH-04") is None

    # Record 10 valid STRK-07 Rapid games with unassisted Move-12 self-reviews across days.
    for idx in range(1, 11):
        day = 8 + (idx // 3)
        hour = 10 + (idx % 3)
        monkeypatch.setattr(
            app_module,
            "utc_now_iso",
            lambda d=day, h=hour: f"2026-12-{d:02d}T{h:02d}:00:00Z",
        )
        sess_res = client.post(
            "/api/games/session",
            headers=headers,
            json={"mode": "rapid_training", "timeControl": "15+10", "level": 4},
        )
        gid = sess_res.json()["gameId"]

        # Step 1: Finish Rapid game without selfReview yet
        res_game = client.post(
            "/api/games",
            headers=headers,
            json={
                "gameId": gid,
                "mode": "rapid_training",
                "level": 4,
                "timeControl": "15+10",
                "result": "win",
                "movesCount": 36,
                "pgn": "1. e4 e5 2. Nf3 Nc6",
                "scores5d": {
                    "material": 85,
                    "tactics": 82,
                    "calculation": 80,
                    "kingSafety": 80,
                    "tempo": 78,
                },
                "durationSec": 600,
            },
        )
        assert res_game.status_code == 201

        # Step 2: Attach Move-12 unassisted self-review (pre-populated from Move12CheckInModal)
        res_review = client.post(
            "/api/games",
            headers=headers,
            json={
                "gameId": gid,
                "mode": "rapid_training",
                "level": 4,
                "timeControl": "15+10",
                "result": "win",
                "movesCount": 36,
                "pgn": "1. e4 e5 2. Nf3 Nc6",
                "scores5d": {
                    "material": 85,
                    "tactics": 82,
                    "calculation": 80,
                    "kingSafety": 80,
                    "tempo": 78,
                },
                "selfReview": {
                    "unassistedNotes": f"[Move 12 Check-In Plan] Game {idx} outpost plan",
                    "variationCount": 3,
                    "move12Imbalances": ["minor_pieces", "pawn_structure"],
                    "completedBeforeEngine": True,
                },
            },
        )
        assert res_review.status_code == 201
        assert res_review.json()["unlockedPhaseIds"] == []

        # Re-saving the same game MUST NOT double-increment ACH-PH-04!
        res_dup = client.post(
            "/api/games",
            headers=headers,
            json={
                "gameId": gid,
                "mode": "rapid_training",
                "level": 4,
                "timeControl": "15+10",
                "result": "win",
                "movesCount": 36,
                "pgn": "1. e4 e5 2. Nf3 Nc6",
                "scores5d": {
                    "material": 85,
                    "tactics": 82,
                    "calculation": 80,
                    "kingSafety": 80,
                    "tempo": 78,
                },
                "selfReview": {
                    "unassistedNotes": f"[Move 12 Check-In Plan] Game {idx} edited",
                    "variationCount": 3,
                    "move12Imbalances": ["minor_pieces", "pawn_structure"],
                    "completedBeforeEngine": True,
                },
            },
        )
        assert res_dup.status_code == 201
        ph04 = storage.get_achievement(uid, "ACH-PH-04")
        assert ph04 is not None
        assert ph04.progress_value == float(idx)
        assert ph04.unlocked is False

    # With 10 Move-12 Rapid games but IM-4.4.6 not yet mastered, Phase 5 MUST remain locked.
    phases_before = client.get("/api/curriculum/phases", headers=headers).json()["phases"]
    p5_before = next(p for p in phases_before if p["phase"]["phaseId"] == "phase_5")
    assert p5_before["unlocked"] is False

    # Now pass IM-4.4.6 Synthesis Boss (>=80% accuracy, 0 hints) -> unlocks ACH-PH-04 + phase_5!
    monkeypatch.setattr(app_module, "utc_now_iso", lambda: "2026-12-13T10:00:00Z")
    im446_detail = client.get("/api/curriculum/modules/im_4_4_6", headers=headers).json()
    im446_attempts = [
        {
            "exerciseId": ex["exerciseId"],
            "solved": True,
            "mistakesCount": 0,
            "hintsUsed": 0,
            "solveTimeMs": 8000,
            "pointsEarned": 100,
            "maxPoints": 100,
        }
        for ex in im446_detail["exercises"]
    ]
    boss_res = client.post(
        "/api/curriculum/sessions",
        headers=headers,
        json={
            "sessionId": "sess-im446-dual-gate-01",
            "moduleId": "im_4_4_6",
            "durationSec": 420,
            "attempts": im446_attempts,
        },
    )
    assert boss_res.status_code == 200
    boss_body = boss_res.json()
    assert boss_body["passedGate"] is True
    assert "phase_5" in boss_body["unlockedPhaseIds"]
    assert any(b["badgeId"] == "ACH-PH-04" for b in boss_body["newlyUnlockedBadges"])

    phases_after = client.get("/api/curriculum/phases", headers=headers).json()["phases"]
    p5_after = next(p for p in phases_after if p["phase"]["phaseId"] == "phase_5")
    assert p5_after["unlocked"] is True


def test_ach_ph_04_dual_gate_im446_first_then_tenth_move12_game_unlocks_phase5(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """Story #65: IM-4.4.6 >=80% first stays gated until 10th Move-12 Rapid game unlocks Phase 5."""
    client, storage = _build_client()
    headers = {"Authorization": "Bearer dev:boss-first@jodachess.org"}

    me = client.get("/api/me", headers=headers).json()
    uid = me["uid"]

    for mod_id, phase_id in (
        ("mg_1_4_6", "phase_1"),
        ("st_2_4_6", "phase_2"),
        ("eg_3_4_6", "phase_3"),
        ("im_4_4_5", "phase_4"),
    ):
        storage.upsert_module_progress(
            UserModuleProgress(
                uid=uid,
                module_id=mod_id,
                phase_id=phase_id,
                status="mastered",
                best_score_100=100,
                stars=3,
                current_streak=3,
                best_streak=3,
                attempts_count=1,
            )
        )

    # 1. Master IM-4.4.6 Boss (>=80%) FIRST with 0 Move-12 Rapid games.
    monkeypatch.setattr(app_module, "utc_now_iso", lambda: "2026-12-07T09:00:00Z")
    im446_detail = client.get("/api/curriculum/modules/im_4_4_6", headers=headers).json()
    im446_attempts = [
        {
            "exerciseId": ex["exerciseId"],
            "solved": True,
            "mistakesCount": 0,
            "hintsUsed": 0,
            "solveTimeMs": 7000,
            "pointsEarned": 90,
            "maxPoints": 100,
        }
        for ex in im446_detail["exercises"]
    ]
    boss_res = client.post(
        "/api/curriculum/sessions",
        headers=headers,
        json={
            "sessionId": "sess-im446-boss-first",
            "moduleId": "im_4_4_6",
            "durationSec": 360,
            "attempts": im446_attempts,
        },
    )
    assert boss_res.status_code == 200
    boss_body = boss_res.json()
    assert boss_body["passedGate"] is True
    # Phase 5 and ACH-PH-04 MUST stay locked until 10 Move-12 Rapid games are completed.
    assert "phase_5" not in boss_body["unlockedPhaseIds"]
    assert not any(b["badgeId"] == "ACH-PH-04" for b in boss_body["newlyUnlockedBadges"])

    phases_mid = client.get("/api/curriculum/phases", headers=headers).json()["phases"]
    p5_mid = next(p for p in phases_mid if p["phase"]["phaseId"] == "phase_5")
    assert p5_mid["unlocked"] is False

    # 2. Complete 9 Move-12 Rapid games -> ACH-PH-04 reaches 9/10, still locked & phase_5 locked.
    for idx in range(1, 10):
        day = 8 + (idx // 3)
        hour = 10 + (idx % 3)
        monkeypatch.setattr(
            app_module,
            "utc_now_iso",
            lambda d=day, h=hour: f"2026-12-{d:02d}T{h:02d}:00:00Z",
        )
        res = client.post(
            "/api/games",
            headers=headers,
            json={
                "mode": "rapid_training",
                "level": 4,
                "timeControl": "10+5",
                "result": "win",
                "movesCount": 32,
                "pgn": "1. d4 d5 2. c4 e6",
                "scores5d": {
                    "material": 84,
                    "tactics": 81,
                    "calculation": 79,
                    "kingSafety": 82,
                    "tempo": 77,
                },
                "selfReview": {
                    "unassistedNotes": f"[Move 12 Check-In Plan] Game {idx}",
                    "variationCount": 3,
                    "move12Imbalances": ["space", "files_squares"],
                    "completedBeforeEngine": True,
                },
                "durationSec": 500,
            },
        )
        assert res.status_code == 201
        assert res.json()["unlockedPhaseIds"] == []
        assert not any(b["badgeId"] == "ACH-PH-04" for b in res.json()["newlyUnlockedBadges"])

    ph04_nine = storage.get_achievement(uid, "ACH-PH-04")
    assert ph04_nine is not None
    assert ph04_nine.progress_value == 9.0
    assert ph04_nine.unlocked is False

    # 3. 10th Move-12 Rapid game -> unlocks BOTH ACH-PH-04 AND Phase 5 gate!
    monkeypatch.setattr(app_module, "utc_now_iso", lambda: "2026-12-14T11:00:00Z")
    res_tenth = client.post(
        "/api/games",
        headers=headers,
        json={
            "mode": "rapid_training",
            "level": 5,
            "timeControl": "15+10",
            "result": "win",
            "movesCount": 40,
            "pgn": "1. d4 d5 2. c4 e6",
            "scores5d": {
                "material": 88,
                "tactics": 85,
                "calculation": 84,
                "kingSafety": 83,
                "tempo": 80,
            },
            "selfReview": {
                "unassistedNotes": "[Move 12 Check-In Plan] Final 10th game",
                "variationCount": 3,
                "move12Imbalances": ["initiative", "development"],
                "completedBeforeEngine": True,
            },
            "durationSec": 650,
        },
    )
    assert res_tenth.status_code == 201
    tenth_body = res_tenth.json()
    assert any(b["badgeId"] == "ACH-PH-04" for b in tenth_body["newlyUnlockedBadges"])
    assert tenth_body["unlockedPhaseIds"] == ["phase_5"]

    ph04_ten = storage.get_achievement(uid, "ACH-PH-04")
    assert ph04_ten is not None
    assert ph04_ten.progress_value == 10.0
    assert ph04_ten.unlocked is True

    phases_final = client.get("/api/curriculum/phases", headers=headers).json()["phases"]
    p5_final = next(p for p in phases_final if p["phase"]["phaseId"] == "phase_5")
    assert p5_final["unlocked"] is True


def test_all_32_badges_end_to_end_http_integration_unlocks_and_verifies_summary(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """Story #84: Full HTTP integration verifying all 32 badges (ACH-PH/CG/PR/ST-01..08)."""
    client, storage = _build_client(include_v040=True)
    headers = {"Authorization": "Bearer dev:all32-grandmaster@jodachess.org"}
    catalog = _catalog()

    # 1. Hydrate user & configure timezone/rest days via PATCH /api/me -> unlocks ACH-ST-08
    monkeypatch.setattr(app_module, "utc_now_iso", lambda: "2026-12-01T10:00:00Z")
    me = client.get("/api/me", headers=headers).json()
    uid = me["uid"]
    patch_res = client.patch(
        "/api/me",
        headers=headers,
        json={"settings": {"timezone": "Europe/Kyiv", "restDays": [6]}},
    )
    assert patch_res.status_code == 200
    assert storage.get_achievement(uid, "ACH-ST-08") is not None
    assert storage.get_achievement(uid, "ACH-ST-08").unlocked is True  # type: ignore[union-attr]

    # 2. Seed baseline mastery for non-gate modules & historical streak counters so real HTTP
    #    sessions/games trigger every single one of the remaining 31 badge unlock paths cleanly.
    gate_modules = {
        "mg_1_4_6",
        "st_2_4_6",
        "eg_3_2_6",
        "eg_3_3_6",
        "im_4_4_6",
        "wp_5_1_6",
        "wp_5_3_6",
        "wp_5_4_6",
        "yu_6_3_18",
    }
    for mod in catalog.modules:
        if mod.module_id in gate_modules:
            continue
        storage.upsert_module_progress(
            UserModuleProgress(
                uid=uid,
                module_id=mod.module_id,
                phase_id=mod.phase_id,
                status="mastered",
                best_score_100=95,
                stars=3,
                current_streak=3,
                best_streak=3,
                attempts_count=1,
                completed_at="2026-12-01T09:00:00Z",
                updated_at="2026-12-01T09:00:00Z",
            )
        )

    # Pre-seed 59-day streak, 12-week cadence, 1 rebound, 20 zero-hang streak, 99 puzzles
    # so the next real HTTP curriculum session on Dec 2 pushes daily streak to 60 cleanly.
    storage.upsert_streak_state(
        UserStreakState(
            uid=uid,
            current_daily_streak=59,
            longest_daily_streak=59,
            last_qualified_local_date="2026-12-01",
            weekly_cadence_streak=12,
            rebound_restored_count=1,
            best_zero_hang_puzzle_streak=20,
            distinct_phases_touched=["phase_1", "phase_2", "phase_3", "phase_4", "phase_5"],
            total_calibrated_puzzles_solved=99,
            total_calibrated_puzzles_correct=95,
            updated_at="2026-12-01T10:00:00Z",
        )
    )

    # Seed 10 Mistake Vault exercises across st_2_1_1 (4), st_2_1_2 (4), st_2_1_3 (2) with
    # streak_count=2 so clean HTTP sessions graduate all 10 and unlock ACH-PR-03.
    vault_modules = ("st_2_1_1", "st_2_1_2", "st_2_1_3")
    vault_exs_by_mod = {
        mid: list(catalog.exercises_by_module[mid][: (2 if mid == "st_2_1_3" else 4)])
        for mid in vault_modules
    }
    assert sum(len(items) for items in vault_exs_by_mod.values()) == 10
    for mid, items in vault_exs_by_mod.items():
        for ex in items:
            storage.upsert_exercise_state(
                UserExerciseState(
                    uid=uid,
                    exercise_id=ex.exercise_id,
                    module_id=mid,
                    phase_id="phase_2",
                    in_mistake_vault=True,
                    streak_count=2,
                    attempts_count=2,
                    blunder_count=1,
                    next_review_at="2026-12-01T08:00:00Z",
                )
            )

    # 3. Complete Mistake Vault graduation sessions on Dec 2 (day 60 consecutive!) ->
    #    unlocks ACH-PR-03, ACH-PR-04, ACH-PR-06, ACH-PR-07, ACH-PR-08, ACH-CG-07, ACH-ST-01..07
    monkeypatch.setattr(app_module, "utc_now_iso", lambda: "2026-12-02T09:00:00Z")
    for mid, items in vault_exs_by_mod.items():
        vault_res = client.post(
            "/api/curriculum/sessions",
            headers=headers,
            json={
                "sessionId": f"sess-all32-vault-grad-{mid}",
                "moduleId": mid,
                "durationSec": 180,
                "attempts": [
                    {
                        "exerciseId": ex.exercise_id,
                        "solved": True,
                        "mistakesCount": 0,
                        "hintsUsed": 0,
                        "solveTimeMs": 5000,
                    }
                    for ex in items
                ],
            },
        )
        assert vault_res.status_code == 200

    # 4. Play & annotate 10 valid STRK-07 Rapid games with 5D >= 85 (material=96) and
    #    unassisted Move-12 self-reviews across HTTP POST /api/games:
    #    -> Unlocks ACH-CG-01..06, ACH-CG-08, ACH-PR-01, ACH-PR-02, ACH-PR-05
    #    -> Populates GET /api/games/diary (10/10 qualified & Move-12 audited)
    for idx in range(1, 11):
        day = 3 + (idx // 4)
        hour = 10 + (idx % 4)
        monkeypatch.setattr(
            app_module,
            "utc_now_iso",
            lambda d=day, h=hour: f"2026-12-{d:02d}T{h:02d}:00:00Z",
        )
        res_game = client.post(
            "/api/games",
            headers=headers,
            json={
                "mode": "rapid_training",
                "level": 5,
                "timeControl": "15+10",
                "result": "win",
                "movesCount": 36,
                "pgn": "1. e4 e5 2. Nf3 Nc6 3. Bb5 a6",
                "scores5d": {
                    "material": 96,
                    "tactics": 88,
                    "calculation": 85,
                    "kingSafety": 86,
                    "tempo": 84,
                },
                "highlightMove": f"16. Nd5! (#{idx})",
                "turningPoint": f"22. f4! (#{idx})",
                "selfReview": {
                    "unassistedNotes": f"[Move 12 Check-In Plan] Rapid game {idx} central break.",
                    "turningPoints": ["endgame_transition"],
                    "move12Imbalances": ["minor_pieces", "pawn_structure"],
                    "variationCount": 3,
                    "completedBeforeEngine": True,
                },
                "durationSec": 600,
            },
        )
        assert res_game.status_code == 201

    diary_res = client.get("/api/games/diary?limit=50", headers=headers)
    assert diary_res.status_code == 200
    assert diary_res.json()["qualifiedCount"] == 10
    assert diary_res.json()["move12Count"] == 10

    # 5. Clear Phase 1..6 exit gates via POST /api/curriculum/sessions -> ACH-PH-01..08!
    # ACH-PH-01: MG-1.4.6 (3 consecutive clears)
    mg_ex_id = catalog.exercises_by_module["mg_1_4_6"][0].exercise_id
    for run in range(1, 4):
        monkeypatch.setattr(
            app_module,
            "utc_now_iso",
            lambda r=run: f"2026-12-07T0{r}:00:00Z",
        )
        r = client.post(
            "/api/curriculum/sessions",
            headers=headers,
            json={
                "sessionId": f"sess-all32-mg146-{run}",
                "moduleId": "mg_1_4_6",
                "durationSec": 180,
                "attempts": [{"exerciseId": mg_ex_id, "solved": True, "solveTimeMs": 4000}],
            },
        )
        assert r.status_code == 200

    # ACH-PH-02: ST-2.4.6 (0 hints, >=80%)
    monkeypatch.setattr(app_module, "utc_now_iso", lambda: "2026-12-08T10:00:00Z")
    st246_exs = catalog.exercises_by_module["st_2_4_6"][:10]
    assert (
        client.post(
            "/api/curriculum/sessions",
            headers=headers,
            json={
                "sessionId": "sess-all32-st246",
                "moduleId": "st_2_4_6",
                "durationSec": 300,
                "attempts": [
                    {"exerciseId": ex.exercise_id, "solved": True, "hintsUsed": 0}
                    for ex in st246_exs
                ],
            },
        ).status_code
        == 200
    )

    # ACH-PH-03: EG-3.2.6
    eg326_exs = catalog.exercises_by_module["eg_3_2_6"][:6]
    assert (
        client.post(
            "/api/curriculum/sessions",
            headers=headers,
            json={
                "sessionId": "sess-all32-eg326",
                "moduleId": "eg_3_2_6",
                "durationSec": 300,
                "attempts": [{"exerciseId": ex.exercise_id, "solved": True} for ex in eg326_exs],
            },
        ).status_code
        == 200
    )

    # ACH-PH-05: EG-3.3.6 (6 consecutive clears)
    eg336_exs = catalog.exercises_by_module["eg_3_3_6"][:6]
    for run in range(1, 7):
        monkeypatch.setattr(
            app_module,
            "utc_now_iso",
            lambda r=run: f"2026-12-09T1{r}:00:00Z",
        )
        assert (
            client.post(
                "/api/curriculum/sessions",
                headers=headers,
                json={
                    "sessionId": f"sess-all32-eg336-{run}",
                    "moduleId": "eg_3_3_6",
                    "durationSec": 180,
                    "attempts": [
                        {"exerciseId": ex.exercise_id, "solved": True} for ex in eg336_exs
                    ],
                },
            ).status_code
            == 200
        )

    # ACH-PH-04: IM-4.4.6 (>=80%, 0 hints + 10 Move-12 Rapid games already recorded!)
    monkeypatch.setattr(app_module, "utc_now_iso", lambda: "2026-12-10T10:00:00Z")
    im446_exs = catalog.exercises_by_module["im_4_4_6"][:10]
    assert (
        client.post(
            "/api/curriculum/sessions",
            headers=headers,
            json={
                "sessionId": "sess-all32-im446",
                "moduleId": "im_4_4_6",
                "durationSec": 360,
                "attempts": [
                    {
                        "exerciseId": ex.exercise_id,
                        "solved": True,
                        "hintsUsed": 0,
                        "pointsEarned": 100,
                        "maxPoints": 100,
                    }
                    for ex in im446_exs
                ],
            },
        ).status_code
        == 200
    )

    # ACH-PH-06 & ACH-PH-07: WP-5.1.6 -> Cycle 6 single-day batch -> WP-5.4.6 Boss!
    monkeypatch.setattr(app_module, "utc_now_iso", lambda: "2026-12-11T10:00:00Z")
    wp516_exs = catalog.exercises_by_module["wp_5_1_6"][:20]
    assert (
        client.post(
            "/api/curriculum/sessions",
            headers=headers,
            json={
                "sessionId": "sess-all32-wp_5_1_6",
                "moduleId": "wp_5_1_6",
                "sessionType": "woodpecker_sprint",
                "durationSec": 480,
                "attempts": [
                    {"exerciseId": ex.exercise_id, "solved": True, "solveTimeMs": 4000}
                    for ex in wp516_exs
                ],
            },
        ).status_code
        == 200
    )

    # Complete Cycle 6 single-day sprint via real POST /api/woodpecker/cycles/6/batch
    monkeypatch.setattr(app_module, "utc_now_iso", lambda: "2026-12-12T10:00:00Z")
    c6_res = client.post(
        "/api/woodpecker/cycles/6/batch",
        headers=headers,
        json={
            "batchId": "wp-c6-all32-batch",
            "deckSize": 10,
            "activeElapsedSec": 120,
            "attempts": [
                {
                    "exerciseId": f"wp_core_{idx:03d}",
                    "deckIndex": idx,
                    "solved": True,
                    "firstTry": True,
                    "timeSpentMs": 8000,
                    "wrongMovesCount": 0,
                }
                for idx in range(1, 11)
            ],
        },
    )
    assert c6_res.status_code == 200
    assert c6_res.json()["cycle"]["status"] == "completed"

    monkeypatch.setattr(app_module, "utc_now_iso", lambda: "2026-12-13T10:00:00Z")
    wp546_exs = catalog.exercises_by_module["wp_5_4_6"]
    assert (
        client.post(
            "/api/curriculum/sessions",
            headers=headers,
            json={
                "sessionId": "sess-all32-wp_5_4_6",
                "moduleId": "wp_5_4_6",
                "sessionType": "woodpecker_sprint",
                "durationSec": 420,
                "attempts": [
                    {"exerciseId": ex.exercise_id, "solved": True, "solveTimeMs": 10000}
                    for ex in wp546_exs
                ],
            },
        ).status_code
        == 200
    )

    # ACH-PH-08: YU-6.3.18 Grand Graduation Exam (>=18/24 + 54 mastered + 10 annotated Rapid)
    monkeypatch.setattr(app_module, "utc_now_iso", lambda: "2026-12-14T10:00:00Z")
    grad_exs = catalog.exercises_by_module["yu_6_3_18"]
    grad_res = client.post(
        "/api/curriculum/sessions",
        headers=headers,
        json={
            "sessionId": "sess-all32-yu6318",
            "moduleId": "yu_6_3_18",
            "durationSec": 3600,
            "attempts": [
                {
                    "exerciseId": ex.exercise_id,
                    "solved": True,
                    "mistakesCount": 0,
                    "hintsUsed": 0,
                    "solveTimeMs": 15000,
                    "submittedUciMoves": list(ex.solution_tree.uci_moves),
                }
                for ex in grad_exs
            ],
        },
    )
    assert grad_res.status_code == 200
    assert grad_res.json()["passedGate"] is True

    # 6. Final verification via GET /api/gamification/summary -> ALL 32/32 badges unlocked!
    summary_res = client.get("/api/gamification/summary", headers=headers)
    assert summary_res.status_code == 200
    summary = summary_res.json()
    locked_ids = [b["badgeId"] for b in summary["achievements"] if not b["unlocked"]]
    assert summary["totalBadges"] == 32
    assert summary["unlockedCount"] == 32, f"Still locked: {locked_ids}"

    unlocked_map = {item["badgeId"]: item for item in summary["achievements"]}
    expected_all_32 = {
        *(f"ACH-PH-0{i}" for i in range(1, 9)),
        *(f"ACH-CG-0{i}" for i in range(1, 9)),
        *(f"ACH-PR-0{i}" for i in range(1, 9)),
        *(f"ACH-ST-0{i}" for i in range(1, 9)),
    }
    assert set(unlocked_map.keys()) == expected_all_32
    for badge_id in sorted(expected_all_32):
        badge = unlocked_map[badge_id]
        assert badge["unlocked"] is True, f"Expected {badge_id} to be unlocked"
        assert badge["unlockedAt"] is not None
        assert badge["progressValue"] == pytest.approx(badge["targetThreshold"])
