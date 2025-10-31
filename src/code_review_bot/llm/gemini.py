"""Gemini LLM provider implementation."""

import asyncio
import json
import random
from collections.abc import AsyncIterator
from typing import Any

import httpx

from code_review_bot.config import GeminiConfig
from code_review_bot.llm.base import LLMProvider, LLMResponse
from code_review_bot.llm.exceptions import (
    LLMAPIError,
    LLMAuthenticationError,
    LLMConnectionError,
    LLMInvalidRequestError,
    LLMRateLimitError,
    LLMTimeoutError,
)


class GeminiProvider(LLMProvider):
    """Google Gemini LLM provider implementation.

    This provider integrates with Google's Gemini API to generate code reviews.
    It supports both streaming and non-streaming responses, automatic retry logic,
    and comprehensive error handling.

    Example:
        >>> config = GeminiConfig(api_key="your-key")
        >>> provider = GeminiProvider(config)
        >>> response = await provider.generate("Review this code: ...")
        >>> print(response.text)
    """

    # Model context window sizes (in tokens)
    MODEL_MAX_TOKENS = {
        "gemini-1.5-pro": 1048576,  # 1M tokens
        "gemini-1.5-flash": 1048576,  # 1M tokens
        "gemini-pro": 32768,  # 32K tokens
        "gemini-1.0-pro": 32768,  # 32K tokens
    }

    def __init__(self, config: GeminiConfig | None = None):
        """Initialize Gemini provider.

        Args:
            config: Gemini configuration. If None, loads from environment variables.
        """
        self.config = config or GeminiConfig()
        self._client: httpx.AsyncClient | None = None

    @property
    def client(self) -> httpx.AsyncClient:
        """Get or create HTTP client."""
        if self._client is None:
            self._client = httpx.AsyncClient(
                timeout=httpx.Timeout(self.config.timeout),
                limits=httpx.Limits(max_keepalive_connections=5, max_connections=10),
            )
        return self._client

    async def generate(
        self,
        prompt: str,
        *,
        temperature: float | None = None,
        max_tokens: int | None = None,
        **kwargs: Any,
    ) -> LLMResponse:
        """Generate a complete response from Gemini.

        Args:
            prompt: The input prompt text
            temperature: Sampling temperature (overrides config)
            max_tokens: Maximum tokens to generate (overrides config)
            **kwargs: Additional Gemini-specific parameters

        Returns:
            LLMResponse containing the generated text and metadata

        Raises:
            LLMAuthenticationError: If API key is invalid
            LLMRateLimitError: If rate limit is exceeded
            LLMInvalidRequestError: If request is invalid
            LLMAPIError: For other API errors
            LLMConnectionError: For network errors
            LLMTimeoutError: If request times out
        """
        # Validate prompt length
        token_count = await self.count_tokens(prompt)
        max_context = self.get_max_tokens()
        if token_count > max_context:
            raise LLMInvalidRequestError(
                f"Prompt too long: {token_count} tokens exceeds maximum {max_context} tokens"
            )

        # Build request payload
        payload = self._build_request_payload(
            prompt=prompt,
            temperature=temperature,
            max_tokens=max_tokens,
            **kwargs,
        )

        # Make API request with retry logic
        response_data = await self._make_request_with_retry(
            endpoint=f"models/{self.config.model}:generateContent",
            payload=payload,
        )

        # Parse response
        return self._parse_response(response_data)

    async def generate_stream(
        self,
        prompt: str,
        *,
        temperature: float | None = None,
        max_tokens: int | None = None,
        **kwargs: Any,
    ) -> AsyncIterator[str]:
        """Generate a streaming response from Gemini.

        Args:
            prompt: The input prompt text
            temperature: Sampling temperature (overrides config)
            max_tokens: Maximum tokens to generate (overrides config)
            **kwargs: Additional Gemini-specific parameters

        Yields:
            String chunks of the generated response

        Raises:
            LLMAuthenticationError: If API key is invalid
            LLMRateLimitError: If rate limit is exceeded
            LLMInvalidRequestError: If request is invalid
            LLMAPIError: For other API errors
            LLMConnectionError: For network errors
            LLMTimeoutError: If request times out
        """
        # Validate prompt length
        token_count = await self.count_tokens(prompt)
        max_context = self.get_max_tokens()
        if token_count > max_context:
            raise LLMInvalidRequestError(
                f"Prompt too long: {token_count} tokens exceeds maximum {max_context} tokens"
            )

        # Build request payload
        payload = self._build_request_payload(
            prompt=prompt,
            temperature=temperature,
            max_tokens=max_tokens,
            **kwargs,
        )

        # Stream response
        async for chunk in self._stream_request_with_retry(
            endpoint=f"models/{self.config.model}:streamGenerateContent",
            payload=payload,
        ):
            yield chunk

    async def count_tokens(self, text: str) -> int:
        """Count tokens using Gemini's token counting API.

        Args:
            text: The text to count tokens for

        Returns:
            Number of tokens in the text

        Raises:
            LLMAPIError: If token counting fails
        """
        payload = {
            "contents": [
                {
                    "parts": [{"text": text}],
                    "role": "user",
                }
            ]
        }

        try:
            response_data = await self._make_request_with_retry(
                endpoint=f"models/{self.config.model}:countTokens",
                payload=payload,
            )
            return response_data.get("totalTokens", 0)
        except Exception as e:
            # Fallback to rough estimation if API fails
            # Rough estimate: ~4 characters per token for English
            estimated = len(text) // 4
            return estimated

    def get_max_tokens(self) -> int:
        """Get maximum context window size for the current model.

        Returns:
            Maximum number of tokens the model can handle
        """
        return self.MODEL_MAX_TOKENS.get(self.config.model, 32768)

    async def close(self) -> None:
        """Close the HTTP client and release resources."""
        if self._client is not None:
            await self._client.aclose()
            self._client = None

    def _build_request_payload(
        self,
        prompt: str,
        temperature: float | None = None,
        max_tokens: int | None = None,
        **kwargs: Any,
    ) -> dict[str, Any]:
        """Build the request payload for Gemini API.

        Args:
            prompt: The input prompt
            temperature: Sampling temperature
            max_tokens: Maximum tokens to generate
            **kwargs: Additional parameters

        Returns:
            Request payload dictionary
        """
        payload: dict[str, Any] = {
            "contents": [
                {
                    "parts": [{"text": prompt}],
                    "role": "user",
                }
            ],
            "generationConfig": {
                "temperature": temperature or self.config.temperature,
                "maxOutputTokens": max_tokens or self.config.max_tokens,
            },
            "safetySettings": [
                {
                    "category": category,
                    "threshold": self.config.safety_threshold,
                }
                for category in [
                    "HARM_CATEGORY_HARASSMENT",
                    "HARM_CATEGORY_HATE_SPEECH",
                    "HARM_CATEGORY_SEXUALLY_EXPLICIT",
                    "HARM_CATEGORY_DANGEROUS_CONTENT",
                ]
            ],
        }

        # Add any additional kwargs
        payload.update(kwargs)

        return payload

    async def _make_request_with_retry(
        self,
        endpoint: str,
        payload: dict[str, Any],
    ) -> dict[str, Any]:
        """Make an API request with exponential backoff retry logic.

        Args:
            endpoint: API endpoint (e.g., "models/gemini-pro:generateContent")
            payload: Request payload

        Returns:
            Response data as dictionary

        Raises:
            LLMAuthenticationError: If authentication fails
            LLMRateLimitError: If rate limit is exceeded after all retries
            LLMInvalidRequestError: If request is invalid
            LLMAPIError: For other API errors
            LLMConnectionError: For network errors
            LLMTimeoutError: If request times out
        """
        url = f"{self.config.base_url}/{endpoint}?key={self.config.api_key}"
        last_exception: Exception | None = None

        for attempt in range(self.config.max_retries + 1):
            try:
                response = await self.client.post(url, json=payload)

                # Handle successful response
                if response.status_code == 200:
                    return response.json()

                # Handle error responses
                await self._handle_error_response(response)

            except httpx.TimeoutException as e:
                last_exception = LLMTimeoutError(
                    f"Request timed out after {self.config.timeout} seconds",
                    timeout_seconds=self.config.timeout,
                )
                if not self._should_retry(last_exception):
                    raise last_exception

            except httpx.ConnectError as e:
                last_exception = LLMConnectionError(
                    f"Failed to connect to Gemini API: {str(e)}",
                    original_error=e,
                )
                if not self._should_retry(last_exception):
                    raise last_exception

            except httpx.HTTPError as e:
                last_exception = LLMConnectionError(
                    f"HTTP error occurred: {str(e)}",
                    original_error=e,
                )
                if not self._should_retry(last_exception):
                    raise last_exception

            # Wait before retrying (exponential backoff with jitter)
            if attempt < self.config.max_retries:
                delay = self._calculate_backoff_delay(attempt)
                await asyncio.sleep(delay)

        # All retries exhausted
        if last_exception:
            raise last_exception
        raise LLMAPIError("Request failed after all retry attempts")

    async def _stream_request_with_retry(
        self,
        endpoint: str,
        payload: dict[str, Any],
    ) -> AsyncIterator[str]:
        """Stream API request with retry logic.

        Args:
            endpoint: API endpoint
            payload: Request payload

        Yields:
            Response text chunks

        Raises:
            LLMAuthenticationError: If authentication fails
            LLMRateLimitError: If rate limit is exceeded
            LLMInvalidRequestError: If request is invalid
            LLMAPIError: For other API errors
        """
        url = f"{self.config.base_url}/{endpoint}?key={self.config.api_key}&alt=sse"

        for attempt in range(self.config.max_retries + 1):
            try:
                async with self.client.stream("POST", url, json=payload) as response:
                    if response.status_code != 200:
                        await self._handle_error_response(response)

                    async for line in response.aiter_lines():
                        if line.startswith("data: "):
                            data_str = line[6:]  # Remove "data: " prefix
                            try:
                                data = json.loads(data_str)
                                if "candidates" in data and len(data["candidates"]) > 0:
                                    candidate = data["candidates"][0]
                                    if "content" in candidate:
                                        parts = candidate["content"].get("parts", [])
                                        for part in parts:
                                            if "text" in part:
                                                yield part["text"]
                            except json.JSONDecodeError:
                                continue

                    return  # Successful completion

            except (httpx.TimeoutException, httpx.ConnectError, httpx.HTTPError) as e:
                if attempt < self.config.max_retries:
                    delay = self._calculate_backoff_delay(attempt)
                    await asyncio.sleep(delay)
                else:
                    raise LLMConnectionError(
                        f"Streaming request failed: {str(e)}",
                        original_error=e,
                    )

    async def _handle_error_response(self, response: httpx.Response) -> None:
        """Handle error responses from the API.

        Args:
            response: HTTP response object

        Raises:
            LLMAuthenticationError: For 401/403 errors
            LLMRateLimitError: For 429 errors
            LLMInvalidRequestError: For 400 errors
            LLMAPIError: For other errors
        """
        status_code = response.status_code
        try:
            error_data = response.json()
            error_message = error_data.get("error", {}).get("message", "Unknown error")
        except Exception:
            error_message = response.text or f"HTTP {status_code} error"

        if status_code == 401 or status_code == 403:
            raise LLMAuthenticationError(
                f"Authentication failed: {error_message}",
                status_code=status_code,
            )
        elif status_code == 429:
            retry_after = response.headers.get("Retry-After")
            retry_after_seconds = int(retry_after) if retry_after else None
            raise LLMRateLimitError(
                f"Rate limit exceeded: {error_message}",
                retry_after=retry_after_seconds,
                status_code=status_code,
            )
        elif status_code == 400:
            raise LLMInvalidRequestError(
                f"Invalid request: {error_message}",
                status_code=status_code,
                response_body=response.text,
            )
        else:
            raise LLMAPIError(
                f"API error: {error_message}",
                status_code=status_code,
                response_body=response.text,
            )

    def _should_retry(self, exception: Exception) -> bool:
        """Determine if a request should be retried based on the exception.

        Args:
            exception: The exception that occurred

        Returns:
            True if the request should be retried, False otherwise
        """
        # Retry on rate limits, server errors, timeouts, and connection errors
        if isinstance(exception, (LLMRateLimitError, LLMTimeoutError, LLMConnectionError)):
            return True

        # Retry on server errors (5xx)
        if isinstance(exception, LLMAPIError):
            if exception.status_code and exception.status_code >= 500:
                return True

        # Don't retry on client errors (4xx except 429)
        return False

    def _calculate_backoff_delay(self, attempt: int) -> float:
        """Calculate exponential backoff delay with jitter.

        Args:
            attempt: Current attempt number (0-indexed)

        Returns:
            Delay in seconds
        """
        # Exponential backoff: 2^attempt seconds
        base_delay = 2**attempt

        # Add random jitter (0-1 seconds) to prevent thundering herd
        jitter = random.random()

        return base_delay + jitter

    def _parse_response(self, response_data: dict[str, Any]) -> LLMResponse:
        """Parse Gemini API response into LLMResponse object.

        Args:
            response_data: Raw response data from API

        Returns:
            Parsed LLMResponse object

        Raises:
            LLMAPIError: If response format is invalid
        """
        try:
            candidates = response_data.get("candidates", [])
            if not candidates:
                raise LLMAPIError("No candidates in response")

            candidate = candidates[0]
            content = candidate.get("content", {})
            parts = content.get("parts", [])

            if not parts:
                raise LLMAPIError("No content parts in response")

            # Combine all text parts
            text = "".join(part.get("text", "") for part in parts)

            # Extract token usage
            usage_metadata = response_data.get("usageMetadata", {})
            prompt_tokens = usage_metadata.get("promptTokenCount", 0)
            completion_tokens = usage_metadata.get("candidatesTokenCount", 0)
            total_tokens = usage_metadata.get("totalTokenCount", prompt_tokens + completion_tokens)

            # Extract finish reason
            finish_reason = candidate.get("finishReason", "STOP")

            return LLMResponse(
                text=text,
                model=self.config.model,
                prompt_tokens=prompt_tokens,
                completion_tokens=completion_tokens,
                total_tokens=total_tokens,
                finish_reason=finish_reason,
                raw_response=response_data,
            )

        except KeyError as e:
            raise LLMAPIError(f"Invalid response format: missing key {e}")

