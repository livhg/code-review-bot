"""Tests for token counter."""

import pytest
from code_review_bot.utils.token_counter import TokenCounter, LLMProvider


def test_token_counter_initialization():
    """Test creating a token counter."""
    counter = TokenCounter()
    assert counter is not None


def test_count_tokens_openai():
    """Test counting tokens for OpenAI."""
    counter = TokenCounter()
    text = "Hello, world! This is a test."

    count = counter.count_tokens(text, LLMProvider.OPENAI, "gpt-4")

    assert count > 0
    assert isinstance(count, int)


def test_count_tokens_anthropic():
    """Test counting tokens for Anthropic."""
    counter = TokenCounter()
    text = "Hello, world! This is a test."

    count = counter.count_tokens(text, LLMProvider.ANTHROPIC, "claude-3-sonnet")

    assert count > 0
    assert isinstance(count, int)


def test_get_context_window():
    """Test getting context window sizes."""
    counter = TokenCounter()

    assert counter.get_context_window("gpt-4") == 8192
    assert counter.get_context_window("gpt-4-turbo") == 128000
    assert counter.get_context_window("claude-3-opus") == 200000


def test_get_context_window_unknown_model():
    """Test fallback for unknown model."""
    counter = TokenCounter()

    # Should return default
    assert counter.get_context_window("unknown-model") == 8192


def test_check_token_limit():
    """Test checking token limits."""
    counter = TokenCounter()
    text = "Short text"

    within_limit, count, window = counter.check_token_limit(
        text, LLMProvider.OPENAI, "gpt-4"
    )

    assert within_limit is True
    assert count > 0
    assert window == 8192


def test_check_token_limit_exceeded():
    """Test token limit check with very long text."""
    counter = TokenCounter()
    # Create a very long text
    text = "word " * 10000

    within_limit, count, window = counter.check_token_limit(
        text, LLMProvider.OPENAI, "gpt-4", threshold=0.1  # Very low threshold
    )

    assert within_limit is False
    assert count > window * 0.1


def test_estimate_cost():
    """Test cost estimation."""
    counter = TokenCounter()
    text = "Hello, world!"

    cost = counter.estimate_cost(text, LLMProvider.OPENAI, "gpt-4", is_input=True)

    assert cost >= 0
    assert isinstance(cost, float)


def test_estimate_cost_output_vs_input():
    """Test that output tokens cost more than input."""
    counter = TokenCounter()
    text = "Hello, world!"

    input_cost = counter.estimate_cost(text, LLMProvider.OPENAI, "gpt-4", is_input=True)
    output_cost = counter.estimate_cost(text, LLMProvider.OPENAI, "gpt-4", is_input=False)

    assert output_cost > input_cost

