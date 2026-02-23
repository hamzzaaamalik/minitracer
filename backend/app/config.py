"""Application configuration using Pydantic Settings"""

from typing import Literal
from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """Application settings loaded from environment variables"""

    # OpenAI Configuration
    openai_api_key: str = Field(default="")
    openai_model: str = Field(default="gpt-4-turbo-preview")
    openai_temperature: float = Field(default=0.1, ge=0.0, le=1.0)

    # Application Configuration
    environment: Literal["development", "production"] = Field(default="development")
    log_level: Literal["DEBUG", "INFO", "WARN", "ERROR"] = Field(default="INFO")

    # Storage Paths
    artifact_store_path: str = Field(default="./data/artifacts")
    db_path: str = Field(default="./data/investigations.db")
    mock_data_path: str = Field(default="../mock_data")

    # Investigation Defaults
    default_top_k_hypotheses: int = Field(default=3, ge=1, le=10)
    default_max_steps: int = Field(default=100, ge=10, le=500)
    default_mode: Literal["fast", "thorough"] = Field(default="thorough")
    default_timeout_seconds: int = Field(default=300, ge=30, le=600)

    # API Configuration
    api_host: str = Field(default="0.0.0.0")
    api_port: int = Field(default=8000)
    cors_origins: list[str] = Field(default=["http://localhost:3000"])

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        case_sensitive=False,
        extra="ignore"
    )


# Global settings instance
settings = Settings()
