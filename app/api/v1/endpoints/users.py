"""User (and user-scoped project) HTTP endpoints."""

from typing import Annotated

from fastapi import APIRouter, Depends, Path, status

from app.api.deps import ProjectServiceDep, UserServiceDep
from app.schemas.common import Page, PaginationParams
from app.schemas.project import ProjectRead
from app.schemas.user import UserCreate, UserRead

router = APIRouter(prefix="/users", tags=["users"])

# Reusable path parameter with validation and documentation.
UserIdPath = Annotated[int, Path(gt=0, description="Unique identifier of the user.")]


@router.post(
    "",
    response_model=UserRead,
    status_code=status.HTTP_201_CREATED,
    summary="Create a user",
    description="Create a new user. The email address must be unique.",
    responses={status.HTTP_409_CONFLICT: {"description": "Email already in use."}},
)
async def create_user(payload: UserCreate, service: UserServiceDep) -> UserRead:
    """Create a user and return the created resource."""
    user = await service.create_user(payload)
    return UserRead.model_validate(user)


@router.get(
    "",
    response_model=Page[UserRead],
    summary="List users",
    description="Return a paginated list of users using `limit` and `offset`.",
)
async def list_users(
    service: UserServiceDep,
    pagination: Annotated[PaginationParams, Depends()],
) -> Page[UserRead]:
    """Return a page of users together with the total count."""
    users, total = await service.list_users(
        limit=pagination.limit, offset=pagination.offset
    )
    return Page[UserRead](
        items=[UserRead.model_validate(u) for u in users],
        total=total,
        limit=pagination.limit,
        offset=pagination.offset,
    )


@router.get(
    "/{user_id}",
    response_model=UserRead,
    summary="Get a user by ID",
    responses={status.HTTP_404_NOT_FOUND: {"description": "User not found."}},
)
async def get_user(user_id: UserIdPath, service: UserServiceDep) -> UserRead:
    """Return a single user by its identifier."""
    user = await service.get_user(user_id)
    return UserRead.model_validate(user)


@router.delete(
    "/{user_id}",
    status_code=status.HTTP_204_NO_CONTENT,
    summary="Delete a user by ID",
    description=(
        "Delete a user. All projects owned by the user are deleted as well "
        "(database-enforced cascade), keeping the data consistent."
    ),
    responses={status.HTTP_404_NOT_FOUND: {"description": "User not found."}},
)
async def delete_user(user_id: UserIdPath, service: UserServiceDep) -> None:
    """Delete a user; returns 204 with no body on success."""
    await service.delete_user(user_id)


@router.get(
    "/{user_id}/projects",
    response_model=Page[ProjectRead],
    tags=["projects"],
    summary="List projects owned by a user",
    description="Return a paginated list of the projects owned by the given user.",
    responses={status.HTTP_404_NOT_FOUND: {"description": "User not found."}},
)
async def list_user_projects(
    user_id: UserIdPath,
    service: ProjectServiceDep,
    pagination: Annotated[PaginationParams, Depends()],
) -> Page[ProjectRead]:
    """Return a page of the user's projects together with the total count."""
    projects, total = await service.list_user_projects(
        user_id, limit=pagination.limit, offset=pagination.offset
    )
    return Page[ProjectRead](
        items=[ProjectRead.model_validate(p) for p in projects],
        total=total,
        limit=pagination.limit,
        offset=pagination.offset,
    )
