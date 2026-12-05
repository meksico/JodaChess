"""Structured logging and runtime diagnostic probes (RULE-DIAG)."""

from __future__ import annotations

import logging
import sys
import threading
import time
from collections.abc import Sequence
from datetime import datetime, timedelta, timezone
from importlib import metadata

from jodachess.config import Settings
from jodachess.domain.models import (
    APP_VERSION,
    AdapterSelection,
    DependencyStatus,
    HealthResponse,
)

DEFAULT_PROBED_PACKAGES: tuple[str, ...] = (
    "fastapi",
    "pydantic",
    "uvicorn",
    "httpx",
    "google-genai",
    "firebase-admin",
    "google-cloud-firestore",
)


_UTC_TS_LOCK = threading.Lock()
_LAST_UTC_US: int = 0


def utc_now_iso() -> str:
    """Return a monotonically increasing UTC ISO-8601 timestamp with Z suffix."""
    global _LAST_UTC_US
    now_us = time.time_ns() // 1_000
    with _UTC_TS_LOCK:
        if now_us <= _LAST_UTC_US:
            now_us = _LAST_UTC_US + 1
        _LAST_UTC_US = now_us
    dt = datetime(1970, 1, 1, tzinfo=timezone.utc) + timedelta(microseconds=now_us)
    return dt.strftime("%Y-%m-%dT%H:%M:%S.%fZ")


def configure_logging(level: str = "INFO") -> logging.Logger:
    """Configure structured timestamped logging for JodaChess."""
    logger = logging.getLogger("jodachess")
    resolved_level = getattr(logging, level.upper(), logging.INFO)
    logger.setLevel(resolved_level)

    if not logger.handlers:
        handler = logging.StreamHandler(sys.stdout)
        formatter = logging.Formatter(
            fmt="%(asctime)s | %(levelname)-5s | %(name)s | %(message)s",
            datefmt="%Y-%m-%dT%H:%M:%SZ",
        )
        formatter.converter = time.gmtime
        handler.setFormatter(formatter)
        logger.addHandler(handler)
    logger.propagate = False
    return logger


def probe_dependencies(
    packages: Sequence[str] = DEFAULT_PROBED_PACKAGES,
) -> dict[str, DependencyStatus]:
    """Check availability and installed versions of core and cloud dependencies."""
    statuses: dict[str, DependencyStatus] = {}
    for package_name in packages:
        try:
            installed_version = metadata.version(package_name)
            statuses[package_name] = DependencyStatus(
                available=True,
                version=installed_version,
            )
        except metadata.PackageNotFoundError:
            statuses[package_name] = DependencyStatus(
                available=False,
                version=None,
            )
    return statuses


def build_health_response(settings: Settings) -> HealthResponse:
    """Assemble full diagnostic health payload for /api/health."""
    return HealthResponse(
        status="ok",
        version=APP_VERSION,
        python_executable=sys.executable,
        python_version=sys.version,
        platform=sys.platform,
        adapters=AdapterSelection(
            auth=settings.auth_provider,
            storage=settings.storage_provider,
            coach=settings.coach_provider,
        ),
        dependencies=probe_dependencies(),
        workspace=str(settings.workspace_dir.resolve()),
        timestamp=utc_now_iso(),
    )
