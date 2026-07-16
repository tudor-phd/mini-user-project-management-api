"""User request/response schemas."""

from datetime import datetime

from pydantic import BaseModel, ConfigDict, EmailStr, Field


class UserBase(BaseModel):
    """Fields shared between user create requests and responses."""

    email: EmailStr = Field(
        description="Unique email address. Validated for correct format.",
        examples=["ada@example.com"],
    )
    full_name: str = Field(
        min_length=1,
        max_length=255,
        description="Display name of the user.",
        examples=["Ada Lovelace"],
    )


class UserCreate(UserBase):
    """Payload accepted by ``POST /users``."""


class UserRead(UserBase):
    """User representation returned by the API."""

    # `from_attributes` allows building this schema directly from an ORM object.
    model_config = ConfigDict(from_attributes=True)

    id: int = Field(description="Unique identifier of the user.")
    created_at: datetime = Field(description="When the user was created (UTC).")
