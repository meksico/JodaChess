"""Runtime configuration loader with loopback-safe defaults."""

from __future__ import annotations

import os
from collections.abc import Mapping
from dataclasses import dataclass, field
from pathlib import Path

from jodachess.domain.catalog_schemas import ReleaseTag
from jodachess.domain.models import APP_VERSION
from jodachess.domain.progression_gate import (
    ACTIVE_PLAYABLE_RELEASES,
    SUPPORTED_RELEASE_TAGS,
)


def load_dotenv_file(dotenv_path: Path) -> dict[str, str]:
    """Parse key=value pairs from a local .env file without external dependencies."""
    if not dotenv_path.is_file():
        return {}
    parsed: dict[str, str] = {}
    for raw_line in dotenv_path.read_text(encoding="utf-8").splitlines():
        line = raw_line.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        key, value = line.split("=", 1)
        clean_key = key.strip()
        clean_val = value.strip()
        if len(clean_val) >= 2 and clean_val[0] == clean_val[-1] and clean_val[0] in {"'", '"'}:
            clean_val = clean_val[1:-1]
        if clean_key:
            parsed[clean_key] = clean_val
    return parsed


def _parse_email_set(raw: str) -> frozenset[str]:
    """Parse a comma-separated list of emails into lowercase normalized entries."""
    items = [part.strip().lower() for part in raw.split(",") if part.strip()]
    return frozenset(items)


def _parse_port(raw: str, default: int) -> int:
    """Parse TCP port integer safely with bounds check."""
    if not raw.strip():
        return default
    port = int(raw.strip())
    if port < 1 or port > 65535:
        raise ValueError(f"APP_PORT/PORT must be between 1 and 65535, got {port}")
    return port


def _parse_active_releases(raw: str) -> frozenset[ReleaseTag]:
    """Parse comma-separated ACTIVE_PLAYABLE_RELEASES into validated ReleaseTags."""
    if not raw.strip():
        return ACTIVE_PLAYABLE_RELEASES
    allowed: dict[str, ReleaseTag] = {tag: tag for tag in SUPPORTED_RELEASE_TAGS}
    resolved: set[ReleaseTag] = set()
    for part in raw.split(","):
        cleaned = part.strip()
        if not cleaned:
            continue
        tag = allowed.get(cleaned)
        if tag is None:
            valid = ", ".join(SUPPORTED_RELEASE_TAGS)
            raise ValueError(
                f"ACTIVE_PLAYABLE_RELEASES contains unknown tag '{cleaned}' "
                f"(valid: {valid})"
            )
        resolved.add(tag)
    return frozenset(resolved) if resolved else ACTIVE_PLAYABLE_RELEASES


def _parse_positive_float(raw: str, default: float, var_name: str) -> float:
    """Parse a positive float setting with validation."""
    if not raw.strip():
        return default
    value = float(raw.strip())
    if value <= 0.0:
        raise ValueError(f"{var_name} must be > 0, got {value}")
    return value


@dataclass(frozen=True)
class Settings:
    """Immutable application settings resolved from environment and .env."""

    app_env: str = "local"
    app_version: str = APP_VERSION
    app_host: str = "127.0.0.1"
    app_port: int = 8000
    auth_provider: str = "dev"
    storage_provider: str = "memory"
    coach_provider: str = "deterministic"
    gemini_api_key: str = ""
    gemini_model: str = "gemini-3.5-flash-lite"
    gemini_timeout_seconds: float = 8.0
    gemini_api_base_url: str = "https://generativelanguage.googleapis.com"
    google_cloud_project: str = ""
    google_cloud_region: str = "europe-west1"
    firebase_project_id: str = ""
    firestore_database: str = "(default)"
    firebase_web_api_key: str = ""
    firebase_auth_domain: str = ""
    firebase_app_id: str = ""
    admin_emails: frozenset[str] = frozenset()
    allowed_emails: frozenset[str] = frozenset()
    workspace_dir: Path = field(default_factory=Path.cwd)
    static_dir: Path | None = None
    catalog_dir: Path | None = None
    active_playable_releases: frozenset[ReleaseTag] = ACTIVE_PLAYABLE_RELEASES

    @property
    def resolved_firebase_project_id(self) -> str:
        """Resolve Firebase/GCP project ID from FIREBASE_PROJECT_ID or GOOGLE_CLOUD_PROJECT."""
        return self.firebase_project_id or self.google_cloud_project

    @property
    def resolved_firebase_auth_domain(self) -> str:
        """Resolve Firebase Auth domain with <project>.firebaseapp.com fallback."""
        if self.firebase_auth_domain:
            return self.firebase_auth_domain
        project_id = self.resolved_firebase_project_id
        return f"{project_id}.firebaseapp.com" if project_id else ""

    @classmethod
    def from_env(
        cls,
        env: Mapping[str, str] | None = None,
        dotenv_path: Path | None = None,
    ) -> Settings:
        """Construct Settings merging .env defaults beneath explicit environment vars."""
        workspace = Path.cwd().resolve()
        resolved_dotenv = dotenv_path if dotenv_path is not None else workspace / ".env"
        merged: dict[str, str] = load_dotenv_file(resolved_dotenv)
        source_env = os.environ if env is None else env
        for key, value in source_env.items():
            merged[key] = value

        raw_static = merged.get("STATIC_DIR", "").strip()
        static_path = Path(raw_static).resolve() if raw_static else None
        raw_catalog = merged.get("CATALOG_DIR", "").strip()
        catalog_path = Path(raw_catalog).resolve() if raw_catalog else None
        raw_port = merged.get("APP_PORT", "").strip() or merged.get("PORT", "").strip()

        return cls(
            app_env=merged.get("APP_ENV", "local").strip() or "local",
            app_version=APP_VERSION,
            app_host=merged.get("APP_HOST", "127.0.0.1").strip() or "127.0.0.1",
            app_port=_parse_port(raw_port, 8000),
            auth_provider=merged.get("AUTH_PROVIDER", "dev").strip().lower() or "dev",
            storage_provider=(
                merged.get("STORAGE_PROVIDER", "memory").strip().lower() or "memory"
            ),
            coach_provider=(
                merged.get("COACH_PROVIDER", "deterministic").strip().lower() or "deterministic"
            ),
            gemini_api_key=merged.get("GEMINI_API_KEY", "").strip(),
            gemini_model=merged.get("GEMINI_MODEL", "gemini-3.5-flash-lite").strip()
            or "gemini-3.5-flash-lite",
            gemini_timeout_seconds=_parse_positive_float(
                merged.get("GEMINI_TIMEOUT_SECONDS", "8.0"),
                8.0,
                "GEMINI_TIMEOUT_SECONDS",
            ),
            gemini_api_base_url=(
                merged.get(
                    "GEMINI_API_BASE_URL",
                    "https://generativelanguage.googleapis.com",
                ).strip()
                or "https://generativelanguage.googleapis.com"
            ),
            google_cloud_project=merged.get("GOOGLE_CLOUD_PROJECT", "").strip(),
            google_cloud_region=(
                merged.get("GOOGLE_CLOUD_REGION", "europe-west1").strip() or "europe-west1"
            ),
            firebase_project_id=merged.get("FIREBASE_PROJECT_ID", "").strip(),
            firestore_database=(
                merged.get("FIRESTORE_DATABASE", "(default)").strip() or "(default)"
            ),
            firebase_web_api_key=merged.get("FIREBASE_WEB_API_KEY", "").strip(),
            firebase_auth_domain=merged.get("FIREBASE_AUTH_DOMAIN", "").strip(),
            firebase_app_id=merged.get("FIREBASE_APP_ID", "").strip(),
            admin_emails=_parse_email_set(merged.get("ADMIN_EMAILS", "")),
            allowed_emails=_parse_email_set(merged.get("ALLOWED_EMAILS", "")),
            workspace_dir=workspace,
            static_dir=static_path,
            catalog_dir=catalog_path,
            active_playable_releases=_parse_active_releases(
                merged.get("ACTIVE_PLAYABLE_RELEASES", "")
            ),
        )
