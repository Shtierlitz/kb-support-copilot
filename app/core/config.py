from functools import lru_cache

from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    app_name: str = 'KB Support Copilot'
    debug: bool = True
    openai_api_key: str | None = None
    database_url: str = Field(default='postgresql://postgres:postgres@localhost:5432/kb_support_copilot')
    redis_url: str = 'redis://localhost:6379/0'
    qdrant_url: str = 'http://localhost:6333'

    model_config = SettingsConfigDict(
        env_file='.env',
        env_file_encoding='utf-8',
        extra='ignore',
    )


@lru_cache(maxsize=1)
def get_settings() -> Settings:
    return Settings()
