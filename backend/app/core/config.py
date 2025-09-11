from functools import lru_cache
from typing import List, Optional

from pydantic_settings import BaseSettings, SettingsConfigDict
from pydantic import Field

class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8", case_sensitive=False)

    # App
    APP_NAME: str = Field(default="vidushi-backend")
    APP_ENV: str = Field(default="dev")
    LOG_LEVEL: str = Field(default="INFO")

    # Security
    JWT_SECRET: str = Field(default="change_this_in_.env")
    ACCESS_TOKEN_EXPIRE_MINUTES: int = Field(default=15)
    REFRESH_TOKEN_EXPIRE_MINUTES: int = Field(default=43200)

    # Database
    DATABASE_URL: str = Field(default="sqlite+aiosqlite:///./dev.db")
    DB_POOL_SIZE: int = Field(default=5)
    DB_MAX_OVERFLOW: int = Field(default=10)

    # CORS
    CORS_ORIGINS: List[str] = Field(default_factory=lambda: ["http://localhost", "http://127.0.0.1"])

    # Translation Model Settings
    TRANSLATION_MODEL: str = Field(default="Helsinki-NLP/opus-mt-sa-en", description="Translation model to use")
    MODEL_CACHE_DIR: Optional[str] = Field(default="./models", description="Directory to cache models")
    MODEL_MAX_LENGTH: int = Field(default=512, description="Maximum input length for translation")
    MODEL_NUM_BEAMS: int = Field(default=4, description="Number of beams for beam search")
    MODEL_DEVICE: str = Field(default="cpu", description="Device for model inference (cpu/cuda)")
    ENABLE_MODEL_CACHING: bool = Field(default=True, description="Enable model caching")
    MODEL_TIMEOUT: int = Field(default=30, description="Model inference timeout in seconds")

@lru_cache
def get_settings() -> Settings:
    return Settings()

settings = get_settings()
