"""Optional real LLM classification provider.

The provider is opt-in. When no API key is configured, callers must use the
explicit rule-based prototype path and disclose that fact to users.
"""
from __future__ import annotations

import json
import os
from typing import Any, Dict

import httpx


class LLMConfigurationError(RuntimeError):
    pass


class LLMInferenceError(RuntimeError):
    pass


class LLMClassifier:
    def __init__(self) -> None:
        self.api_key = os.getenv("OPENAI_API_KEY", "").strip()
        self.model = os.getenv("OPENAI_MODEL", "gpt-4o-mini").strip()
        self.enabled = bool(self.api_key) and os.getenv("ENABLE_LLM_CLASSIFICATION", "false").lower() in {"1", "true", "yes"}

    def status(self) -> Dict[str, Any]:
        return {
            "enabled": self.enabled,
            "provider": "openai" if self.enabled else "none",
            "model": self.model if self.enabled else None,
        }

    async def classify(self, text: str) -> Dict[str, Any]:
        if not self.enabled:
            raise LLMConfigurationError("LLM classification is disabled or OPENAI_API_KEY is not configured.")

        schema = {
            "cybersecurity_relevant": "boolean",
            "attack_type": "string",
            "affected_industry": "string",
            "event_significance": "integer 0 through 5",
            "location": "string or Unknown",
            "confidence": "number 0 through 1",
        }
        payload = {
            "model": self.model,
            "temperature": 0,
            "response_format": {"type": "json_object"},
            "messages": [
                {"role": "system", "content": "Classify cybersecurity reporting. Return only JSON matching this schema: " + json.dumps(schema)},
                {"role": "user", "content": text[:20000]},
            ],
        }
        headers = {"Authorization": f"Bearer {self.api_key}", "Content-Type": "application/json"}
        try:
            async with httpx.AsyncClient(timeout=httpx.Timeout(30.0, connect=5.0)) as client:
                response = await client.post("https://api.openai.com/v1/chat/completions", json=payload, headers=headers)
                response.raise_for_status()
                content = response.json()["choices"][0]["message"]["content"]
                result = json.loads(content)
        except (httpx.HTTPError, KeyError, IndexError, json.JSONDecodeError) as exc:
            raise LLMInferenceError("The configured LLM could not return a valid structured classification.") from exc

        significance = int(result.get("event_significance", 0))
        confidence = float(result.get("confidence", 0.0))
        if not 0 <= significance <= 5 or not 0 <= confidence <= 1:
            raise LLMInferenceError("The LLM returned values outside the supported schema bounds.")
        return {
            "cybersecurity_relevant": bool(result.get("cybersecurity_relevant", False)),
            "attack_type": str(result.get("attack_type", "Unknown")),
            "affected_industry": str(result.get("affected_industry", "Unknown")),
            "event_significance": significance,
            "location": str(result.get("location", "Unknown")),
            "confidence": confidence,
            "provider": "openai",
            "model": self.model,
        }


llm_classifier = LLMClassifier()
