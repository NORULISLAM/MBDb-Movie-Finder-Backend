import os
from pathlib import Path
from typing import Optional

from pydantic import AliasChoices, Field
from pydantic_settings import BaseSettings, SettingsConfigDict


_ENVIRONMENT = os.getenv("APP_ENV", "").lower()
_ENV_FILE_OVERRIDE = os.getenv("APP_ENV_FILE") or os.getenv("ENV_FILE")
_DEFAULT_ENV_FILES = [".env"]

if not _ENV_FILE_OVERRIDE and _ENVIRONMENT != "test" and Path("env.local").exists():
    _DEFAULT_ENV_FILES.append("env.local")


class Settings(BaseSettings):
    DATABASE_URL: str = Field(default="sqlite:///./app.db")
    JWT_SECRET: str = Field(default="change-me-to-a-secure-random-string")
    JWT_ALGORITHM: str = Field(
        default="HS256",
        validation_alias=AliasChoices("JWT_ALGORITHM", "JWT_ALG"),
    )
    JWT_EXPIRE_MINUTES: int = Field(
        default=60,
        validation_alias=AliasChoices("JWT_EXPIRE_MINUTES", "JWT_EXPIRES_MIN"),
    )
    TMDB_BASE_URL: str = Field(default="https://api.themoviedb.org/3")
    TMDB_API_KEY: Optional[str] = None
    TMDB_READ_TOKEN: Optional[str] = Field(
        default=None,
        validation_alias=AliasChoices("TMDB_READ_TOKEN", "TMDB_BEARER_TOKEN"),
    )

    model_config = SettingsConfigDict(
        env_file=(_ENV_FILE_OVERRIDE,) if _ENV_FILE_OVERRIDE else tuple(_DEFAULT_ENV_FILES),
        env_file_encoding="utf-8",
        extra="ignore",
    )


settings = Settings()
