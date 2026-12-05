"""Pure domain aggregation for Admin Feedback & Game Transcript dashboards."""

from __future__ import annotations

from collections.abc import Mapping, Sequence

from jodachess.domain.models import (
    AdminFeedbackFilter,
    AdminFeedbackKpis,
    AdminFeedbackResponse,
    AdminGameTranscript,
    FeedbackEvent,
    GameRecord,
    PulseDistribution,
    PulseRecord,
    ReactionCounts,
    UserProfile,
)


def build_admin_feedback_response(
    *,
    users_by_uid: Mapping[str, UserProfile],
    games: Sequence[GameRecord],
    events: Sequence[FeedbackEvent],
    pulses: Sequence[PulseRecord],
    filter_mode: AdminFeedbackFilter = "all",
) -> AdminFeedbackResponse:
    """Aggregate KPIs, distributions, transcripts, and filtered feedback items.

    Assumes ``games``, ``events``, and ``pulses`` are already ordered newest-first.
    """
    enriched_events: list[FeedbackEvent] = []
    for evt in events:
        if evt.user_email is None and evt.uid in users_by_uid:
            enriched_events.append(
                evt.model_copy(update={"user_email": users_by_uid[evt.uid].email})
            )
        else:
            enriched_events.append(evt)

    enriched_pulses: list[PulseRecord] = []
    for pls in pulses:
        if pls.user_email is None and pls.uid in users_by_uid:
            enriched_pulses.append(
                pls.model_copy(update={"user_email": users_by_uid[pls.uid].email})
            )
        else:
            enriched_pulses.append(pls)

    reaction_counts = ReactionCounts(
        helpful=sum(1 for evt in enriched_events if evt.reaction == "helpful"),
        simpler=sum(1 for evt in enriched_events if evt.reaction == "simpler"),
        arrows=sum(1 for evt in enriched_events if evt.reaction == "arrows"),
        harder=sum(1 for evt in enriched_events if evt.reaction == "harder"),
        confusing=sum(1 for evt in enriched_events if evt.reaction == "confusing"),
    )
    pulse_distribution = PulseDistribution(
        too_easy=sum(1 for pls in enriched_pulses if pls.rating == "too_easy"),
        just_right=sum(1 for pls in enriched_pulses if pls.rating == "just_right"),
        brain_fried=sum(1 for pls in enriched_pulses if pls.rating == "brain_fried"),
    )

    total_reactions = len(enriched_events)
    helpful_rate = (
        round(reaction_counts.helpful / total_reactions, 4)
        if total_reactions > 0
        else 0.0
    )

    events_by_game: dict[str, list[FeedbackEvent]] = {}
    for evt in enriched_events:
        events_by_game.setdefault(evt.game_id, []).append(evt)

    latest_pulse_by_game: dict[str, PulseRecord] = {}
    for pls in enriched_pulses:
        if pls.game_id not in latest_pulse_by_game:
            latest_pulse_by_game[pls.game_id] = pls

    game_transcripts: list[AdminGameTranscript] = []
    for game in games:
        game_events = events_by_game.get(game.game_id, [])
        game_pulse = latest_pulse_by_game.get(game.game_id)
        user_profile = users_by_uid.get(game.uid)
        game_transcripts.append(
            AdminGameTranscript(
                game_id=game.game_id,
                uid=game.uid,
                user_email=user_profile.email if user_profile is not None else None,
                mode=game.mode,
                module_id=game.module_id,
                etude_id=game.etude_id,
                level=game.level,
                time_control=game.time_control,
                result=game.result,
                moves_count=game.moves_count,
                pgn=game.pgn,
                scores_5d=game.scores_5d,
                highlight_move=game.highlight_move,
                turning_point=game.turning_point,
                saved_at=game.saved_at,
                reaction_count=len(game_events),
                confusing_count=sum(
                    1 for evt in game_events if evt.reaction == "confusing"
                ),
                pulse_rating=game_pulse.rating if game_pulse is not None else None,
                pulse_note=game_pulse.note if game_pulse is not None else "",
            )
        )

    kpis = AdminFeedbackKpis(
        total_events=total_reactions + len(enriched_pulses),
        helpful_rate=helpful_rate,
        just_right_count=pulse_distribution.just_right,
        confusing_count=reaction_counts.confusing,
        total_games=len(game_transcripts),
    )

    if filter_mode == "confusing":
        filtered_events = [
            evt for evt in enriched_events if evt.reaction == "confusing"
        ]
        filtered_pulses: list[PulseRecord] = []
    elif filter_mode == "pulse":
        filtered_events = []
        filtered_pulses = enriched_pulses
    else:
        filtered_events = enriched_events
        filtered_pulses = enriched_pulses

    return AdminFeedbackResponse(
        kpis=kpis,
        reaction_counts=reaction_counts,
        pulse_distribution=pulse_distribution,
        events=filtered_events,
        pulses=filtered_pulses,
        games=game_transcripts,
    )
