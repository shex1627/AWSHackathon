"""Graph visualization endpoints — full graph, frontier, bridges, recommendations."""

import logging

from fastapi import APIRouter, Depends

from app.api.dependencies import get_neo4j, get_recommendation_agent
from app.api.metrics import track_agent
from app.api.schemas import (
    GraphResponse,
    GraphNode,
    GraphEdge,
    GraphStats,
    RecommendationResponse,
)

logger = logging.getLogger(__name__)
router = APIRouter(prefix="/api", tags=["graph"])


@router.get("/graph/full", response_model=GraphResponse)
async def get_full_graph(db=Depends(get_neo4j)):
    """Return the complete knowledge graph for visualization."""
    if db is not None:
        try:
            data = db.get_graph_for_visualization("default")
            nodes = data.get("nodes", [])
            edges = data.get("edges", [])
            return GraphResponse(
                nodes=[GraphNode(**n) for n in nodes],
                edges=[GraphEdge(**e) for e in edges],
                stats=GraphStats(**data.get("stats", {})),
            )
        except Exception as exc:
            logger.warning("Neo4j graph query failed: %s", exc)

    return GraphResponse(nodes=[], edges=[], stats=GraphStats(
        total_concepts=0, total_domains=0, total_bridges=0,
        frontier_count=0, mastered_count=0,
    ))


@router.get("/graph/frontier", response_model=list[GraphNode])
async def get_frontier(db=Depends(get_neo4j)):
    """Return only frontier concepts (unknown, adjacent to known, prereqs met)."""
    if db is not None:
        try:
            frontier = db.get_frontier("default")
            return [GraphNode(**n) for n in frontier]
        except Exception as exc:
            logger.warning("Neo4j frontier query failed: %s", exc)

    return []


@router.get("/graph/bridges", response_model=list[GraphEdge])
async def get_bridges(db=Depends(get_neo4j)):
    """Return only cross-domain bridge edges."""
    if db is not None:
        try:
            bridges = db.get_bridges("default")
            return [GraphEdge(**e) for e in bridges]
        except Exception as exc:
            logger.warning("Neo4j bridges query failed: %s", exc)

    return []


@router.get("/recommendations", response_model=list[RecommendationResponse])
async def get_recommendations(
    db=Depends(get_neo4j),
    agent=Depends(get_recommendation_agent),
):
    """Get personalized learning recommendations based on graph state."""
    if agent is not None:
        try:
            frontier = []
            total_known = 0
            if db is not None:
                frontier = db.get_frontier("default")
                total_known = len(frontier)

            if not frontier:
                return []

            logger.info("Recommendation: %d frontier concepts, calling agent...", len(frontier))

            with track_agent("recommendation"):
                result = await agent.execute({
                    "frontier_concepts": frontier,
                    "user_context": {
                        "available_minutes": 10,
                        "total_concepts_known": total_known,
                        "domain_priorities": {},
                        "decaying_concepts": [],
                    },
                })

            logger.info("Recommendation agent returned: %s", result.get("name", "?"))

            if result and result.get("concept_id"):
                return [RecommendationResponse(**result)]
        except Exception as exc:
            logger.error("Recommendation failed: %s", exc, exc_info=True)

    return []
