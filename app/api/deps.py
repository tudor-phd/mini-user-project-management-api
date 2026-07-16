"""Reusable FastAPI dependencies (dependency injection wiring).

Each request gets its own database session, repositories and services built on
top of that session. Using FastAPI's ``Depends`` keeps handlers free of manual
construction logic and makes everything trivial to override in tests.
"""

from typing import Annotated

from fastapi import Depends
from sqlmodel.ext.asyncio.session import AsyncSession

from app.core.database import get_session
from app.repositories.project import ProjectRepository
from app.repositories.user import UserRepository
from app.services.project import ProjectService
from app.services.user import UserService

# Type alias for "an injected database session", reused by the providers below.
SessionDep = Annotated[AsyncSession, Depends(get_session)]


def get_user_repository(session: SessionDep) -> UserRepository:
    """Provide a :class:`UserRepository` bound to the request session."""
    return UserRepository(session)


def get_project_repository(session: SessionDep) -> ProjectRepository:
    """Provide a :class:`ProjectRepository` bound to the request session."""
    return ProjectRepository(session)


UserRepositoryDep = Annotated[UserRepository, Depends(get_user_repository)]
ProjectRepositoryDep = Annotated[ProjectRepository, Depends(get_project_repository)]


def get_user_service(
    session: SessionDep,
    repository: UserRepositoryDep,
) -> UserService:
    """Provide a fully wired :class:`UserService`."""
    return UserService(session=session, repository=repository)


def get_project_service(
    session: SessionDep,
    repository: ProjectRepositoryDep,
    user_repository: UserRepositoryDep,
) -> ProjectService:
    """Provide a fully wired :class:`ProjectService`."""
    return ProjectService(
        session=session,
        repository=repository,
        user_repository=user_repository,
    )


UserServiceDep = Annotated[UserService, Depends(get_user_service)]
ProjectServiceDep = Annotated[ProjectService, Depends(get_project_service)]
