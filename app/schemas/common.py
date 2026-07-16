"""Shared schemas: pagination request params and generic paginated responses."""

from typing import Annotated, Generic, TypeVar

from fastapi import Query
from pydantic import BaseModel, Field

# Generic type parameter representing the item type contained in a page.
T = TypeVar("T")


class PaginationParams(BaseModel):
    """Query parameters controlling list pagination.

    Used as a FastAPI dependency so ``limit``/``offset`` validation and defaults
    live in one place and are reused across every list endpoint.
    """

    limit: Annotated[
        int,
        Query(
            ge=1,
            le=100,
            description="Maximum number of items to return (1-100).",
        ),
    ] = 20
    offset: Annotated[
        int,
        Query(
            ge=0,
            description="Number of items to skip before collecting the result set.",
        ),
    ] = 0


class Page(BaseModel, Generic[T]):
    """A generic, paginated collection response.

    Returning the total count alongside the items lets API clients build proper
    pagination controls without issuing a second request.
    """

    items: list[T] = Field(description="Items in the current page.")
    total: int = Field(description="Total number of items matching the query.")
    limit: int = Field(description="Limit that was applied to this response.")
    offset: int = Field(description="Offset that was applied to this response.")
