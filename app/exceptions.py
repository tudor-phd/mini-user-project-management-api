"""Domain-level exceptions.

These are framework-agnostic errors raised by the service layer. They are
translated into proper HTTP responses by exception handlers registered on the
FastAPI app (see ``app.api.errors``). Keeping them decoupled from FastAPI means
the business logic does not depend on the web framework.
"""


class DomainError(Exception):
    """Base class for all domain errors."""


class NotFoundError(DomainError):
    """Raised when a requested resource does not exist."""

    def __init__(self, resource: str, resource_id: int) -> None:
        self.resource = resource
        self.resource_id = resource_id
        super().__init__(f"{resource} with id {resource_id} was not found.")


class ConflictError(DomainError):
    """Raised when an operation violates a uniqueness/consistency constraint."""

    def __init__(self, message: str) -> None:
        self.message = message
        super().__init__(message)
