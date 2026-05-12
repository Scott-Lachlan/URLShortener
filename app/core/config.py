from typing import List

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        case_sensitive=True,
    )

    # Database
    DATABASE_URL: str = "sqlite:///./urlshortener.db"

    # Auth
    AUTH_TOKEN: str = "change-me-in-production"

    # Rate limiting
    RATE_LIMIT_REQUESTS: int = 10
    RATE_LIMIT_WINDOW_SECONDS: int = 3600  # 1 hour

    # App
    BASE_URL: str = "http://localhost:8000"
    SHORT_ID_LENGTH: int = 6
    CORS_ORIGINS: List[str] = ["*"]

    # Alias validation
    ALIAS_MAX_LENGTH: int = 32
    ALIAS_MIN_LENGTH: int = 3


settings = Settings()
