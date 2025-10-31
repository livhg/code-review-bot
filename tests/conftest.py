"""Pytest configuration and fixtures."""

import pytest
from pathlib import Path
from code_review_bot.prompts.models import PromptTemplate, PromptMetadata, PromptVariable, PromptVariableType


@pytest.fixture
def sample_prompt_template() -> PromptTemplate:
    """Create a sample prompt template for testing."""
    return PromptTemplate(
        version="1.0",
        metadata=PromptMetadata(
            name="test-prompt",
            version="1.0.0",
            description="Test prompt template",
            author="test",
        ),
        system_prompt="You are a test code reviewer.",
        user_prompt_template="Review this code:\n\n{diff_content}\n\n{context}",
        variables={
            "diff_content": PromptVariable(
                name="diff_content",
                type=PromptVariableType.STRING,
                required=True,
                description="The diff to review",
            ),
            "context": PromptVariable(
                name="context",
                type=PromptVariableType.STRING,
                required=False,
                default="",
                description="Additional context",
            ),
        },
    )


@pytest.fixture
def sample_diff() -> str:
    """Sample git diff for testing."""
    return """diff --git a/example.py b/example.py
index 1234567..abcdefg 100644
--- a/example.py
+++ b/example.py
@@ -1,5 +1,8 @@
 def calculate_sum(numbers):
-    total = 0
-    for num in numbers:
-        total += num
-    return total
+    # Use built-in sum function
+    return sum(numbers)
+
+def calculate_average(numbers):
+    if not numbers:
+        return 0
+    return sum(numbers) / len(numbers)
"""


@pytest.fixture
def temp_prompts_dir(tmp_path: Path) -> Path:
    """Create a temporary directory for prompt templates."""
    prompts_dir = tmp_path / "prompts"
    prompts_dir.mkdir()
    return prompts_dir
