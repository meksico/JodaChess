"""Domain exception hierarchy with zero framework coupling."""

from __future__ import annotations


class DomainError(Exception):
    """Base error raised for domain and port contract violations."""


class AuthError(DomainError):
    """Raised when authentication credentials are missing or invalid."""


class ForbiddenError(DomainError):
    """Raised when an authenticated user lacks required permissions."""


class NotFoundError(DomainError):
    """Raised when a requested domain entity cannot be located."""


class InvalidQueryError(DomainError):
    """Raised when query parameters (such as cursor, limit, or fromDate) are invalid."""


class AdapterConfigurationError(DomainError):
    """Raised when configured adapter providers cannot be initialized."""
