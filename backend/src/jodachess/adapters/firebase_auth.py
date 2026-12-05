"""Firebase Auth ID-token verification adapter (AUTH_PROVIDER=firebase)."""

from __future__ import annotations

import logging
from collections.abc import Mapping
from typing import Protocol

from jodachess.domain.exceptions import (
    AdapterConfigurationError,
    AuthError,
    ForbiddenError,
)
from jodachess.domain.models import UserProfile

_LOGGER = logging.getLogger("jodachess.auth")


def _display_name_from_email(email: str) -> str:
    """Derive a clean display name fallback from a verified email address."""
    local_part = email.split("@", 1)[0].replace(".", " ").replace("_", " ").strip()
    return local_part.title() if local_part else "Chess Player"


def _scrub_token(message: str, token: str) -> str:
    """Ensure raw JWT bearer tokens never appear in logs or error payloads."""
    clean = token.strip()
    if clean and clean in message:
        return message.replace(clean, "[REDACTED_TOKEN]")
    return message


class FirebaseTokenVerifier(Protocol):
    """Protocol abstracting Firebase Admin ID-token verification."""

    def verify_id_token(
        self,
        id_token: str,
        *,
        check_revoked: bool = False,
    ) -> Mapping[str, object]:
        """Verify a Firebase ID JWT and return its decoded claims."""
        ...


class FirebaseAdminTokenVerifier:
    """Production Firebase Admin SDK token verifier using ADC / Workload Identity."""

    def __init__(self, project_id: str) -> None:
        """Initialize or reuse a named firebase-admin App for the given project."""
        clean_project = project_id.strip()
        if not clean_project:
            raise AdapterConfigurationError(
                "FIREBASE_PROJECT_ID or GOOGLE_CLOUD_PROJECT is required "
                "when AUTH_PROVIDER='firebase'."
            )
        try:
            import firebase_admin
            from firebase_admin import auth as firebase_auth
        except ImportError as exc:
            raise AdapterConfigurationError(
                "Package 'firebase-admin' is required for AUTH_PROVIDER='firebase'."
            ) from exc

        app_name = f"jodachess-{clean_project}"
        try:
            try:
                app = firebase_admin.get_app(app_name)
            except ValueError:
                app = firebase_admin.initialize_app(
                    options={"projectId": clean_project},
                    name=app_name,
                )
        except Exception as exc:
            raise AdapterConfigurationError(
                f"Failed to initialize Firebase Admin app for '{clean_project}': {exc}"
            ) from exc

        self._app = app
        self._firebase_auth = firebase_auth

    def verify_id_token(
        self,
        id_token: str,
        *,
        check_revoked: bool = False,
    ) -> Mapping[str, object]:
        """Verify a Firebase ID JWT with firebase_admin.auth.verify_id_token."""
        try:
            decoded: Mapping[str, object] = self._firebase_auth.verify_id_token(
                id_token,
                app=self._app,
                check_revoked=check_revoked,
            )
            return decoded
        except Exception as exc:
            exc_name = type(exc).__name__
            if exc_name == "ExpiredIdTokenError":
                raise AuthError("Firebase ID token has expired; please sign in again.") from exc
            if exc_name == "RevokedIdTokenError":
                raise AuthError(
                    "Firebase ID token has been revoked; please sign in again."
                ) from exc
            if exc_name == "UserDisabledError":
                raise ForbiddenError("Firebase user account is disabled.") from exc
            if exc_name in {
                "InvalidIdTokenError",
                "CertificateFetchError",
                "ValueError",
            }:
                safe_msg = _scrub_token(str(exc), id_token)
                raise AuthError(f"Invalid Firebase ID token: {safe_msg}") from exc
            safe_msg = _scrub_token(str(exc), id_token)
            _LOGGER.warning("Firebase token verification failed (%s): %s", exc_name, safe_msg)
            raise AuthError("Could not verify Firebase ID token.") from exc


class FirebaseAuthAdapter:
    """Production AuthPort verifying Google Sign-In Firebase ID tokens."""

    def __init__(
        self,
        *,
        project_id: str = "",
        admin_emails: frozenset[str] = frozenset(),
        allowed_emails: frozenset[str] = frozenset(),
        verifier: FirebaseTokenVerifier | None = None,
        check_revoked: bool = False,
        require_verified_email: bool = True,
    ) -> None:
        """Initialize FirebaseAuthAdapter with verifier and RBAC email lists."""
        self._admin_emails = frozenset(email.strip().lower() for email in admin_emails)
        self._allowed_emails = frozenset(email.strip().lower() for email in allowed_emails)
        self._check_revoked = check_revoked
        self._require_verified_email = require_verified_email
        self._verifier: FirebaseTokenVerifier = (
            verifier
            if verifier is not None
            else FirebaseAdminTokenVerifier(project_id=project_id)
        )

    def verify_token(
        self,
        token: str | None,
        dev_email: str | None = None,
    ) -> UserProfile:
        """Verify Firebase ID bearer token; never trusts local dev headers."""
        _ = dev_email
        if token is None or not token.strip():
            raise AuthError("Missing Firebase ID token. Please sign in with Google.")

        stripped = token.strip()
        try:
            claims = self._verifier.verify_id_token(
                stripped,
                check_revoked=self._check_revoked,
            )
        except (AuthError, ForbiddenError):
            raise
        except Exception as exc:
            safe_msg = _scrub_token(str(exc), stripped)
            raise AuthError(f"Invalid Firebase ID token: {safe_msg}") from exc

        raw_uid = claims.get("uid") or claims.get("sub")
        if not isinstance(raw_uid, str) or not raw_uid.strip():
            raise AuthError("Firebase ID token is missing a valid 'uid' claim.")
        uid = raw_uid.strip()

        raw_email = claims.get("email")
        if not isinstance(raw_email, str) or "@" not in raw_email.strip():
            raise AuthError("Firebase ID token is missing a valid 'email' claim.")
        email = raw_email.strip().lower()

        if self._require_verified_email and claims.get("email_verified") is not True:
            raise AuthError("Google account email must be verified to access JodaChess.")

        if self._allowed_emails and email not in self._allowed_emails:
            raise ForbiddenError(
                f"Account '{email}' is not listed in ALLOWED_EMAILS."
            )

        raw_name = claims.get("name")
        display_name = (
            raw_name.strip()
            if isinstance(raw_name, str) and raw_name.strip()
            else _display_name_from_email(email)
        )

        raw_role = claims.get("role")
        has_admin_claim = claims.get("admin") is True or (
            isinstance(raw_role, str) and raw_role.strip().lower() == "admin"
        )
        is_admin = email in self._admin_emails or has_admin_claim

        return UserProfile(
            uid=uid,
            email=email,
            display_name=display_name,
            is_admin=is_admin,
            role="admin" if is_admin else "user",
        )
