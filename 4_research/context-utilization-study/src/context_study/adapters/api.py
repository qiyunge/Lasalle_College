"""Direct OpenAI-compatible API backend (cloud or local vLLM)."""
import os
from openai import AsyncOpenAI

class APISampler:
    def __init__(self, config):
        api = config.get("api", {})
        self.model = api.get("model", "qwen-1.5b")
        self.client = AsyncOpenAI(
            api_key=os.getenv(api.get("api_key_env", "OPENAI_API_KEY"), "EMPTY"),
            base_url=api.get("base_url") or os.getenv("OPENAI_BASE_URL") or None,
            timeout=api.get("timeout_seconds", 60),
            max_retries=api.get("max_retries", 2),
        )
        self.temperature = api.get("temperature", 0)
        self.max_tokens = api.get("max_tokens", 64)

    async def sample_text(self, prompt: str) -> str:
        response = await self.client.chat.completions.create(
            model=self.model,
            messages=[{"role": "user", "content": prompt}],
            temperature=self.temperature,
            max_tokens=self.max_tokens,
        )
        self.last_usage = response.usage
        return response.choices[0].message.content or ""
