# syntax=docker/dockerfile:1.7
# Multi-stage Cloud Run monolith for JodaChess (REQ-INFRA-001, REQ-INFRA-003).
# Stage 1 compiles the React + TypeScript + Tailwind PWA and Stockfish WASM assets.
# Stage 2 installs the typed FastAPI backend and serves both /api/* and static SPA.

FROM node:22-slim AS frontend-builder

WORKDIR /build/frontend

# Copy dependency manifests and postinstall sync script first for layer caching.
COPY frontend/package.json frontend/package-lock.json ./
COPY frontend/scripts ./scripts
RUN npm ci

# Copy remaining frontend sources and build production dist/ (runs sync:engine + tsc + vite).
COPY frontend/ ./
RUN npm run build


FROM python:3.12-slim AS runtime

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    PIP_NO_CACHE_DIR=1 \
    APP_ENV=production \
    APP_HOST=0.0.0.0 \
    PORT=8080 \
    STATIC_DIR=/app/static

WORKDIR /app

# Create an unprivileged runtime user for defense-in-depth inside Cloud Run.
RUN groupadd --system appuser \
    && useradd --system --gid appuser --create-home appuser

# Install the JodaChess backend package (README.md is referenced by pyproject.toml).
COPY pyproject.toml README.md ./
COPY backend/src ./backend/src
RUN pip install --no-cache-dir .

# Bundle built React PWA assets (including /engine/stockfish*.wasm) for SPA fallback.
COPY --from=frontend-builder /build/frontend/dist /app/static

RUN chown -R appuser:appuser /app

USER appuser

EXPOSE 8080

HEALTHCHECK --interval=30s --timeout=5s --start-period=10s --retries=3 \
    CMD ["python", "-c", "import os, urllib.request; port = os.environ.get('PORT', '8080'); urllib.request.urlopen(f'http://127.0.0.1:{port}/api/health', timeout=3)"]

# Exec form ensures PID 1 receives SIGTERM cleanly; Settings.from_env() honors Cloud Run $PORT.
CMD ["python", "-m", "jodachess"]
