"""Application configuration settings."""
from pydantic_settings import BaseSettings
from typing import List


class Settings(BaseSettings):
    """Application settings."""

    APP_NAME: str = "FastAPI Application"
    APP_VERSION: str = "1.0.0"
    DEBUG: bool = True

    # CORS settings
    CORS_ORIGINS: List[str] = ["*"]
    CORS_ALLOW_CREDENTIALS: bool = True
    CORS_ALLOW_METHODS: List[str] = ["*"]
    CORS_ALLOW_HEADERS: List[str] = ["*"]

    # MongoDB settings
    MONGODB_URI: str = "mongodb://localhost:27017"
    MONGODB_DB: str = "app_db"
    MONGODB_COLLECTION: str = "items"

    # Server settings
    HOST: str = "0.0.0.0"
    PORT: int = 8000

    # Auth settings
    SECRET_KEY: str = "supersecretkey"

    class Config:
        env_file = ".env"
        case_sensitive = True


settings = Settings()