"""Tests for Phase 2-B: all 5 agents (mocked Bedrock + MiniMax)."""

from __future__ import annotations

import json
from unittest.mock import MagicMock, patch

import pytest


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------

def _make_bedrock_response(payload: dict | list) -> dict:
    """Wrap a Python object as a faked Bedrock converse() response."""
    text = json.dumps(payload)
    return {
        "output": {"message": {"content": [{"text": text}]}}
    }


@pytest.fixture()
def mock_boto3():
    with patch("app.agents.base.boto3") as m:
        mock_client = MagicMock()
        m.client.return_value = mock_client
        yield mock_client


# ---------------------------------------------------------------------------
# DiscoveryAgent
# ---------------------------------------------------------------------------

DISCOVERY_OUTPUT = {
    "concepts": [
        {"name": "Knife Skills", "description": "Basic cutting techniques", "difficulty": 2, "domain": "Cooking", "domain_color": "#22C55E"},
        {"name": "Heat Control", "description": "Managing cooking temperatures", "difficulty": 3, "domain": "Cooking", "domain_color": "#22C55E"},
    ],
    "edges": [
        {"source": "Knife Skills", "target": "Heat Control", "type": "RELATED_TO", "strength": 0.7}
    ],
    "resources": [
        {"title": "Knife Skills 101", "type": "video", "url": "", "duration_minutes": 8, "concept_name": "Knife Skills", "image_url": None}
    ],
}


@pytest.mark.asyncio
async def test_discovery_agent(mock_boto3):
    mock_boto3.converse.return_value = _make_bedrock_response(DISCOVERY_OUTPUT)

    from app.agents.discovery import DiscoveryAgent

    agent = DiscoveryAgent()
    result = await agent.execute({"interest": "cooking", "context_graph": None, "clarification": None})

    assert "concepts" in result
    assert "edges" in result
    assert "resources" in result
    assert len(result["concepts"]) == 2
    # IDs should be assigned
    assert all("id" in c for c in result["concepts"])
    # Edges should have source_id / target_id
    assert result["edges"][0]["source_id"] is not None
    assert result["edges"][0]["target_id"] is not None
    # Resources should have id and concept_id
    assert result["resources"][0]["id"] is not None
    assert result["resources"][0]["concept_id"] is not None


# ---------------------------------------------------------------------------
# GenerationAgent
# ---------------------------------------------------------------------------

GENERATION_OUTPUT = {
    "content_md": "# Heat Control\n\nHeat control is the foundation...",
    "format": "article",
    "image_urls": [],
    "key_concepts": ["conduction", "convection", "radiation"],
}


@pytest.mark.asyncio
async def test_generation_agent(mock_boto3):
    mock_boto3.converse.return_value = _make_bedrock_response(GENERATION_OUTPUT)

    from app.agents.generation import GenerationAgent

    agent = GenerationAgent()
    result = await agent.execute({
        "concept": {"id": "c1", "name": "Heat Control", "description": "Managing temps", "difficulty": 3, "domain": "Cooking"},
        "neighbors": [
            {"name": "Knife Skills", "mastery": 0.8},
            {"name": "Sauces", "mastery": None},
        ],
        "user_mastery": {"Knife Skills": 0.8},
    })

    assert "content_md" in result
    assert result["format"] == "article"
    assert isinstance(result["key_concepts"], list)


@pytest.mark.asyncio
async def test_generation_format_inference():
    from app.agents.generation import _infer_format

    assert _infer_format("How to make pasta") == "tutorial"
    assert _infer_format("Tiles vs Epoxy Coating") == "comparison"
    assert _infer_format("Quick Reference Guide to Herbs") == "guide"
    assert _infer_format("Setup Checklist for Grilling") == "checklist"
    assert _infer_format("Understanding Fermentation") == "article"


# ---------------------------------------------------------------------------
# QuizAgent
# ---------------------------------------------------------------------------

QUIZ_OUTPUT = {
    "questions": [
        {
            "question": "What is the primary purpose of controlling heat in cooking?",
            "options": ["Speed up cooking", "Control chemical reactions in food", "Save energy", "Reduce smoke"],
            "correct_answer": "B",
            "explanation": "Heat control is fundamentally about controlling the chemical reactions that transform food."
        },
        {
            "question": "Which type of heat transfer occurs through direct contact?",
            "options": ["Radiation", "Convection", "Conduction", "Evaporation"],
            "correct_answer": "C",
            "explanation": "Conduction is heat transfer through direct physical contact."
        },
        {
            "question": "When should you use high heat for cooking?",
            "options": ["For slow braising", "For searing and browning", "For melting chocolate", "For proofing dough"],
            "correct_answer": "B",
            "explanation": "High heat is used for searing to create the Maillard reaction."
        },
        {
            "question": "What happens when you overheat oil past its smoke point?",
            "options": ["It becomes healthier", "It develops flavor", "It breaks down and releases toxins", "It cooks food faster"],
            "correct_answer": "C",
            "explanation": "Overheated oil degrades, producing harmful compounds and off flavors."
        },
    ]
}


@pytest.mark.asyncio
async def test_quiz_agent(mock_boto3):
    mock_boto3.converse.return_value = _make_bedrock_response(QUIZ_OUTPUT)

    from app.agents.quiz import QuizAgent

    agent = QuizAgent()
    result = await agent.execute({
        "content_md": "# Heat Control\n\nLong lesson content here...",
        "concept_name": "Heat Control",
        "key_concepts": ["conduction", "convection", "radiation"],
    })

    assert "questions" in result
    assert len(result["questions"]) == 4
    for q in result["questions"]:
        assert "id" in q  # IDs assigned
        assert q["correct_answer"] in ("A", "B", "C", "D")
        assert len(q["options"]) == 4


def test_quiz_validation():
    from app.agents.quiz import QuizAgent

    good = [
        {"question": "A valid question here?", "options": ["Option A", "Option B", "Option C", "Option D"], "correct_answer": "A", "explanation": "Because."},
    ]
    bad_missing_field = [
        {"question": "Missing correct_answer?", "options": ["Option A", "Option B", "Option C", "Option D"]},
    ]
    bad_options = [
        {"question": "Wrong option count?", "options": ["Option A", "Option B"], "correct_answer": "A", "explanation": "X"},
    ]
    bad_answer = [
        {"question": "Invalid correct_answer?", "options": ["Option A", "Option B", "Option C", "Option D"], "correct_answer": "E", "explanation": "X"},
    ]

    assert len(QuizAgent._validate_questions(good)) == 1
    assert len(QuizAgent._validate_questions(bad_missing_field)) == 0
    assert len(QuizAgent._validate_questions(bad_options)) == 0
    assert len(QuizAgent._validate_questions(bad_answer)) == 0


# ---------------------------------------------------------------------------
# RecommendationAgent
# ---------------------------------------------------------------------------

RECOMMENDATION_OUTPUT = {
    "concept_id": "c5",
    "name": "Maillard Reaction",
    "reason": "You already understand heat control and browning basics. The Maillard reaction bridges your cooking knowledge with food chemistry.",
    "domain": "Cooking",
    "domain_color": "#22C55E",
    "duration_minutes": 7,
    "lesson_type": "bridge",
}


@pytest.mark.asyncio
async def test_recommendation_agent(mock_boto3):
    mock_boto3.converse.return_value = _make_bedrock_response(RECOMMENDATION_OUTPUT)

    from app.agents.recommendation import RecommendationAgent

    agent = RecommendationAgent()
    result = await agent.execute({
        "frontier_concepts": [
            {
                "id": "c5", "name": "Maillard Reaction", "domain": "Cooking",
                "domain_color": "#22C55E", "difficulty": 5,
                "description": "Chemical reaction causing browning",
                "connected_known": [{"name": "Heat Control", "mastery": 0.8}],
                "is_bridge": True,
            },
            {
                "id": "c6", "name": "Sauces", "domain": "Cooking",
                "domain_color": "#22C55E", "difficulty": 4,
                "description": "Making sauces",
                "connected_known": [],
                "is_bridge": False,
            },
        ],
        "user_context": {
            "available_minutes": 10,
            "domain_priorities": {"Cooking": 8},
            "decaying_concepts": [],
            "total_concepts_known": 5,
        },
    })

    assert result["concept_id"] == "c5"
    assert result["lesson_type"] == "bridge"
    assert "reason" in result


def test_recommendation_prescore():
    from app.agents.recommendation import RecommendationAgent

    frontier = [
        {"id": "a", "name": "A", "domain": "X", "difficulty": 3, "is_bridge": False, "connected_known": []},
        {"id": "b", "name": "B", "domain": "X", "difficulty": 5, "is_bridge": True, "connected_known": [{"name": "C", "mastery": 0.8}]},
    ]
    ctx = {"available_minutes": 10, "domain_priorities": {"X": 5}, "decaying_concepts": []}

    scored = RecommendationAgent._prescore(frontier, ctx)
    # Bridge concept should score higher
    assert scored[0]["id"] == "b"


@pytest.mark.asyncio
async def test_recommendation_empty_frontier(mock_boto3):
    from app.agents.recommendation import RecommendationAgent

    agent = RecommendationAgent()
    result = await agent.execute({"frontier_concepts": [], "user_context": {}})

    assert result["lesson_type"] == "new"
    assert "Explore" in result["name"] or "interest" in result["reason"].lower()


# ---------------------------------------------------------------------------
# AudioAgent
# ---------------------------------------------------------------------------

SPEECH_OUTPUT = {"spoken_text": "Today we're learning about heat control..."}

MINIMAX_RESPONSE = {
    "data": {"audio": "4944330400".ljust(200, "0")},  # fake hex
    "extra_info": {"audio_length": 5000},
    "base_resp": {"status_code": 0, "status_msg": "success"},
}


@pytest.mark.asyncio
async def test_audio_agent(mock_boto3, tmp_path):
    mock_boto3.converse.return_value = _make_bedrock_response(SPEECH_OUTPUT)

    with patch("app.agents.audio.httpx.post") as mock_post, \
         patch("app.agents.audio.get_settings") as mock_settings:
        mock_resp = MagicMock()
        mock_resp.json.return_value = MINIMAX_RESPONSE
        mock_resp.raise_for_status = MagicMock()
        mock_post.return_value = mock_resp

        settings = MagicMock()
        settings.minimax_api_key = "test-key"
        settings.minimax_group_id = "test-group"
        settings.audio_dir = tmp_path
        settings.aws_default_region = "us-west-2"
        settings.bedrock_model_id = "us.anthropic.claude-sonnet-4-5-20250929-v1:0"
        mock_settings.return_value = settings

        from app.agents.audio import AudioAgent

        agent = AudioAgent()
        result = await agent.execute({
            "content_md": "# Heat Control\n\nLesson content...",
            "concept_name": "Heat Control",
            "concept_id": "c2",
        })

        assert "audio_url" in result
        assert result["audio_url"].endswith(".mp3")
        assert result["duration_seconds"] >= 1
        # Verify file was written
        assert (tmp_path / "c2.mp3").exists()
