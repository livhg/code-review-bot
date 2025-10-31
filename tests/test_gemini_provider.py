"""Tests for Gemini LLM provider."""

import json

import httpx
import pytest
from pytest_mock import MockerFixture

from code_review_bot.config import GeminiConfig
from code_review_bot.llm import GeminiProvider
from code_review_bot.llm.base import LLMResponse
from code_review_bot.llm.exceptions import (
    LLMAPIError,
    LLMAuthenticationError,
    LLMConnectionError,
    LLMInvalidRequestError,
    LLMRateLimitError,
    LLMTimeoutError,
)


@pytest.fixture
def gemini_provider(gemini_config: GeminiConfig) -> GeminiProvider:
    """Create a Gemini provider instance."""
    return GeminiProvider(gemini_config)


class TestGeminiProviderInit:
    """Tests for GeminiProvider initialization."""

    def test_init_with_config(self, gemini_config: GeminiConfig):
        """Test initialization with provided config."""
        provider = GeminiProvider(gemini_config)
        assert provider.config == gemini_config
        assert provider._client is None

    def test_init_without_config(self, mocker: MockerFixture):
        """Test initialization without config loads from environment."""
        mock_config = mocker.patch("code_review_bot.llm.gemini.GeminiConfig")
        provider = GeminiProvider()
        mock_config.assert_called_once()

    def test_client_lazy_initialization(self, gemini_provider: GeminiProvider):
        """Test HTTP client is created lazily."""
        assert gemini_provider._client is None
        client = gemini_provider.client
        assert isinstance(client, httpx.AsyncClient)
        assert gemini_provider._client is client

    def test_get_max_tokens(self, gemini_provider: GeminiProvider):
        """Test get_max_tokens returns correct value for model."""
        assert gemini_provider.get_max_tokens() == 1048576  # gemini-1.5-pro

    def test_get_max_tokens_unknown_model(self, gemini_config: GeminiConfig):
        """Test get_max_tokens returns default for unknown model."""
        gemini_config.model = "gemini-pro"
        provider = GeminiProvider(gemini_config)
        assert provider.get_max_tokens() == 32768


class TestGeminiProviderGenerate:
    """Tests for generate method."""

    @pytest.mark.asyncio
    async def test_generate_success(
        self,
        gemini_provider: GeminiProvider,
        sample_prompt: str,
        sample_gemini_response: dict,
        mocker: MockerFixture,
    ):
        """Test successful generation."""
        # Mock count_tokens
        mocker.patch.object(gemini_provider, "count_tokens", return_value=15)

        # Mock HTTP request
        mock_response = mocker.Mock(spec=httpx.Response)
        mock_response.status_code = 200
        mock_response.json.return_value = sample_gemini_response

        mock_post = mocker.patch.object(
            gemini_provider.client, "post", return_value=mock_response
        )

        # Call generate
        response = await gemini_provider.generate(sample_prompt)

        # Assertions
        assert isinstance(response, LLMResponse)
        assert response.text == "This is a simple addition function. It looks good!"
        assert response.model == "gemini-1.5-pro"
        assert response.prompt_tokens == 15
        assert response.completion_tokens == 12
        assert response.total_tokens == 27
        assert response.finish_reason == "STOP"

        # Verify API call
        mock_post.assert_called_once()
        call_args = mock_post.call_args
        assert "models/gemini-1.5-pro:generateContent" in call_args[0][0]

    @pytest.mark.asyncio
    async def test_generate_with_custom_params(
        self,
        gemini_provider: GeminiProvider,
        sample_prompt: str,
        sample_gemini_response: dict,
        mocker: MockerFixture,
    ):
        """Test generation with custom temperature and max_tokens."""
        mocker.patch.object(gemini_provider, "count_tokens", return_value=15)

        mock_response = mocker.Mock(spec=httpx.Response)
        mock_response.status_code = 200
        mock_response.json.return_value = sample_gemini_response

        mock_post = mocker.patch.object(
            gemini_provider.client, "post", return_value=mock_response
        )

        await gemini_provider.generate(sample_prompt, temperature=0.9, max_tokens=512)

        # Verify custom params in payload
        call_args = mock_post.call_args
        payload = call_args[1]["json"]
        assert payload["generationConfig"]["temperature"] == 0.9
        assert payload["generationConfig"]["maxOutputTokens"] == 512

    @pytest.mark.asyncio
    async def test_generate_prompt_too_long(
        self,
        gemini_provider: GeminiProvider,
        mocker: MockerFixture,
    ):
        """Test generation fails when prompt exceeds context window."""
        # Mock count_tokens to return a value larger than max tokens
        mocker.patch.object(gemini_provider, "count_tokens", return_value=2000000)

        with pytest.raises(LLMInvalidRequestError, match="Prompt too long"):
            await gemini_provider.generate("Very long prompt")

    @pytest.mark.asyncio
    async def test_generate_authentication_error(
        self,
        gemini_provider: GeminiProvider,
        sample_prompt: str,
        mocker: MockerFixture,
    ):
        """Test generation handles authentication errors."""
        mocker.patch.object(gemini_provider, "count_tokens", return_value=15)

        mock_response = mocker.Mock(spec=httpx.Response)
        mock_response.status_code = 401
        mock_response.json.return_value = {"error": {"message": "Invalid API key"}}
        mock_response.text = '{"error": {"message": "Invalid API key"}}'

        mocker.patch.object(gemini_provider.client, "post", return_value=mock_response)

        with pytest.raises(LLMAuthenticationError, match="Invalid API key"):
            await gemini_provider.generate(sample_prompt)

    @pytest.mark.asyncio
    async def test_generate_rate_limit_error(
        self,
        gemini_provider: GeminiProvider,
        sample_prompt: str,
        mocker: MockerFixture,
    ):
        """Test generation handles rate limit errors."""
        mocker.patch.object(gemini_provider, "count_tokens", return_value=15)

        mock_response = mocker.Mock(spec=httpx.Response)
        mock_response.status_code = 429
        mock_response.headers = {"Retry-After": "60"}
        mock_response.json.return_value = {"error": {"message": "Rate limit exceeded"}}
        mock_response.text = '{"error": {"message": "Rate limit exceeded"}}'

        mocker.patch.object(gemini_provider.client, "post", return_value=mock_response)

        with pytest.raises(LLMRateLimitError) as exc_info:
            await gemini_provider.generate(sample_prompt)

        assert exc_info.value.retry_after == 60

    @pytest.mark.asyncio
    async def test_generate_timeout_error(
        self,
        gemini_provider: GeminiProvider,
        sample_prompt: str,
        mocker: MockerFixture,
    ):
        """Test generation handles timeout errors."""
        mocker.patch.object(gemini_provider, "count_tokens", return_value=15)

        mocker.patch.object(
            gemini_provider.client,
            "post",
            side_effect=httpx.TimeoutException("Request timed out"),
        )

        with pytest.raises(LLMTimeoutError, match="Request timed out"):
            await gemini_provider.generate(sample_prompt)

    @pytest.mark.asyncio
    async def test_generate_connection_error(
        self,
        gemini_provider: GeminiProvider,
        sample_prompt: str,
        mocker: MockerFixture,
    ):
        """Test generation handles connection errors."""
        mocker.patch.object(gemini_provider, "count_tokens", return_value=15)

        mocker.patch.object(
            gemini_provider.client,
            "post",
            side_effect=httpx.ConnectError("Connection failed"),
        )

        with pytest.raises(LLMConnectionError, match="Failed to connect"):
            await gemini_provider.generate(sample_prompt)


class TestGeminiProviderGenerateStream:
    """Tests for generate_stream method."""

    @pytest.mark.asyncio
    async def test_generate_stream_success(
        self,
        gemini_provider: GeminiProvider,
        sample_prompt: str,
        mocker: MockerFixture,
    ):
        """Test successful streaming generation."""
        mocker.patch.object(gemini_provider, "count_tokens", return_value=15)

        # Mock streaming response
        stream_data = [
            'data: {"candidates":[{"content":{"parts":[{"text":"Hello"}]}}]}',
            'data: {"candidates":[{"content":{"parts":[{"text":" world"}]}}]}',
            'data: {"candidates":[{"content":{"parts":[{"text":"!"}]}}]}',
        ]

        async def mock_aiter_lines():
            for line in stream_data:
                yield line

        mock_response = mocker.Mock()
        mock_response.status_code = 200
        mock_response.aiter_lines = mock_aiter_lines

        mock_stream = mocker.MagicMock()
        mock_stream.__aenter__.return_value = mock_response
        mock_stream.__aexit__.return_value = None

        mocker.patch.object(gemini_provider.client, "stream", return_value=mock_stream)

        # Collect streamed chunks
        chunks = []
        async for chunk in gemini_provider.generate_stream(sample_prompt):
            chunks.append(chunk)

        assert chunks == ["Hello", " world", "!"]

    @pytest.mark.asyncio
    async def test_generate_stream_prompt_too_long(
        self,
        gemini_provider: GeminiProvider,
        mocker: MockerFixture,
    ):
        """Test streaming fails when prompt exceeds context window."""
        mocker.patch.object(gemini_provider, "count_tokens", return_value=2000000)

        with pytest.raises(LLMInvalidRequestError, match="Prompt too long"):
            async for _ in gemini_provider.generate_stream("Very long prompt"):
                pass


class TestGeminiProviderTokenCounting:
    """Tests for token counting."""

    @pytest.mark.asyncio
    async def test_count_tokens_success(
        self,
        gemini_provider: GeminiProvider,
        sample_token_count_response: dict,
        mocker: MockerFixture,
    ):
        """Test successful token counting."""
        mock_response = mocker.Mock(spec=httpx.Response)
        mock_response.status_code = 200
        mock_response.json.return_value = sample_token_count_response

        mock_post = mocker.patch.object(
            gemini_provider.client, "post", return_value=mock_response
        )

        count = await gemini_provider.count_tokens("Hello world")

        assert count == 42
        mock_post.assert_called_once()
        call_args = mock_post.call_args
        assert "countTokens" in call_args[0][0]

    @pytest.mark.asyncio
    async def test_count_tokens_fallback_on_error(
        self,
        gemini_provider: GeminiProvider,
        mocker: MockerFixture,
    ):
        """Test token counting falls back to estimation on error."""
        mocker.patch.object(
            gemini_provider.client,
            "post",
            side_effect=Exception("API error"),
        )

        text = "Hello world! This is a test."
        count = await gemini_provider.count_tokens(text)

        # Should use rough estimation (length // 4)
        expected = len(text) // 4
        assert count == expected


class TestGeminiProviderRetryLogic:
    """Tests for retry logic."""

    @pytest.mark.asyncio
    async def test_retry_on_server_error(
        self,
        gemini_provider: GeminiProvider,
        sample_prompt: str,
        sample_gemini_response: dict,
        mocker: MockerFixture,
    ):
        """Test retry on 500 server error."""
        mocker.patch.object(gemini_provider, "count_tokens", return_value=15)

        # First call returns 500, second call succeeds
        mock_error_response = mocker.Mock(spec=httpx.Response)
        mock_error_response.status_code = 500
        mock_error_response.json.return_value = {"error": {"message": "Server error"}}
        mock_error_response.text = '{"error": {"message": "Server error"}}'

        mock_success_response = mocker.Mock(spec=httpx.Response)
        mock_success_response.status_code = 200
        mock_success_response.json.return_value = sample_gemini_response

        mock_post = mocker.patch.object(
            gemini_provider.client,
            "post",
            side_effect=[mock_error_response, mock_success_response],
        )

        # Mock sleep to speed up test
        mocker.patch("asyncio.sleep")

        response = await gemini_provider.generate(sample_prompt)

        assert isinstance(response, LLMResponse)
        assert mock_post.call_count == 2

    @pytest.mark.asyncio
    async def test_no_retry_on_client_error(
        self,
        gemini_provider: GeminiProvider,
        sample_prompt: str,
        mocker: MockerFixture,
    ):
        """Test no retry on 400 client error."""
        mocker.patch.object(gemini_provider, "count_tokens", return_value=15)

        mock_response = mocker.Mock(spec=httpx.Response)
        mock_response.status_code = 400
        mock_response.json.return_value = {"error": {"message": "Bad request"}}
        mock_response.text = '{"error": {"message": "Bad request"}}'

        mock_post = mocker.patch.object(
            gemini_provider.client, "post", return_value=mock_response
        )

        with pytest.raises(LLMInvalidRequestError):
            await gemini_provider.generate(sample_prompt)

        # Should only call once, no retries
        assert mock_post.call_count == 1

    @pytest.mark.asyncio
    async def test_exponential_backoff(
        self,
        gemini_provider: GeminiProvider,
        sample_prompt: str,
        mocker: MockerFixture,
    ):
        """Test exponential backoff delay calculation."""
        mocker.patch.object(gemini_provider, "count_tokens", return_value=15)

        mock_response = mocker.Mock(spec=httpx.Response)
        mock_response.status_code = 500
        mock_response.json.return_value = {"error": {"message": "Server error"}}
        mock_response.text = '{"error": {"message": "Server error"}}'

        mocker.patch.object(gemini_provider.client, "post", return_value=mock_response)

        mock_sleep = mocker.patch("asyncio.sleep")

        with pytest.raises(LLMAPIError):
            await gemini_provider.generate(sample_prompt)

        # Check that sleep was called with increasing delays
        sleep_calls = [call[0][0] for call in mock_sleep.call_args_list]
        assert len(sleep_calls) == 3  # max_retries = 3

        # Each delay should be roughly 2^attempt + jitter
        # First retry: ~1s, second: ~2s, third: ~4s
        assert 1.0 <= sleep_calls[0] < 3.0
        assert 2.0 <= sleep_calls[1] < 5.0
        assert 4.0 <= sleep_calls[2] < 9.0


class TestGeminiProviderResourceManagement:
    """Tests for resource management."""

    @pytest.mark.asyncio
    async def test_close_client(self, gemini_provider: GeminiProvider, mocker: MockerFixture):
        """Test closing the HTTP client."""
        # Access client to initialize it
        _ = gemini_provider.client
        assert gemini_provider._client is not None

        mock_aclose = mocker.patch.object(gemini_provider._client, "aclose")

        await gemini_provider.close()

        mock_aclose.assert_called_once()
        assert gemini_provider._client is None

    @pytest.mark.asyncio
    async def test_context_manager(
        self,
        gemini_config: GeminiConfig,
        mocker: MockerFixture,
    ):
        """Test async context manager."""
        async with GeminiProvider(gemini_config) as provider:
            assert isinstance(provider, GeminiProvider)
            _ = provider.client  # Initialize client
            mock_aclose = mocker.patch.object(provider._client, "aclose")

        mock_aclose.assert_called_once()


class TestGeminiProviderHelperMethods:
    """Tests for helper methods."""

    def test_build_request_payload(self, gemini_provider: GeminiProvider):
        """Test building request payload."""
        payload = gemini_provider._build_request_payload(
            prompt="Test prompt",
            temperature=0.9,
            max_tokens=512,
        )

        assert payload["contents"][0]["parts"][0]["text"] == "Test prompt"
        assert payload["generationConfig"]["temperature"] == 0.9
        assert payload["generationConfig"]["maxOutputTokens"] == 512
        assert len(payload["safetySettings"]) == 4

    def test_should_retry_logic(self, gemini_provider: GeminiProvider):
        """Test retry decision logic."""
        # Should retry
        assert gemini_provider._should_retry(LLMRateLimitError())
        assert gemini_provider._should_retry(LLMTimeoutError("timeout"))
        assert gemini_provider._should_retry(LLMConnectionError("connection"))
        assert gemini_provider._should_retry(LLMAPIError("error", status_code=500))

        # Should not retry
        assert not gemini_provider._should_retry(LLMAuthenticationError())
        assert not gemini_provider._should_retry(LLMInvalidRequestError("bad"))
        assert not gemini_provider._should_retry(LLMAPIError("error", status_code=400))

    def test_calculate_backoff_delay(self, gemini_provider: GeminiProvider):
        """Test backoff delay calculation."""
        # Attempt 0: 1s + jitter
        delay0 = gemini_provider._calculate_backoff_delay(0)
        assert 1.0 <= delay0 < 2.0

        # Attempt 1: 2s + jitter
        delay1 = gemini_provider._calculate_backoff_delay(1)
        assert 2.0 <= delay1 < 3.0

        # Attempt 2: 4s + jitter
        delay2 = gemini_provider._calculate_backoff_delay(2)
        assert 4.0 <= delay2 < 5.0

    def test_parse_response(
        self,
        gemini_provider: GeminiProvider,
        sample_gemini_response: dict,
    ):
        """Test parsing Gemini API response."""
        response = gemini_provider._parse_response(sample_gemini_response)

        assert isinstance(response, LLMResponse)
        assert response.text == "This is a simple addition function. It looks good!"
        assert response.model == "gemini-1.5-pro"
        assert response.prompt_tokens == 15
        assert response.completion_tokens == 12
        assert response.total_tokens == 27
        assert response.finish_reason == "STOP"

    def test_parse_response_invalid_format(self, gemini_provider: GeminiProvider):
        """Test parsing invalid response format."""
        invalid_response = {"invalid": "format"}

        with pytest.raises(LLMAPIError, match="No candidates in response"):
            gemini_provider._parse_response(invalid_response)

