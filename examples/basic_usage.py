"""Basic usage example for code review bot."""

import asyncio

from code_review_bot.llm import GeminiProvider


async def main() -> None:
    """Run a simple code review example."""
    # Initialize provider (loads API key from GEMINI_API_KEY env var)
    async with GeminiProvider() as provider:
        # Sample code to review
        code_diff = """
diff --git a/example.py b/example.py
+++ b/example.py
@@ -1,3 +1,5 @@
 def calculate_total(items):
+    if not items:
+        return 0
     total = 0
     for item in items:
         total += item['price']
"""

        prompt = f"Please review this code change:\n\n{code_diff}"

        print("Generating code review...")
        print("-" * 80)

        # Non-streaming generation
        response = await provider.generate(prompt)
        print(response.text)
        print("-" * 80)
        print(f"Tokens used: {response.total_tokens}")
        print(f"  Prompt: {response.prompt_tokens}")
        print(f"  Completion: {response.completion_tokens}")


async def streaming_example() -> None:
    """Example of streaming generation."""
    async with GeminiProvider() as provider:
        prompt = "Review this function:\n\ndef add(a, b):\n    return a + b"

        print("Streaming code review...")
        print("-" * 80)

        # Streaming generation
        async for chunk in provider.generate_stream(prompt):
            print(chunk, end="", flush=True)

        print("\n" + "-" * 80)


if __name__ == "__main__":
    # Run non-streaming example
    asyncio.run(main())

    # Run streaming example
    # asyncio.run(streaming_example())

