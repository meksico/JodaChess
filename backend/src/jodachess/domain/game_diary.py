"""Pure domain filtering, STRK-08 qualification, and cursor pagination for Annotated Game Diary."""

from __future__ import annotations

import base64
import binascii
import json
from collections.abc import Sequence

from jodachess.domain.exceptions import InvalidQueryError
from jodachess.domain.models import (
    AnnotatedDiaryResponse,
    DiaryModeFilter,
    GameRecord,
)
from jodachess.domain.streak_engine import (
    SELF_REVIEW_MIN_VARIATIONS,
    SELF_REVIEW_MIN_WORDS,
)

DEFAULT_DIARY_LIMIT: int = 10
MAX_DIARY_LIMIT: int = 50
VALID_DIARY_MODES: frozenset[str] = frozenset({"all", "rapid_training", "sparring"})
VALID_SILMAN_IMBALANCES: frozenset[str] = frozenset(
    {
        "minor_pieces",
        "pawn_structure",
        "space",
        "material",
        "files_squares",
        "development",
        "initiative",
    }
)

DiaryCursorPosition = tuple[str, str]


def validate_diary_limit(limit: int) -> int:
    """Validate bounded diary page size (1..50)."""
    if isinstance(limit, bool) or not isinstance(limit, int):
        raise InvalidQueryError("Parameter 'limit' must be an integer between 1 and 50.")
    if not (1 <= limit <= MAX_DIARY_LIMIT):
        raise InvalidQueryError(
            f"Parameter 'limit' must be between 1 and {MAX_DIARY_LIMIT}."
        )
    return limit


def validate_diary_mode(mode: str) -> DiaryModeFilter:
    """Validate diary mode filter (all, rapid_training, sparring)."""
    if mode not in VALID_DIARY_MODES:
        raise InvalidQueryError(
            f"Invalid mode '{mode}'; expected one of all, rapid_training, sparring."
        )
    return mode  # type: ignore[return-value]


def normalize_imbalance_filter(imbalance: str | None) -> str | None:
    """Normalize and validate an optional Move-12 Silman imbalance filter."""
    if imbalance is None:
        return None
    cleaned = imbalance.strip().lower()
    if not cleaned:
        return None
    if cleaned not in VALID_SILMAN_IMBALANCES:
        raise InvalidQueryError(
            f"Invalid imbalance '{imbalance}'; expected one of "
            f"{', '.join(sorted(VALID_SILMAN_IMBALANCES))}."
        )
    return cleaned


def has_completed_self_review(game: GameRecord) -> bool:
    """Return True when game carries a non-empty persisted selfReview annotation."""
    review = game.self_review
    if review is None:
        return False
    if review.unassisted_notes.strip():
        return True
    if review.word_count > 0 or review.variation_count > 0:
        return True
    if any(tag.strip() for tag in review.turning_points):
        return True
    if any(tag.strip() for tag in review.move12_imbalances):
        return True
    return False


def is_diary_review_qualified(game: GameRecord) -> bool:
    """Return True when a game's selfReview satisfies STRK-08 unassisted thresholds."""
    review = game.self_review
    if review is None or not review.completed_before_engine:
        return False
    derived_words = len(review.unassisted_notes.split()) if review.unassisted_notes.strip() else 0
    word_count = max(review.word_count, derived_words)
    return (
        word_count >= SELF_REVIEW_MIN_WORDS
        or review.variation_count >= SELF_REVIEW_MIN_VARIATIONS
    )


def has_move12_imbalance_audit(game: GameRecord) -> bool:
    """Return True when a game includes unassisted Move-12 Silman imbalance tags."""
    review = game.self_review
    if review is None or not review.completed_before_engine:
        return False
    return any(tag.strip() for tag in review.move12_imbalances)


def encode_diary_cursor(pos: DiaryCursorPosition) -> str:
    """Encode (savedAt, gameId) into a URL-safe opaque base64 pagination token."""
    payload = {"v": 1, "ts": pos[0], "id": pos[1]}
    raw = json.dumps(payload, separators=(",", ":"), sort_keys=True).encode("utf-8")
    return base64.urlsafe_b64encode(raw).decode("ascii").rstrip("=")


def decode_diary_cursor(raw_cursor: str | None) -> DiaryCursorPosition | None:
    """Decode and validate an opaque diary pagination cursor."""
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
        raise InvalidQueryError("Invalid diary pagination cursor.") from exc

    if not isinstance(parsed, dict) or parsed.get("v") != 1:
        raise InvalidQueryError("Unsupported diary pagination cursor format.")

    ts_val = parsed.get("ts")
    game_id = parsed.get("id")
    if (
        not isinstance(ts_val, str)
        or not ts_val.strip()
        or not isinstance(game_id, str)
        or not game_id.strip()
    ):
        raise InvalidQueryError("Malformed diary pagination cursor coordinates.")
    return (ts_val, game_id)


def _is_after_diary_cursor(game: GameRecord, cursor: DiaryCursorPosition) -> bool:
    """Return True when game sorts strictly after cursor in (savedAt DESC, gameId DESC)."""
    cur_ts, cur_id = cursor
    if game.saved_at < cur_ts:
        return True
    if game.saved_at > cur_ts:
        return False
    return game.game_id < cur_id


def build_annotated_diary_response(
    games: Sequence[GameRecord],
    *,
    limit: int = DEFAULT_DIARY_LIMIT,
    cursor: str | None = None,
    mode: DiaryModeFilter = "all",
    imbalance: str | None = None,
    qualified_only: bool = False,
) -> AnnotatedDiaryResponse:
    """Filter annotated games, compute KPI counts, and slice a deterministic cursor page."""
    resolved_limit = validate_diary_limit(limit)
    resolved_mode = validate_diary_mode(mode)
    resolved_imbalance = normalize_imbalance_filter(imbalance)
    decoded_cursor = decode_diary_cursor(cursor)

    annotated = [game for game in games if has_completed_self_review(game)]
    annotated.sort(key=lambda item: (item.saved_at, item.game_id), reverse=True)

    qualified_count = sum(1 for game in annotated if is_diary_review_qualified(game))
    move12_count = sum(1 for game in annotated if has_move12_imbalance_audit(game))

    filtered: list[GameRecord] = []
    for game in annotated:
        if resolved_mode != "all" and game.mode != resolved_mode:
            continue
        if qualified_only and not is_diary_review_qualified(game):
            continue
        if resolved_imbalance is not None:
            tags = {
                tag.strip().lower()
                for tag in (game.self_review.move12_imbalances if game.self_review else ())
                if tag.strip()
            }
            if resolved_imbalance not in tags:
                continue
        filtered.append(game)

    total = len(filtered)
    window = (
        [game for game in filtered if _is_after_diary_cursor(game, decoded_cursor)]
        if decoded_cursor is not None
        else filtered
    )
    has_more = len(window) > resolved_limit
    page_items = window[:resolved_limit]
    next_cursor = (
        encode_diary_cursor((page_items[-1].saved_at, page_items[-1].game_id))
        if has_more and page_items
        else None
    )

    return AnnotatedDiaryResponse(
        items=page_items,
        total=total,
        qualified_count=qualified_count,
        move12_count=move12_count,
        limit=resolved_limit,
        next_cursor=next_cursor,
        has_more=has_more,
    )
