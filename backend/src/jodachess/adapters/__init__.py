"""Local and offline infrastructure adapters for JodaChess."""

from __future__ import annotations

from jodachess.adapters.dev_auth import DevAuthAdapter
from jodachess.adapters.deterministic_coach import DeterministicCoachAdapter
from jodachess.adapters.memory_storage import InMemoryStorageAdapter

__all__ = [
    "DeterministicCoachAdapter",
    "DevAuthAdapter",
    "InMemoryStorageAdapter",
]
