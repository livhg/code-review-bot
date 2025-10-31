"""LLM-specific exceptions."""


class LLMError(Exception):
    """Base exception for all LLM-related errors."""

    pass


class LLMAPIError(LLMError):
    """Exception raised when the LLM API returns an error response."""

    def __init__(self, message: str, status_code: int | None = None, response_body: str | None = None):
        """Initialize LLMAPIError.

        Args:
            message: Error message
            status_code: HTTP status code from the API
            response_body: Raw response body from the API
        """
        super().__init__(message)
        self.status_code = status_code
        self.response_body = response_body


class LLMRateLimitError(LLMAPIError):
    """Exception raised when rate limit is exceeded (HTTP 429)."""

    def __init__(
        self,
        message: str = "Rate limit exceeded",
        retry_after: int | None = None,
        status_code: int = 429,
    ):
        """Initialize LLMRateLimitError.

        Args:
            message: Error message
            retry_after: Seconds to wait before retrying (from Retry-After header)
            status_code: HTTP status code (default 429)
        """
        super().__init__(message, status_code)
        self.retry_after = retry_after


class LLMAuthenticationError(LLMAPIError):
    """Exception raised when authentication fails (HTTP 401, 403)."""

    def __init__(self, message: str = "Authentication failed", status_code: int = 401):
        """Initialize LLMAuthenticationError.

        Args:
            message: Error message
            status_code: HTTP status code (401 or 403)
        """
        super().__init__(message, status_code)


class LLMInvalidRequestError(LLMAPIError):
    """Exception raised when the request is invalid (HTTP 400)."""

    def __init__(self, message: str, status_code: int = 400, response_body: str | None = None):
        """Initialize LLMInvalidRequestError.

        Args:
            message: Error message
            status_code: HTTP status code (default 400)
            response_body: Raw response body from the API
        """
        super().__init__(message, status_code, response_body)


class LLMConnectionError(LLMError):
    """Exception raised when a network connection error occurs."""

    def __init__(self, message: str, original_error: Exception | None = None):
        """Initialize LLMConnectionError.

        Args:
            message: Error message
            original_error: The original exception that caused the connection error
        """
        super().__init__(message)
        self.original_error = original_error


class LLMTimeoutError(LLMError):
    """Exception raised when a request times out."""

    def __init__(self, message: str, timeout_seconds: int | None = None):
        """Initialize LLMTimeoutError.

        Args:
            message: Error message
            timeout_seconds: The timeout duration that was exceeded
        """
        super().__init__(message)
        self.timeout_seconds = timeout_seconds

