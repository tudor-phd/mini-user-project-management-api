"""Translation of domain exceptions into HTTP responses.

Registering handlers centrally means endpoints can simply raise domain errors
(``NotFoundError``, ``ConflictError``) and get consistent, well-formed HTTP
responses without repeating try/except blocks everywhere.
"""

from fastapi import FastAPI, Request, status
from fastapi.responses import JSONResponse

from app.exceptions import ConflictError, NotFoundError


def register_exception_handlers(app: FastAPI) -> None:
    """Attach domain-exception handlers to the given FastAPI application."""

    @app.exception_handler(NotFoundError)
    async def _handle_not_found(_: Request, exc: NotFoundError) -> JSONResponse:
        """Return 404 for missing resources."""
        return JSONResponse(
            status_code=status.HTTP_404_NOT_FOUND,
            content={"detail": str(exc)},
        )

    @app.exception_handler(ConflictError)
    async def _handle_conflict(_: Request, exc: ConflictError) -> JSONResponse:
        """Return 409 for uniqueness/consistency violations."""
        return JSONResponse(
            status_code=status.HTTP_409_CONFLICT,
            content={"detail": str(exc)},
        )
