"""Application configuration.

All runtime configuration is loaded from environment variables (12-factor style)
and validated by Pydantic. Centralising settings here keeps configuration typed,
documented and easy to override per environment (local, Docker, CI, ...).
"""

from enum import Enum
from functools import lru_cache

from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict


class Environment(str, Enum):
    """Supported deployment environments."""

    DEVELOPMENT = "development"
    PRODUCTION = "production"


class Settings(BaseSettings):
    """Strongly-typed application settings.

    Values are read (in order of precedence) from real environment variables and
    then from a local ``.env`` file. Unknown environment variables are ignored so
    the app does not crash when the host defines unrelated variables.
    """

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore",
    )

    # --- General -------------------------------------------------------------
    app_name: str = Field(
        default="Mini User & Project Management API",
        description="Human-readable application name shown in the OpenAPI docs.",
    )
    environment: Environment = Field(
        default=Environment.DEVELOPMENT,
        description="Active deployment environment.",
    )

    # --- Database ------------------------------------------------------------
    # Async SQLAlchemy URL. The default points at the Docker Compose service so
    # the stack works out of the box; override via DATABASE_URL when needed.
    database_url: str = Field(
        default="postgresql+asyncpg://postgres:postgres@db:5432/app",
        description="Async SQLAlchemy database URL (must use an async driver).",
    )
    db_echo: bool = Field(
        default=False,
        description="If true, SQLAlchemy logs every SQL statement it executes.",
    )

    @property
    def is_production(self) -> bool:
        """Convenience flag used to tighten behaviour outside development."""
        return self.environment is Environment.PRODUCTION


@lru_cache
def get_settings() -> Settings:
    """Return a cached :class:`Settings` instance.

    Caching guarantees the environment is parsed only once per process and lets
    other modules (and tests, via dependency overrides) share the same object.
    """
    return Settings()
