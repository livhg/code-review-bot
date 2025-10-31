# Project Context

## Purpose
A lightweight bridge tool for AI-powered code reviews. Takes git diff as input, combines it with optimized prompts, sends to LLM APIs, and returns the review response. The core focus is on:
1. **Prompt Engineering**: Continuously developing and optimizing review prompts
2. **LLM Integration**: Flexible API client supporting multiple LLM providers (OpenAI, Anthropic, etc.)

This is a CLI/library tool, not a web service or bot - users provide git diff, we return LLM's code review.

## Tech Stack
- **Language**: Python 3.11+
- **CLI Framework**: Click or Typer (for command-line interface)
- **LLM APIs**: 
  - OpenAI (GPT-4, GPT-3.5-turbo)
  - Anthropic (Claude 3.5 Sonnet, Claude 3 Opus)
  - Support for adding more providers
- **HTTP Client**: httpx (async support)
- **Configuration**: YAML or TOML for prompt templates
- **Testing**: pytest, pytest-asyncio
- **Linting/Formatting**: ruff, black, mypy
- **Package Management**: Poetry or pip with requirements.txt
- **Distribution**: PyPI package

## Project Conventions

### Code Style
- **Python Style Guide**: Follow PEP 8 with line length of 100 characters
- **Formatting**: Use `black` for automatic code formatting
- **Linting**: Use `ruff` for fast linting (replaces flake8, isort, etc.)
- **Type Hints**: All functions must have type hints; enforce with `mypy --strict`
- **Naming Conventions**:
  - Variables and functions: `snake_case`
  - Classes: `PascalCase`
  - Constants: `UPPER_SNAKE_CASE`
  - Private methods/attributes: prefix with single underscore `_private_method`
- **Imports**: Group in order: standard library, third-party, local (use `ruff` to auto-sort)
- **Docstrings**: Use Google-style docstrings for all public functions and classes

### Architecture Patterns
- **Simple Modular Structure**:
  - `prompts/`: Prompt templates and prompt management
  - `llm/`: LLM provider clients (OpenAI, Anthropic, base interfaces)
  - `core/`: Core review logic (combining diff + prompt, parsing responses)
  - `cli/`: Command-line interface
  - `utils/`: Shared utilities (diff parsing, formatting)
  - `config/`: Configuration management
- **Provider Pattern**: Abstract LLM provider interface with concrete implementations
- **Async-First**: Use async/await for LLM API calls
- **Error Handling**: Graceful handling of API errors, rate limits, timeouts
- **Configuration**: Environment variables for API keys; YAML/TOML for prompt templates
- **Logging**: Simple structured logging for debugging and monitoring API usage

### Testing Strategy
- **Coverage Target**: Minimum 80% code coverage
- **Test Structure**: Mirror source code structure in `tests/` directory
- **Test Types**:
  - Unit tests: Test prompt generation, diff parsing, response formatting
  - Integration tests: Test LLM API calls with mocked responses
  - E2E tests: Test full flow with sample git diffs
- **Fixtures**: Use pytest fixtures for sample diffs and LLM responses
- **Mocking**: Mock LLM API calls in unit tests to avoid costs
- **Test Naming**: `test_<function_name>_<scenario>_<expected_outcome>`
- **CI**: All tests must pass before merge; run on every PR

### Git Workflow
- **Branching Strategy**: GitHub Flow (main + feature branches)
  - `main`: Production-ready code, protected branch
  - `feature/<name>`: Feature development branches
  - `fix/<name>`: Bug fix branches
  - `docs/<name>`: Documentation updates
- **Commit Conventions**: Use Conventional Commits
  - Format: `<type>(<scope>): <description>`
  - Types: `feat`, `fix`, `docs`, `style`, `refactor`, `test`, `chore`
  - Example: `feat(review): add support for Python type hint analysis`
- **Pull Requests**:
  - Require at least one approval
  - Must pass all CI checks
  - Squash and merge to main
  - PR title must follow Conventional Commits format
- **Branch Protection**: No direct commits to main; require PR reviews

## Domain Context
- **Git Diff Format**: Understanding unified diff format (+++, ---, @@, +, -)
- **Input**: Git diff output (from `git diff`, `git show`, or similar commands)
- **Output**: Structured code review feedback from LLM
- **Review Focus Areas**:
  - Code quality and readability
  - Potential bugs and logic errors
  - Security vulnerabilities
  - Performance issues
  - Best practices and patterns
  - Naming and structure
- **Prompt Engineering**:
  - System prompts define the reviewer's role and expertise
  - User prompts include the diff and specific review instructions
  - Prompts are versioned and continuously improved
  - Different prompt templates for different languages/frameworks
- **Token Management**: 
  - Must handle large diffs that exceed LLM context windows
  - Chunk large diffs intelligently (by file, by hunk)
  - Balance between context and token limits
- **Review Tone**: Constructive, educational, and respectful

## Important Constraints
- **API Rate Limits**: 
  - OpenAI: Requests per minute (RPM) and tokens per minute (TPM) based on tier
  - Anthropic: Similar rate limiting based on usage tier
  - Implement exponential backoff for rate limit errors
- **Security**:
  - Never log or expose API keys
  - API keys should be stored in environment variables or secure config
  - Warn users about sending proprietary code to external LLM services
- **Performance**:
  - Async API calls for better responsiveness
  - Handle large diffs efficiently (streaming, chunking)
  - Provide progress feedback for long-running reviews
- **Cost Management**: 
  - Allow users to choose models (GPT-4 vs GPT-3.5 for cost/quality tradeoff)
  - Estimate token usage before sending
  - Provide usage statistics
- **Token Limits**:
  - GPT-4: ~8K-128K tokens depending on model
  - Claude: ~100K-200K tokens depending on model
  - Must chunk diffs that exceed limits
- **Reliability**: 
  - Graceful error handling for API failures
  - Retry logic with exponential backoff
  - Timeout handling for slow API responses

## External Dependencies
- **LLM APIs**:
  - **OpenAI API**: GPT-4, GPT-4 Turbo, GPT-3.5-turbo
    - Endpoint: `https://api.openai.com/v1/chat/completions`
    - Auth: Bearer token (API key)
  - **Anthropic API**: Claude 3.5 Sonnet, Claude 3 Opus, Claude 3 Haiku
    - Endpoint: `https://api.anthropic.com/v1/messages`
    - Auth: x-api-key header
  - Future: Support for local models (Ollama), Azure OpenAI, etc.
- **Python Packages**:
  - `httpx`: Async HTTP client for API calls
  - `click` or `typer`: CLI framework
  - `pyyaml` or `toml`: Configuration file parsing
  - `pydantic`: Data validation and settings management
  - `rich`: Beautiful terminal output and progress bars
- **Development Tools**:
  - `pytest`: Testing framework
  - `ruff`: Linting
  - `black`: Code formatting
  - `mypy`: Type checking
- **Distribution**:
  - **PyPI**: Package distribution
  - **GitHub Actions**: CI/CD for testing and publishing
