"""Service layer: business logic and orchestration.

Services coordinate repositories, enforce business rules (uniqueness, existence
checks, ...) and own the transaction boundary (commit/rollback). Endpoints stay
thin by delegating to services, and services stay testable by depending only on
repositories rather than on FastAPI.
"""
