import os
from functools import lru_cache

from dotenv import load_dotenv
from pydantic import BaseModel, Field, ValidationError


load_dotenv()


class Settings(BaseModel):
    app_name: str = "Code Extraction API"
    app_version: str = "1.0.0"
    app_env: str = "development"
    log_level: str = "INFO"
    groq_api_key: str = Field(min_length=1)
    groq_model: str = "llama-3.3-70b-versatile"
    groq_timeout_seconds: float = 30.0
    groq_max_retries: int = 3


@lru_cache(maxsize=1)
def get_settings() -> Settings:
    try:
        return Settings(
            app_name=os.getenv("APP_NAME", "Code Extraction API"),
            app_version=os.getenv("APP_VERSION", "1.0.0"),
            app_env=os.getenv("APP_ENV", "development"),
            log_level=os.getenv("LOG_LEVEL", "INFO"),
            groq_api_key=os.getenv("GROQ_API_KEY", ""),
            groq_model=os.getenv("GROQ_MODEL", "llama-3.3-70b-versatile"),
            groq_timeout_seconds=float(os.getenv("GROQ_TIMEOUT_SECONDS", "30")),
            groq_max_retries=int(os.getenv("GROQ_MAX_RETRIES", "3")),
        )
    except (ValueError, ValidationError) as exc:
        raise RuntimeError(f"Invalid configuration: {exc}") from exc
