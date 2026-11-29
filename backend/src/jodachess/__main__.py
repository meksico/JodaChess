"""CLI entrypoint for launching the JodaChess FastAPI server."""

from __future__ import annotations

import argparse
import sys
from collections.abc import Sequence

import uvicorn

from jodachess import __version__
from jodachess.config import Settings
from jodachess.diagnostics import configure_logging
from jodachess.presentation.app import create_app


def build_parser() -> argparse.ArgumentParser:
    """Create the CLI argument parser for python -m jodachess."""
    parser = argparse.ArgumentParser(
        prog="jodachess",
        description="Run the JodaChess FastAPI backend server.",
    )
    parser.add_argument(
        "--version",
        action="version",
        version=f"jodachess {__version__}",
    )
    parser.add_argument(
        "--host",
        default=None,
        help="Host interface to bind (defaults to APP_HOST / 127.0.0.1).",
    )
    parser.add_argument(
        "--port",
        type=int,
        default=None,
        help="TCP port to bind (defaults to APP_PORT / 8000).",
    )
    parser.add_argument(
        "--reload",
        action="store_true",
        help="Enable auto-reload for local development.",
    )
    return parser


def main(argv: Sequence[str] | None = None) -> int:
    """Parse CLI arguments, log startup diagnostics, and serve via Uvicorn."""
    parser = build_parser()
    args = parser.parse_args(list(argv) if argv is not None else None)

    settings = Settings.from_env()
    host: str = args.host if args.host is not None else settings.app_host
    port: int = args.port if args.port is not None else settings.app_port

    logger = configure_logging()
    logger.info(
        "Starting JodaChess v%s on %s:%s (python=%s, adapters=%s/%s/%s)",
        __version__,
        host,
        port,
        sys.executable,
        settings.auth_provider,
        settings.storage_provider,
        settings.coach_provider,
    )
    app = create_app(settings)
    uvicorn.run(app, host=host, port=port, reload=bool(args.reload))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
