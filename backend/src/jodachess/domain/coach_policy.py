"""Pure neuro-symbolic coach trigger, grounding, and language parity policy."""

from __future__ import annotations

import json
import re
from dataclasses import dataclass

from jodachess.domain.models import (
    CoachCommentRequest,
    CoachCommentResponse,
    CoachTrigger,
)

BLUNDER_CP_THRESHOLD: int = -200
VALUABLE_HANGING_MIN_VALUE: int = 3
MISSED_SAFE_CP_FLOOR: int = -100
MISSED_BEST_GAP_MIN_CP: int = 250
BRILLIANT_CAPTURE_MIN_VALUE: int = 3
MAX_COACH_TEXT_LENGTH: int = 500

EXPLICIT_USER_TRIGGERS: frozenset[CoachTrigger] = frozenset({"hint", "why", "simpler"})
TACTICAL_PLAYER_TRIGGERS: frozenset[CoachTrigger] = frozenset(
    {"blunder", "missed", "brilliant"}
)
_BRILLIANT_MOTIFS: frozenset[str] = frozenset({"checkmate", "back_rank_mate", "fork"})

_SQUARE_PAIR_RE: re.Pattern[str] = re.compile(r"[a-h][1-8]")
_STANDALONE_SQUARE_RE: re.Pattern[str] = re.compile(
    r"(?<![A-Za-z0-9\u0400-\u04FF])([a-h][1-8])(?![A-Za-z0-9\u0400-\u04FF])"
)
_MOVE_TOKEN_RE: re.Pattern[str] = re.compile(
    r"(?<![A-Za-z0-9\u0400-\u04FF])"
    r"([KQRBN]?[a-h]?[1-8]?[-x]?[a-h][1-8](?:=[QRBN])?[+#]?)"
    r"(?![A-Za-z0-9\u0400-\u04FF])"
)
_CYRILLIC_RE: re.Pattern[str] = re.compile(r"[\u0400-\u04FF]")
_LATIN_WORD_RE: re.Pattern[str] = re.compile(r"[A-Za-z]{4,}")
_CHESS_TOKEN_STRIP_RE: re.Pattern[str] = re.compile(
    r"(?<![A-Za-z0-9])"
    r"(?:O-O-O|O-O|[KQRBN]?[a-h]?[1-8]?[-x]?[a-h][1-8](?:=[QRBN])?[+#]?)"
    r"(?![A-Za-z0-9])"
)


@dataclass(frozen=True)
class TriggerDecision:
    """Selective coach trigger decision derived from actor, trigger, and facts."""

    should_speak: bool
    effective_trigger: CoachTrigger
    reason: str


def evaluate_coach_trigger(request: CoachCommentRequest) -> TriggerDecision:
    """Determine whether the coach should speak and resolve the effective trigger."""
    if request.trigger in EXPLICIT_USER_TRIGGERS:
        return TriggerDecision(
            should_speak=True,
            effective_trigger=request.trigger,
            reason="explicit_user_request",
        )

    if request.actor == "ai" or request.trigger == "ai_move":
        return TriggerDecision(
            should_speak=True,
            effective_trigger="ai_move",
            reason="ai_move",
        )

    if request.trigger in TACTICAL_PLAYER_TRIGGERS:
        return TriggerDecision(
            should_speak=True,
            effective_trigger=request.trigger,
            reason=f"explicit_{request.trigger}",
        )

    facts = request.tactical_facts
    has_valuable_hanging = (
        bool(facts.hanging_squares)
        and facts.hanging_piece_max_value >= VALUABLE_HANGING_MIN_VALUE
    )
    if (
        facts.cp_delta <= BLUNDER_CP_THRESHOLD
        or facts.allows_mate_in_1
        or has_valuable_hanging
    ):
        return TriggerDecision(
            should_speak=True,
            effective_trigger="blunder",
            reason="blunder_threshold",
        )

    if (
        facts.captured_value >= BRILLIANT_CAPTURE_MIN_VALUE
        or (facts.motif in _BRILLIANT_MOTIFS)
        or len(facts.fork_targets) >= 2
    ):
        return TriggerDecision(
            should_speak=True,
            effective_trigger="brilliant",
            reason="brilliant_threshold",
        )

    if facts.cp_delta > MISSED_SAFE_CP_FLOOR and (
        facts.best_move_cp_gap >= MISSED_BEST_GAP_MIN_CP
        or facts.motif == "missed_opportunity"
    ):
        return TriggerDecision(
            should_speak=True,
            effective_trigger="missed",
            reason="missed_opportunity_threshold",
        )

    return TriggerDecision(
        should_speak=False,
        effective_trigger="routine",
        reason="routine_player_move",
    )


def build_skipped_response(
    decision: TriggerDecision,
    latency_ms: int,
) -> CoachCommentResponse:
    """Construct a silent CoachCommentResponse when selective trigger skips narration."""
    return CoachCommentResponse(
        text="",
        simpler_text="",
        mode="skipped",
        arrows=[],
        latency_ms=max(0, latency_ms),
        triggered=False,
        skip_reason=decision.reason,
        fallback_reason=None,
    )


def _extract_squares_from_text(raw: str | None) -> set[str]:
    """Extract lowercase algebraic squares [a-h][1-8] from a text or move string."""
    if not raw:
        return set()
    return {sq.lower() for sq in _SQUARE_PAIR_RE.findall(raw)}


def collect_allowed_squares(request: CoachCommentRequest) -> frozenset[str]:
    """Collect every board square grounded in the request move and TacticalFacts."""
    facts = request.tactical_facts
    allowed: set[str] = set()
    allowed.update(_extract_squares_from_text(request.move_san))
    for sq in facts.hanging_squares:
        allowed.update(_extract_squares_from_text(sq))
    if facts.attacker_defender is not None:
        allowed.update(_extract_squares_from_text(facts.attacker_defender.square))
    allowed.update(_extract_squares_from_text(facts.best_move))
    allowed.update(_extract_squares_from_text(facts.best_move_san))
    for sq in facts.fork_targets:
        allowed.update(_extract_squares_from_text(sq))
    for arrow in facts.arrows:
        allowed.update(_extract_squares_from_text(arrow.from_square))
        allowed.update(_extract_squares_from_text(arrow.to_square))
    return frozenset(allowed)


def build_coach_prompts(
    request: CoachCommentRequest,
    effective_trigger: CoachTrigger,
) -> tuple[str, str]:
    """Build grounded system instruction and user prompt for Gemini Flash."""
    persona_rule = (
        "Persona: Patient Academy Coach. Speak warmly, calmly, and clearly to an "
        "absolute beginner; emphasize piece values (P=1, N=3, B=3, R=5, Q=9) and "
        "counting attackers vs. defenders."
        if request.persona == "academy"
        else "Persona: Witty Park Hustler. Speak with playful, encouraging street-chess "
        "banter while keeping beginner tactical advice crystal clear."
    )
    language_rule = (
        "Language: UKRAINIAN (uk) ONLY. Write 100% natural Ukrainian prose. Never "
        "write English commentary or translate back into English; chess move notation "
        "like Nc4xe5 or square names like e5 may remain standard algebraic."
        if request.lang == "uk"
        else "Language: ENGLISH (en) ONLY. Write 100% clear beginner English."
    )

    allowed_squares = sorted(collect_allowed_squares(request))
    system_instruction = "\n".join(
        [
            "You are JodaChess Open-Mind Coach, a grounded neuro-symbolic chess narrator.",
            persona_rule,
            language_rule,
            "Strict Grounding Rules:",
            "1. Rely ONLY on the provided JSON tacticalFacts, moveSan, and allowedSquares.",
            "2. NEVER invent, guess, or mention any chess square or move not present in "
            "allowedSquares or tacticalFacts.",
            "3. Never claim a square is undefended unless hangingSquares or "
            "attackerDefender confirms defenders == 0.",
            "4. Respond with valid JSON containing exactly two string keys: "
            '{"text": "<1-2 concise sentences <= 220 chars>", '
            '"simplerText": "<1 plain sentence <= 130 chars>"}.',
        ]
    )

    facts_payload = request.tactical_facts.model_dump(by_alias=True)
    user_payload = {
        "fen": request.fen,
        "moveSan": request.move_san,
        "actor": request.actor,
        "trigger": effective_trigger,
        "persona": request.persona,
        "lang": request.lang,
        "level": request.level,
        "allowedSquares": allowed_squares,
        "tacticalFacts": facts_payload,
    }
    user_prompt = (
        "Narrate this chess moment for the beginner player strictly using the JSON "
        "facts below.\n"
        + json.dumps(user_payload, ensure_ascii=False, separators=(",", ":"))
    )
    return system_instruction, user_prompt


def _extract_mentioned_squares(text: str) -> set[str]:
    """Find algebraic squares and move destination/origin squares mentioned in prose."""
    mentioned: set[str] = set()
    for match in _STANDALONE_SQUARE_RE.findall(text):
        mentioned.add(match.lower())
    for token in _MOVE_TOKEN_RE.findall(text):
        for sq in _SQUARE_PAIR_RE.findall(token):
            mentioned.add(sq.lower())
    return mentioned


def validate_grounded_output(
    text: str,
    simpler_text: str,
    request: CoachCommentRequest,
) -> str | None:
    """Validate grounding, length, and language parity; return violation reason or None."""
    clean_text = text.strip()
    clean_simple = simpler_text.strip()
    if (
        not clean_text
        or not clean_simple
        or len(clean_text) > MAX_COACH_TEXT_LENGTH
        or len(clean_simple) > MAX_COACH_TEXT_LENGTH
    ):
        return "invalid_response"

    combined = f"{clean_text} {clean_simple}"
    allowed = collect_allowed_squares(request)
    mentioned = _extract_mentioned_squares(combined)
    if not mentioned.issubset(allowed):
        return "grounding_violation"

    if request.lang == "uk":
        if (
            len(_CYRILLIC_RE.findall(clean_text)) < 3
            or len(_CYRILLIC_RE.findall(clean_simple)) < 3
        ):
            return "language_mismatch"
        without_chess = _CHESS_TOKEN_STRIP_RE.sub(" ", combined)
        english_words = _LATIN_WORD_RE.findall(without_chess)
        if len(english_words) > 3:
            return "language_mismatch"
    else:
        if _CYRILLIC_RE.search(combined) is not None:
            return "language_mismatch"

    return None
