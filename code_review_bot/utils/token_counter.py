"""Token counting utilities for different LLM providers."""

from typing import Optional
from enum import Enum


class LLMProvider(str, Enum):
    """Supported LLM providers."""

    OPENAI = "openai"
    ANTHROPIC = "anthropic"


class TokenCounter:
    """Counts tokens for different LLM providers."""

    # Context window sizes for different models
    CONTEXT_WINDOWS = {
        "gpt-4": 8192,
        "gpt-4-32k": 32768,
        "gpt-4-turbo": 128000,
        "gpt-4-turbo-preview": 128000,
        "gpt-3.5-turbo": 16385,
        "gpt-3.5-turbo-16k": 16385,
        "claude-3-opus": 200000,
        "claude-3-sonnet": 200000,
        "claude-3-5-sonnet": 200000,
        "claude-3-haiku": 200000,
    }

    def __init__(self) -> None:
        """Initialize token counter."""
        self._tiktoken_cache: dict[str, Any] = {}

    def count_tokens(self, text: str, provider: LLMProvider, model: str) -> int:
        """Count tokens in text for a specific provider and model.

        Args:
            text: Text to count tokens for
            provider: LLM provider
            model: Model name

        Returns:
            Number of tokens
        """
        if provider == LLMProvider.OPENAI:
            return self._count_openai_tokens(text, model)
        elif provider == LLMProvider.ANTHROPIC:
            return self._count_anthropic_tokens(text, model)
        else:
            # Fallback: rough estimation (1 token ≈ 4 characters)
            return len(text) // 4

    def _count_openai_tokens(self, text: str, model: str) -> int:
        """Count tokens using OpenAI's tiktoken."""
        try:
            import tiktoken

            # Get or create encoding for model
            if model not in self._tiktoken_cache:
                try:
                    encoding = tiktoken.encoding_for_model(model)
                except KeyError:
                    # Fallback to cl100k_base for unknown models
                    encoding = tiktoken.get_encoding("cl100k_base")
                self._tiktoken_cache[model] = encoding
            else:
                encoding = self._tiktoken_cache[model]

            return len(encoding.encode(text))

        except ImportError:
            # Fallback if tiktoken not installed
            return len(text) // 4

    def _count_anthropic_tokens(self, text: str, model: str) -> int:
        """Count tokens using Anthropic's method."""
        try:
            import anthropic

            client = anthropic.Anthropic()
            # Anthropic's count_tokens method
            return client.count_tokens(text)

        except (ImportError, Exception):
            # Fallback: Anthropic uses similar tokenization to OpenAI
            # Rough estimation: 1 token ≈ 4 characters
            return len(text) // 4

    def get_context_window(self, model: str) -> int:
        """Get context window size for a model.

        Args:
            model: Model name

        Returns:
            Context window size in tokens
        """
        # Try exact match first
        if model in self.CONTEXT_WINDOWS:
            return self.CONTEXT_WINDOWS[model]

        # Try partial match (e.g., "gpt-4-0125-preview" matches "gpt-4-turbo")
        for known_model, window_size in self.CONTEXT_WINDOWS.items():
            if known_model in model or model.startswith(known_model):
                return window_size

        # Default fallback
        return 8192

    def check_token_limit(
        self, text: str, provider: LLMProvider, model: str, threshold: float = 0.8
    ) -> tuple[bool, int, int]:
        """Check if text is within token limits.

        Args:
            text: Text to check
            provider: LLM provider
            model: Model name
            threshold: Warning threshold (0.0-1.0). Default 0.8 (80%)

        Returns:
            Tuple of (within_limit, token_count, context_window)
        """
        token_count = self.count_tokens(text, provider, model)
        context_window = self.get_context_window(model)
        limit = int(context_window * threshold)

        return token_count <= limit, token_count, context_window

    def estimate_cost(
        self, text: str, provider: LLMProvider, model: str, is_input: bool = True
    ) -> float:
        """Estimate cost for processing text.

        Args:
            text: Text to estimate cost for
            provider: LLM provider
            model: Model name
            is_input: Whether this is input tokens (vs output tokens)

        Returns:
            Estimated cost in USD
        """
        token_count = self.count_tokens(text, provider, model)

        # Pricing per 1M tokens (as of 2024)
        # These are approximate and should be updated
        pricing = {
            "gpt-4": {"input": 30.0, "output": 60.0},
            "gpt-4-turbo": {"input": 10.0, "output": 30.0},
            "gpt-3.5-turbo": {"input": 0.5, "output": 1.5},
            "claude-3-opus": {"input": 15.0, "output": 75.0},
            "claude-3-sonnet": {"input": 3.0, "output": 15.0},
            "claude-3-5-sonnet": {"input": 3.0, "output": 15.0},
            "claude-3-haiku": {"input": 0.25, "output": 1.25},
        }

        # Find pricing for model
        price_per_million = 1.0  # Default
        for known_model, prices in pricing.items():
            if known_model in model or model.startswith(known_model):
                price_per_million = prices["input"] if is_input else prices["output"]
                break

        return (token_count / 1_000_000) * price_per_million


# Type hint fix
from typing import Any

