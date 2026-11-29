"""Authentication port contract."""

from __future__ import annotations

from typing import Protocol

from jodachess.domain.models import UserProfile


class AuthPort(Protocol):
    """Port verifying user identity tokens into domain UserProfile objects."""

    def verify_token(
        self,
        token: str | None,
        dev_email: str | None = None,
    ) -> UserProfile:
        """Verify bearer token or local dev identity and return a UserProfile."""
        ...
