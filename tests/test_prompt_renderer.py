"""Tests for prompt renderer."""

import pytest
from code_review_bot.prompts.renderer import PromptRenderer, PromptRenderError
from code_review_bot.prompts.models import PromptVariable, PromptVariableType


def test_render_with_all_variables(sample_prompt_template):
    """Test rendering with all variables provided."""
    renderer = PromptRenderer(sample_prompt_template)

    system, user = renderer.render({
        "diff_content": "test diff",
        "context": "test context"
    })

    assert system == "You are a test code reviewer."
    assert "test diff" in user
    assert "test context" in user


def test_render_with_optional_variable_missing(sample_prompt_template):
    """Test rendering with optional variable not provided."""
    renderer = PromptRenderer(sample_prompt_template)

    system, user = renderer.render({"diff_content": "test diff"})

    assert "test diff" in user
    # Optional variable should use default (empty string)


def test_render_missing_required_variable(sample_prompt_template):
    """Test error when required variable is missing."""
    renderer = PromptRenderer(sample_prompt_template)

    with pytest.raises(PromptRenderError, match="Required variable"):
        renderer.render({"context": "only context"})


def test_render_wrong_variable_type(sample_prompt_template):
    """Test error when variable has wrong type."""
    renderer = PromptRenderer(sample_prompt_template)

    with pytest.raises(PromptRenderError, match="wrong type"):
        renderer.render({
            "diff_content": 123,  # Should be string
            "context": ""
        })


def test_render_with_list_variable(sample_prompt_template):
    """Test rendering with list variable."""
    from code_review_bot.prompts.models import PromptTemplate, PromptMetadata

    template = PromptTemplate(
        version="1.0",
        metadata=PromptMetadata(name="test", version="1.0.0"),
        system_prompt="Test",
        user_prompt_template="Files: {files}",
        variables={
            "files": PromptVariable(
                name="files",
                type=PromptVariableType.LIST,
                required=True,
                description="List of files"
            )
        }
    )

    renderer = PromptRenderer(template)
    system, user = renderer.render({"files": ["file1.py", "file2.py"]})

    assert "file1.py" in user
    assert "file2.py" in user


def test_preview(sample_prompt_template):
    """Test preview functionality."""
    renderer = PromptRenderer(sample_prompt_template)

    preview = renderer.preview({
        "diff_content": "test diff",
        "context": "test context"
    })

    assert "SYSTEM PROMPT" in preview
    assert "USER PROMPT" in preview
    assert "test diff" in preview


def test_get_required_variables(sample_prompt_template):
    """Test getting required variables."""
    renderer = PromptRenderer(sample_prompt_template)
    required = renderer.get_required_variables()

    assert "diff_content" in required
    assert "context" not in required


def test_get_optional_variables(sample_prompt_template):
    """Test getting optional variables."""
    renderer = PromptRenderer(sample_prompt_template)
    optional = renderer.get_optional_variables()

    assert "context" in optional
    assert "diff_content" not in optional
    assert optional["context"][1] == ""  # Default value

