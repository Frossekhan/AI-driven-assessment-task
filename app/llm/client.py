from app.core.config import settings
from typing import Any, Dict

class LLMClient:
    def __init__(self):
        self.provider = settings.LLM_PROVIDER

    def generate(self, prompt: str) -> str:
        # Mocked LLM for local dev/test
        # A real implementation would call OpenAI / Anthropic / other provider
        return f"MOCKED_RESPONSE: {prompt[:200]}"

    def generate_structured(self, prompt: str) -> Dict[str, Any]:
        # Return a mocked structured response
        return {"text": self.generate(prompt)}
