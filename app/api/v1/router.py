"""Aggregate router that mounts all v1 endpoint routers."""

from fastapi import APIRouter

from app.api.v1.endpoints import projects, users

# Single entry point imported by the application factory. Additional resource
# routers can be included here as the API grows.
api_router = APIRouter()
api_router.include_router(users.router)
api_router.include_router(projects.router)
