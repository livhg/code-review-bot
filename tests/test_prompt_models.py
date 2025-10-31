"""Tests for prompt data models."""

import pytest
from pydantic import ValidationError

from code_review_bot.prompts.models import (
    PromptTemplate,
    PromptMetadata,
    PromptVariable,
    PromptVariableType,
    PromptSettings,
)


def test_prompt_variable_creation():
    """Test creating a prompt variable."""
    var = PromptVariable(
        name="test_var",
        type=PromptVariableType.STRING,
        required=True,
        description="Test variable",
    )
    assert var.name == "test_var"
    assert var.type == PromptVariableType.STRING
    assert var.required is True


def test_prompt_variable_default_validation():
    """Test that default values are validated against type."""
    # Valid default
    var = PromptVariable(
        name="test",
        type=PromptVariableType.INTEGER,
        required=False,
        default=42,
    )
    assert var.default == 42

    # Invalid default type
    with pytest.raises(ValidationError):
        PromptVariable(
            name="test",
            type=PromptVariableType.INTEGER,
            required=False,
            default="not an integer",
        )


def test_prompt_metadata_version_validation():
    """Test semantic version validation."""
    # Valid version
    metadata = PromptMetadata(name="test", version="1.2.3")
    assert metadata.version == "1.2.3"

    # Invalid version formats
    with pytest.raises(ValidationError):
        PromptMetadata(name="test", version="1.2")  # Missing patch

    with pytest.raises(ValidationError):
        PromptMetadata(name="test", version="v1.2.3")  # Has prefix

    with pytest.raises(ValidationError):
        PromptMetadata(name="test", version="1.2.3-beta")  # Has suffix


def test_prompt_template_creation(sample_prompt_template):
    """Test creating a complete prompt template."""
    assert sample_prompt_template.metadata.name == "test-prompt"
    assert sample_prompt_template.metadata.version == "1.0.0"
    assert len(sample_prompt_template.variables) == 2


def test_prompt_template_get_variable_names(sample_prompt_template):
    """Test extracting variable names from template."""
    var_names = sample_prompt_template.get_variable_names()
    assert set(var_names) == {"diff_content", "context"}


def test_prompt_template_validate_variables():
    """Test variable validation."""
    # Valid template
    template = PromptTemplate(
        version="1.0",
        metadata=PromptMetadata(name="test", version="1.0.0"),
        system_prompt="Test",
        user_prompt_template="Review {code}",
        variables={
            "code": PromptVariable(name="code", required=True, description="Code to review")
        },
    )
    template.validate_variables()  # Should not raise

    # Template with undefined variable
    template_bad = PromptTemplate(
        version="1.0",
        metadata=PromptMetadata(name="test", version="1.0.0"),
        system_prompt="Test",
        user_prompt_template="Review {code} with {context}",
        variables={
            "code": PromptVariable(name="code", required=True, description="Code to review")
        },
    )
    with pytest.raises(ValueError, match="Undefined variables"):
        template_bad.validate_variables()


def test_prompt_settings_defaults():
    """Test prompt settings with defaults."""
    settings = PromptSettings()
    assert settings.temperature == 0.3
    assert settings.tone == "professional"
    assert settings.max_tokens is None


def test_prompt_template_empty_prompts():
    """Test that empty prompts are rejected."""
    with pytest.raises(ValidationError):
        PromptTemplate(
            version="1.0",
            metadata=PromptMetadata(name="test", version="1.0.0"),
            system_prompt="",  # Empty
            user_prompt_template="Test",
        )

    with pytest.raises(ValidationError):
        PromptTemplate(
            version="1.0",
            metadata=PromptMetadata(name="test", version="1.0.0"),
            system_prompt="Test",
            user_prompt_template="   ",  # Whitespace only
        )

