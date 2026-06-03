import os
from functools import lru_cache
from typing import Literal

from pydantic_settings import BaseSettings

class Settings(BaseSettings):
    app_name: str = os.environ.get("APP_NAME")
    api_version: str = os.environ.get("API_VERSION")
    api_prefix: str = os.environ.get("API_PREFIX") or "/api/v1"
    environment: Literal["LOCAL", "STAGING", "PRODUCTION"] = (
            os.environ.get("ENVIRONMENT") or "LOCAL"
    )
    database_url: str = os.environ.get("DATABASE_URL")
    log_level: str = os.environ.get("LOG_LEVEL") or "debug"
    system_log_file: str | None = os.environ.get("SYSTEM_LOG_FILE")
    access_token_secret: str = os.environ.get("ACCESS_TOKEN_SECRET")
    access_token_expired_time: int = int(os.environ.get("ACCESS_TOKEN_EXPIRED_TIME") or 900)
    refresh_token_secret: str = os.environ.get("REFRESH_TOKEN_SECRET")
    refresh_token_expired_time: int = int(os.environ.get("REFRESH_TOKEN_EXPIRED_TIME") or 2592000)
    tz: str = os.environ.get("TZ") or "UTC"

    class Config:
        env_file = ".env"


@lru_cache
def get_settings() -> Settings:
    return Settings()
