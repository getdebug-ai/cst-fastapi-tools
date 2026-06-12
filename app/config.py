"""Application configuration.

Settings are loaded from the environment via pydantic-settings. The LLM
provider keys live here and are read by the service layer.
"""
from __future__ import annotations

from functools import lru_cache

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

    openai_api_key: str = ""
    anthropic_api_key: str = ""
    database_url: str = "sqlite:///./app.db"

    default_model: str = "gpt-4o-mini"
    request_timeout_seconds: float = 30.0

    # Bounds the streaming generators. Used by the *safe* variants.
    stream_idle_timeout_seconds: float = 60.0


@lru_cache
def get_settings() -> Settings:
    return Settings()


settings = get_settings()
