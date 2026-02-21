"""Quick smoke test for Phase 1-B: config + base agent.

Run:  cd backend && source .venv/bin/activate && python -m pytest tests/test_phase1b.py -v
"""

from __future__ import annotations

import json
from unittest.mock import MagicMock, patch

import pytest

# ---------------------------------------------------------------------------
# Config tests
# ---------------------------------------------------------------------------


def test_settings_defaults():
    """Settings should load with sensible defaults even without a .env."""
    from app.core.config import Settings

    s = Settings()
    assert s.aws_default_region == "us-west-2"
    assert "claude" in s.bedrock_model_id.lower() or "anthropic" in s.bedrock_model_id
    assert s.neo4j_username == "neo4j"
    assert s.app_env == "development"
    assert s.audio_storage_path == "./static/audio"


def test_get_settings_singleton():
    """get_settings() should return the same object."""
    from app.core.config import get_settings

    get_settings.cache_clear()
    a = get_settings()
    b = get_settings()
    assert a is b
    get_settings.cache_clear()


# ---------------------------------------------------------------------------
# BaseAgent tests
# ---------------------------------------------------------------------------

MOCK_BEDROCK_RESPONSE = {
    "output": {
        "message": {
            "content": [{"text": '```json\n{"name": "Alice", "age": 30}\n```'}]
        }
    }
}


class _TestAgent:
    """Concrete subclass for testing (avoids actual Bedrock calls)."""

    pass


@pytest.fixture()
def agent():
    with patch("app.agents.base.boto3") as mock_boto3:
        mock_client = MagicMock()
        mock_client.converse.return_value = MOCK_BEDROCK_RESPONSE
        mock_boto3.client.return_value = mock_client

        from app.agents.base import BaseAgent

        class ConcreteAgent(BaseAgent):
            async def execute(self, input_data: dict) -> dict:
                return self._call_with_retry(
                    json.dumps(input_data),
                    required_fields=["name", "age"],
                )

        ag = ConcreteAgent(system_prompt="You are a test agent.")
        yield ag


def test_call_llm(agent):
    """_call_llm should return the text from Bedrock."""
    text = agent._call_llm("Say hello")
    assert "Alice" in text


def test_parse_json_fenced():
    from app.agents.base import BaseAgent

    data = BaseAgent._parse_json('Here is the JSON:\n```json\n{"x": 1}\n```\nDone.')
    assert data == {"x": 1}


def test_parse_json_bare():
    from app.agents.base import BaseAgent

    data = BaseAgent._parse_json('Sure! {"x": 1}')
    assert data == {"x": 1}


def test_parse_json_array():
    from app.agents.base import BaseAgent

    data = BaseAgent._parse_json("Here: [1, 2, 3]")
    assert data == [1, 2, 3]


def test_validate_output():
    from app.agents.base import BaseAgent

    assert BaseAgent._validate_output({"a": 1, "b": 2}, ["a", "b"])
    assert not BaseAgent._validate_output({"a": 1}, ["a", "b"])
    assert not BaseAgent._validate_output([1, 2], ["a"])  # type: ignore[arg-type]


def test_call_with_retry_success(agent):
    """call_with_retry should parse the fenced JSON from Bedrock."""
    result = agent._call_with_retry(
        "Return JSON with name and age",
        required_fields=["name", "age"],
    )
    assert result == {"name": "Alice", "age": 30}


def test_call_with_retry_retries(agent):
    """Should retry on parse failure and succeed when fixed."""
    bad = {"output": {"message": {"content": [{"text": "not json at all"}]}}}
    good = MOCK_BEDROCK_RESPONSE

    agent._client.converse.side_effect = [bad, good]

    result = agent._call_with_retry(
        "Return JSON with name and age",
        required_fields=["name", "age"],
    )
    assert result == {"name": "Alice", "age": 30}
    assert agent._client.converse.call_count == 2


def test_call_with_retry_exhausted(agent):
    """Should raise after exhausting retries."""
    bad = {"output": {"message": {"content": [{"text": "nope"}]}}}
    agent._client.converse.return_value = bad

    with pytest.raises(RuntimeError, match="Failed after"):
        agent._call_with_retry(
            "Return JSON",
            required_fields=["name"],
            max_retries=1,
        )
