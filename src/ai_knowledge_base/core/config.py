"""Typed application settings loaded from environment variables."""

from functools import lru_cache
from typing import Literal

from pydantic import AnyHttpUrl, Field, field_validator
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """Runtime configuration for the API process."""

    app_name: str = "AI Knowledge Base"
    environment: Literal["development", "test", "production"] = "development"
    api_v1_prefix: str = "/api/v1"
    debug: bool = False
    cors_origins: list[AnyHttpUrl] = Field(default_factory=list)

    model_config = SettingsConfigDict(
        env_file=".env",
        env_prefix="AKB_",
        extra="ignore",
        case_sensitive=False,
    )

    @field_validator("api_v1_prefix")
    @classmethod
    def validate_api_prefix(cls, value: str) -> str:
        """Require an absolute API path without a trailing slash."""
        normalized = value.strip()
        if not normalized.startswith("/") or normalized.endswith("/"):
            raise ValueError("API prefix must start with '/' and must not end with '/'")
        return normalized


@lru_cache
def get_settings() -> Settings:
    """Return cached process settings."""
    return Settings()
