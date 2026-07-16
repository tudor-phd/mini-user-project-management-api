# syntax=docker/dockerfile:1

# -----------------------------------------------------------------------------
# Production image for the API.
#
# Uses `uv` for fast, reproducible dependency installation from the committed
# lockfile, runs as a non-root user for security, and starts uvicorn directly.
# -----------------------------------------------------------------------------
FROM python:3.12-slim AS runtime

# Pull the `uv` binary from its official, version-pinned image.
COPY --from=ghcr.io/astral-sh/uv:0.10 /uv /bin/uv

# - Don't write .pyc files to a mounted volume / keep output unbuffered so logs
#   show up immediately in `docker-compose` output.
# - Install the virtualenv at a fixed path and put it first on PATH.
# - Make the source importable without installing the project as a package.
ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    PYTHONPATH=/app \
    UV_COMPILE_BYTECODE=1 \
    UV_LINK_MODE=copy \
    UV_PROJECT_ENVIRONMENT=/app/.venv \
    PATH="/app/.venv/bin:$PATH"

WORKDIR /app

# Install dependencies first, in their own layer, so they are cached across
# source-code changes. `--frozen` guarantees the lockfile is respected exactly
# and `--no-dev` keeps test-only packages out of the production image.
COPY pyproject.toml uv.lock ./
RUN --mount=type=cache,target=/root/.cache/uv \
    uv sync --frozen --no-install-project --no-dev

# Copy the application source.
COPY app ./app

# Create and switch to an unprivileged user (never run the app as root).
RUN useradd --create-home --uid 1000 appuser \
    && chown -R appuser:appuser /app
USER appuser

EXPOSE 8000

# Start the ASGI server. The schema is created automatically on startup via the
# application's lifespan handler, so no manual migration step is required.
CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]
