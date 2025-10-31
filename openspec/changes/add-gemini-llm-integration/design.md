# Design: Gemini LLM Integration

## Context
This is the first LLM provider integration for the code review bot. The design must balance immediate functionality (Gemini support) with future extensibility (supporting OpenAI, Anthropic, local models, etc.). We're starting with Gemini because:
- Generous free tier for development and testing
- Competitive quality with GPT-4 class models
- Simple REST API without complex SDK requirements
- Good documentation and developer experience

## Goals / Non-Goals

### Goals
- Provide a clean, extensible abstraction for LLM providers
- Fully implement Gemini API client with all essential features
- Handle errors gracefully with retry logic and meaningful messages
- Support both streaming and non-streaming responses
- Enable easy addition of new providers in the future
- Maintain async-first architecture for performance

### Non-Goals
- Multi-provider support in v1 (focus on Gemini only)
- Advanced features like function calling or embeddings (code review only)
- Local model support (future enhancement)
- Prompt caching or optimization (separate concern)
- Cost tracking beyond basic token counting (future enhancement)

## Decisions

### 1. Abstract Provider Interface
**Decision**: Create an abstract `LLMProvider` base class using Python's ABC (Abstract Base Class).

**Rationale**:
- Enforces consistent interface across all providers
- Makes it easy to add new providers (OpenAI, Anthropic, etc.)
- Enables dependency injection and testing with mock providers
- Clear contract for what methods providers must implement

**Interface**:
```python
class LLMProvider(ABC):
    @abstractmethod
    async def generate(self, prompt: str, **kwargs) -> LLMResponse:
        """Generate a single response"""
        
    @abstractmethod
    async def generate_stream(self, prompt: str, **kwargs) -> AsyncIterator[str]:
        """Generate streaming response"""
        
    @abstractmethod
    def count_tokens(self, text: str) -> int:
        """Count tokens in text"""
        
    @abstractmethod
    def get_max_tokens(self) -> int:
        """Get max context window size"""
```

### 2. Direct REST API vs SDK
**Decision**: Use direct REST API calls with `httpx` instead of Google's `google-generativeai` SDK.

**Rationale**:
- Keeps dependencies minimal and under our control
- Better understanding of API behavior for debugging
- Easier to implement custom retry logic and error handling
- SDK may add unnecessary complexity for our simple use case
- Direct API calls are more transparent and maintainable

**Alternatives considered**:
- Using `google-generativeai` SDK: Simpler initial implementation but adds dependency and abstracts away important details
- Using `requests` library: Synchronous, doesn't fit our async-first architecture

### 3. Error Handling Strategy
**Decision**: Implement comprehensive error handling with custom exception hierarchy and exponential backoff.

**Exception hierarchy**:
```python
LLMError (base)
├── LLMAPIError (API returned error)
│   ├── LLMRateLimitError (429)
│   ├── LLMAuthenticationError (401, 403)
│   └── LLMInvalidRequestError (400)
├── LLMConnectionError (network issues)
└── LLMTimeoutError (request timeout)
```

**Retry logic**:
- Retry on: 429 (rate limit), 500, 502, 503, 504 (server errors), connection errors
- No retry on: 400, 401, 403 (client errors)
- Exponential backoff: 1s, 2s, 4s, 8s, 16s (max 5 retries)
- Jitter: Add random 0-1s to prevent thundering herd

### 4. Configuration Management
**Decision**: Use environment variables for secrets (API keys) and Pydantic settings for configuration.

**Configuration structure**:
```python
class GeminiConfig(BaseSettings):
    api_key: str  # from GEMINI_API_KEY env var
    model: str = "gemini-1.5-pro"
    temperature: float = 0.7
    max_tokens: int = 2048
    timeout: int = 60
    max_retries: int = 5
```

**Rationale**:
- Environment variables are standard for API keys (12-factor app)
- Pydantic provides validation and type safety
- Easy to override for testing
- Clear separation of secrets and configuration

### 5. Streaming Support
**Decision**: Implement both streaming and non-streaming methods from the start.

**Rationale**:
- Streaming provides better UX for long responses (real-time feedback)
- Some use cases may prefer complete responses (easier to process)
- Gemini API supports streaming natively
- Async generators fit naturally with our async architecture

**Implementation**:
- `generate()`: Returns complete `LLMResponse` object
- `generate_stream()`: Returns `AsyncIterator[str]` for token-by-token streaming

### 6. Token Counting
**Decision**: Implement token counting using Gemini's token counting API endpoint.

**Rationale**:
- Accurate token counts are essential for context window management
- Gemini provides a dedicated token counting endpoint
- Enables pre-flight validation before expensive API calls
- Supports usage tracking and cost estimation

**Alternatives considered**:
- Using tiktoken (OpenAI's tokenizer): Inaccurate for Gemini models
- Character-based estimation: Too inaccurate for production use

## Risks / Trade-offs

### Risk: API Changes
**Mitigation**: 
- Pin API version in requests
- Comprehensive error handling for unexpected responses
- Integration tests to catch breaking changes early

### Risk: Rate Limiting
**Mitigation**:
- Exponential backoff with jitter
- Clear error messages to users about rate limits
- Token counting to avoid unnecessary large requests

### Risk: API Key Security
**Mitigation**:
- Never log API keys
- Use environment variables only
- Add warnings in documentation about key security
- Validate key format before use

### Trade-off: Direct API vs SDK
**Trade-off**: More initial implementation work vs better control and understanding
**Accepted because**: Control and transparency are more valuable for a library/CLI tool

### Trade-off: Single Provider vs Multi-Provider
**Trade-off**: Simpler implementation vs immediate flexibility
**Accepted because**: Starting with one provider allows us to refine the interface before adding complexity

## Migration Plan

N/A - This is a new capability with no existing code to migrate.

## Open Questions

1. **Q**: Should we support Gemini's safety settings configuration?
   **A**: Yes, but with sensible defaults. Add to configuration with default to "BLOCK_NONE" for code review context.

2. **Q**: Should we implement request queuing for rate limit management?
   **A**: Not in v1. Start with simple retry logic. Add queuing if users hit rate limits frequently.

3. **Q**: Should we support multiple API keys for load balancing?
   **A**: Not in v1. Single key is sufficient for initial use cases.

4. **Q**: How should we handle very large diffs that exceed context windows?
   **A**: Out of scope for this change. Will be handled by diff chunking logic in a separate capability.

