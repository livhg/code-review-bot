# Specification: Prompt Engineering

## ADDED Requirements

### Requirement: Prompt Template Format
The system SHALL support YAML-based prompt templates with a standardized schema including version, metadata, system prompt, user prompt template, variables, and settings.

#### Scenario: Load valid prompt template
- **WHEN** a valid YAML prompt template file is loaded
- **THEN** the system parses all fields correctly and returns a PromptTemplate object

#### Scenario: Reject invalid template
- **WHEN** a prompt template is missing required fields (version, system_prompt, user_prompt_template)
- **THEN** the system raises a validation error with specific missing field information

#### Scenario: Variable interpolation
- **WHEN** a prompt template with variables is rendered with provided values
- **THEN** all variable placeholders are replaced with actual values

### Requirement: Prompt Template Discovery
The system SHALL automatically discover and load prompt templates from predefined directories (built-in prompts and user prompts).

#### Scenario: List available prompts
- **WHEN** user requests available prompts
- **THEN** system returns a list of all discovered prompt templates with their metadata

#### Scenario: Load prompt by identifier
- **WHEN** user specifies a prompt by name (e.g., "python-security")
- **THEN** system loads the corresponding template file

#### Scenario: User prompt override
- **WHEN** user provides a custom prompt file path
- **THEN** system loads the custom prompt instead of built-in prompts

### Requirement: Hierarchical Prompt Composition
The system SHALL support composing prompts from multiple layers: base prompt, language-specific prompt, framework-specific prompt, and review-type specific prompt.

#### Scenario: Compose multi-layer prompt
- **WHEN** prompts are composed from base → language → review-type
- **THEN** the final prompt combines instructions from all layers in order

#### Scenario: Override in composition
- **WHEN** a derived prompt specifies the same field as a base prompt
- **THEN** the derived prompt's value takes precedence

#### Scenario: Partial composition
- **WHEN** only base and language prompts are available (no framework or review-type)
- **THEN** system composes from available layers only

### Requirement: Token Counting
The system SHALL provide accurate token counting for prompts using provider-specific tokenizers (OpenAI tiktoken, Anthropic tokenizer).

#### Scenario: Count tokens for OpenAI
- **WHEN** a prompt is prepared for OpenAI GPT-4
- **THEN** system uses tiktoken to count tokens accurately

#### Scenario: Count tokens for Anthropic
- **WHEN** a prompt is prepared for Anthropic Claude
- **THEN** system uses Anthropic's tokenizer to count tokens accurately

#### Scenario: Token limit warning
- **WHEN** a prompt exceeds 80% of the model's context window
- **THEN** system issues a warning with token count and limit

#### Scenario: Token limit exceeded
- **WHEN** a prompt exceeds the model's context window
- **THEN** system raises an error and suggests truncation strategies

### Requirement: Prompt Versioning
The system SHALL support semantic versioning for prompt templates (MAJOR.MINOR.PATCH) and allow users to pin specific versions.

#### Scenario: Version in template metadata
- **WHEN** a prompt template is loaded
- **THEN** the version field is parsed and validated as semantic version

#### Scenario: Pin to specific version
- **WHEN** user specifies a prompt with version (e.g., "python-security@1.2.0")
- **THEN** system loads exactly that version if available

#### Scenario: Use latest version by default
- **WHEN** user specifies a prompt without version
- **THEN** system loads the latest available version

#### Scenario: Version compatibility check
- **WHEN** a prompt template declares minimum required system version
- **THEN** system validates compatibility before loading

### Requirement: Language-Specific Prompts
The system SHALL provide specialized prompt templates for common programming languages (Python, JavaScript, TypeScript, Go, Rust, Java).

#### Scenario: Detect language from diff
- **WHEN** a git diff contains file extensions
- **THEN** system automatically selects appropriate language-specific prompt

#### Scenario: Multi-language diff
- **WHEN** a diff contains multiple programming languages
- **THEN** system applies appropriate prompt per file and aggregates results

#### Scenario: Fallback to general prompt
- **WHEN** no language-specific prompt exists for detected language
- **THEN** system falls back to general code review prompt

### Requirement: Review-Type Specific Prompts
The system SHALL provide specialized prompts for different review types: security, performance, style, architecture, and general.

#### Scenario: Security review focus
- **WHEN** user selects security review type
- **THEN** prompt emphasizes security vulnerabilities, exploits, and security best practices

#### Scenario: Performance review focus
- **WHEN** user selects performance review type
- **THEN** prompt emphasizes algorithmic complexity, resource usage, and optimization opportunities

#### Scenario: Style review focus
- **WHEN** user selects style review type
- **THEN** prompt emphasizes code readability, naming conventions, and style guide compliance

#### Scenario: Combined review types
- **WHEN** user selects multiple review types (e.g., security + performance)
- **THEN** prompt combines instructions from all selected types

### Requirement: Prompt Configuration
The system SHALL support user-level and project-level configuration for prompt customization via configuration files and environment variables.

#### Scenario: Load user configuration
- **WHEN** user has a config file in home directory (~/.code-review-bot/config.yaml)
- **THEN** system loads user preferences for default prompts and settings

#### Scenario: Load project configuration
- **WHEN** a project has a config file (.code-review-bot.yaml in repo root)
- **THEN** system loads project-specific prompt preferences

#### Scenario: Configuration precedence
- **WHEN** both user and project configurations exist
- **THEN** project configuration overrides user configuration

#### Scenario: Environment variable override
- **WHEN** environment variables are set (e.g., CODE_REVIEW_PROMPT=python-security)
- **THEN** environment variables override file-based configuration

### Requirement: Prompt Variable Interpolation
The system SHALL support variable interpolation in prompt templates with required and optional variables, default values, and validation.

#### Scenario: Required variable provided
- **WHEN** all required variables are provided for rendering
- **THEN** prompt renders successfully with interpolated values

#### Scenario: Required variable missing
- **WHEN** a required variable is not provided
- **THEN** system raises an error specifying the missing variable

#### Scenario: Optional variable with default
- **WHEN** an optional variable is not provided
- **THEN** system uses the default value specified in template

#### Scenario: Variable type validation
- **WHEN** a variable has type constraints (e.g., integer, enum)
- **THEN** system validates provided value matches expected type

### Requirement: Prompt Optimization Tools
The system SHALL provide tools for optimizing prompts including length reduction, token efficiency analysis, and context window fitting.

#### Scenario: Analyze prompt efficiency
- **WHEN** user runs prompt analysis on a template
- **THEN** system reports token count, efficiency score, and optimization suggestions

#### Scenario: Truncate prompt to fit context
- **WHEN** a prompt exceeds context window and truncation is requested
- **THEN** system intelligently truncates while preserving critical instructions

#### Scenario: Suggest prompt improvements
- **WHEN** user requests prompt optimization suggestions
- **THEN** system analyzes prompt and suggests ways to reduce tokens while maintaining clarity

### Requirement: Prompt Testing Framework
The system SHALL provide a testing framework for evaluating prompt effectiveness with sample diffs, expected patterns, and quality metrics.

#### Scenario: Run prompt test suite
- **WHEN** user executes prompt tests
- **THEN** system runs all test cases and reports pass/fail with metrics

#### Scenario: Test prompt coverage
- **WHEN** a prompt test includes a sample diff
- **THEN** system verifies the generated review addresses all changed code sections

#### Scenario: Test prompt specificity
- **WHEN** a prompt test evaluates review output
- **THEN** system measures specificity (concrete suggestions vs vague feedback)

#### Scenario: Compare prompt variants
- **WHEN** user runs A/B test between two prompt versions
- **THEN** system generates reviews with both prompts and compares quality metrics

### Requirement: Prompt Preview and Debugging
The system SHALL provide tools for previewing assembled prompts and debugging prompt composition issues.

#### Scenario: Preview final prompt
- **WHEN** user requests prompt preview before sending to LLM
- **THEN** system displays the fully assembled prompt with all variables interpolated

#### Scenario: Show composition layers
- **WHEN** user requests verbose prompt inspection
- **THEN** system shows each composition layer and how they combine

#### Scenario: Validate prompt before use
- **WHEN** user validates a prompt template
- **THEN** system checks for syntax errors, missing variables, and configuration issues

#### Scenario: Debug prompt rendering
- **WHEN** prompt rendering fails
- **THEN** system provides detailed error message with problematic section and suggested fix

### Requirement: Framework-Specific Prompts
The system SHALL support framework-aware prompts for popular frameworks (React, Vue, Django, FastAPI, Express, Spring Boot).

#### Scenario: Detect framework from diff
- **WHEN** a diff contains framework-specific patterns or imports
- **THEN** system automatically selects appropriate framework-specific prompt

#### Scenario: Framework best practices
- **WHEN** a framework-specific prompt is used
- **THEN** review includes framework-specific best practices and common pitfalls

#### Scenario: Framework version awareness
- **WHEN** framework version is specified in configuration
- **THEN** prompt includes version-specific guidance (e.g., React Hooks vs Class Components)

### Requirement: Prompt Caching
The system SHALL cache assembled prompts to improve performance for repeated prompt compositions.

#### Scenario: Cache assembled prompt
- **WHEN** a prompt is assembled from multiple layers
- **THEN** system caches the result with cache key based on composition parameters

#### Scenario: Retrieve cached prompt
- **WHEN** the same prompt composition is requested again
- **THEN** system returns cached prompt without re-assembly

#### Scenario: Cache invalidation
- **WHEN** a prompt template file is modified
- **THEN** system invalidates related cached prompts

#### Scenario: Cache TTL expiration
- **WHEN** a cached prompt exceeds time-to-live (default 1 hour)
- **THEN** system re-assembles prompt on next request

### Requirement: Prompt Documentation
The system SHALL provide comprehensive documentation for prompt authoring, best practices, and contribution guidelines.

#### Scenario: Prompt template schema documentation
- **WHEN** user views prompt documentation
- **THEN** documentation includes complete YAML schema with examples

#### Scenario: Best practices guide
- **WHEN** user reads prompt authoring guide
- **THEN** guide includes best practices for clarity, specificity, and token efficiency

#### Scenario: Example prompts
- **WHEN** user explores example prompts
- **THEN** examples cover common scenarios with annotations explaining design choices

### Requirement: Custom Prompt Paths
The system SHALL allow users to specify custom prompt directories and individual prompt files via CLI flags and configuration.

#### Scenario: Custom prompt directory
- **WHEN** user specifies custom prompt directory via --prompts-dir flag
- **THEN** system loads prompts from specified directory in addition to built-in prompts

#### Scenario: Custom prompt file
- **WHEN** user specifies custom prompt file via --prompt-file flag
- **THEN** system uses specified file instead of auto-discovery

#### Scenario: Custom prompt precedence
- **WHEN** custom and built-in prompts have same name
- **THEN** custom prompt takes precedence

### Requirement: Prompt Metrics and Analytics
The system SHALL optionally collect metrics on prompt usage and effectiveness (opt-in, privacy-first).

#### Scenario: Opt-in analytics
- **WHEN** user enables analytics in configuration
- **THEN** system collects local metrics on prompt usage and effectiveness

#### Scenario: Analytics disabled by default
- **WHEN** user has not explicitly enabled analytics
- **THEN** system does not collect any usage metrics

#### Scenario: View prompt statistics
- **WHEN** user requests prompt statistics
- **THEN** system displays usage counts, average token counts, and effectiveness scores

#### Scenario: Export analytics data
- **WHEN** user exports analytics data
- **THEN** system provides JSON export of collected metrics

