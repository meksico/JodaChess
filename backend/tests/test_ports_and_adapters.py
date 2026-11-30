"""Unit tests for hexagonal ports, local adapters, and dependency container."""

from __future__ import annotations

import pytest

from jodachess.adapters import (
    DeterministicCoachAdapter,
    DevAuthAdapter,
    GeminiFlashCoachAdapter,
    InMemoryStorageAdapter,
)
from jodachess.config import Settings
from jodachess.domain.exceptions import (
    AdapterConfigurationError,
    AuthError,
    ForbiddenError,
)
from jodachess.domain.models import (
    ArrowHint,
    AttackerDefenderInfo,
    CoachCommentRequest,
    FeedbackPulseRequest,
    FeedbackReactionRequest,
    GameCreateRequest,
    Scores5D,
    TacticalFacts,
    UserProfile,
)
from jodachess.presentation.dependencies import build_container


def test_dev_auth_adapter_resolves_default_bearer_header_and_lists() -> None:
    """DevAuthAdapter handles defaults, bearer tokens, headers, admins, and blocks."""
    adapter = DevAuthAdapter(
        admin_emails=frozenset({"coach@jodachess.org"}),
        allowed_emails=frozenset({"coach@jodachess.org", "player@jodachess.org"}),
    )

    admin_user = adapter.verify_token(token="dev:coach@jodachess.org")
    assert admin_user.email == "coach@jodachess.org"
    assert admin_user.is_admin is True
    assert admin_user.uid.startswith("dev-")

    header_user = adapter.verify_token(token=None, dev_email="player@jodachess.org")
    assert header_user.email == "player@jodachess.org"
    assert header_user.is_admin is False

    with pytest.raises(ForbiddenError):
        adapter.verify_token(token="dev:stranger@example.com")

    with pytest.raises(AuthError):
        adapter.verify_token(token="invalid-token-format")

    open_adapter = DevAuthAdapter()
    default_user = open_adapter.verify_token(token=None)
    assert default_user.email == "dev@jodachess.local"
    assert default_user.display_name == "Dev Tester"


def test_in_memory_storage_adapter_persists_games_and_feedback() -> None:
    """InMemoryStorageAdapter tracks games, reactions, pulses, KPIs, and filters."""
    storage = InMemoryStorageAdapter()
    storage.upsert_user(
        UserProfile(
            uid="dev-123",
            email="tester@jodachess.local",
            display_name="Tester",
            is_admin=False,
        )
    )
    game = storage.save_game(
        uid="dev-123",
        request=GameCreateRequest(
            mode="sparring",
            level=1,
            pgn="1. e4 e5 2. Nf3 Nc6",
            scores_5d=Scores5D(
                material=85,
                tactics=74,
                calculation=60,
                king_safety=80,
                tempo=70,
            ),
            highlight_move="Nc3xe4",
            turning_point="Qd1-h5",
        ),
    )
    assert storage.get_game(game.game_id) == game
    assert len(storage.list_games("dev-123")) == 1
    persisted_user = storage.upsert_user(
        UserProfile(
            uid="dev-123",
            email="tester@jodachess.local",
            display_name="Tester",
            is_admin=False,
        )
    )
    assert persisted_user.latest_scores_5d == game.scores_5d

    storage.log_feedback_event(
        uid="dev-123",
        request=FeedbackReactionRequest(
            game_id=game.game_id,
            fen="6k1/5ppp/8/4r3/2N5/8/5PPP/6K1 w - - 0 1",
            move_san="Nc4xe5",
            persona="academy",
            lang="en",
            coach_text="Free rook!",
            reaction="helpful",
        ),
    )
    storage.log_feedback_event(
        uid="dev-123",
        request=FeedbackReactionRequest(
            game_id=game.game_id,
            fen="6k1/5ppp/8/4r3/2N5/8/5PPP/6K1 w - - 0 1",
            move_san="Kd1-e2",
            persona="hustler",
            lang="uk",
            coach_text="Трохи складно",
            reaction="confusing",
        ),
    )
    storage.log_pulse(
        uid="dev-123",
        request=FeedbackPulseRequest(
            game_id=game.game_id,
            rating="just_right",
            note="Clear arrows!",
        ),
    )

    all_data = storage.list_admin_feedback("all")
    assert all_data.kpis.total_events == 3
    assert all_data.kpis.helpful_rate == 0.5
    assert all_data.kpis.just_right_count == 1
    assert all_data.kpis.confusing_count == 1
    assert all_data.kpis.total_games == 1
    assert all_data.reaction_counts.helpful == 1
    assert all_data.reaction_counts.confusing == 1
    assert all_data.reaction_counts.simpler == 0
    assert all_data.reaction_counts.arrows == 0
    assert all_data.reaction_counts.harder == 0
    assert all_data.pulse_distribution.too_easy == 0
    assert all_data.pulse_distribution.just_right == 1
    assert all_data.pulse_distribution.brain_fried == 0
    assert len(all_data.events) == 2
    assert all_data.events[0].user_email == "tester@jodachess.local"
    assert len(all_data.pulses) == 1
    assert all_data.pulses[0].user_email == "tester@jodachess.local"
    assert len(all_data.games) == 1
    transcript = all_data.games[0]
    assert transcript.game_id == game.game_id
    assert transcript.user_email == "tester@jodachess.local"
    assert transcript.pgn == "1. e4 e5 2. Nf3 Nc6"
    assert transcript.reaction_count == 2
    assert transcript.confusing_count == 1
    assert transcript.pulse_rating == "just_right"
    assert transcript.pulse_note == "Clear arrows!"

    confusing_only = storage.list_admin_feedback("confusing")
    assert len(confusing_only.events) == 1
    assert confusing_only.events[0].reaction == "confusing"
    assert confusing_only.pulses == []
    assert len(confusing_only.games) == 1

    pulses_only = storage.list_admin_feedback("pulse")
    assert pulses_only.events == []
    assert len(pulses_only.pulses) == 1
    assert len(pulses_only.games) == 1


def test_deterministic_coach_adapter_supports_bilingual_personas_and_facts() -> None:
    """DeterministicCoachAdapter honors EN/UK parity, both personas, and arrows."""
    coach = DeterministicCoachAdapter()
    arrows = [ArrowHint(from_square="c4", to_square="e5", color="green")]
    facts = TacticalFacts(
        material_balance=5,
        cp_delta=-280,
        hanging_squares=["e5"],
        attacker_defender=AttackerDefenderInfo(
            square="e5",
            attackers=2,
            defenders=0,
        ),
        best_move="c4e5",
        arrows=arrows,
    )

    triggers = (
        "ai_move",
        "blunder",
        "missed",
        "brilliant",
        "hint",
        "why",
        "simpler",
    )
    for persona in ("academy", "hustler"):
        for trigger in triggers:
            en_res = coach.generate_commentary(
                CoachCommentRequest(
                    fen="6k1/5ppp/8/4r3/2N5/8/5PPP/6K1 w - - 0 1",
                    move_san="Nc4xe5",
                    actor="player",
                    trigger=trigger,
                    persona=persona,
                    lang="en",
                    tactical_facts=facts,
                )
            )
            uk_res = coach.generate_commentary(
                CoachCommentRequest(
                    fen="6k1/5ppp/8/4r3/2N5/8/5PPP/6K1 w - - 0 1",
                    move_san="Nc4xe5",
                    actor="player",
                    trigger=trigger,
                    persona=persona,
                    lang="uk",
                    tactical_facts=facts,
                )
            )
            assert en_res.mode == "fallback"
            assert uk_res.mode == "fallback"
            assert en_res.arrows == arrows
            assert uk_res.arrows == arrows
            assert "e5" in en_res.text or "Nc4xe5" in en_res.text
            assert en_res.text != uk_res.text
            assert "Undefended" not in uk_res.text


def test_build_container_wires_gemini_and_rejects_unimplemented_providers() -> None:
    """Gemini coach adapter builds cleanly; unimplemented/unknown providers raise error."""
    gemini_container = build_container(
        Settings(coach_provider="gemini", gemini_api_key="test-key")
    )
    assert isinstance(gemini_container.coach, GeminiFlashCoachAdapter)

    with pytest.raises(AdapterConfigurationError):
        build_container(Settings(auth_provider="firebase"))
    with pytest.raises(AdapterConfigurationError):
        build_container(Settings(storage_provider="firestore"))
    with pytest.raises(AdapterConfigurationError):
        build_container(Settings(coach_provider="unknown"))
