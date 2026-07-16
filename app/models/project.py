"""Project ORM entity."""

from datetime import datetime
from typing import TYPE_CHECKING

from sqlalchemy import func
from sqlmodel import Column, DateTime, Field, Relationship, SQLModel

if TYPE_CHECKING:
    from app.models.user import User


class Project(SQLModel, table=True):
    """A project owned by exactly one user.

    ``owner_id`` is a non-nullable foreign key with ``ON DELETE CASCADE`` so that
    deleting a user automatically removes their projects at the database level,
    keeping referential integrity without extra application code.
    """

    __tablename__ = "projects"

    id: int | None = Field(default=None, primary_key=True)

    name: str = Field(
        index=True,
        max_length=255,
        description="Name of the project.",
    )
    description: str | None = Field(
        default=None,
        max_length=2000,
        description="Optional longer description of the project.",
    )

    owner_id: int = Field(
        foreign_key="users.id",
        # Database-enforced cascade: removing the owner removes their projects.
        ondelete="CASCADE",
        index=True,
        description="ID of the owning user.",
    )

    created_at: datetime = Field(
        sa_column=Column(DateTime(timezone=True), server_default=func.now(), nullable=False),
    )

    # Many-to-one side of the relationship back to the owning user.
    owner: "User" = Relationship(back_populates="projects")
