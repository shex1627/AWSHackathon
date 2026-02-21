"""Interest discovery endpoints."""

import logging

from fastapi import APIRouter, Depends, HTTPException

from app.api.dependencies import get_neo4j, get_discovery_agent
from app.api.metrics import track_agent, record_graph_growth
from app.api.schemas import (
    InterestCreate,
    DiscoveryStatus,
    DiscoveredConcept,
    DiscoveredEdge,
    DomainSummary,
)

logger = logging.getLogger(__name__)
router = APIRouter(prefix="/api/interests", tags=["interests"])


@router.post("", response_model=DiscoveryStatus)
async def add_interest(
    body: InterestCreate,
    db=Depends(get_neo4j),
    agent=Depends(get_discovery_agent),
):
    """Submit a new interest. Triggers discovery agent to build a learning subgraph."""
    if agent is None:
        raise HTTPException(status_code=503, detail="Discovery agent not available. Check AWS credentials.")

    try:
        with track_agent("discovery"):
            result = await agent.execute({
                "interest": body.interest,
                "context_graph": None,
                "clarification": body.clarification,
            })
        concepts = result.get("concepts", [])
        edges = result.get("edges", [])
        resources = result.get("resources", [])

        if db is not None:
            domain = concepts[0].get("domain", body.interest) if concepts else body.interest
            domain_color = concepts[0].get("domain_color", "#22C55E") if concepts else "#22C55E"
            stats = db.merge_subgraph(
                user_id="default", domain_name=domain, domain_color=domain_color,
                concepts=concepts, edges=edges, resources=resources,
            )
            record_graph_growth(stats["nodes_created"], stats["edges_created"])

        def _make_id(name: str) -> str:
            return name.strip().lower().replace(" ", "-").replace("&", "and")

        discovered_concepts = [
            DiscoveredConcept(
                id=c.get("id") or _make_id(c["name"]),
                name=c["name"],
                domain=c.get("domain", body.interest),
                domain_color=c.get("domain_color", "#22C55E"),
                difficulty=c.get("difficulty", 5),
                description=c.get("description", ""),
            )
            for c in concepts
        ]
        discovered_edges = [
            DiscoveredEdge(
                source=e.get("source") or _make_id(e.get("source_name", "")),
                target=e.get("target") or _make_id(e.get("target_name", "")),
                type=e.get("type", "RELATED_TO"),
            )
            for e in edges
        ]

        return DiscoveryStatus(
            status="complete",
            concepts_found=len(concepts),
            connections=len(edges),
            message=f"Discovered {len(concepts)} concepts for '{body.interest}' with {len(edges)} connections.",
            concepts=discovered_concepts,
            edges=discovered_edges,
        )
    except HTTPException:
        raise
    except Exception as exc:
        logger.error("Discovery failed: %s", exc)
        raise HTTPException(status_code=500, detail=f"Discovery agent failed: {exc}")


@router.get("", response_model=list[DomainSummary])
async def list_interests(db=Depends(get_neo4j)):
    """List all domains the user has added as interests."""
    if db is not None:
        try:
            domains = db.get_user_domains("default")
            return [
                DomainSummary(
                    id=d["id"], name=d["name"], color=d.get("color", "#888"),
                    concept_count=d.get("concept_count", 0),
                )
                for d in domains
            ]
        except Exception as exc:
            logger.warning("Neo4j domain query failed: %s", exc)

    return []
