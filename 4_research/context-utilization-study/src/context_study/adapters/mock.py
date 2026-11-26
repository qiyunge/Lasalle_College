"""Smoke-test adapter: deliberately extracts the target; NOT an LLM."""
import re

class MockSampler:
    async def sample_text(self, prompt: str) -> str:
        match = re.search(r"^TARGET_KEY: (\S+)$", prompt, re.MULTILINE)
        if not match:
            raise ValueError("TARGET_KEY not found")
        return match.group(1)
