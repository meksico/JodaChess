"""Tests for Settings.from_env(), .env loading, and CLI --version."""

from __future__ import annotations

import subprocess
import sys
from pathlib import Path

from jodachess import __version__
from jodachess.config import Settings


def test_settings_defaults_and_dotenv_override_precedence(tmp_path: Path) -> None:
    """Settings defaults to 127.0.0.1 and merges .env beneath explicit env vars."""
    dotenv_file = tmp_path / ".env"
    dotenv_file.write_text(
        "\n".join(
            [
                "# local comment",
                "APP_HOST=127.0.0.1",
                "APP_PORT=8090",
                "ADMIN_EMAILS='admin1@test.dev, Admin2@test.dev'",
            ]
        ),
        encoding="utf-8",
    )

    defaults = Settings.from_env(env={}, dotenv_path=tmp_path / "missing.env")
    assert defaults.app_host == "127.0.0.1"
    assert defaults.app_port == 8000
    assert defaults.auth_provider == "dev"
    assert defaults.storage_provider == "memory"
    assert defaults.coach_provider == "deterministic"
    assert defaults.gemini_timeout_seconds == 8.0
    assert defaults.firestore_database == "(default)"

    merged = Settings.from_env(
        env={
            "APP_PORT": "9001",
            "GEMINI_TIMEOUT_SECONDS": "12.5",
            "GOOGLE_CLOUD_PROJECT": "jodachess-poc",
            "FIRESTORE_DATABASE": "jodachess-eu",
        },
        dotenv_path=dotenv_file,
    )
    assert merged.app_host == "127.0.0.1"
    assert merged.app_port == 9001
    assert merged.gemini_timeout_seconds == 12.5
    assert merged.admin_emails == frozenset({"admin1@test.dev", "admin2@test.dev"})
    assert merged.resolved_firebase_project_id == "jodachess-poc"
    assert merged.resolved_firebase_auth_domain == "jodachess-poc.firebaseapp.com"
    assert merged.firestore_database == "jodachess-eu"


def test_cli_version_matches_package_semver() -> None:
    """Running python -m jodachess --version prints unified SemVer."""
    result = subprocess.run(
        [sys.executable, "-m", "jodachess", "--version"],
        capture_output=True,
        text=True,
        check=True,
    )
    assert result.stdout.strip() == f"jodachess {__version__}"
