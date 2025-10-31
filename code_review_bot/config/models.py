"""Configuration data models."""

from typing import List, Optional
from pathlib import Path
from pydantic import BaseModel, Field
from pydantic_settings import BaseSettings, SettingsConfigDict


class LLMConfig(BaseModel):
    """LLM provider configuration."""

    provider: str = Field(default="openai", description="LLM provider (openai, anthropic)")
    model: str = Field(default="gpt-4-turbo-preview", description="Model name")
    api_key: Optional[str] = Field(default=None, description="API key (or use env var)")
    base_url: Optional[str] = Field(default=None, description="Custom API base URL")
    timeout: int = Field(default=60, description="Request timeout in seconds")
    max_retries: int = Field(default=3, description="Maximum retry attempts")


class PromptConfig(BaseModel):
    """Prompt configuration."""

    default_prompt: Optional[str] = Field(
        default="base-code-review", description="Default prompt template name"
    )
    language: Optional[str] = Field(default=None, description="Default language")
    framework: Optional[str] = Field(default=None, description="Default framework")
    review_types: List[str] = Field(default_factory=list, description="Review types to apply")
    custom_prompts_dir: Optional[Path] = Field(
        default=None, description="Custom prompts directory"
    )
    auto_detect_language: bool = Field(
        default=True, description="Auto-detect language from diff"
    )


class Config(BaseSettings):
    """Main configuration for code review bot."""

    model_config = SettingsConfigDict(
        env_prefix="CODE_REVIEW_",
        env_nested_delimiter="__",
        case_sensitive=False,
    )

    llm: LLMConfig = Field(default_factory=LLMConfig, description="LLM configuration")
    prompt: PromptConfig = Field(default_factory=PromptConfig, description="Prompt configuration")

    # Output settings
    output_format: str = Field(default="markdown", description="Output format (markdown, json)")
    verbose: bool = Field(default=False, description="Verbose output")
    show_token_count: bool = Field(default=False, description="Show token usage")
    show_cost_estimate: bool = Field(default=False, description="Show cost estimate")

    # Review settings
    min_severity: str = Field(default="info", description="Minimum severity to report")
    max_issues: Optional[int] = Field(default=None, description="Maximum issues to report")

