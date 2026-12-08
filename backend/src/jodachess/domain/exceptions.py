"""Domain exception hierarchy with zero framework coupling."""

from __future__ import annotations


class DomainError(Exception):
    """Base error raised for domain and port contract violations."""

    def __init__(
        self,
        message: str,
        *,
        code: str | None = None,
        details: dict[str, object] | None = None,
    ) -> None:
        """Attach optional machine-readable error code and structured details."""
        super().__init__(message)
        self.code: str | None = code
        self.details: dict[str, object] | None = details


class AuthError(DomainError):
    """Raised when authentication credentials are missing or invalid."""


class ForbiddenError(DomainError):
    """Raised when an authenticated user lacks required permissions."""


class CooldownActiveError(ForbiddenError):
    """Raised when a LESSON_EXAM submission is blocked by an active cooldown (#76)."""


class NotFoundError(DomainError):
    """Raised when a requested domain entity cannot be located."""


class InvalidQueryError(DomainError):
    """Raised when query parameters (such as cursor, limit, or fromDate) are invalid."""


class AdapterConfigurationError(DomainError):
    """Raised when configured adapter providers cannot be initialized."""
