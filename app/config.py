"""
Application configuration.
Load environment variables and provide settings.
"""
from pydantic_settings import BaseSettings
from functools import lru_cache


class Settings(BaseSettings):
    """Application settings loaded from environment variables."""

    # OpenAI Configuration
    openai_api_key: str = ""
    openai_model: str = "gpt-4-turbo-preview"

    # File Upload Limits
    max_file_size: int = 2 * 1024 * 1024  # 2MB
    allowed_extensions: set = {"pdf"}

    # Server Configuration
    app_name: str = "Brutally Honest AI Resume Analyzer"
    debug: bool = False

    class Config:
        env_file = ".env"
        case_sensitive = False


@lru_cache()
def get_settings() -> Settings:
    """Get cached settings instance."""
    return Settings()
