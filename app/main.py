"""Application entry point / FastAPI application factory.

Exposes :func:`create_app` (factory pattern) so the application can be created
with a clean configuration in production and re-created with overrides in tests.
A module-level ``app`` instance is provided for the ASGI server (uvicorn).
"""

from collections.abc import AsyncGenerator
from contextlib import asynccontextmanager

from fastapi import FastAPI

from app import __version__
from app.api.errors import register_exception_handlers
from app.api.v1.router import api_router
from app.core.config import get_settings
from app.core.database import init_db

# Metadata surfaced in the OpenAPI docs, giving each tag a helpful description.
OPENAPI_TAGS = [
    {"name": "users", "description": "Create, retrieve, list and delete users."},
    {"name": "projects", "description": "Create and retrieve projects owned by users."},
    {"name": "health", "description": "Service liveness checks."},
]


@asynccontextmanager
async def lifespan(_: FastAPI) -> AsyncGenerator[None, None]:
    """Application lifespan handler.

    On startup the database schema is created automatically (satisfying the
    "no manual steps" requirement). There is nothing to tear down on shutdown
    beyond what the engine handles itself.
    """
    await init_db()
    yield


def create_app() -> FastAPI:
    """Create and configure a FastAPI application instance."""
    settings = get_settings()

    app = FastAPI(
        title=settings.app_name,
        version=__version__,
        summary="A small REST API to manage users and the projects they own.",
        description=(
            "Mini User & Project Management API built with FastAPI, SQLModel and "
            "async SQLAlchemy. Users can be created and assigned many projects."
        ),
        openapi_tags=OPENAPI_TAGS,
        lifespan=lifespan,
    )

    # Translate domain errors into consistent HTTP responses.
    register_exception_handlers(app)

    # Mount the API at the root so the required resource paths (/users,
    # /projects, ...) match the specification exactly. The internal `v1` package
    # layout keeps the code ready for future versioning without changing paths.
    app.include_router(api_router)

    @app.get("/health", tags=["health"], summary="Health check")
    async def health() -> dict[str, str]:
        """Lightweight liveness probe used by Docker/orchestrators."""
        return {"status": "ok"}

    return app


# ASGI application instance used by `uvicorn app.main:app`.
app = create_app()
