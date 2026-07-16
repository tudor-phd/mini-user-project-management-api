"""Pydantic schemas used for request validation and response serialisation.

Schemas are intentionally kept separate from the ORM models (``app.models``) so
the public API contract is decoupled from the database representation. This is a
core "separation of concerns" best practice.
"""
