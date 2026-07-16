# Mini User & Project Management API

A small, production-minded REST API to manage **Users** and the **Projects** they
own. Built with **FastAPI**, **Pydantic**, **SQLModel** and **async
SQLAlchemy**, backed by **PostgreSQL**, and fully containerised so the whole
stack starts with a single command.

---

## Quick start

The only command you need:

```bash
docker-compose up
```

This will:

1. Start a PostgreSQL database.
2. Build and start the API, waiting until the database is healthy.
3. Automatically create the database schema on startup (no migrations to run).
4. Expose the API on **http://localhost:8000**.

Interactive API docs (Swagger UI): **http://localhost:8000/docs**
Alternative docs (ReDoc): **http://localhost:8000/redoc**
Health check: **http://localhost:8000/health**

---

## Domain model

Two entities with a one-to-many relationship:

- **User** — has a unique `email` and a `full_name`.
- **Project** — has a `name`, optional `description` and belongs to exactly one
  user (`owner_id`).

> One **User** owns many **Projects**.
>
> Deleting a user cascades to their projects (database-enforced
> `ON DELETE CASCADE`), keeping the data consistent.

---

## API endpoints

### Users

| Method   | Path                    | Description                                   |
| -------- | ----------------------- | --------------------------------------------- |
| `POST`   | `/users`                | Create a user (validates email uniqueness).   |
| `GET`    | `/users/{id}`           | Retrieve a user by ID.                        |
| `GET`    | `/users`                | List users (`limit`, `offset` pagination).    |
| `DELETE` | `/users/{id}`           | Delete a user (cascades to their projects).   |

### Projects

| Method | Path                     | Description                          |
| ------ | ------------------------ | ------------------------------------ |
| `POST` | `/projects`              | Create a project for an existing user. |
| `GET`  | `/projects/{id}`         | Retrieve a project by ID.            |
| `GET`  | `/users/{id}/projects`   | List all projects owned by a user.   |

List endpoints return a paginated envelope:

```json
{
  "items": [ ... ],
  "total": 42,
  "limit": 20,
  "offset": 0
}
```

---

## Example requests

```bash
# Create a user
curl -X POST http://localhost:8000/users \
  -H "Content-Type: application/json" \
  -d '{"email": "ada@example.com", "full_name": "Ada Lovelace"}'

# Create a project for that user (assuming the user got id 1)
curl -X POST http://localhost:8000/projects \
  -H "Content-Type: application/json" \
  -d '{"name": "Analytical Engine", "owner_id": 1}'

# List a user's projects
curl http://localhost:8000/users/1/projects
```

---

## Project structure

The code follows a clean, layered architecture with clear separation of
concerns:

```
app/
├── main.py                 # App factory, lifespan (auto-creates schema), OpenAPI metadata
├── core/
│   ├── config.py           # Typed settings from environment variables
│   └── database.py         # Async engine, session factory, get_session dependency
├── models/                 # SQLModel ORM entities (the database tables)
│   ├── user.py
│   └── project.py
├── schemas/                # Pydantic request/response models (the API contract)
│   ├── common.py           # Pagination params + generic Page response
│   ├── user.py
│   └── project.py
├── repositories/           # Data-access layer (the only place that runs queries)
│   ├── user.py
│   └── project.py
├── services/               # Business logic + transaction boundaries
│   ├── user.py
│   └── project.py
├── api/
│   ├── deps.py             # Dependency-injection wiring (sessions, repos, services)
│   ├── errors.py           # Domain-exception -> HTTP response handlers
│   └── v1/
│       ├── router.py       # Aggregates the endpoint routers
│       └── endpoints/
│           ├── users.py
│           └── projects.py
└── exceptions.py           # Framework-agnostic domain exceptions
```

**Request flow:** `endpoint → service → repository → database`. Each layer has a
single responsibility, depends only on the layer below it, and is injected via
FastAPI's dependency system — which also makes everything easy to test.

---

## Design decisions & best practices

- **Async end-to-end** — async SQLAlchemy engine + `asyncpg` for non-blocking IO.
- **Dependency injection** — sessions, repositories and services are provided via
  `Depends`, so handlers stay thin and tests can override the database.
- **Separation of concerns** — ORM models, API schemas, data access and business
  logic live in distinct layers.
- **Email uniqueness** enforced both at the application layer (friendly 409) and
  by a database unique constraint (authoritative, race-safe).
- **Consistent error handling** — domain exceptions are mapped centrally to
  `404`/`409` responses; validation errors return `422` automatically.
- **Cascade deletes** — removing a user removes their projects via a
  database-level `ON DELETE CASCADE` foreign key.
- **Security** — no hardcoded secrets in code (config via env vars), the
  container runs as a **non-root** user, and all input is validated by Pydantic.
- **OpenAPI** — tags, summaries and descriptions on every endpoint.

---

## Running locally without Docker (optional)

Dependencies are managed with [uv](https://docs.astral.sh/uv/).

```bash
# Install runtime + dev dependencies
uv sync --extra dev

# Start a PostgreSQL instance yourself, then point the app at it:
export DATABASE_URL="postgresql+asyncpg://postgres:postgres@localhost:5432/app"

# Run the API with autoreload
uv run uvicorn app.main:app --reload
```

---

## Tests

The test-suite uses `pytest` with an in-memory SQLite database, so it runs fast
and needs no external services:

```bash
uv sync --extra dev
uv run pytest
```

---

## Configuration

All settings are read from environment variables (see `.env.example`):

| Variable       | Default                                                    | Description                          |
| -------------- | ---------------------------------------------------------- | ------------------------------------ |
| `APP_NAME`     | `Mini User & Project Management API`                       | Application name shown in the docs.  |
| `ENVIRONMENT`  | `development`                                              | `development` or `production`.       |
| `DATABASE_URL` | `postgresql+asyncpg://postgres:postgres@db:5432/app`       | Async SQLAlchemy database URL.       |
| `DB_ECHO`      | `false`                                                    | Log SQL statements when `true`.      |

`docker-compose.yml` provides working defaults, so no `.env` file is required to
run the stack.
