"""Configurações da aplicação lidas do ambiente (.env)."""
from functools import lru_cache

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8", extra="ignore")

    app_name: str = "SprintFlow API"
    database_url: str = "postgresql+psycopg://sprintflow:sprintflow@localhost:5433/sprintflow"
    jwt_secret: str = "troque-esta-chave-no-arquivo-env-minimo-32-chars"
    jwt_algorithm: str = "HS256"
    jwt_expires_minutes: int = 60


@lru_cache
def get_settings() -> Settings:
    return Settings()
