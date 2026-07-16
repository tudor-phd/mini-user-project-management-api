"""Tests for the user endpoints."""

from httpx import AsyncClient


async def test_create_user_returns_201_and_body(client: AsyncClient) -> None:
    """Creating a user returns 201 with the created resource."""
    response = await client.post(
        "/users", json={"email": "ada@example.com", "full_name": "Ada Lovelace"}
    )

    assert response.status_code == 201
    body = response.json()
    assert body["id"] > 0
    assert body["email"] == "ada@example.com"
    assert body["full_name"] == "Ada Lovelace"
    assert "created_at" in body


async def test_create_user_duplicate_email_returns_409(client: AsyncClient) -> None:
    """A second user with the same email is rejected with 409 Conflict."""
    payload = {"email": "dup@example.com", "full_name": "First"}
    first = await client.post("/users", json=payload)
    assert first.status_code == 201

    second = await client.post(
        "/users", json={"email": "dup@example.com", "full_name": "Second"}
    )
    assert second.status_code == 409


async def test_create_user_invalid_email_returns_422(client: AsyncClient) -> None:
    """An invalid email is rejected by request validation with 422."""
    response = await client.post(
        "/users", json={"email": "not-an-email", "full_name": "Nobody"}
    )
    assert response.status_code == 422


async def test_get_user_by_id(client: AsyncClient) -> None:
    """A created user can be retrieved by its id."""
    created = await client.post(
        "/users", json={"email": "grace@example.com", "full_name": "Grace Hopper"}
    )
    user_id = created.json()["id"]

    response = await client.get(f"/users/{user_id}")
    assert response.status_code == 200
    assert response.json()["email"] == "grace@example.com"


async def test_get_unknown_user_returns_404(client: AsyncClient) -> None:
    """Requesting a non-existent user returns 404."""
    response = await client.get("/users/999")
    assert response.status_code == 404


async def test_list_users_pagination(client: AsyncClient) -> None:
    """Listing users honours the limit/offset pagination parameters."""
    for i in range(3):
        await client.post(
            "/users", json={"email": f"user{i}@example.com", "full_name": f"User {i}"}
        )

    response = await client.get("/users", params={"limit": 2, "offset": 0})
    assert response.status_code == 200
    body = response.json()
    assert body["total"] == 3
    assert body["limit"] == 2
    assert body["offset"] == 0
    assert len(body["items"]) == 2

    # The next page contains the remaining item.
    page2 = await client.get("/users", params={"limit": 2, "offset": 2})
    assert len(page2.json()["items"]) == 1


async def test_delete_user_returns_204_and_removes_user(client: AsyncClient) -> None:
    """Deleting a user returns 204 and the user is gone afterwards."""
    created = await client.post(
        "/users", json={"email": "temp@example.com", "full_name": "Temp"}
    )
    user_id = created.json()["id"]

    deleted = await client.delete(f"/users/{user_id}")
    assert deleted.status_code == 204

    assert (await client.get(f"/users/{user_id}")).status_code == 404


async def test_delete_unknown_user_returns_404(client: AsyncClient) -> None:
    """Deleting a non-existent user returns 404."""
    response = await client.delete("/users/12345")
    assert response.status_code == 404


async def test_delete_user_cascades_projects(client: AsyncClient) -> None:
    """Deleting a user also removes the projects they own (cascade)."""
    user = (
        await client.post(
            "/users", json={"email": "owner@example.com", "full_name": "Owner"}
        )
    ).json()
    project = (
        await client.post(
            "/projects", json={"name": "P1", "owner_id": user["id"]}
        )
    ).json()

    await client.delete(f"/users/{user['id']}")

    # The project must no longer be retrievable.
    assert (await client.get(f"/projects/{project['id']}")).status_code == 404
