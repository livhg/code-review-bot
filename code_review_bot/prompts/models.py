"""Data models for prompt templates."""

from typing import Any, Dict, List, Optional
from enum import Enum
from pydantic import BaseModel, Field, field_validator


class PromptVariableType(str, Enum):
    """Types for prompt variables."""

    STRING = "string"
    INTEGER = "integer"
    FLOAT = "float"
    BOOLEAN = "boolean"
    LIST = "list"
    DICT = "dict"


class PromptVariable(BaseModel):
    """Definition of a prompt template variable."""

    name: str = Field(..., description="Variable name")
    type: PromptVariableType = Field(
        default=PromptVariableType.STRING, description="Variable type"
    )
    required: bool = Field(default=True, description="Whether variable is required")
    default: Optional[Any] = Field(default=None, description="Default value if not provided")
    description: str = Field(default="", description="Variable description")

    @field_validator("default")
    @classmethod
    def validate_default(cls, v: Any, info: Any) -> Any:
        """Validate that default value matches the variable type."""
        if v is None:
            return v
        var_type = info.data.get("type", PromptVariableType.STRING)
        if var_type == PromptVariableType.STRING and not isinstance(v, str):
            raise ValueError("Default value must be a string")
        elif var_type == PromptVariableType.INTEGER and not isinstance(v, int):
            raise ValueError("Default value must be an integer")
        elif var_type == PromptVariableType.FLOAT and not isinstance(v, (int, float)):
            raise ValueError("Default value must be a float")
        elif var_type == PromptVariableType.BOOLEAN and not isinstance(v, bool):
            raise ValueError("Default value must be a boolean")
        elif var_type == PromptVariableType.LIST and not isinstance(v, list):
            raise ValueError("Default value must be a list")
        elif var_type == PromptVariableType.DICT and not isinstance(v, dict):
            raise ValueError("Default value must be a dict")
        return v


class PromptMetadata(BaseModel):
    """Metadata for a prompt template."""

    name: str = Field(..., description="Unique prompt name")
    version: str = Field(..., description="Semantic version (MAJOR.MINOR.PATCH)")
    description: str = Field(default="", description="Prompt description")
    language: Optional[str] = Field(default=None, description="Target programming language")
    framework: Optional[str] = Field(default=None, description="Target framework")
    review_type: Optional[str] = Field(default=None, description="Review focus type")
    author: str = Field(default="code-review-bot", description="Prompt author")
    tags: List[str] = Field(default_factory=list, description="Searchable tags")
    extends: Optional[str] = Field(
        default=None, description="Base prompt to extend (for composition)"
    )

    @field_validator("version")
    @classmethod
    def validate_version(cls, v: str) -> str:
        """Validate semantic version format."""
        parts = v.split(".")
        if len(parts) != 3:
            raise ValueError("Version must be in MAJOR.MINOR.PATCH format")
        for part in parts:
            if not part.isdigit():
                raise ValueError("Version parts must be integers")
        return v


class PromptSettings(BaseModel):
    """Settings for prompt behavior."""

    max_tokens: Optional[int] = Field(default=None, description="Maximum tokens for this prompt")
    temperature: float = Field(default=0.3, ge=0.0, le=2.0, description="LLM temperature")
    tone: str = Field(default="professional", description="Review tone")
    min_system_version: Optional[str] = Field(
        default=None, description="Minimum required system version"
    )


class PromptTemplate(BaseModel):
    """Complete prompt template definition."""

    version: str = Field(..., description="Template format version")
    metadata: PromptMetadata = Field(..., description="Prompt metadata")
    system_prompt: str = Field(..., description="System prompt defining reviewer role")
    user_prompt_template: str = Field(..., description="User prompt template with variables")
    variables: Dict[str, PromptVariable] = Field(
        default_factory=dict, description="Variable definitions"
    )
    settings: PromptSettings = Field(
        default_factory=PromptSettings, description="Prompt settings"
    )

    @field_validator("system_prompt", "user_prompt_template")
    @classmethod
    def validate_not_empty(cls, v: str) -> str:
        """Validate that prompts are not empty."""
        if not v or not v.strip():
            raise ValueError("Prompt cannot be empty")
        return v

    def get_variable_names(self) -> List[str]:
        """Extract variable names from user prompt template."""
        import re

        pattern = r"\{(\w+)\}"
        return list(set(re.findall(pattern, self.user_prompt_template)))

    def validate_variables(self) -> None:
        """Validate that all variables in template are defined."""
        template_vars = self.get_variable_names()
        defined_vars = set(self.variables.keys())

        undefined = set(template_vars) - defined_vars
        if undefined:
            raise ValueError(f"Undefined variables in template: {', '.join(undefined)}")

        unused = defined_vars - set(template_vars)
        if unused:
            # Warning only, not an error
            pass

