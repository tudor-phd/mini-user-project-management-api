"""SQLModel ORM entities.

Importing the concrete models here ensures their tables are registered on
``SQLModel.metadata`` as soon as the package is imported, which is what
``init_db`` relies on to create the schema.
"""

from app.models.project import Project
from app.models.user import User

__all__ = ["User", "Project"]
