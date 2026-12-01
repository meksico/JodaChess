"""Grounded Gemini Flash coach adapter with selective triggers and deterministic fallback."""

from __future__ import annotations

import json
import logging
import re
import time
from typing import Protocol

import httpx

from jodachess.adapters.deterministic_coach import DeterministicCoachAdapter
from jodachess.domain.coach_policy import (
    build_coach_prompts,
    build_skipped_response,
    evaluate_coach_trigger,
    validate_grounded_output,
)
from jodachess.domain.models import CoachCommentRequest, CoachCommentResponse

_LOGGER = logging.getLogger("jodachess.coach")
_FENCE_RE: re.Pattern[str] = re.compile(
    r"^```(?:json)?\s*(.*?)\s*```$",
    re.DOTALL | re.IGNORECASE,
)


class GeminiTransportError(RuntimeError):
    """Base error raised when calling the Gemini REST API fails."""


class GeminiRateLimitError(GeminiTransportError):
    """Raised when the Gemini API responds with HTTP 429 rate limiting."""


class GeminiTimeoutError(GeminiTransportError):
    """Raised when the Gemini API request exceeds its configured timeout."""


class GeminiTransport(Protocol):
    """Transport abstraction for invoking Gemini Flash structured JSON generation."""

    def generate_json(
        self,
        *,
        model: str,
        api_key: str,
        system_instruction: str,
        user_prompt: str,
        timeout_seconds: float,
    ) -> str:
        """Send grounded prompt to Gemini and return the raw JSON text response."""
        ...


def _scrub_secret(message: str, api_key: str) -> str:
    """Redact any accidental occurrences of the API key from error messages."""
    clean_key = api_key.strip()
    if clean_key and clean_key in message:
        return message.replace(clean_key, "[REDACTED]")
    return message


class HttpxGeminiTransport:
    """HTTPX-based Gemini REST client using x-goog-api-key header authentication."""

    def __init__(
        self,
        base_url: str = "https://generativelanguage.googleapis.com",
        http_client: httpx.Client | None = None,
    ) -> None:
        """Configure base URL and optional injectable httpx.Client for testing."""
        self._base_url = base_url.rstrip("/")
        self._http_client = http_client

    def generate_json(
        self,
        *,
        model: str,
        api_key: str,
        system_instruction: str,
        user_prompt: str,
        timeout_seconds: float,
    ) -> str:
        """Call Gemini generateContent endpoint and extract structured JSON string."""
        url = f"{self._base_url}/v1beta/models/{model}:generateContent"
        headers = {
            "Content-Type": "application/json",
            "x-goog-api-key": api_key,
        }
        body: dict[str, object] = {
            "systemInstruction": {"parts": [{"text": system_instruction}]},
            "contents": [{"role": "user", "parts": [{"text": user_prompt}]}],
            "generationConfig": {
                "temperature": 0.4,
                "maxOutputTokens": 240,
                "responseMimeType": "application/json",
                "responseSchema": {
                    "type": "OBJECT",
                    "properties": {
                        "text": {"type": "STRING"},
                        "simplerText": {"type": "STRING"},
                    },
                    "required": ["text", "simplerText"],
                },
            },
        }

        try:
            if self._http_client is not None:
                response = self._http_client.post(
                    url,
                    headers=headers,
                    json=body,
                    timeout=timeout_seconds,
                )
            else:
                with httpx.Client(timeout=timeout_seconds) as client:
                    response = client.post(url, headers=headers, json=body)
        except httpx.TimeoutException as exc:
            raise GeminiTimeoutError(
                _scrub_secret(f"Gemini request timed out: {exc}", api_key)
            ) from exc
        except httpx.HTTPError as exc:
            raise GeminiTransportError(
                _scrub_secret(f"Gemini HTTP error: {exc}", api_key)
            ) from exc

        if response.status_code == 429:
            raise GeminiRateLimitError("Gemini API rate limit exceeded (HTTP 429).")
        if response.status_code < 200 or response.status_code >= 300:
            snippet = _scrub_secret(response.text[:240], api_key)
            raise GeminiTransportError(
                f"Gemini API returned HTTP {response.status_code}: {snippet}"
            )

        try:
            payload = response.json()
            candidates = payload["candidates"]
            parts = candidates[0]["content"]["parts"]
            raw_text = parts[0]["text"]
        except (ValueError, KeyError, IndexError, TypeError) as exc:
            raise GeminiTransportError(
                f"Malformed Gemini API envelope: {exc}"
            ) from exc

        if not isinstance(raw_text, str):
            raise GeminiTransportError("Gemini candidate part text is not a string.")
        return raw_text


def parse_gemini_coach_json(raw_text: str) -> tuple[str, str]:
    """Parse structured JSON coach response, stripping optional markdown fences."""
    cleaned = raw_text.strip()
    fence_match = _FENCE_RE.match(cleaned)
    if fence_match is not None:
        cleaned = fence_match.group(1).strip()

    try:
        parsed = json.loads(cleaned)
    except json.JSONDecodeError as exc:
        raise ValueError(f"Invalid Gemini JSON payload: {exc}") from exc

    if not isinstance(parsed, dict):
        raise ValueError("Gemini payload must be a JSON object.")

    text = parsed.get("text")
    simpler_text = parsed.get("simplerText")
    if not isinstance(text, str) or not isinstance(simpler_text, str):
        raise ValueError("Gemini payload must contain string 'text' and 'simplerText'.")
    return text.strip(), simpler_text.strip()


class GeminiFlashCoachAdapter:
    """Neuro-symbolic CoachPort backed by Gemini Flash with deterministic fallback."""

    def __init__(
        self,
        api_key: str,
        model: str = "gemini-3.5-flash-lite",
        timeout_seconds: float = 8.0,
        base_url: str = "https://generativelanguage.googleapis.com",
        transport: GeminiTransport | None = None,
        fallback: DeterministicCoachAdapter | None = None,
    ) -> None:
        """Initialize Gemini coach adapter with resilient fallback."""
        self._api_key = api_key
        self._model = model
        self._timeout_seconds = timeout_seconds
        self._transport: GeminiTransport = (
            transport if transport is not None else HttpxGeminiTransport(base_url=base_url)
        )
        self._fallback = (
            fallback if fallback is not None else DeterministicCoachAdapter()
        )

    def generate_commentary(
        self,
        request: CoachCommentRequest,
    ) -> CoachCommentResponse:
        """Enforce selective triggers, call Gemini Flash, validate grounding, or fallback."""
        started_ns = time.perf_counter_ns()
        decision = evaluate_coach_trigger(request)
        if not decision.should_speak:
            elapsed_ms = max(0, int((time.perf_counter_ns() - started_ns) // 1_000_000))
            _LOGGER.info(
                "Skipped routine player move %s (%s)",
                request.move_san,
                decision.reason,
            )
            return build_skipped_response(decision, elapsed_ms)

        if not self._api_key.strip():
            _LOGGER.warning(
                "GEMINI_API_KEY missing; falling back deterministically for %s",
                request.move_san,
            )
            return self._fallback.generate_fallback(
                request,
                fallback_reason="missing_api_key",
                effective_trigger=decision.effective_trigger,
                started_ns=started_ns,
            )

        system_instruction, user_prompt = build_coach_prompts(
            request,
            decision.effective_trigger,
        )

        try:
            raw_json = self._transport.generate_json(
                model=self._model,
                api_key=self._api_key,
                system_instruction=system_instruction,
                user_prompt=user_prompt,
                timeout_seconds=self._timeout_seconds,
            )
        except GeminiRateLimitError as exc:
            _LOGGER.warning("Gemini rate limit fallback: %s", exc)
            return self._fallback.generate_fallback(
                request,
                fallback_reason="rate_limited",
                effective_trigger=decision.effective_trigger,
                started_ns=started_ns,
            )
        except GeminiTimeoutError as exc:
            _LOGGER.warning("Gemini timeout fallback: %s", exc)
            return self._fallback.generate_fallback(
                request,
                fallback_reason="timeout",
                effective_trigger=decision.effective_trigger,
                started_ns=started_ns,
            )
        except Exception as exc:
            _LOGGER.warning("Gemini upstream error fallback: %s", exc)
            return self._fallback.generate_fallback(
                request,
                fallback_reason="upstream_error",
                effective_trigger=decision.effective_trigger,
                started_ns=started_ns,
            )

        try:
            text, simpler_text = parse_gemini_coach_json(raw_json)
        except ValueError as exc:
            _LOGGER.warning("Gemini invalid JSON fallback: %s", exc)
            return self._fallback.generate_fallback(
                request,
                fallback_reason="invalid_response",
                effective_trigger=decision.effective_trigger,
                started_ns=started_ns,
            )

        violation = validate_grounded_output(text, simpler_text, request)
        if violation is not None:
            _LOGGER.warning(
                "Gemini output rejected (%s) for move %s; using fallback",
                violation,
                request.move_san,
            )
            return self._fallback.generate_fallback(
                request,
                fallback_reason=violation,
                effective_trigger=decision.effective_trigger,
                started_ns=started_ns,
            )

        final_text = text
        if decision.effective_trigger == "simpler" and len(text) > len(simpler_text):
            final_text = simpler_text

        elapsed_ms = max(0, int((time.perf_counter_ns() - started_ns) // 1_000_000))
        return CoachCommentResponse(
            text=final_text.strip(),
            simpler_text=simpler_text.strip(),
            mode="gemini",
            arrows=list(request.tactical_facts.arrows),
            latency_ms=elapsed_ms,
            triggered=True,
            skip_reason=None,
            fallback_reason=None,
        )
