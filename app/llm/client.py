import json
import logging
import time
from typing import Any, Dict, Optional, Type, TypeVar
from urllib import request

from pydantic import BaseModel, ValidationError

from app.core.config import settings

logger = logging.getLogger(__name__)
ModelT = TypeVar("ModelT", bound=BaseModel)


class LLMUnavailable(RuntimeError):
    pass

class LLMClient:
    def __init__(self):
        self.provider = settings.LLM_PROVIDER.lower()

    def generate(self, prompt: str, system: str = "You are a careful candidate intelligence assistant.") -> str:
        if self.provider in {"mock", "test"}:
            raise LLMUnavailable("LLM provider is not configured for production")
        if self.provider not in {"openai", "compatible", "openai-compatible"}:
            raise LLMUnavailable(f"Unsupported LLM provider: {self.provider}")
        if not settings.LLM_API_KEY:
            raise LLMUnavailable("LLM_API_KEY is missing")
        body = json.dumps({"model": settings.LLM_MODEL, "temperature": 0.1, "response_format": {"type": "json_object"}, "messages": [{"role": "system", "content": system}, {"role": "user", "content": prompt}]}).encode()
        endpoint = settings.LLM_BASE_URL.rstrip("/") + "/chat/completions"
        last_error: Optional[Exception] = None
        for attempt in range(settings.LLM_MAX_RETRIES + 1):
            try:
                req = request.Request(endpoint, data=body, headers={"Authorization": f"Bearer {settings.LLM_API_KEY}", "Content-Type": "application/json"})
                with request.urlopen(req, timeout=settings.LLM_TIMEOUT_SECONDS) as response:
                    payload = json.loads(response.read().decode())
                return payload["choices"][0]["message"]["content"]
            except Exception as exc:
                last_error = exc
                if attempt < settings.LLM_MAX_RETRIES:
                    time.sleep(0.25 * (attempt + 1))
        logger.exception("LLM provider failed after retries")
        raise LLMUnavailable("LLM provider request failed") from last_error

    def generate_structured(self, prompt: str, schema: Optional[Type[ModelT]] = None, system: str = "You are a careful candidate intelligence assistant.") -> Any:
        raw = self.generate(prompt, system=system)
        if schema is None:
            return json.loads(raw)
        try:
            return schema.model_validate_json(raw)
        except (ValidationError, ValueError, TypeError) as exc:
            logger.warning("LLM returned invalid structured output: %s", exc)
            raise LLMUnavailable("LLM returned invalid structured output") from exc
