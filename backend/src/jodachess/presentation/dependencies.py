"""Dependency injection container wiring hexagonal ports to adapters."""

from __future__ import annotations

from dataclasses import dataclass

from jodachess.adapters import (
    DeterministicCoachAdapter,
    DevAuthAdapter,
    InMemoryStorageAdapter,
)
from jodachess.config import Settings
from jodachess.domain.exceptions import AdapterConfigurationError
from jodachess.ports import AuthPort, CoachPort, StoragePort


@dataclass(frozen=True)
class AppContainer:
    """Resolved port implementations for the running JodaChess application."""

    settings: Settings
    auth: AuthPort
    storage: StoragePort
    coach: CoachPort


def _build_auth_adapter(settings: Settings) -> AuthPort:
    """Instantiate the configured AuthPort adapter."""
    if settings.auth_provider == "dev":
        return DevAuthAdapter(
            admin_emails=settings.admin_emails,
            allowed_emails=settings.allowed_emails,
        )
    if settings.auth_provider == "firebase":
        raise AdapterConfigurationError(
            "AUTH_PROVIDER='firebase' is scheduled for Story #24; use 'dev' locally."
        )
    raise AdapterConfigurationError(
        f"Unsupported AUTH_PROVIDER '{settings.auth_provider}'."
    )


def _build_storage_adapter(settings: Settings) -> StoragePort:
    """Instantiate the configured StoragePort adapter."""
    if settings.storage_provider == "memory":
        return InMemoryStorageAdapter()
    if settings.storage_provider == "firestore":
        raise AdapterConfigurationError(
            "STORAGE_PROVIDER='firestore' is scheduled for Story #24; use 'memory' locally."
        )
    raise AdapterConfigurationError(
        f"Unsupported STORAGE_PROVIDER '{settings.storage_provider}'."
    )


def _build_coach_adapter(settings: Settings) -> CoachPort:
    """Instantiate the configured CoachPort adapter."""
    if settings.coach_provider == "deterministic":
        return DeterministicCoachAdapter()
    if settings.coach_provider == "gemini":
        raise AdapterConfigurationError(
            "COACH_PROVIDER='gemini' is scheduled for Story #17; "
            "use 'deterministic' offline."
        )
    raise AdapterConfigurationError(
        f"Unsupported COACH_PROVIDER '{settings.coach_provider}'."
    )


def build_container(settings: Settings) -> AppContainer:
    """Build and validate the full hexagonal AppContainer from Settings."""
    return AppContainer(
        settings=settings,
        auth=_build_auth_adapter(settings),
        storage=_build_storage_adapter(settings),
        coach=_build_coach_adapter(settings),
    )
