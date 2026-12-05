"""Pure domain aggregation and pagination for Admin Feedback dashboards."""

from __future__ import annotations

import base64
import binascii
import json
import re
from collections.abc import Mapping, Sequence
from dataclasses import dataclass
from datetime import date, datetime, timezone

from jodachess.domain.exceptions import InvalidQueryError
from jodachess.domain.models import (
    AdminFeedbackCounters,
    AdminFeedbackFilter,
    AdminFeedbackKpis,
    AdminFeedbackResponse,
    AdminGameTranscript,
    FeedbackEvent,
    FeedbackReaction,
    GameRecord,
    PulseDistribution,
    PulseRating,
    PulseRecord,
    ReactionCounts,
    UserProfile,
)

DEFAULT_ADMIN_FEEDBACK_LIMIT: int = 25
MAX_ADMIN_FEEDBACK_LIMIT: int = 100
_DATE_ONLY_RE: re.Pattern[str] = re.compile(r"^\d{4}-\d{2}-\d{2}$")

PULSE_RATING_TO_COUNTER_KEY: dict[PulseRating, str] = {
    "too_easy": "tooEasy",
    "just_right": "justRight",
    "brain_fried": "brainFried",
}

CursorPosition = tuple[str, str]


@dataclass(frozen=True)
class AdminFeedbackCursor:
    """Decoded opaque pagination cursor for GET /api/admin/feedback."""

    filter_mode: AdminFeedbackFilter
    event_pos: CursorPosition | None = None
    pulse_pos: CursorPosition | None = None


def validate_admin_limit(limit: int) -> int:
    """Validate bounded admin feedback page size (1..100)."""
    if isinstance(limit, bool) or not isinstance(limit, int):
        raise InvalidQueryError("Parameter 'limit' must be an integer between 1 and 100.")
    if not (1 <= limit <= MAX_ADMIN_FEEDBACK_LIMIT):
        raise InvalidQueryError(
            f"Parameter 'limit' must be between 1 and {MAX_ADMIN_FEEDBACK_LIMIT}."
        )
    return limit


def normalize_from_date(value: str | None) -> str | None:
    """Normalize YYYY-MM-DD or ISO-8601 fromDate into UTC lower-bound ISO string."""
    if value is None:
        return None
    cleaned = value.strip()
    if not cleaned:
        return None
    if _DATE_ONLY_RE.match(cleaned):
        try:
            parsed_date = date.fromisoformat(cleaned)
        except ValueError as exc:
            raise InvalidQueryError(
                f"Invalid fromDate '{value}'; expected YYYY-MM-DD or UTC ISO-8601."
            ) from exc
        return f"{parsed_date.isoformat()}T00:00:00.000000Z"

    iso_candidate = f"{cleaned[:-1]}+00:00" if cleaned.endswith("Z") else cleaned
    try:
        parsed_dt = datetime.fromisoformat(iso_candidate)
    except ValueError as exc:
        raise InvalidQueryError(
            f"Invalid fromDate '{value}'; expected YYYY-MM-DD or UTC ISO-8601."
        ) from exc
    utc_dt = (
        parsed_dt.astimezone(timezone.utc)
        if parsed_dt.tzinfo is not None
        else parsed_dt.replace(tzinfo=timezone.utc)
    )
    return utc_dt.strftime("%Y-%m-%dT%H:%M:%S.%fZ")


def encode_admin_cursor(cursor: AdminFeedbackCursor) -> str:
    """Serialize an AdminFeedbackCursor into a URL-safe opaque base64 token."""
    payload: dict[str, object] = {
        "v": 1,
        "f": cursor.filter_mode,
        "ec": list(cursor.event_pos) if cursor.event_pos is not None else None,
        "pc": list(cursor.pulse_pos) if cursor.pulse_pos is not None else None,
    }
    raw = json.dumps(payload, separators=(",", ":"), sort_keys=True).encode("utf-8")
    return base64.urlsafe_b64encode(raw).decode("ascii").rstrip("=")


def _parse_cursor_pair(raw_value: object, field_name: str) -> CursorPosition | None:
    """Validate an optional [createdAt, docId] pair inside a decoded cursor."""
    if raw_value is None:
        return None
    if not isinstance(raw_value, list) or len(raw_value) != 2:
        raise InvalidQueryError(f"Malformed cursor field '{field_name}'.")
    ts_val, doc_id = raw_value[0], raw_value[1]
    if (
        not isinstance(ts_val, str)
        or not ts_val.strip()
        or not isinstance(doc_id, str)
        or not doc_id.strip()
    ):
        raise InvalidQueryError(f"Malformed cursor coordinates in '{field_name}'.")
    return (ts_val, doc_id)


def decode_admin_cursor(
    raw_cursor: str | None,
    *,
    expected_filter: AdminFeedbackFilter,
) -> AdminFeedbackCursor | None:
    """Decode and validate an opaque cursor token for the requested filter mode."""
    if raw_cursor is None:
        return None
    cleaned = raw_cursor.strip()
    if not cleaned:
        return None
    padding = "=" * (-len(cleaned) % 4)
    try:
        decoded_bytes = base64.urlsafe_b64decode(f"{cleaned}{padding}".encode("ascii"))
        parsed = json.loads(decoded_bytes.decode("utf-8"))
    except (ValueError, UnicodeDecodeError, binascii.Error) as exc:
        raise InvalidQueryError("Invalid pagination cursor.") from exc

    if not isinstance(parsed, dict) or parsed.get("v") != 1:
        raise InvalidQueryError("Unsupported pagination cursor format.")

    cursor_filter = parsed.get("f")
    if cursor_filter not in {"all", "confusing", "pulse"}:
        raise InvalidQueryError("Invalid filter inside pagination cursor.")
    if cursor_filter != expected_filter:
        raise InvalidQueryError(
            "Pagination cursor filter does not match the requested filter."
        )

    event_pos = _parse_cursor_pair(parsed.get("ec"), "ec")
    pulse_pos = _parse_cursor_pair(parsed.get("pc"), "pc")
    if event_pos is None and pulse_pos is None:
        raise InvalidQueryError("Pagination cursor contains no stream position.")

    return AdminFeedbackCursor(
        filter_mode=expected_filter,
        event_pos=event_pos,
        pulse_pos=pulse_pos,
    )


def is_after_cursor(created_at: str, doc_id: str, pos: CursorPosition) -> bool:
    """Return True when (created_at, doc_id) sorts strictly after pos in (DESC, ASC)."""
    cur_ts, cur_id = pos
    if created_at < cur_ts:
        return True
    if created_at == cur_ts and doc_id > cur_id:
        return True
    return False


def compute_admin_feedback_counters(
    *,
    games_count: int,
    events: Sequence[FeedbackEvent],
    pulses: Sequence[PulseRecord],
    updated_at: str = "",
) -> AdminFeedbackCounters:
    """Build AdminFeedbackCounters from raw records (used for lazy backfill)."""
    reaction_counts = ReactionCounts(
        helpful=sum(1 for evt in events if evt.reaction == "helpful"),
        simpler=sum(1 for evt in events if evt.reaction == "simpler"),
        arrows=sum(1 for evt in events if evt.reaction == "arrows"),
        harder=sum(1 for evt in events if evt.reaction == "harder"),
        confusing=sum(1 for evt in events if evt.reaction == "confusing"),
    )
    pulse_distribution = PulseDistribution(
        too_easy=sum(1 for pls in pulses if pls.rating == "too_easy"),
        just_right=sum(1 for pls in pulses if pls.rating == "just_right"),
        brain_fried=sum(1 for pls in pulses if pls.rating == "brain_fried"),
    )
    return AdminFeedbackCounters(
        total_events=len(events) + len(pulses),
        reaction_counts=reaction_counts,
        pulse_distribution=pulse_distribution,
        total_games=max(0, games_count),
        updated_at=updated_at,
    )


def apply_counter_delta(
    counters: AdminFeedbackCounters,
    *,
    updated_at: str,
    total_events_delta: int = 0,
    reaction: FeedbackReaction | None = None,
    pulse_rating: PulseRating | None = None,
    total_games_delta: int = 0,
) -> AdminFeedbackCounters:
    """Return an updated copy of AdminFeedbackCounters with atomic deltas applied."""
    reaction_counts = counters.reaction_counts
    if reaction is not None:
        current_val = int(getattr(reaction_counts, reaction))
        reaction_counts = reaction_counts.model_copy(update={reaction: current_val + 1})

    pulse_distribution = counters.pulse_distribution
    if pulse_rating is not None:
        current_pulse = int(getattr(pulse_distribution, pulse_rating))
        pulse_distribution = pulse_distribution.model_copy(
            update={pulse_rating: current_pulse + 1}
        )

    return counters.model_copy(
        update={
            "total_events": counters.total_events + total_events_delta,
            "reaction_counts": reaction_counts,
            "pulse_distribution": pulse_distribution,
            "total_games": counters.total_games + total_games_delta,
            "updated_at": updated_at,
        }
    )


def slice_admin_feedback_page(
    *,
    events: Sequence[FeedbackEvent],
    pulses: Sequence[PulseRecord],
    filter_mode: AdminFeedbackFilter,
    limit: int,
    cursor: AdminFeedbackCursor | None = None,
    has_more_events_hint: bool = False,
    has_more_pulses_hint: bool = False,
) -> tuple[list[FeedbackEvent], list[PulseRecord], str | None]:
    """Merge and slice candidate streams into one bounded page plus optional nextCursor.

    Assumes ``events`` and ``pulses`` are ordered by ``(created_at DESC, id ASC)``.
    """
    if filter_mode == "confusing":
        page_events = list(events[:limit])
        has_more = len(events) > limit or has_more_events_hint
        next_cursor = (
            encode_admin_cursor(
                AdminFeedbackCursor(
                    filter_mode="confusing",
                    event_pos=(page_events[-1].created_at, page_events[-1].event_id),
                    pulse_pos=None,
                )
            )
            if has_more and page_events
            else None
        )
        return page_events, [], next_cursor

    if filter_mode == "pulse":
        page_pulses = list(pulses[:limit])
        has_more = len(pulses) > limit or has_more_pulses_hint
        next_cursor = (
            encode_admin_cursor(
                AdminFeedbackCursor(
                    filter_mode="pulse",
                    event_pos=None,
                    pulse_pos=(page_pulses[-1].created_at, page_pulses[-1].pulse_id),
                )
            )
            if has_more and page_pulses
            else None
        )
        return [], page_pulses, next_cursor

    page_events = []
    page_pulses = []
    ev_idx = 0
    pl_idx = 0

    while len(page_events) + len(page_pulses) < limit and (
        ev_idx < len(events) or pl_idx < len(pulses)
    ):
        if ev_idx < len(events) and pl_idx < len(pulses):
            evt = events[ev_idx]
            pls = pulses[pl_idx]
            if evt.created_at > pls.created_at or (
                evt.created_at == pls.created_at and evt.event_id <= pls.pulse_id
            ):
                page_events.append(evt)
                ev_idx += 1
            else:
                page_pulses.append(pls)
                pl_idx += 1
        elif ev_idx < len(events):
            page_events.append(events[ev_idx])
            ev_idx += 1
        else:
            page_pulses.append(pulses[pl_idx])
            pl_idx += 1

    has_more = (
        ev_idx < len(events)
        or pl_idx < len(pulses)
        or has_more_events_hint
        or has_more_pulses_hint
    )
    if has_more and (page_events or page_pulses):
        next_event_pos = (
            (page_events[-1].created_at, page_events[-1].event_id)
            if page_events
            else (cursor.event_pos if cursor is not None else None)
        )
        next_pulse_pos = (
            (page_pulses[-1].created_at, page_pulses[-1].pulse_id)
            if page_pulses
            else (cursor.pulse_pos if cursor is not None else None)
        )
        next_cursor = encode_admin_cursor(
            AdminFeedbackCursor(
                filter_mode="all",
                event_pos=next_event_pos,
                pulse_pos=next_pulse_pos,
            )
        )
    else:
        next_cursor = None

    return page_events, page_pulses, next_cursor


def build_admin_feedback_response(
    *,
    users_by_uid: Mapping[str, UserProfile],
    games: Sequence[GameRecord],
    events: Sequence[FeedbackEvent],
    pulses: Sequence[PulseRecord],
    filter_mode: AdminFeedbackFilter = "all",
    counters: AdminFeedbackCounters | None = None,
    next_cursor: str | None = None,
    limit: int = DEFAULT_ADMIN_FEEDBACK_LIMIT,
    from_date: str | None = None,
) -> AdminFeedbackResponse:
    """Assemble KPIs, distributions, transcripts, and filtered feedback items.

    When ``counters`` is supplied (from ``system_counters/admin_feedback``), KPIs and
    distributions reflect global atomic totals even when ``events``/``pulses``/``games``
    contain only a single bounded page.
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

    resolved_counters = (
        counters
        if counters is not None
        else compute_admin_feedback_counters(
            games_count=len(games),
            events=enriched_events,
            pulses=enriched_pulses,
        )
    )
    reaction_counts = resolved_counters.reaction_counts
    pulse_distribution = resolved_counters.pulse_distribution

    total_reactions = (
        reaction_counts.helpful
        + reaction_counts.simpler
        + reaction_counts.arrows
        + reaction_counts.harder
        + reaction_counts.confusing
    )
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
        total_events=resolved_counters.total_events,
        helpful_rate=helpful_rate,
        just_right_count=pulse_distribution.just_right,
        confusing_count=reaction_counts.confusing,
        total_games=resolved_counters.total_games,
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
        next_cursor=next_cursor,
        limit=limit,
        from_date=from_date,
    )
