"""Project request/response schemas."""

from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field


class ProjectBase(BaseModel):
    """Fields shared between project create requests and responses."""

    name: str = Field(
        min_length=1,
        max_length=255,
        description="Name of the project.",
        examples=["Analytical Engine"],
    )
    description: str | None = Field(
        default=None,
        max_length=2000,
        description="Optional longer description of the project.",
        examples=["A general-purpose mechanical computer."],
    )


class ProjectCreate(ProjectBase):
    """Payload accepted by ``POST /projects``.

    ``owner_id`` must reference an existing user; this is validated in the
    service layer before the project is persisted.
    """

    owner_id: int = Field(
        gt=0,
        description="ID of the existing user who will own this project.",
        examples=[1],
    )


class ProjectRead(ProjectBase):
    """Project representation returned by the API."""

    model_config = ConfigDict(from_attributes=True)

    id: int = Field(description="Unique identifier of the project.")
    owner_id: int = Field(description="ID of the owning user.")
    created_at: datetime = Field(description="When the project was created (UTC).")
