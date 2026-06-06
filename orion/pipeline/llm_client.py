"""
ORION LLM Client — Groq (groq.com) via OpenAI-compatible API.

Fast inference on Llama / Mixtral models. Free tier available at console.groq.com.
All calls are logged for auditability. Retries with exponential backoff.
"""
from __future__ import annotations

import json
import logging
import time
from typing import Any, Dict, List, Optional

import httpx

from .config import Config

logger = logging.getLogger("orion.llm")


class GroqClient:
    """Thin wrapper around Groq's OpenAI-compatible REST endpoint."""

    def __init__(self, cfg: Config):
        self.cfg = cfg
        self._call_count = 0

    @property
    def calls_made(self) -> int:
        return self._call_count

    def chat(
        self,
        messages: List[Dict[str, str]],
        *,
        temperature: Optional[float] = None,
        max_tokens: Optional[int] = None,
    ) -> str:
        """
        Call Groq chat completions. Returns the assistant message text.
        Raises on non-2xx after retries.
        """
        payload: Dict[str, Any] = {
            "model": self.cfg.groq_model,
            "messages": messages,
            "temperature": temperature if temperature is not None else self.cfg.groq_temperature,
            "max_tokens": max_tokens or self.cfg.groq_max_tokens,
        }

        headers = {
            "Authorization": f"Bearer {self.cfg.groq_api_key}",
            "Content-Type": "application/json",
        }

        url = f"{self.cfg.groq_base_url}/chat/completions"
        last_exc: Optional[Exception] = None

        for attempt in range(3):
            try:
                logger.debug("LLM call attempt %d, model=%s", attempt + 1, self.cfg.groq_model)
                resp = httpx.post(url, json=payload, headers=headers, timeout=120)
                resp.raise_for_status()
                data = resp.json()
                content = data["choices"][0]["message"]["content"]
                self._call_count += 1
                logger.info(
                    "LLM call #%d OK — %d prompt tokens, %d completion tokens",
                    self._call_count,
                    data.get("usage", {}).get("prompt_tokens", 0),
                    data.get("usage", {}).get("completion_tokens", 0),
                )
                return content
            except httpx.HTTPStatusError as exc:
                logger.warning("HTTP %d on attempt %d: %s", exc.response.status_code, attempt + 1, exc)
                last_exc = exc
                if exc.response.status_code in (429, 500, 502, 503):
                    time.sleep(2 ** attempt)
                else:
                    raise
            except Exception as exc:
                logger.warning("LLM call failed attempt %d: %s", attempt + 1, exc)
                last_exc = exc
                time.sleep(2 ** attempt)

        raise RuntimeError(f"LLM call failed after 3 attempts: {last_exc}")

    def json_chat(
        self,
        system_prompt: str,
        user_prompt: str,
        *,
        temperature: float = 0.1,
    ) -> Dict[str, Any]:
        """
        Call Groq and parse the response as JSON.
        The system prompt must instruct the model to return only JSON.
        """
        messages = [
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": user_prompt},
        ]
        raw = self.chat(messages, temperature=temperature)

        # Strip markdown fences if present
        cleaned = raw.strip()
        if cleaned.startswith("```"):
            lines = cleaned.split("\n")
            inner = lines[1:-1] if lines[-1].strip() == "```" else lines[1:]
            cleaned = "\n".join(inner)

        try:
            return json.loads(cleaned)
        except json.JSONDecodeError as exc:
            logger.error("Failed to parse LLM JSON response: %s\nRaw: %s", exc, raw[:500])
            raise ValueError(f"LLM returned non-JSON: {exc}") from exc
