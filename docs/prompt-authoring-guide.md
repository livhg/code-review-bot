# Prompt Authoring Guide

This guide explains how to create and optimize prompt templates for the code review bot.

## Table of Contents

- [Template Format](#template-format)
- [Best Practices](#best-practices)
- [Variable System](#variable-system)
- [Prompt Composition](#prompt-composition)
- [Testing Prompts](#testing-prompts)
- [Examples](#examples)

## Template Format

Prompt templates are YAML files with the following structure:

```yaml
version: "1.0"

metadata:
  name: "prompt-name"
  version: "1.0.0"
  description: "Brief description"
  language: "python"  # Optional
  framework: "django"  # Optional
  review_type: "security"  # Optional
  author: "your-name"
  tags:
    - "tag1"
    - "tag2"
  extends: "base-prompt"  # Optional

system_prompt: |
  You are an expert code reviewer...
  
  Focus areas:
  - Area 1
  - Area 2

user_prompt_template: |
  Please review the following code:
  
  {diff_content}
  
  {additional_context}

variables:
  diff_content:
    type: string
    required: true
    description: "Git diff to review"
  additional_context:
    type: string
    required: false
    default: ""
    description: "Extra context"

settings:
  max_tokens: 4000
  temperature: 0.3
  tone: "professional"
```

### Required Fields

- `version`: Template format version (currently "1.0")
- `metadata.name`: Unique prompt name (kebab-case)
- `metadata.version`: Semantic version (MAJOR.MINOR.PATCH)
- `system_prompt`: System prompt defining the reviewer's role
- `user_prompt_template`: User prompt template with variables

### Optional Fields

- `metadata.description`: Human-readable description
- `metadata.language`: Target programming language
- `metadata.framework`: Target framework
- `metadata.review_type`: Type of review (security, performance, etc.)
- `metadata.extends`: Base prompt to extend
- `variables`: Variable definitions
- `settings`: Prompt behavior settings

## Best Practices

### 1. Clear Role Definition

Start with a clear definition of the reviewer's role:

```yaml
system_prompt: |
  You are an expert Python security reviewer with 10+ years of experience.
  Your specialty is identifying SQL injection, XSS, and authentication vulnerabilities.
```

### 2. Specific Focus Areas

List specific areas the reviewer should focus on:

```yaml
system_prompt: |
  Focus Areas:
  - SQL injection vulnerabilities
  - XSS prevention
  - Authentication bypass
  - Cryptographic weaknesses
```

### 3. Output Format

Specify the exact output format you want:

```yaml
system_prompt: |
  Output Format:
  For each issue:
  1. **Severity**: Critical/High/Medium/Low
  2. **Location**: file:line
  3. **Issue**: Clear description
  4. **Fix**: Specific recommendation with code example
```

### 4. Examples in Prompts

Include examples of good and bad patterns:

```yaml
system_prompt: |
  Common Anti-patterns:
  - Using `var` instead of `let`/`const`
  - Not handling promise rejections
  - Comparing with `==` instead of `===`
```

### 5. Token Efficiency

Keep prompts concise while maintaining clarity:

- Use bullet points instead of paragraphs
- Avoid repetition
- Focus on actionable guidance
- Use abbreviations where clear (e.g., "XSS" vs "Cross-Site Scripting")

### 6. Professional Tone

Maintain a constructive, educational tone:

```yaml
system_prompt: |
  Tone Guidelines:
  - Be constructive, not critical
  - Explain the "why" behind recommendations
  - Acknowledge good practices when observed
  - Provide learning resources when relevant
```

## Variable System

### Variable Types

Supported variable types:

- `string`: Text content
- `integer`: Whole numbers
- `float`: Decimal numbers
- `boolean`: true/false
- `list`: Array of values
- `dict`: Key-value pairs

### Required vs Optional

```yaml
variables:
  diff_content:
    type: string
    required: true  # Must be provided
    description: "The code diff"
    
  context:
    type: string
    required: false  # Optional
    default: ""  # Default value if not provided
    description: "Additional context"
```

### Using Variables

Reference variables in templates with `{variable_name}`:

```yaml
user_prompt_template: |
  Review this {language} code:
  
  {diff_content}
  
  Focus on: {focus_areas}
```

## Prompt Composition

### Extending Base Prompts

Create specialized prompts by extending base prompts:

```yaml
metadata:
  name: "python-security"
  extends: "python-base"  # Inherits from python-base

system_prompt: |
  Additional security-specific instructions...
```

### Composition Hierarchy

Prompts compose in this order:

1. Base prompt (general code review)
2. Language prompt (Python-specific)
3. Framework prompt (Django-specific)
4. Review type prompt (security-focused)

Each layer adds or overrides instructions from previous layers.

### When to Extend

- **Extend** when you want to add to existing instructions
- **Create new** when the review approach is fundamentally different

## Testing Prompts

### Validation

Validate your prompt before use:

```bash
code-review validate-prompt my-prompt
```

### Test with Sample Diff

Test with a real diff:

```bash
code-review validate-prompt my-prompt --diff-file sample.diff
```

### Preview Output

Preview the rendered prompt:

```bash
git diff | code-review review --prompt my-prompt --preview
```

### A/B Testing

Compare two prompt versions:

1. Create two versions (e.g., `prompt-v1.yaml`, `prompt-v2.yaml`)
2. Run both on the same diff
3. Compare quality of reviews

### Quality Metrics

Evaluate prompts on:

- **Coverage**: Does it address all changed code?
- **Specificity**: Are suggestions concrete and actionable?
- **Accuracy**: Are identified issues real problems?
- **Tone**: Is feedback constructive?
- **Token Efficiency**: Is it concise without losing quality?

## Examples

### Example 1: Simple Language Prompt

```yaml
version: "1.0"

metadata:
  name: "go-base"
  version: "1.0.0"
  description: "Go language code review"
  language: "go"

system_prompt: |
  You are an expert Go code reviewer.
  
  Focus on:
  - Idiomatic Go patterns
  - Error handling
  - Goroutine safety
  - Interface usage
  
  Common issues:
  - Not checking errors
  - Goroutine leaks
  - Race conditions
  - Inefficient string concatenation

user_prompt_template: |
  Review this Go code:
  
  {diff_content}

variables:
  diff_content:
    type: string
    required: true
    description: "Git diff"
```

### Example 2: Security Review

```yaml
version: "1.0"

metadata:
  name: "security-review"
  version: "1.0.0"
  description: "Security-focused review"
  review_type: "security"

system_prompt: |
  You are a security expert specializing in vulnerability detection.
  
  OWASP Top 10 Focus:
  1. Broken Access Control
  2. Cryptographic Failures
  3. Injection
  4. Insecure Design
  5. Security Misconfiguration
  
  For each vulnerability:
  - Severity: Critical/High/Medium/Low
  - Attack scenario
  - Secure alternative
  - Code example

user_prompt_template: |
  Security review of:
  
  {diff_content}
  
  Threat model: {threat_model}

variables:
  diff_content:
    type: string
    required: true
    description: "Code diff"
  threat_model:
    type: string
    required: false
    default: "Web application with user authentication"
    description: "Threat model context"
```

### Example 3: Framework-Specific

```yaml
version: "1.0"

metadata:
  name: "python-fastapi"
  version: "1.0.0"
  description: "FastAPI framework review"
  language: "python"
  framework: "fastapi"
  extends: "python-base"

system_prompt: |
  FastAPI-specific focus:
  
  - Dependency injection usage
  - Pydantic model validation
  - Async endpoint patterns
  - Background tasks
  - Security (OAuth2, JWT)
  - OpenAPI documentation
  
  Best practices:
  - Use dependency injection for shared logic
  - Validate all inputs with Pydantic
  - Use async for I/O operations
  - Proper exception handling
  - Type hints for auto-documentation

user_prompt_template: |
  Review this FastAPI code:
  
  {diff_content}

variables:
  diff_content:
    type: string
    required: true
    description: "Code diff"
```

## Tips for Optimization

### 1. Iterate Based on Results

- Start with a basic prompt
- Review actual outputs
- Refine based on what's missing or excessive

### 2. Use Concrete Examples

Instead of:
> "Check for security issues"

Use:
> "Check for SQL injection (e.g., string concatenation in queries), XSS (e.g., unescaped user input in templates)"

### 3. Prioritize

Tell the LLM what's most important:

```yaml
system_prompt: |
  Priority order:
  1. Security vulnerabilities (highest)
  2. Logic errors
  3. Performance issues
  4. Style and readability (lowest)
```

### 4. Provide Context

Help the LLM understand the codebase:

```yaml
user_prompt_template: |
  Project context: {project_type}
  Scale: {user_scale}
  
  Code changes:
  {diff_content}
```

### 5. Request Structured Output

Ask for consistent formatting:

```yaml
system_prompt: |
  Format each finding as:
  
  ### [Severity] Issue Title
  **File**: path/to/file.py:42
  **Problem**: Description
  **Fix**: Recommendation
  ```python
  # Code example
  ```
```

## Contributing Prompts

To contribute a prompt to the project:

1. Create your prompt following this guide
2. Test thoroughly with diverse code samples
3. Document any special considerations
4. Submit a pull request with:
   - The prompt YAML file
   - Test cases
   - Example outputs
   - Rationale for design choices

## Resources

- [OpenAI Prompt Engineering Guide](https://platform.openai.com/docs/guides/prompt-engineering)
- [Anthropic Prompt Engineering](https://docs.anthropic.com/claude/docs/prompt-engineering)
- [OWASP Top 10](https://owasp.org/www-project-top-ten/)
- [Code Review Best Practices](https://google.github.io/eng-practices/review/)

