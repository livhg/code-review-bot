"""Tests for configuration settings."""

import pytest
from pydantic import ValidationError

from code_review_bot.config import GeminiConfig


def test_gemini_config_defaults():
    """Test GeminiConfig with default values."""
    config = GeminiConfig(api_key="test-key")
    assert config.api_key == "test-key"
    assert config.model == "gemini-1.5-pro"
    assert config.temperature == 0.7
    assert config.max_tokens == 2048
    assert config.timeout == 60
    assert config.max_retries == 5
    assert config.base_url == "https://generativelanguage.googleapis.com/v1beta"
    assert config.safety_threshold == "BLOCK_NONE"


def test_gemini_config_custom_values():
    """Test GeminiConfig with custom values."""
    config = GeminiConfig(
        api_key="custom-key",
        model="gemini-pro",
        temperature=0.5,
        max_tokens=1024,
        timeout=30,
        max_retries=3,
    )
    assert config.api_key == "custom-key"
    assert config.model == "gemini-pro"
    assert config.temperature == 0.5
    assert config.max_tokens == 1024
    assert config.timeout == 30
    assert config.max_retries == 3


def test_gemini_config_api_key_validation():
    """Test API key validation."""
    # Empty API key should fail
    with pytest.raises(ValidationError, match="API key cannot be empty"):
        GeminiConfig(api_key="")

    # Whitespace-only API key should fail
    with pytest.raises(ValidationError, match="API key cannot be empty"):
        GeminiConfig(api_key="   ")


def test_gemini_config_api_key_strip():
    """Test API key whitespace stripping."""
    config = GeminiConfig(api_key="  test-key  ")
    assert config.api_key == "test-key"


def test_gemini_config_invalid_model():
    """Test invalid model name validation."""
    with pytest.raises(ValidationError, match="Invalid model"):
        GeminiConfig(api_key="test-key", model="invalid-model")


def test_gemini_config_valid_models():
    """Test all valid model names."""
    valid_models = [
        "gemini-1.5-pro",
        "gemini-1.5-flash",
        "gemini-pro",
        "gemini-1.0-pro",
    ]
    for model in valid_models:
        config = GeminiConfig(api_key="test-key", model=model)
        assert config.model == model


def test_gemini_config_temperature_range():
    """Test temperature validation range."""
    # Valid temperatures
    GeminiConfig(api_key="test-key", temperature=0.0)
    GeminiConfig(api_key="test-key", temperature=1.0)
    GeminiConfig(api_key="test-key", temperature=2.0)

    # Invalid temperatures
    with pytest.raises(ValidationError):
        GeminiConfig(api_key="test-key", temperature=-0.1)

    with pytest.raises(ValidationError):
        GeminiConfig(api_key="test-key", temperature=2.1)


def test_gemini_config_max_tokens_positive():
    """Test max_tokens must be positive."""
    GeminiConfig(api_key="test-key", max_tokens=1)

    with pytest.raises(ValidationError):
        GeminiConfig(api_key="test-key", max_tokens=0)

    with pytest.raises(ValidationError):
        GeminiConfig(api_key="test-key", max_tokens=-1)


def test_gemini_config_timeout_positive():
    """Test timeout must be positive."""
    GeminiConfig(api_key="test-key", timeout=1)

    with pytest.raises(ValidationError):
        GeminiConfig(api_key="test-key", timeout=0)


def test_gemini_config_max_retries_range():
    """Test max_retries validation range."""
    GeminiConfig(api_key="test-key", max_retries=0)
    GeminiConfig(api_key="test-key", max_retries=5)
    GeminiConfig(api_key="test-key", max_retries=10)

    with pytest.raises(ValidationError):
        GeminiConfig(api_key="test-key", max_retries=-1)

    with pytest.raises(ValidationError):
        GeminiConfig(api_key="test-key", max_retries=11)


def test_gemini_config_safety_threshold():
    """Test safety threshold options."""
    valid_thresholds = [
        "BLOCK_NONE",
        "BLOCK_ONLY_HIGH",
        "BLOCK_MEDIUM_AND_ABOVE",
        "BLOCK_LOW_AND_ABOVE",
    ]
    for threshold in valid_thresholds:
        config = GeminiConfig(api_key="test-key", safety_threshold=threshold)
        assert config.safety_threshold == threshold
