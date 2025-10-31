"""Application settings and configuration."""

from functools import lru_cache
from typing import Literal

from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """Application settings loaded from environment variables."""

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        case_sensitive=False,
        extra="ignore",
    )

    # LLM API Keys
    openai_api_key: str = Field(default="", description="OpenAI API key")
    anthropic_api_key: str = Field(default="", description="Anthropic API key")

    # LLM Configuration
    default_llm_provider: Literal["openai", "anthropic"] = Field(
        default="openai", description="Default LLM provider"
    )
    default_model: str = Field(
        default="gpt-4-turbo-preview", description="Default model to use"
    )
    max_tokens: int = Field(default=4096, description="Maximum tokens for LLM requests")
    temperature: float = Field(default=0.7, ge=0.0, le=1.0, description="LLM temperature")

    # Application Configuration
    log_level: Literal["DEBUG", "INFO", "WARNING", "ERROR", "CRITICAL"] = Field(
        default="INFO", description="Logging level"
    )

    def validate_api_keys(self) -> None:
        """Validate that required API keys are present."""
        if self.default_llm_provider == "openai" and not self.openai_api_key:
            raise ValueError("OPENAI_API_KEY is required when using OpenAI provider")
        if self.default_llm_provider == "anthropic" and not self.anthropic_api_key:
            raise ValueError("ANTHROPIC_API_KEY is required when using Anthropic provider")


@lru_cache
def get_settings() -> Settings:
    """Get cached application settings."""
    return Settings()

