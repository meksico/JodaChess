"""Presentation layer (FastAPI HTTP endpoints and dependency container)."""

from __future__ import annotations

from jodachess.presentation.app import create_app
from jodachess.presentation.dependencies import AppContainer, build_container

__all__ = ["AppContainer", "build_container", "create_app"]
