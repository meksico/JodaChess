"""Offline development authentication adapter (AUTH_PROVIDER=dev)."""

from __future__ import annotations

import hashlib

from jodachess.domain.exceptions import AuthError, ForbiddenError
from jodachess.domain.models import UserProfile

DEFAULT_DEV_EMAIL: str = "dev@jodachess.local"


def _display_name_from_email(email: str) -> str:
    """Derive a clean readable display name from a local email address."""
    if email == DEFAULT_DEV_EMAIL:
        return "Dev Tester"
    local_part = email.split("@", 1)[0].replace(".", " ").replace("_", " ").strip()
    return local_part.title() if local_part else "Dev Tester"


class DevAuthAdapter:
    """Local offline AuthPort adapter using 'dev:<email>' bearer tokens."""

    def __init__(
        self,
        admin_emails: frozenset[str] = frozenset(),
        allowed_emails: frozenset[str] = frozenset(),
    ) -> None:
        """Initialize DevAuthAdapter with normalized admin and allowlist email sets."""
        self._admin_emails = frozenset(email.strip().lower() for email in admin_emails)
        self._allowed_emails = frozenset(email.strip().lower() for email in allowed_emails)

    def verify_token(
        self,
        token: str | None,
        dev_email: str | None = None,
    ) -> UserProfile:
        """Verify local dev bearer token or X-Dev-Email header into a UserProfile."""
        resolved_email = DEFAULT_DEV_EMAIL
        if token is not None and token.strip():
            stripped = token.strip()
            if not stripped.startswith("dev:"):
                raise AuthError(
                    "Invalid development bearer token; expected 'dev:<email>'."
                )
            candidate = stripped[4:].strip().lower()
            if not candidate or "@" not in candidate:
                raise AuthError(
                    "Invalid development bearer token; expected 'dev:<email>'."
                )
            resolved_email = candidate
        elif dev_email is not None and dev_email.strip():
            candidate = dev_email.strip().lower()
            if "@" not in candidate:
                raise AuthError("Invalid X-Dev-Email header; expected valid email.")
            resolved_email = candidate

        if self._allowed_emails and resolved_email not in self._allowed_emails:
            raise ForbiddenError(
                f"Account '{resolved_email}' is not listed in ALLOWED_EMAILS."
            )

        digest = hashlib.sha256(resolved_email.encode("utf-8")).hexdigest()[:12]
        is_admin = resolved_email in self._admin_emails
        return UserProfile(
            uid=f"dev-{digest}",
            email=resolved_email,
            display_name=_display_name_from_email(resolved_email),
            is_admin=is_admin,
            role="admin" if is_admin else "user",
        )
