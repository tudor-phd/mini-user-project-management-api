"""Tests for the project endpoints."""

from httpx import AsyncClient


async def _create_user(client: AsyncClient, email: str = "owner@example.com") -> int:
    """Helper: create a user and return its id."""
    response = await client.post(
        "/users", json={"email": email, "full_name": "Owner"}
    )
    assert response.status_code == 201
    return response.json()["id"]


async def test_create_project_for_existing_user(client: AsyncClient) -> None:
    """A project can be created for an existing user."""
    owner_id = await _create_user(client)

    response = await client.post(
        "/projects",
        json={"name": "Analytical Engine", "description": "A machine", "owner_id": owner_id},
    )

    assert response.status_code == 201
    body = response.json()
    assert body["id"] > 0
    assert body["name"] == "Analytical Engine"
    assert body["owner_id"] == owner_id


async def test_create_project_for_unknown_user_returns_404(client: AsyncClient) -> None:
    """Creating a project for a non-existent owner returns 404."""
    response = await client.post(
        "/projects", json={"name": "Orphan", "owner_id": 9999}
    )
    assert response.status_code == 404


async def test_get_project_by_id(client: AsyncClient) -> None:
    """A created project can be retrieved by its id."""
    owner_id = await _create_user(client)
    created = await client.post(
        "/projects", json={"name": "Proj", "owner_id": owner_id}
    )
    project_id = created.json()["id"]

    response = await client.get(f"/projects/{project_id}")
    assert response.status_code == 200
    assert response.json()["name"] == "Proj"


async def test_get_unknown_project_returns_404(client: AsyncClient) -> None:
    """Requesting a non-existent project returns 404."""
    assert (await client.get("/projects/4242")).status_code == 404


async def test_list_projects_for_user(client: AsyncClient) -> None:
    """Listing a user's projects returns only that user's projects, paginated."""
    owner_id = await _create_user(client, email="multi@example.com")
    other_id = await _create_user(client, email="other@example.com")

    for i in range(2):
        await client.post(
            "/projects", json={"name": f"Owned {i}", "owner_id": owner_id}
        )
    await client.post("/projects", json={"name": "Not owned", "owner_id": other_id})

    response = await client.get(f"/users/{owner_id}/projects")
    assert response.status_code == 200
    body = response.json()
    assert body["total"] == 2
    assert {item["name"] for item in body["items"]} == {"Owned 0", "Owned 1"}


async def test_list_projects_for_unknown_user_returns_404(client: AsyncClient) -> None:
    """Listing projects for a non-existent user returns 404."""
    assert (await client.get("/users/777/projects")).status_code == 404
