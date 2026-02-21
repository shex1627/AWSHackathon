"""Base agent class wrapping AWS Bedrock via the Converse API."""

from __future__ import annotations

import asyncio
import json
import logging
import os
import re
from abc import ABC, abstractmethod
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

import boto3

from app.core.config import get_settings

logger = logging.getLogger(__name__)

_DUMP_DIR = Path(__file__).resolve().parents[2] / "data" / "llm_dumps"
_DUMP_DIR.mkdir(parents=True, exist_ok=True)


def _dump_raw(agent_name: str, prompt: str, raw_output: str, error: str | None = None) -> None:
    """Write raw LLM prompt+output to a timestamped file for debugging."""
    ts = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%S_%f")
    tag = "error" if error else "ok"
    filename = f"{ts}_{agent_name}_{tag}.txt"
    path = _DUMP_DIR / filename
    sep = "=" * 72
    parts = [
        f"AGENT: {agent_name}",
        f"TIMESTAMP: {ts}",
        f"STATUS: {tag}",
        sep,
        "PROMPT:",
        sep,
        prompt,
        sep,
        "RAW LLM OUTPUT:",
        sep,
        raw_output,
    ]
    if error:
        parts += [sep, "PARSE ERROR:", sep, error]
    path.write_text("\n".join(parts), encoding="utf-8")
    logger.debug("Dumped raw LLM output to %s", path)


class BaseAgent(ABC):
    """Abstract base for all Pomodorino agents.

    Subclasses implement ``execute()``; this class provides LLM calling,
    JSON parsing, validation, and retry helpers.
    """

    def __init__(self, system_prompt: str) -> None:
        self.system_prompt = system_prompt
        settings = get_settings()
        self._model_id = settings.bedrock_model_id
        client_kwargs = {"region_name": settings.aws_default_region}
        if settings.aws_access_key_id:
            client_kwargs["aws_access_key_id"] = settings.aws_access_key_id
            client_kwargs["aws_secret_access_key"] = settings.aws_secret_access_key
        if settings.aws_session_token:
            client_kwargs["aws_session_token"] = settings.aws_session_token
        self._client = boto3.client("bedrock-runtime", **client_kwargs)

    # ------------------------------------------------------------------
    # Abstract interface
    # ------------------------------------------------------------------

    @abstractmethod
    async def execute(self, input_data: dict) -> dict:
        """Run the agent. Each subclass defines its own logic."""
        ...

    # ------------------------------------------------------------------
    # LLM helpers
    # ------------------------------------------------------------------

    def _call_llm(
        self,
        user_prompt: str,
        max_tokens: int = 4096,
        temperature: float = 0.7,
    ) -> str:
        """Send a single request to Bedrock Converse and return the text."""
        response = self._client.converse(
            modelId=self._model_id,
            system=[{"text": self.system_prompt}],
            messages=[
                {"role": "user", "content": [{"text": user_prompt}]},
            ],
            inferenceConfig={
                "maxTokens": max_tokens,
                "temperature": temperature,
            },
        )
        return response["output"]["message"]["content"][0]["text"]

    # ------------------------------------------------------------------
    # JSON parsing
    # ------------------------------------------------------------------

    @staticmethod
    def _parse_json(raw_text: str) -> Any:
        """Extract and parse JSON from LLM output.

        Handles:
        - ```json ... ``` fenced blocks
        - Bare JSON objects / arrays
        - JSON with leading/trailing prose
        """
        # Try fenced code block first
        fence_match = re.search(r"```(?:json)?\s*\n?(.*?)```", raw_text, re.DOTALL)
        if fence_match:
            return json.loads(fence_match.group(1).strip(), strict=False)

        # Try to find the outermost { ... } or [ ... ]
        for open_char, close_char in [("{", "}"), ("[", "]")]:
            start = raw_text.find(open_char)
            if start == -1:
                continue
            # Walk backwards from end to find the matching close
            end = raw_text.rfind(close_char)
            if end > start:
                return json.loads(raw_text[start : end + 1], strict=False)

        # Last resort – try the whole string
        return json.loads(raw_text.strip(), strict=False)

    # ------------------------------------------------------------------
    # Validation
    # ------------------------------------------------------------------

    @staticmethod
    def _validate_output(data: dict, required_fields: list[str]) -> bool:
        """Return True if *data* is a dict containing all *required_fields*."""
        if not isinstance(data, dict):
            return False
        return all(field in data for field in required_fields)

    # ------------------------------------------------------------------
    # Call-with-retry
    # ------------------------------------------------------------------

    def _call_with_retry(
        self,
        user_prompt: str,
        required_fields: list[str],
        max_tokens: int = 4096,
        temperature: float = 0.7,
        max_retries: int = 2,
    ) -> dict:
        """Call the LLM, parse JSON, validate required fields.

        Retries up to *max_retries* times on parse/validation failures.
        The retry prompt appends the error so the model can self-correct.
        """
        last_error: Exception | None = None
        prompt = user_prompt

        agent_name = self.__class__.__name__

        for attempt in range(1 + max_retries):
            raw = ""
            try:
                raw = self._call_llm(prompt, max_tokens=max_tokens, temperature=temperature)
                data = self._parse_json(raw)

                if required_fields and not self._validate_output(data, required_fields):
                    missing = [f for f in required_fields if f not in data]
                    raise ValueError(f"Missing required fields: {missing}")

                _dump_raw(agent_name, prompt, raw)
                return data  # type: ignore[return-value]

            except (json.JSONDecodeError, ValueError) as exc:
                _dump_raw(agent_name, prompt, raw, error=str(exc))
                last_error = exc
                logger.warning(
                    "Attempt %d/%d failed: %s",
                    attempt + 1,
                    1 + max_retries,
                    exc,
                )
                # Build a retry prompt that includes the error
                prompt = (
                    f"{user_prompt}\n\n"
                    f"Your previous response could not be parsed. "
                    f"Error: {exc}\n"
                    f"Please respond with ONLY valid JSON containing "
                    f"these keys: {required_fields}"
                )

        raise RuntimeError(
            f"Failed after {1 + max_retries} attempts. Last error: {last_error}"
        )

    async def _acall_with_retry(
        self,
        user_prompt: str,
        required_fields: list[str],
        max_tokens: int = 4096,
        temperature: float = 0.7,
        max_retries: int = 2,
    ) -> dict:
        """Async wrapper — runs _call_with_retry in a thread so it doesn't block the event loop."""
        return await asyncio.to_thread(
            self._call_with_retry,
            user_prompt,
            required_fields,
            max_tokens,
            temperature,
            max_retries,
        )
