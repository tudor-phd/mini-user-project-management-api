"""Business logic for projects."""

from collections.abc import Sequence

from sqlmodel.ext.asyncio.session import AsyncSession

from app.exceptions import NotFoundError
from app.models.project import Project
from app.repositories.project import ProjectRepository
from app.repositories.user import UserRepository
from app.schemas.project import ProjectCreate


class ProjectService:
    """Coordinates project use-cases.

    Depends on the user repository as well, because creating a project or listing
    a user's projects requires validating that the owner exists.
    """

    def __init__(
        self,
        session: AsyncSession,
        repository: ProjectRepository,
        user_repository: UserRepository,
    ) -> None:
        self._session = session
        self._repository = repository
        self._user_repository = user_repository

    async def create_project(self, data: ProjectCreate) -> Project:
        """Create a project for an existing user.

        Raises :class:`NotFoundError` if the referenced owner does not exist, so
        the API returns a clear 404 instead of a database foreign-key error.
        """
        owner = await self._user_repository.get(data.owner_id)
        if owner is None:
            raise NotFoundError("User", data.owner_id)

        project = Project(
            name=data.name,
            description=data.description,
            owner_id=data.owner_id,
        )
        await self._repository.add(project)
        await self._session.commit()
        await self._session.refresh(project)
        return project

    async def get_project(self, project_id: int) -> Project:
        """Return a project by id or raise :class:`NotFoundError`."""
        project = await self._repository.get(project_id)
        if project is None:
            raise NotFoundError("Project", project_id)
        return project

    async def list_user_projects(
        self, owner_id: int, *, limit: int, offset: int
    ) -> tuple[Sequence[Project], int]:
        """Return a page of the given user's projects and the total count.

        Validates that the user exists first, so requesting projects for an
        unknown user yields a 404 rather than a misleading empty list.
        """
        owner = await self._user_repository.get(owner_id)
        if owner is None:
            raise NotFoundError("User", owner_id)

        projects = await self._repository.list_by_owner(owner_id, limit=limit, offset=offset)
        total = await self._repository.count_by_owner(owner_id)
        return projects, total
