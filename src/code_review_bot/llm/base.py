"""Abstract base class for LLM providers."""

from abc import ABC, abstractmethod
from collections.abc import AsyncIterator
from dataclasses import dataclass
from typing import Any


@dataclass
class LLMResponse:
    """Response from an LLM generation request.

    Attributes:
        text: The generated text content
        model: The model that generated the response
        prompt_tokens: Number of tokens in the prompt
        completion_tokens: Number of tokens in the completion
        total_tokens: Total number of tokens (prompt + completion)
        finish_reason: Reason why generation stopped (e.g., "stop", "length", "error")
        raw_response: Raw response data from the API (optional, for debugging)
    """

    text: str
    model: str
    prompt_tokens: int
    completion_tokens: int
    total_tokens: int
    finish_reason: str
    raw_response: dict[str, Any] | None = None


class LLMProvider(ABC):
    """Abstract base class for LLM providers.

    All LLM provider implementations must inherit from this class and implement
    the required methods. This ensures a consistent interface across different
    LLM providers (Gemini, OpenAI, Anthropic, etc.).
    """

    @abstractmethod
    async def generate(
        self,
        prompt: str,
        *,
        temperature: float | None = None,
        max_tokens: int | None = None,
        **kwargs: Any,
    ) -> LLMResponse:
        """Generate a complete response from the LLM.

        Args:
            prompt: The input prompt text
            temperature: Sampling temperature (0.0 to 1.0+). Higher values make output
                more random, lower values make it more deterministic.
            max_tokens: Maximum number of tokens to generate
            **kwargs: Additional provider-specific parameters

        Returns:
            LLMResponse containing the generated text and metadata

        Raises:
            LLMError: Base exception for all LLM-related errors
            LLMAPIError: When the API returns an error
            LLMRateLimitError: When rate limit is exceeded
            LLMAuthenticationError: When authentication fails
            LLMInvalidRequestError: When the request is invalid
            LLMConnectionError: When a network error occurs
            LLMTimeoutError: When the request times out
        """
        pass

    @abstractmethod
    async def generate_stream(
        self,
        prompt: str,
        *,
        temperature: float | None = None,
        max_tokens: int | None = None,
        **kwargs: Any,
    ) -> AsyncIterator[str]:
        """Generate a streaming response from the LLM.

        Yields response tokens as they are generated, allowing for real-time display
        of the response to the user.

        Args:
            prompt: The input prompt text
            temperature: Sampling temperature (0.0 to 1.0+)
            max_tokens: Maximum number of tokens to generate
            **kwargs: Additional provider-specific parameters

        Yields:
            String chunks of the generated response

        Raises:
            LLMError: Base exception for all LLM-related errors
            LLMAPIError: When the API returns an error
            LLMRateLimitError: When rate limit is exceeded
            LLMAuthenticationError: When authentication fails
            LLMInvalidRequestError: When the request is invalid
            LLMConnectionError: When a network error occurs
            LLMTimeoutError: When the request times out
        """
        pass

    @abstractmethod
    async def count_tokens(self, text: str) -> int:
        """Count the number of tokens in the given text.

        This should use the provider's official token counting method for accuracy.

        Args:
            text: The text to count tokens for

        Returns:
            Number of tokens in the text

        Raises:
            LLMError: If token counting fails
        """
        pass

    @abstractmethod
    def get_max_tokens(self) -> int:
        """Get the maximum context window size for the current model.

        Returns:
            Maximum number of tokens the model can handle (prompt + completion)
        """
        pass

    async def __aenter__(self) -> "LLMProvider":
        """Async context manager entry."""
        return self

    async def __aexit__(self, exc_type: Any, exc_val: Any, exc_tb: Any) -> None:
        """Async context manager exit."""
        await self.close()

    async def close(self) -> None:
        """Close the provider and release resources.

        Subclasses should override this if they need to clean up resources
        (e.g., close HTTP clients, database connections, etc.).
        """
        pass

