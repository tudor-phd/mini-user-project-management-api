"""Data-access layer for :class:`~app.models.project.Project`."""

from collections.abc import Sequence

from sqlmodel import func, select
from sqlmodel.ext.asyncio.session import AsyncSession

from app.models.project import Project


class ProjectRepository:
    """Encapsulates all database operations for projects."""

    def __init__(self, session: AsyncSession) -> None:
        self._session = session

    async def add(self, project: Project) -> Project:
        """Persist a new project and return it with database-generated fields."""
        self._session.add(project)
        await self._session.flush()
        await self._session.refresh(project)
        return project

    async def get(self, project_id: int) -> Project | None:
        """Return the project with ``project_id`` or ``None``."""
        return await self._session.get(Project, project_id)

    async def list_by_owner(
        self, owner_id: int, *, limit: int, offset: int
    ) -> Sequence[Project]:
        """Return a page of projects owned by ``owner_id`` ordered by id."""
        result = await self._session.exec(
            select(Project)
            .where(Project.owner_id == owner_id)
            .order_by(Project.id)
            .limit(limit)
            .offset(offset)
        )
        return result.all()

    async def count_by_owner(self, owner_id: int) -> int:
        """Return the number of projects owned by ``owner_id``."""
        result = await self._session.exec(
            select(func.count()).select_from(Project).where(Project.owner_id == owner_id)
        )
        return result.one()
