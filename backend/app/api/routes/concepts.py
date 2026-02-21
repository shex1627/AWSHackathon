"""Concept detail and neighborhood endpoints."""

import logging

from fastapi import APIRouter, Depends, HTTPException

from app.api.dependencies import get_neo4j
from app.api.schemas import (
    ConceptResponse,
    ConceptConnection,
    NeighborhoodResponse,
    GraphEdge,
)

logger = logging.getLogger(__name__)
router = APIRouter(prefix="/api/concepts", tags=["concepts"])


@router.get("/{concept_id}", response_model=ConceptResponse)
async def get_concept(concept_id: str, db=Depends(get_neo4j)):
    """Get full details for a single concept."""
    if db is not None:
        try:
            concept = db.get_concept(concept_id)
            if concept:
                hood = db.get_concept_neighborhood(concept_id)
                connections = []
                for n in (hood or {}).get("nodes", []):
                    if n.get("id") != concept_id:
                        connections.append(ConceptConnection(
                            id=n["id"], name=n["name"],
                            relationship=n.get("relationship", "RELATED_TO"),
                            mastery=n.get("mastery"),
                        ))
                return ConceptResponse(
                    id=concept["id"], name=concept["name"],
                    domain=concept.get("domain", "Unknown"),
                    domain_color=concept.get("domain_color", "#888"),
                    mastery=concept.get("mastery"),
                    difficulty=concept.get("difficulty", 5),
                    description=concept.get("description", ""),
                    last_seen=concept.get("last_seen"),
                    times_seen=concept.get("times_seen"),
                    connections=connections,
                )
        except Exception as exc:
            logger.warning("Neo4j concept query failed: %s", exc)

    raise HTTPException(status_code=404, detail=f"Concept '{concept_id}' not found.")


@router.get("/{concept_id}/neighborhood", response_model=NeighborhoodResponse)
async def get_neighborhood(concept_id: str, depth: int = 1, db=Depends(get_neo4j)):
    """Get a concept and its immediate neighborhood (connected nodes + edges)."""
    if db is not None:
        try:
            hood = db.get_concept_neighborhood(concept_id, depth)
            center_data = db.get_concept(concept_id)
            if center_data:
                center = ConceptResponse(
                    id=center_data["id"], name=center_data["name"],
                    domain=center_data.get("domain", "Unknown"),
                    domain_color=center_data.get("domain_color", "#888"),
                    mastery=center_data.get("mastery"),
                    difficulty=center_data.get("difficulty", 5),
                    description=center_data.get("description", ""),
                )
                nodes = [
                    ConceptResponse(
                        id=n["id"], name=n["name"],
                        domain=n.get("domain", "Unknown"),
                        domain_color=n.get("domain_color", "#888"),
                        mastery=n.get("mastery"),
                        difficulty=n.get("difficulty", 5),
                    )
                    for n in (hood or {}).get("nodes", []) if n.get("id") != concept_id
                ]
                edges = [GraphEdge(**e) for e in (hood or {}).get("edges", [])]
                return NeighborhoodResponse(center=center, nodes=nodes, edges=edges)
        except Exception as exc:
            logger.warning("Neo4j neighborhood query failed: %s", exc)

    raise HTTPException(status_code=404, detail=f"Concept '{concept_id}' not found.")
