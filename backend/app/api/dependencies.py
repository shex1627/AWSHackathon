"""Dependency injection stubs for FastAPI routes.

Phase 1: Returns None placeholders.
Phase 3: Will return real Neo4j sessions and agent instances.
"""


def get_neo4j():
    """Yield a Neo4j session. Stub — returns None until Phase 3."""
    # TODO: Phase 3 — yield real Neo4jConnection.get_session()
    yield None


def get_discovery_agent():
    """Return DiscoveryAgent instance. Stub — returns None until Phase 3."""
    # TODO: Phase 3 — return DiscoveryAgent()
    return None


def get_generation_agent():
    """Return GenerationAgent instance. Stub — returns None until Phase 3."""
    # TODO: Phase 3 — return GenerationAgent()
    return None


def get_quiz_agent():
    """Return QuizAgent instance. Stub — returns None until Phase 3."""
    # TODO: Phase 3 — return QuizAgent()
    return None


def get_recommendation_agent():
    """Return RecommendationAgent instance. Stub — returns None until Phase 3."""
    # TODO: Phase 3 — return RecommendationAgent()
    return None


def get_audio_agent():
    """Return AudioAgent instance. Stub — returns None until Phase 3."""
    # TODO: Phase 3 — return AudioAgent()
    return None