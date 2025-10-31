"""Tests for prompt template loader."""

import pytest
from pathlib import Path
import yaml

from code_review_bot.prompts.loader import PromptLoader, PromptLoadError
from code_review_bot.prompts.models import PromptTemplate


def test_load_template_from_file(temp_prompts_dir):
    """Test loading a template from a specific file."""
    # Create a test template file
    template_data = {
        "version": "1.0",
        "metadata": {
            "name": "test-prompt",
            "version": "1.0.0",
            "description": "Test template",
        },
        "system_prompt": "You are a test reviewer.",
        "user_prompt_template": "Review: {code}",
        "variables": {
            "code": {
                "type": "string",
                "required": True,
                "description": "Code to review",
            }
        },
    }

    template_file = temp_prompts_dir / "test-prompt.yaml"
    with open(template_file, "w") as f:
        yaml.dump(template_data, f)

    # Load the template
    loader = PromptLoader(search_paths=[temp_prompts_dir])
    template = loader.load_from_file(template_file)

    assert isinstance(template, PromptTemplate)
    assert template.metadata.name == "test-prompt"
    assert template.metadata.version == "1.0.0"
    assert "code" in template.variables


def test_load_template_by_name(temp_prompts_dir):
    """Test loading a template by name."""
    # Create template file
    template_data = {
        "version": "1.0",
        "metadata": {
            "name": "my-prompt",
            "version": "2.0.0",
            "description": "My template",
        },
        "system_prompt": "Test",
        "user_prompt_template": "Test {var}",
        "variables": {"var": {"required": True}},
    }

    template_file = temp_prompts_dir / "my-prompt.yaml"
    with open(template_file, "w") as f:
        yaml.dump(template_data, f)

    # Load by name
    loader = PromptLoader(search_paths=[temp_prompts_dir])
    template = loader.load_template("my-prompt")

    assert template.metadata.name == "my-prompt"


def test_load_template_with_version(temp_prompts_dir):
    """Test loading a specific version of a template."""
    # Create versioned template file
    template_data = {
        "version": "1.0",
        "metadata": {
            "name": "versioned-prompt",
            "version": "1.2.3",
            "description": "Versioned template",
        },
        "system_prompt": "Test",
        "user_prompt_template": "Test",
    }

    template_file = temp_prompts_dir / "versioned-prompt@1.2.3.yaml"
    with open(template_file, "w") as f:
        yaml.dump(template_data, f)

    # Load specific version
    loader = PromptLoader(search_paths=[temp_prompts_dir])
    template = loader.load_template("versioned-prompt", version="1.2.3")

    assert template.metadata.version == "1.2.3"


def test_load_template_not_found():
    """Test error when template not found."""
    loader = PromptLoader(search_paths=[])

    with pytest.raises(PromptLoadError, match="not found"):
        loader.load_template("nonexistent-prompt")


def test_load_invalid_yaml(temp_prompts_dir):
    """Test error on invalid YAML."""
    template_file = temp_prompts_dir / "invalid.yaml"
    with open(template_file, "w") as f:
        f.write("invalid: yaml: content: [")

    loader = PromptLoader(search_paths=[temp_prompts_dir])

    with pytest.raises(PromptLoadError, match="Invalid YAML"):
        loader.load_from_file(template_file)


def test_load_invalid_template_format(temp_prompts_dir):
    """Test error on invalid template format."""
    template_data = {
        "version": "1.0",
        "metadata": {
            "name": "bad-template",
            "version": "invalid-version",  # Invalid version format
        },
        "system_prompt": "Test",
        "user_prompt_template": "Test",
    }

    template_file = temp_prompts_dir / "bad-template.yaml"
    with open(template_file, "w") as f:
        yaml.dump(template_data, f)

    loader = PromptLoader(search_paths=[temp_prompts_dir])

    with pytest.raises(PromptLoadError, match="Invalid template format"):
        loader.load_from_file(template_file)


def test_list_templates(temp_prompts_dir):
    """Test listing available templates."""
    # Create multiple templates
    for i in range(3):
        template_data = {
            "version": "1.0",
            "metadata": {
                "name": f"prompt-{i}",
                "version": f"1.{i}.0",
                "description": f"Prompt {i}",
            },
            "system_prompt": "Test",
            "user_prompt_template": "Test",
        }
        template_file = temp_prompts_dir / f"prompt-{i}.yaml"
        with open(template_file, "w") as f:
            yaml.dump(template_data, f)

    # List templates
    loader = PromptLoader(search_paths=[temp_prompts_dir])
    templates = loader.list_templates()

    assert len(templates) == 3
    assert all("name" in t for t in templates)
    assert all("version" in t for t in templates)


def test_template_caching(temp_prompts_dir):
    """Test that templates are cached."""
    template_data = {
        "version": "1.0",
        "metadata": {"name": "cached", "version": "1.0.0"},
        "system_prompt": "Test",
        "user_prompt_template": "Test",
    }

    template_file = temp_prompts_dir / "cached.yaml"
    with open(template_file, "w") as f:
        yaml.dump(template_data, f)

    loader = PromptLoader(search_paths=[temp_prompts_dir])

    # Load twice
    template1 = loader.load_template("cached")
    template2 = loader.load_template("cached")

    # Should be the same object (cached)
    assert template1 is template2


def test_clear_cache(temp_prompts_dir):
    """Test clearing the template cache."""
    template_data = {
        "version": "1.0",
        "metadata": {"name": "cached", "version": "1.0.0"},
        "system_prompt": "Test",
        "user_prompt_template": "Test",
    }

    template_file = temp_prompts_dir / "cached.yaml"
    with open(template_file, "w") as f:
        yaml.dump(template_data, f)

    loader = PromptLoader(search_paths=[temp_prompts_dir])

    # Load, clear cache, load again
    template1 = loader.load_template("cached")
    loader.clear_cache()
    template2 = loader.load_template("cached")

    # Should be different objects after cache clear
    assert template1 is not template2

