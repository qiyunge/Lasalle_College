from typing import Protocol

class TextSampler(Protocol):
    async def sample_text(self, prompt: str) -> str: ...
