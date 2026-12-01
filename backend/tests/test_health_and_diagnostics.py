"""Tests for /api/health diagnostics and full traceback capture."""

from __future__ import annotations

import logging
import sys
from pathlib import Path

from fastapi.testclient import TestClient

from jodachess import __version__
from jodachess.config import Settings
from jodachess.presentation.app import create_app


def test_health_endpoint_exposes_runtime_diagnostics(tmp_path: Path) -> None:
    """Verify /api/health reports Python, platform, adapters, deps, and workspace."""
    settings = Settings(workspace_dir=tmp_path)
    app = create_app(settings)
    client = TestClient(app)

    response = client.get("/api/health")
    assert response.status_code == 200
    data = response.json()

    assert data["status"] == "ok"
    assert data["version"] == __version__
    assert data["pythonExecutable"] == sys.executable
    assert data["pythonVersion"] == sys.version
    assert data["platform"] == sys.platform
    assert data["adapters"] == {
        "auth": "dev",
        "storage": "memory",
        "coach": "deterministic",
    }
    assert data["dependencies"]["fastapi"]["available"] is True
    assert data["dependencies"]["pydantic"]["available"] is True
    assert data["dependencies"]["uvicorn"]["available"] is True
    assert data["dependencies"]["httpx"]["available"] is True
    assert data["dependencies"]["firebase-admin"]["available"] is True
    assert data["dependencies"]["google-cloud-firestore"]["available"] is True
    assert data["workspace"] == str(tmp_path.resolve())
    assert data["timestamp"].endswith("Z")


def test_unhandled_exception_captures_traceback_in_local_env(
    caplog: object,
) -> None:
    """Unhandled exceptions log full tracebacks and include traceback in local JSON."""
    settings = Settings(app_env="local")
    app = create_app(settings)

    @app.get("/api/test-boom")
    def trigger_boom() -> dict[str, str]:
        raise RuntimeError("boom diagnostics check")

    client = TestClient(app, raise_server_exceptions=False)
    caplog_logger = logging.getLogger("jodachess")
    records: list[logging.LogRecord] = []

    class _CaptureHandler(logging.Handler):
        def emit(self, record: logging.LogRecord) -> None:
            records.append(record)

    handler = _CaptureHandler()
    caplog_logger.addHandler(handler)
    try:
        response = client.get("/api/test-boom")
    finally:
        caplog_logger.removeHandler(handler)

    assert response.status_code == 500
    body = response.json()
    assert body["error"] == "RuntimeError"
    assert "boom diagnostics check" in body["detail"]
    assert body["traceback"] is not None
    assert "RuntimeError: boom diagnostics check" in body["traceback"]
    assert any(
        rec.levelno == logging.ERROR and "boom diagnostics check" in rec.getMessage()
        for rec in records
    )


def test_unhandled_exception_hides_traceback_in_production() -> None:
    """Production mode suppresses raw stack traces from HTTP JSON responses."""
    settings = Settings(app_env="production")
    app = create_app(settings)

    @app.get("/api/test-prod-boom")
    def trigger_prod_boom() -> dict[str, str]:
        raise ValueError("secret internal failure")

    client = TestClient(app, raise_server_exceptions=False)
    response = client.get("/api/test-prod-boom")
    assert response.status_code == 500
    body = response.json()
    assert body["error"] == "ValueError"
    assert body["traceback"] is None
