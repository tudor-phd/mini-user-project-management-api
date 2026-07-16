"""Project HTTP endpoints."""

from typing import Annotated

from fastapi import APIRouter, Path, status

from app.api.deps import ProjectServiceDep
from app.schemas.project import ProjectCreate, ProjectRead

router = APIRouter(prefix="/projects", tags=["projects"])

ProjectIdPath = Annotated[int, Path(gt=0, description="Unique identifier of the project.")]


@router.post(
    "",
    response_model=ProjectRead,
    status_code=status.HTTP_201_CREATED,
    summary="Create a project",
    description="Create a project owned by an existing user.",
    responses={status.HTTP_404_NOT_FOUND: {"description": "Owner user not found."}},
)
async def create_project(payload: ProjectCreate, service: ProjectServiceDep) -> ProjectRead:
    """Create a project for an existing user and return it."""
    project = await service.create_project(payload)
    return ProjectRead.model_validate(project)


@router.get(
    "/{project_id}",
    response_model=ProjectRead,
    summary="Get a project by ID",
    responses={status.HTTP_404_NOT_FOUND: {"description": "Project not found."}},
)
async def get_project(project_id: ProjectIdPath, service: ProjectServiceDep) -> ProjectRead:
    """Return a single project by its identifier."""
    project = await service.get_project(project_id)
    return ProjectRead.model_validate(project)
