"""Tests for LLM exceptions."""

import pytest

from code_review_bot.llm.exceptions import (
    LLMAPIError,
    LLMAuthenticationError,
    LLMConnectionError,
    LLMError,
    LLMInvalidRequestError,
    LLMRateLimitError,
    LLMTimeoutError,
)


def test_llm_error_base():
    """Test base LLMError exception."""
    error = LLMError("Test error")
    assert str(error) == "Test error"
    assert isinstance(error, Exception)


def test_llm_api_error():
    """Test LLMAPIError with status code and response body."""
    error = LLMAPIError("API failed", status_code=500, response_body='{"error": "internal"}')
    assert str(error) == "API failed"
    assert error.status_code == 500
    assert error.response_body == '{"error": "internal"}'


def test_llm_rate_limit_error():
    """Test LLMRateLimitError with retry-after."""
    error = LLMRateLimitError("Rate limited", retry_after=60)
    assert str(error) == "Rate limited"
    assert error.status_code == 429
    assert error.retry_after == 60


def test_llm_rate_limit_error_defaults():
    """Test LLMRateLimitError with default values."""
    error = LLMRateLimitError()
    assert str(error) == "Rate limit exceeded"
    assert error.status_code == 429
    assert error.retry_after is None


def test_llm_authentication_error():
    """Test LLMAuthenticationError."""
    error = LLMAuthenticationError("Invalid API key", status_code=401)
    assert str(error) == "Invalid API key"
    assert error.status_code == 401


def test_llm_authentication_error_defaults():
    """Test LLMAuthenticationError with defaults."""
    error = LLMAuthenticationError()
    assert str(error) == "Authentication failed"
    assert error.status_code == 401


def test_llm_invalid_request_error():
    """Test LLMInvalidRequestError."""
    error = LLMInvalidRequestError("Bad request", response_body='{"error": "invalid"}')
    assert str(error) == "Bad request"
    assert error.status_code == 400
    assert error.response_body == '{"error": "invalid"}'


def test_llm_connection_error():
    """Test LLMConnectionError with original error."""
    original = ConnectionError("Network down")
    error = LLMConnectionError("Failed to connect", original_error=original)
    assert str(error) == "Failed to connect"
    assert error.original_error is original


def test_llm_timeout_error():
    """Test LLMTimeoutError with timeout duration."""
    error = LLMTimeoutError("Request timed out", timeout_seconds=60)
    assert str(error) == "Request timed out"
    assert error.timeout_seconds == 60


def test_exception_inheritance():
    """Test exception inheritance hierarchy."""
    # All LLM exceptions inherit from LLMError
    assert issubclass(LLMAPIError, LLMError)
    assert issubclass(LLMConnectionError, LLMError)
    assert issubclass(LLMTimeoutError, LLMError)

    # API-specific exceptions inherit from LLMAPIError
    assert issubclass(LLMRateLimitError, LLMAPIError)
    assert issubclass(LLMAuthenticationError, LLMAPIError)
    assert issubclass(LLMInvalidRequestError, LLMAPIError)

    # All inherit from base Exception
    assert issubclass(LLMError, Exception)

