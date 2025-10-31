# Design: Prompt Engineering System

## Context
The code review bot's effectiveness depends entirely on prompt quality. We need a flexible, maintainable system for managing prompts that:
- Supports multiple programming languages and frameworks
- Allows customization without code changes
- Enables continuous prompt improvement through versioning
- Handles token limits across different LLM providers
- Provides tools for measuring and optimizing prompt effectiveness

**Stakeholders**: Bot users (developers), prompt engineers, maintainers

**Constraints**:
- Must work with multiple LLM providers (OpenAI, Anthropic, future additions)
- Token limits vary by provider (8K-200K tokens)
- Prompts must be version-controlled and reproducible
- System should be extensible for community contributions

## Goals / Non-Goals

**Goals**:
- Create a declarative, file-based prompt template system
- Support prompt composition (base + language + review-type)
- Enable easy prompt customization without code changes
- Provide token counting and optimization tools
- Build prompt testing and comparison framework
- Support prompt versioning for reproducibility

**Non-Goals**:
- Automatic prompt generation via LLMs (out of scope for v1)
- Real-time prompt learning/adaptation (future consideration)
- Prompt marketplace or sharing platform (future)
- GUI prompt editor (CLI-first approach)

## Decisions

### Decision 1: YAML for Prompt Templates
**Choice**: Use YAML for prompt template files

**Rationale**:
- Human-readable and easy to edit
- Supports multi-line strings naturally (critical for prompts)
- Good Python library support (PyYAML, ruamel.yaml)
- Allows comments for documentation
- Familiar to developers

**Alternatives considered**:
- TOML: Less intuitive for multi-line text, harder to read for long prompts
- JSON: No comments, poor multi-line support, less human-friendly
- Python files: More flexible but harder to validate, security concerns

**Template Structure**:
```yaml
version: "1.0"
metadata:
  name: "python-security-review"
  description: "Security-focused review for Python code"
  language: "python"
  review_type: "security"
  author: "code-review-bot"
  
system_prompt: |
  You are an expert code reviewer specializing in Python security.
  Your goal is to identify security vulnerabilities, potential exploits,
  and security best practices violations.
  
  Focus areas:
  - SQL injection, XSS, CSRF vulnerabilities
  - Authentication and authorization issues
  - Cryptography misuse
  - Input validation and sanitization
  - Dependency vulnerabilities
  
user_prompt_template: |
  Please review the following Python code changes for security issues:
  
  {diff_content}
  
  {additional_context}
  
  Provide specific, actionable feedback with:
  1. Severity level (Critical/High/Medium/Low)
  2. Exact location (file:line)
  3. Explanation of the issue
  4. Recommended fix with code example
  
variables:
  diff_content:
    required: true
    description: "The git diff to review"
  additional_context:
    required: false
    default: ""
    description: "Additional context or instructions"
    
settings:
  max_tokens: 4000
  temperature: 0.3
  tone: "professional"
```

### Decision 2: Hierarchical Prompt Composition
**Choice**: Implement a layered prompt composition system: base → language → framework → review-type

**Rationale**:
- Avoids duplication across similar prompts
- Allows mixing and matching concerns (e.g., "Python + Django + Security")
- Makes maintenance easier (update base prompt affects all derived prompts)
- Enables fine-grained customization

**Composition Strategy**:
```
Base Prompt (role, general instructions)
  ↓
Language Prompt (Python-specific patterns)
  ↓
Framework Prompt (Django-specific concerns)
  ↓
Review Type Prompt (security focus)
  ↓
Final Assembled Prompt
```

**Alternatives considered**:
- Flat prompts: Simpler but lots of duplication, harder to maintain
- Dynamic generation: More flexible but harder to debug and version
- Template inheritance only: Not flexible enough for multi-dimensional concerns

### Decision 3: Token Counting with Provider-Specific Tokenizers
**Choice**: Use `tiktoken` for OpenAI, Anthropic's tokenizer for Claude, with fallback estimation

**Rationale**:
- Accurate token counting prevents API errors and cost surprises
- Different providers use different tokenization schemes
- Need to optimize prompts to fit context windows

**Implementation**:
```python
class TokenCounter:
    def count_tokens(self, text: str, provider: str, model: str) -> int:
        if provider == "openai":
            encoding = tiktoken.encoding_for_model(model)
            return len(encoding.encode(text))
        elif provider == "anthropic":
            # Use Anthropic's tokenizer
            return anthropic.count_tokens(text)
        else:
            # Fallback: rough estimation (1 token ≈ 4 chars)
            return len(text) // 4
```

**Alternatives considered**:
- Single tokenizer: Inaccurate across providers
- No token counting: Risk of API errors and unexpected costs
- Server-side counting only: Adds latency, requires API calls

### Decision 4: Prompt Versioning with Semantic Versioning
**Choice**: Use semantic versioning (MAJOR.MINOR.PATCH) for prompts

**Rationale**:
- Reproducibility: Users can pin to specific prompt versions
- Evolution tracking: Clear history of prompt improvements
- Breaking changes: MAJOR version indicates significant prompt changes
- Compatibility: MINOR/PATCH for improvements that don't change behavior significantly

**Version Strategy**:
- MAJOR: Complete prompt rewrite, different review philosophy
- MINOR: New focus areas, additional instructions
- PATCH: Wording improvements, bug fixes

**Alternatives considered**:
- Git commit hashes: Less user-friendly, harder to communicate
- Date-based versioning: Doesn't convey compatibility information
- No versioning: Makes debugging and reproducibility difficult

### Decision 5: Prompt Testing Framework
**Choice**: Build a testing framework with sample diffs and expected review patterns

**Rationale**:
- Quality assurance: Ensure prompts produce consistent, high-quality reviews
- Regression prevention: Catch prompt degradation
- A/B testing: Compare prompt variants objectively
- Continuous improvement: Measure prompt effectiveness over time

**Test Structure**:
```python
class PromptTest:
    def __init__(self, name: str, diff: str, expected_patterns: List[str]):
        self.name = name
        self.diff = diff
        self.expected_patterns = expected_patterns
        
    def evaluate(self, review_output: str) -> PromptTestResult:
        # Check if review contains expected patterns
        # Measure: completeness, accuracy, tone, actionability
        pass
```

**Metrics**:
- Coverage: Does review address all changed code?
- Specificity: Are suggestions concrete and actionable?
- Accuracy: Are identified issues real problems?
- Tone: Is feedback constructive and professional?

## Risks / Trade-offs

### Risk: Prompt Complexity
**Risk**: Hierarchical composition might make prompts hard to debug
**Mitigation**: 
- Provide prompt preview/inspection command
- Add verbose logging for prompt assembly
- Create prompt debugging tools
- Document composition clearly

### Risk: Token Limit Variations
**Risk**: Same prompt might work for Claude (200K) but fail for GPT-4 (8K)
**Mitigation**:
- Implement automatic prompt truncation strategies
- Warn users when approaching limits
- Provide model-specific prompt variants
- Smart diff chunking for large changes

### Risk: Prompt Quality Measurement
**Risk**: Subjective nature of "good" code review makes automated testing difficult
**Mitigation**:
- Start with objective metrics (coverage, specificity)
- Build test suite with clear good/bad examples
- Iterate based on user feedback
- Consider human evaluation for key prompts

### Trade-off: Flexibility vs Simplicity
**Trade-off**: More composition options = more complexity
**Decision**: Start simple (base + language), add layers as needed
**Rationale**: YAGNI principle - build complexity only when proven necessary

## Migration Plan

**Phase 1: Foundation (Week 1-2)**
1. Implement basic template loader and parser
2. Create 3-5 base prompts (general, security, performance)
3. Add token counting utilities
4. Basic CLI integration

**Phase 2: Expansion (Week 3-4)**
1. Add language-specific prompts (Python, JavaScript, TypeScript)
2. Implement prompt composition system
3. Build prompt testing framework
4. Add configuration system

**Phase 3: Optimization (Week 5-6)**
1. Create prompt optimization tools
2. Add A/B testing capabilities
3. Build prompt comparison utilities
4. Documentation and examples

**Rollback Strategy**:
- Prompts are data files, easy to revert via git
- Version pinning allows users to stay on working versions
- No database migrations or schema changes required

## Open Questions

1. **Prompt Sharing**: Should we support community-contributed prompts? If yes, how to validate quality?
   - *Deferred to v2*: Start with curated prompts, add community features later

2. **Dynamic Prompt Adaptation**: Should prompts adapt based on review history or user feedback?
   - *Future consideration*: Interesting but complex, needs more research

3. **Multi-language Diffs**: How to handle diffs with multiple languages in one PR?
   - *Solution*: Detect languages per file, use appropriate prompt per file, aggregate results

4. **Prompt Caching**: Should we cache assembled prompts to improve performance?
   - *Yes*: Implement simple in-memory cache with TTL

5. **Prompt Analytics**: Should we collect metrics on prompt usage and effectiveness?
   - *Privacy-first approach*: Optional opt-in analytics, local-only by default

