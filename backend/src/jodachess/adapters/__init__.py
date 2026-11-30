"""Local and cloud infrastructure adapters for JodaChess."""

from __future__ import annotations

from jodachess.adapters.deterministic_coach import DeterministicCoachAdapter
from jodachess.adapters.dev_auth import DevAuthAdapter
from jodachess.adapters.gemini_coach import (
    GeminiFlashCoachAdapter,
    GeminiRateLimitError,
    GeminiTimeoutError,
    GeminiTransport,
    GeminiTransportError,
    HttpxGeminiTransport,
)
from jodachess.adapters.memory_storage import InMemoryStorageAdapter

__all__ = [
    "DeterministicCoachAdapter",
    "DevAuthAdapter",
    "GeminiFlashCoachAdapter",
    "GeminiRateLimitError",
    "GeminiTimeoutError",
    "GeminiTransport",
    "GeminiTransportError",
    "HttpxGeminiTransport",
    "InMemoryStorageAdapter",
]
