"""Dependency injection for FastAPI routes.

Provides real agent instances and Neo4j GraphOperations.
Falls back gracefully — agents return None if import/init fails,
routes already have `if agent is not None` guards.
"""

from __future__ import annotations

import logging

logger = logging.getLogger(__name__)

# ── Lazy singletons (created once, reused across requests) ─────────

_neo4j_connection = None
_graph_ops = None


def init_neo4j():
    """Create the Neo4j connection + GraphOperations singleton.

    Called from main.py lifespan on startup.
    """
    global _neo4j_connection, _graph_ops
    from app.graph.connection import Neo4jConnection
    from app.graph.operations import GraphOperations

    _neo4j_connection = Neo4jConnection()
    if _neo4j_connection.health_check():
        logger.info("Neo4j connection healthy")
    else:
        logger.warning("Neo4j health check failed — routes will use mock fallbacks")
        _neo4j_connection = None

    if _neo4j_connection is not None:
        _graph_ops = GraphOperations(_neo4j_connection)


def close_neo4j():
    """Close the Neo4j connection. Called from main.py lifespan on shutdown."""
    global _neo4j_connection, _graph_ops
    if _neo4j_connection is not None:
        _neo4j_connection.close()
        _neo4j_connection = None
        _graph_ops = None


# ── FastAPI Dependencies ──────────────────────────────────────────

def get_neo4j():
    """Yield the GraphOperations instance (or None if Neo4j is unavailable)."""
    yield _graph_ops


def get_discovery_agent():
    """Return a DiscoveryAgent instance."""
    try:
        from app.agents.discovery import DiscoveryAgent
        return DiscoveryAgent()
    except Exception as exc:
        logger.warning("Could not create DiscoveryAgent: %s", exc)
        return None


def get_generation_agent():
    """Return a GenerationAgent instance."""
    try:
        from app.agents.generation import GenerationAgent
        return GenerationAgent()
    except Exception as exc:
        logger.warning("Could not create GenerationAgent: %s", exc)
        return None


def get_quiz_agent():
    """Return a QuizAgent instance."""
    try:
        from app.agents.quiz import QuizAgent
        return QuizAgent()
    except Exception as exc:
        logger.warning("Could not create QuizAgent: %s", exc)
        return None


def get_recommendation_agent():
    """Return a RecommendationAgent instance."""
    try:
        from app.agents.recommendation import RecommendationAgent
        return RecommendationAgent()
    except Exception as exc:
        logger.warning("Could not create RecommendationAgent: %s", exc)
        return None


def get_audio_agent():
    """Return an AudioAgent instance."""
    try:
        from app.agents.audio import AudioAgent
        return AudioAgent()
    except Exception as exc:
        logger.warning("Could not create AudioAgent: %s", exc)
        return None