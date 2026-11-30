"""Tests for grounded Gemini Flash coach proxy, selective triggers, and fallback."""

from __future__ import annotations

import json
from dataclasses import dataclass, field

import httpx
import pytest
from fastapi.testclient import TestClient

from jodachess.adapters.deterministic_coach import DeterministicCoachAdapter
from jodachess.adapters.gemini_coach import (
    GeminiFlashCoachAdapter,
    GeminiRateLimitError,
    GeminiTimeoutError,
    GeminiTransportError,
    HttpxGeminiTransport,
    parse_gemini_coach_json,
)
from jodachess.config import Settings
from jodachess.domain.coach_policy import (
    build_coach_prompts,
    collect_allowed_squares,
    evaluate_coach_trigger,
    validate_grounded_output,
)
from jodachess.domain.models import (
    ArrowHint,
    AttackerDefenderInfo,
    CoachActor,
    CoachCommentRequest,
    CoachTrigger,
    LangCode,
    PersonaType,
    TacticalFacts,
)
from jodachess.presentation.app import create_app


@dataclass
class _CallRecord:
    """Recorded invocation passed to the fake Gemini transport."""

    model: str
    api_key: str
    system_instruction: str
    user_prompt: str
    timeout_seconds: float


@dataclass
class _FakeGeminiTransport:
    """Deterministic fake GeminiTransport for offline unit tests."""

    response_text: str = ""
    error: Exception | None = None
    calls: list[_CallRecord] = field(default_factory=list)

    def generate_json(
        self,
        *,
        model: str,
        api_key: str,
        system_instruction: str,
        user_prompt: str,
        timeout_seconds: float,
    ) -> str:
        """Record call arguments and return scripted payload or raise error."""
        self.calls.append(
            _CallRecord(
                model=model,
                api_key=api_key,
                system_instruction=system_instruction,
                user_prompt=user_prompt,
                timeout_seconds=timeout_seconds,
            )
        )
        if self.error is not None:
            raise self.error
        return self.response_text


def _sample_facts(
    *,
    cp_delta: int = 0,
    hanging_squares: list[str] | None = None,
    hanging_piece_max_value: int = 0,
    captured_value: int = 0,
    best_move: str | None = "c4e5",
    best_move_san: str | None = "Nc4xe5",
    best_move_cp_gap: int = 0,
    allows_mate_in_1: bool = False,
    motif: str | None = None,
    fork_targets: list[str] | None = None,
) -> TacticalFacts:
    """Construct TacticalFacts fixture for coach tests."""
    return TacticalFacts(
        material_balance=5,
        cp_delta=cp_delta,
        hanging_squares=["e5"] if hanging_squares is None else hanging_squares,
        attacker_defender=AttackerDefenderInfo(
            square="e5",
            attackers=1,
            defenders=0,
        ),
        best_move=best_move,
        arrows=[ArrowHint(from_square="c4", to_square="e5", color="green")],
        motif=motif,
        captured_value=captured_value,
        best_move_san=best_move_san,
        best_move_cp_gap=best_move_cp_gap,
        allows_mate_in_1=allows_mate_in_1,
        fork_targets=[] if fork_targets is None else fork_targets,
        hanging_piece_max_value=hanging_piece_max_value,
    )


def _sample_request(
    *,
    actor: CoachActor = "player",
    trigger: CoachTrigger = "brilliant",
    persona: PersonaType = "academy",
    lang: LangCode = "en",
    move_san: str = "Nc4xe5",
    facts: TacticalFacts | None = None,
) -> CoachCommentRequest:
    """Build CoachCommentRequest fixture."""
    return CoachCommentRequest(
        fen="6k1/5ppp/8/4r3/2N5/8/5PPP/6K1 w - - 0 1",
        move_san=move_san,
        actor=actor,
        trigger=trigger,
        persona=persona,
        lang=lang,
        level=1,
        tactical_facts=_sample_facts() if facts is None else facts,
    )


def test_selective_triggers_skip_routine_and_promote_tactical_moves() -> None:
    """Routine quiet player moves skip Gemini; tactical/user/AI triggers speak."""
    quiet_facts = TacticalFacts(
        material_balance=0,
        cp_delta=-15,
        hanging_squares=[],
        attacker_defender=None,
        best_move="d2d4",
        arrows=[],
    )
    quiet_req = _sample_request(
        actor="player",
        trigger="routine",
        move_san="e4",
        facts=quiet_facts,
    )
    decision = evaluate_coach_trigger(quiet_req)
    assert decision.should_speak is False
    assert decision.effective_trigger == "routine"
    assert decision.reason == "routine_player_move"

    transport = _FakeGeminiTransport(
        response_text='{"text":"Should not run.","simplerText":"No."}'
    )
    adapter = GeminiFlashCoachAdapter(api_key="test-key", transport=transport)
    skipped_res = adapter.generate_commentary(quiet_req)
    assert skipped_res.mode == "skipped"
    assert skipped_res.triggered is False
    assert skipped_res.skip_reason == "routine_player_move"
    assert skipped_res.text == ""
    assert skipped_res.arrows == []
    assert len(transport.calls) == 0

    det_skipped = DeterministicCoachAdapter().generate_commentary(quiet_req)
    assert det_skipped.mode == "skipped"
    assert det_skipped.triggered is False

    blunder_cp = _sample_request(
        actor="player",
        trigger="routine",
        facts=_sample_facts(cp_delta=-250),
    )
    assert evaluate_coach_trigger(blunder_cp).effective_trigger == "blunder"

    blunder_mate = _sample_request(
        actor="player",
        trigger="routine",
        facts=_sample_facts(cp_delta=-40, allows_mate_in_1=True),
    )
    assert evaluate_coach_trigger(blunder_mate).effective_trigger == "blunder"

    blunder_hanging = _sample_request(
        actor="player",
        trigger="routine",
        facts=_sample_facts(
            cp_delta=-50,
            hanging_squares=["d4"],
            hanging_piece_max_value=3,
        ),
    )
    assert evaluate_coach_trigger(blunder_hanging).effective_trigger == "blunder"

    missed_req = _sample_request(
        actor="player",
        trigger="routine",
        facts=_sample_facts(cp_delta=-20, best_move_cp_gap=300),
    )
    assert evaluate_coach_trigger(missed_req).effective_trigger == "missed"

    brilliant_cap = _sample_request(
        actor="player",
        trigger="routine",
        facts=_sample_facts(cp_delta=300, captured_value=5),
    )
    assert evaluate_coach_trigger(brilliant_cap).effective_trigger == "brilliant"

    brilliant_fork = _sample_request(
        actor="player",
        trigger="routine",
        facts=_sample_facts(cp_delta=200, motif="fork", fork_targets=["e8", "a8"]),
    )
    assert evaluate_coach_trigger(brilliant_fork).effective_trigger == "brilliant"

    for actor, trig, expected in (
        ("ai", "ai_move", "ai_move"),
        ("player", "blunder", "blunder"),
        ("player", "missed", "missed"),
        ("player", "brilliant", "brilliant"),
        ("player", "hint", "hint"),
        ("player", "why", "why"),
        ("player", "simpler", "simpler"),
    ):
        req = _sample_request(actor=actor, trigger=trig)
        res = evaluate_coach_trigger(req)
        assert res.should_speak is True
        assert res.effective_trigger == expected


def test_grounded_prompt_construction_includes_facts_persona_and_lang() -> None:
    """Prompt builder embeds FEN, moveSan, tacticalFacts, persona, and EN/UK rules."""
    en_req = _sample_request(persona="academy", lang="en", trigger="blunder")
    sys_en, user_en = build_coach_prompts(en_req, "blunder")
    assert "Patient Academy Coach" in sys_en
    assert "ENGLISH (en) ONLY" in sys_en
    assert en_req.fen in user_en
    assert "Nc4xe5" in user_en
    assert "hangingSquares" in user_en
    assert "attackerDefender" in user_en
    assert "bestMove" in user_en
    assert "arrows" in user_en

    uk_req = _sample_request(persona="hustler", lang="uk", trigger="hint")
    sys_uk, user_uk = build_coach_prompts(uk_req, "hint")
    assert "Witty Park Hustler" in sys_uk
    assert "UKRAINIAN (uk) ONLY" in sys_uk
    assert '"lang":"uk"' in user_uk
    assert '"persona":"hustler"' in user_uk

    allowed = collect_allowed_squares(en_req)
    assert {"c4", "e5"}.issubset(allowed)


def test_grounding_hallucination_guard_rejects_ungrounded_squares() -> None:
    """Coach rejects responses citing squares outside TacticalFacts and falls back."""
    req = _sample_request(lang="en", trigger="brilliant")

    valid = validate_grounded_output(
        "Nice capture Nc4xe5! The rook on e5 had 0 defenders.",
        "Nc4xe5 wins the free rook on e5.",
        req,
    )
    assert valid is None

    hallucinated_sq = validate_grounded_output(
        "Watch out for the bishop on h7 attacking your king!",
        "Check h7 first.",
        req,
    )
    assert hallucinated_sq == "grounding_violation"

    hallucinated_move = validate_grounded_output(
        "You could have played Qh7# instead of Nc4xe5.",
        "Play Qh7# next.",
        req,
    )
    assert hallucinated_move == "grounding_violation"

    transport = _FakeGeminiTransport(
        response_text=json.dumps(
            {
                "text": "Play Qh7# for an instant mate!",
                "simplerText": "Play Qh7#.",
            }
        )
    )
    adapter = GeminiFlashCoachAdapter(api_key="key-123", transport=transport)
    res = adapter.generate_commentary(req)
    assert res.mode == "fallback"
    assert res.fallback_reason == "grounding_violation"
    assert res.triggered is True
    assert "h7" not in res.text


def test_bilingual_parity_guard_en_and_uk() -> None:
    """Coach enforces strict EN/UK language parity and falls back on mismatch."""
    uk_req = _sample_request(lang="uk", persona="hustler", trigger="brilliant")
    good_uk = json.dumps(
        {
            "text": "Оце удар Nc4xe5! Тура на e5 стояла без жодного захисника.",
            "simplerText": "Хід Nc4xe5 безкоштовно забирає туру на e5.",
        },
        ensure_ascii=False,
    )
    uk_adapter = GeminiFlashCoachAdapter(
        api_key="key-123",
        transport=_FakeGeminiTransport(response_text=good_uk),
    )
    uk_ok = uk_adapter.generate_commentary(uk_req)
    assert uk_ok.mode == "gemini"
    assert uk_ok.fallback_reason is None
    assert "Nc4xe5" in uk_ok.text

    english_leak_for_uk = json.dumps(
        {
            "text": "Great capture Nc4xe5 winning the undefended rook on e5!",
            "simplerText": "Nc4xe5 takes free rook on e5.",
        }
    )
    uk_mismatch = GeminiFlashCoachAdapter(
        api_key="key-123",
        transport=_FakeGeminiTransport(response_text=english_leak_for_uk),
    ).generate_commentary(uk_req)
    assert uk_mismatch.mode == "fallback"
    assert uk_mismatch.fallback_reason == "language_mismatch"
    assert "Чудовий" in uk_mismatch.text or "Оце" in uk_mismatch.text

    en_req = _sample_request(lang="en", persona="academy", trigger="brilliant")
    cyrillic_for_en = json.dumps(
        {
            "text": "Чудовий хід Nc4xe5 на e5!",
            "simplerText": "Гарне взяття на e5.",
        },
        ensure_ascii=False,
    )
    en_mismatch = GeminiFlashCoachAdapter(
        api_key="key-123",
        transport=_FakeGeminiTransport(response_text=cyrillic_for_en),
    ).generate_commentary(en_req)
    assert en_mismatch.mode == "fallback"
    assert en_mismatch.fallback_reason == "language_mismatch"
    assert "Clean calculation" in en_mismatch.text


def test_resilience_and_fallback_modes() -> None:
    """Missing key, rate limits, timeouts, errors, and invalid JSON fall back cleanly."""
    req = _sample_request(lang="en", trigger="blunder", facts=_sample_facts(cp_delta=-320))

    no_key_transport = _FakeGeminiTransport(response_text="{}")
    no_key_res = GeminiFlashCoachAdapter(
        api_key="",
        transport=no_key_transport,
    ).generate_commentary(req)
    assert no_key_res.mode == "fallback"
    assert no_key_res.fallback_reason == "missing_api_key"
    assert len(no_key_transport.calls) == 0

    cases: list[tuple[GeminiTransportError | None, str, str]] = [
        (GeminiRateLimitError("429"), "", "rate_limited"),
        (GeminiTimeoutError("timeout"), "", "timeout"),
        (GeminiTransportError("503"), "", "upstream_error"),
        (None, "not valid json {{{", "invalid_response"),
    ]
    for err, raw, expected_reason in cases:
        adapter = GeminiFlashCoachAdapter(
            api_key="secret-key",
            transport=_FakeGeminiTransport(response_text=raw, error=err),
        )
        res = adapter.generate_commentary(req)
        assert res.mode == "fallback"
        assert res.fallback_reason == expected_reason
        assert res.triggered is True
        assert res.arrows == req.tactical_facts.arrows

    fenced = '```json\n{"text":"Careful with Nc4xe5.","simplerText":"Check e5."}\n```'
    parsed_text, parsed_simple = parse_gemini_coach_json(fenced)
    assert parsed_text == "Careful with Nc4xe5."
    assert parsed_simple == "Check e5."

    fenced_res = GeminiFlashCoachAdapter(
        api_key="secret-key",
        transport=_FakeGeminiTransport(response_text=fenced),
    ).generate_commentary(req)
    assert fenced_res.mode == "gemini"
    assert fenced_res.text == "Careful with Nc4xe5."


def test_httpx_gemini_transport_uses_header_auth_and_maps_http_errors() -> None:
    """HttpxGeminiTransport sets x-goog-api-key header, omits key from URL, maps 429/503."""
    captured_headers: list[httpx.Headers] = []
    captured_urls: list[str] = []

    def handler_ok(request: httpx.Request) -> httpx.Response:
        captured_headers.append(request.headers)
        captured_urls.append(str(request.url))
        return httpx.Response(
            200,
            json={
                "candidates": [
                    {
                        "content": {
                            "parts": [
                                {
                                    "text": json.dumps(
                                        {
                                            "text": "Nc4xe5 grabs the loose rook on e5.",
                                            "simplerText": "Take the free rook on e5.",
                                        }
                                    )
                                }
                            ]
                        }
                    }
                ]
            },
        )

    client_ok = httpx.Client(transport=httpx.MockTransport(handler_ok))
    transport_ok = HttpxGeminiTransport(http_client=client_ok)
    raw = transport_ok.generate_json(
        model="gemini-2.5-flash",
        api_key="super-secret-api-key",
        system_instruction="sys",
        user_prompt="user",
        timeout_seconds=5.0,
    )
    assert "Nc4xe5" in raw
    assert captured_headers[0]["x-goog-api-key"] == "super-secret-api-key"
    assert "super-secret-api-key" not in captured_urls[0]
    assert "key=" not in captured_urls[0]

    client_429 = httpx.Client(
        transport=httpx.MockTransport(
            lambda _req: httpx.Response(429, text="quota exceeded")
        )
    )
    with pytest.raises(GeminiRateLimitError):
        HttpxGeminiTransport(http_client=client_429).generate_json(
            model="gemini-2.5-flash",
            api_key="super-secret-api-key",
            system_instruction="sys",
            user_prompt="user",
            timeout_seconds=5.0,
        )

    client_503 = httpx.Client(
        transport=httpx.MockTransport(
            lambda _req: httpx.Response(503, text="bad key super-secret-api-key")
        )
    )
    with pytest.raises(GeminiTransportError) as exc_info:
        HttpxGeminiTransport(http_client=client_503).generate_json(
            model="gemini-2.5-flash",
            api_key="super-secret-api-key",
            system_instruction="sys",
            user_prompt="user",
            timeout_seconds=5.0,
        )
    assert "super-secret-api-key" not in str(exc_info.value)


def test_coach_endpoint_integration_with_gemini_provider() -> None:
    """FastAPI /api/coach/comment supports Gemini mode, selective skip, and 429 fallback."""
    headers = {"Authorization": "Bearer dev:player@jodachess.local"}
    settings = Settings(coach_provider="gemini", gemini_api_key="fake-key")
    app = create_app(settings)

    def _mount_mock_transport(handler: object) -> None:
        mock_client = httpx.Client(transport=httpx.MockTransport(handler))  # type: ignore[arg-type]
        app.state.container = type(app.state.container)(
            settings=settings,
            auth=app.state.container.auth,
            storage=app.state.container.storage,
            coach=GeminiFlashCoachAdapter(
                api_key="fake-key",
                transport=HttpxGeminiTransport(http_client=mock_client),
            ),
        )

    def gemini_ok_handler(request: httpx.Request) -> httpx.Response:
        body = json.loads(request.content.decode("utf-8"))
        user_text = body["contents"][0]["parts"][0]["text"]
        if '"lang":"uk"' in user_text:
            payload = {
                "text": "Блискучий хід Nc4xe5 забирає туру на e5 без захисту.",
                "simplerText": "Заберіть безкоштовну туру на e5 ходом Nc4xe5.",
            }
        else:
            payload = {
                "text": "Clean shot Nc4xe5! The rook on e5 has zero defenders.",
                "simplerText": "Nc4xe5 captures the free rook on e5.",
            }
        return httpx.Response(
            200,
            json={
                "candidates": [
                    {"content": {"parts": [{"text": json.dumps(payload, ensure_ascii=False)}]}}
                ]
            },
        )

    _mount_mock_transport(gemini_ok_handler)
    client = TestClient(app)

    en_res = client.post(
        "/api/coach/comment",
        headers=headers,
        json={
            "fen": "6k1/5ppp/8/4r3/2N5/8/5PPP/6K1 w - - 0 1",
            "moveSan": "Nc4xe5",
            "actor": "player",
            "trigger": "brilliant",
            "persona": "academy",
            "lang": "en",
            "level": 1,
            "tacticalFacts": {
                "materialBalance": 5,
                "cpDelta": 480,
                "hangingSquares": ["e5"],
                "attackerDefender": {"square": "e5", "attackers": 1, "defenders": 0},
                "bestMove": "c4e5",
                "arrows": [{"from": "c4", "to": "e5", "color": "green"}],
            },
        },
    )
    assert en_res.status_code == 200
    en_json = en_res.json()
    assert en_json["mode"] == "gemini"
    assert en_json["triggered"] is True
    assert en_json["fallbackReason"] is None

    uk_res = client.post(
        "/api/coach/comment",
        headers=headers,
        json={
            "fen": "6k1/5ppp/8/4r3/2N5/8/5PPP/6K1 w - - 0 1",
            "moveSan": "Nc4xe5",
            "actor": "player",
            "trigger": "brilliant",
            "persona": "hustler",
            "lang": "uk",
            "level": 1,
            "tacticalFacts": {
                "materialBalance": 5,
                "cpDelta": 480,
                "hangingSquares": ["e5"],
                "attackerDefender": {"square": "e5", "attackers": 1, "defenders": 0},
                "bestMove": "c4e5",
                "arrows": [{"from": "c4", "to": "e5", "color": "green"}],
            },
        },
    )
    assert uk_res.status_code == 200
    uk_json = uk_res.json()
    assert uk_json["mode"] == "gemini"
    assert uk_json["triggered"] is True
    assert "туру" in uk_json["text"].lower()

    routine_res = client.post(
        "/api/coach/comment",
        headers=headers,
        json={
            "fen": "rnbqkbnr/pppppppp/8/8/4P3/8/PPPP1PPP/RNBQKBNR b KQkq - 0 1",
            "moveSan": "e4",
            "actor": "player",
            "trigger": "routine",
            "persona": "academy",
            "lang": "en",
            "level": 1,
            "tacticalFacts": {
                "materialBalance": 0,
                "cpDelta": 5,
                "hangingSquares": [],
                "bestMove": "e2e4",
                "arrows": [],
            },
        },
    )
    assert routine_res.status_code == 200
    routine_json = routine_res.json()
    assert routine_json["mode"] == "skipped"
    assert routine_json["triggered"] is False
    assert routine_json["skipReason"] == "routine_player_move"

    _mount_mock_transport(lambda _req: httpx.Response(429, text="rate limit"))
    fallback_res = client.post(
        "/api/coach/comment",
        headers=headers,
        json={
            "fen": "6k1/5ppp/8/4r3/2N5/8/5PPP/6K1 w - - 0 1",
            "moveSan": "Nc4xe5",
            "actor": "player",
            "trigger": "brilliant",
            "persona": "academy",
            "lang": "en",
            "level": 1,
            "tacticalFacts": {
                "materialBalance": 5,
                "cpDelta": 480,
                "hangingSquares": ["e5"],
                "attackerDefender": {"square": "e5", "attackers": 1, "defenders": 0},
                "bestMove": "c4e5",
                "arrows": [{"from": "c4", "to": "e5", "color": "green"}],
            },
        },
    )
    assert fallback_res.status_code == 200
    fb_json = fallback_res.json()
    assert fb_json["mode"] == "fallback"
    assert fb_json["fallbackReason"] == "rate_limited"
    assert fb_json["triggered"] is True
