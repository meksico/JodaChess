"""Local and cloud infrastructure adapters for JodaChess."""

from __future__ import annotations

from jodachess.adapters.deterministic_coach import DeterministicCoachAdapter
from jodachess.adapters.dev_auth import DevAuthAdapter
from jodachess.adapters.firebase_auth import (
    FirebaseAdminTokenVerifier,
    FirebaseAuthAdapter,
    FirebaseTokenVerifier,
)
from jodachess.adapters.firestore_storage import (
    FirestoreClientProtocol,
    FirestoreCollectionProtocol,
    FirestoreDocumentProtocol,
    FirestoreSnapshotProtocol,
    FirestoreStorageAdapter,
    build_firestore_client,
)
from jodachess.adapters.gemini_coach import (
    GeminiFlashCoachAdapter,
    GeminiRateLimitError,
    GeminiTimeoutError,
    GeminiTransport,
    GeminiTransportError,
    HttpxGeminiTransport,
)
from jodachess.adapters.memory_storage import InMemoryStorageAdapter
from jodachess.adapters.static_catalog import (
    DEFAULT_STATIC_CATALOG_DIR,
    StaticJsonCatalogAdapter,
)

__all__ = [
    "DEFAULT_STATIC_CATALOG_DIR",
    "DeterministicCoachAdapter",
    "DevAuthAdapter",
    "FirebaseAdminTokenVerifier",
    "FirebaseAuthAdapter",
    "FirebaseTokenVerifier",
    "FirestoreClientProtocol",
    "FirestoreCollectionProtocol",
    "FirestoreDocumentProtocol",
    "FirestoreSnapshotProtocol",
    "FirestoreStorageAdapter",
    "GeminiFlashCoachAdapter",
    "GeminiRateLimitError",
    "GeminiTimeoutError",
    "GeminiTransport",
    "GeminiTransportError",
    "HttpxGeminiTransport",
    "InMemoryStorageAdapter",
    "StaticJsonCatalogAdapter",
    "build_firestore_client",
]
