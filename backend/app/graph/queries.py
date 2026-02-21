"""Cypher query library — all Neo4j read/write helpers.

Every public function takes a neo4j `tx` (ManagedTransaction) as its first
argument so it can be used inside `session.execute_read()` or
`session.execute_write()`.
"""

from __future__ import annotations

import uuid
from datetime import datetime, timezone
from typing import Any


# ── helpers ─────────────────────────────────────────────────────────────────

def _now() -> str:
    return datetime.now(timezone.utc).isoformat()


def _uuid() -> str:
    return uuid.uuid4().hex[:12]


# ── Create operations ──────────────────────────────────────────────────────

def create_user(tx, user_id: str, name: str) -> dict:
    result = tx.run(
        """
        MERGE (u:User {id: $id})
        ON CREATE SET u.name = $name, u.created_at = $now
        RETURN u {.*} AS user
        """,
        id=user_id, name=name, now=_now(),
    )
    return result.single()["user"]


def create_domain(tx, domain_id: str, name: str, color: str,
                  description: str = "") -> dict:
    result = tx.run(
        """
        MERGE (d:Domain {id: $id})
        ON CREATE SET d.name = $name, d.color = $color,
                      d.description = $desc, d.created_at = $now
        RETURN d {.*} AS domain
        """,
        id=domain_id, name=name, color=color, desc=description, now=_now(),
    )
    return result.single()["domain"]


def create_concept(tx, concept_id: str, name: str, description: str,
                   difficulty: int, domain_id: str, *,
                   mastery: float | None = None,
                   image_url: str | None = None) -> dict:
    result = tx.run(
        """
        MERGE (c:Concept {id: $id})
        ON CREATE SET c.name = $name, c.description = $desc,
                      c.difficulty = $diff, c.mastery = $mastery,
                      c.image_url = $image_url, c.times_seen = 0,
                      c.created_at = $now
        WITH c
        MATCH (d:Domain {id: $domain_id})
        MERGE (d)-[:CONTAINS]->(c)
        RETURN c {.*} AS concept
        """,
        id=concept_id, name=name, desc=description, diff=difficulty,
        mastery=mastery, image_url=image_url, domain_id=domain_id, now=_now(),
    )
    return result.single()["concept"]


def create_resource(tx, resource_id: str, title: str, rtype: str,
                    concept_id: str, *, url: str | None = None,
                    duration_minutes: int | None = None,
                    content_md: str | None = None,
                    fmt: str = "article",
                    image_urls: list[str] | None = None,
                    audio_url: str | None = None) -> dict:
    result = tx.run(
        """
        MERGE (r:Resource {id: $id})
        ON CREATE SET r.title = $title, r.type = $type, r.url = $url,
                      r.duration_minutes = $dur, r.content_md = $content,
                      r.format = $fmt, r.image_urls = $imgs,
                      r.audio_url = $audio, r.created_at = $now
        WITH r
        MATCH (c:Concept {id: $cid})
        MERGE (c)-[:LEARNED_FROM]->(r)
        RETURN r {.*} AS resource
        """,
        id=resource_id, title=title, type=rtype, url=url, dur=duration_minutes,
        content=content_md, fmt=fmt, imgs=image_urls or [], audio=audio_url,
        cid=concept_id, now=_now(),
    )
    return result.single()["resource"]


def create_relationship(tx, source_id: str, target_id: str,
                        rel_type: str, properties: dict | None = None) -> dict:
    """Create a relationship between two Concept nodes.

    rel_type must be one of: PREREQUISITE, RELATED_TO, BRIDGES.
    """
    props = properties or {}
    strength = props.get("strength", 1.0)

    # Use a per-type query (Cypher doesn't allow parameterised rel types)
    if rel_type == "PREREQUISITE":
        cypher = """
            MATCH (a:Concept {id: $src}), (b:Concept {id: $tgt})
            MERGE (a)-[r:PREREQUISITE]->(b)
            SET r.strength = $str
            RETURN type(r) AS type
        """
    elif rel_type == "BRIDGES":
        cypher = """
            MATCH (a:Concept {id: $src}), (b:Concept {id: $tgt})
            MERGE (a)-[r:BRIDGES]->(b)
            SET r.strength = $str, r.discovered_by = $disc
            RETURN type(r) AS type
        """
    else:
        cypher = """
            MATCH (a:Concept {id: $src}), (b:Concept {id: $tgt})
            MERGE (a)-[r:RELATED_TO]->(b)
            SET r.strength = $str, r.type = $rtype
            RETURN type(r) AS type
        """

    result = tx.run(
        cypher,
        src=source_id, tgt=target_id, str=strength,
        disc=props.get("discovered_by", "system"),
        rtype=props.get("type", "supports"),
    )
    rec = result.single()
    if rec is None:
        # One or both concepts not found — skip silently
        return {"source": source_id, "target": target_id, "type": rel_type, "skipped": True}
    return {"source": source_id, "target": target_id, "type": rec["type"]}


def link_user_to_domain(tx, user_id: str, domain_id: str) -> None:
    tx.run(
        """
        MATCH (u:User {id: $uid}), (d:Domain {id: $did})
        MERGE (u)-[:STUDIES]->(d)
        """,
        uid=user_id, did=domain_id,
    )


def link_user_knows_concept(tx, user_id: str, concept_id: str,
                            mastery: float) -> None:
    tx.run(
        """
        MATCH (u:User {id: $uid}), (c:Concept {id: $cid})
        MERGE (u)-[r:KNOWS]->(c)
        SET r.mastery = $m, r.last_reviewed = $now
        """,
        uid=user_id, cid=concept_id, m=mastery, now=_now(),
    )


# ── Read operations ────────────────────────────────────────────────────────

def get_concept_by_id(tx, concept_id: str) -> dict | None:
    result = tx.run(
        """
        MATCH (d:Domain)-[:CONTAINS]->(c:Concept {id: $id})
        OPTIONAL MATCH (c)-[rel:PREREQUISITE|RELATED_TO|BRIDGES]-(neighbor:Concept)
        WITH c, d,
             collect(DISTINCT {
                 id: neighbor.id,
                 name: neighbor.name,
                 relationship: type(rel),
                 mastery: neighbor.mastery
             }) AS connections
        RETURN c {.*, domain: d.name, domain_color: d.color,
                  connections: connections} AS concept
        """,
        id=concept_id,
    )
    rec = result.single()
    return rec["concept"] if rec else None


def get_concept_neighborhood(tx, concept_id: str, depth: int = 1) -> dict:
    result = tx.run(
        """
        MATCH (center:Concept {id: $id})
        MATCH (d_center:Domain)-[:CONTAINS]->(center)
        OPTIONAL MATCH path = (center)-[:PREREQUISITE|RELATED_TO|BRIDGES*1..%d]-(neighbor:Concept)
        WHERE neighbor.id <> center.id
        OPTIONAL MATCH (d_n:Domain)-[:CONTAINS]->(neighbor)
        WITH center, d_center,
             collect(DISTINCT neighbor {.*, domain: d_n.name, domain_color: d_n.color}) AS neighbors
        RETURN center {.*, domain: d_center.name, domain_color: d_center.color} AS center,
               neighbors
        """ % depth,
        id=concept_id,
    )
    rec = result.single()
    if not rec:
        return {"center": None, "nodes": [], "edges": []}

    # Gather edge info separately
    edge_result = tx.run(
        """
        MATCH (center:Concept {id: $id})-[r:PREREQUISITE|RELATED_TO|BRIDGES]-(neighbor:Concept)
        RETURN center.id AS src, neighbor.id AS tgt, type(r) AS type,
               coalesce(r.strength, 1.0) AS strength
        """,
        id=concept_id,
    )
    edges = [
        {"source": e["src"], "target": e["tgt"],
         "type": e["type"], "strength": e["strength"]}
        for e in edge_result
    ]

    return {
        "center": rec["center"],
        "nodes": rec["neighbors"],
        "edges": edges,
    }


def get_user_domains(tx, user_id: str) -> list[dict]:
    result = tx.run(
        """
        MATCH (u:User {id: $uid})-[:STUDIES]->(d:Domain)
        OPTIONAL MATCH (d)-[:CONTAINS]->(c:Concept)
        WITH d, count(c) AS cnt
        RETURN d {.*, concept_count: cnt} AS domain
        ORDER BY d.name
        """,
        uid=user_id,
    )
    return [r["domain"] for r in result]


def get_full_graph(tx, user_id: str | None = None) -> dict:
    """Return all nodes + edges for visualization."""
    # Nodes: every concept with its domain info
    node_result = tx.run(
        """
        MATCH (d:Domain)-[:CONTAINS]->(c:Concept)
        OPTIONAL MATCH (c)-[rel:PREREQUISITE|RELATED_TO|BRIDGES]-()
        WITH c, d, count(rel) AS conn_count
        OPTIONAL MATCH (c)-[:BRIDGES]-()
        WITH c, d, conn_count, count(*) > 0 AS has_bridge
        RETURN c.id AS id, c.name AS name, d.name AS domain,
               d.color AS domain_color, c.mastery AS mastery,
               c.difficulty AS difficulty, conn_count AS connections,
               c.mastery IS NULL AS is_frontier,
               has_bridge AS is_bridge
        ORDER BY d.name, c.name
        """
    )
    nodes = [dict(r) for r in node_result]

    # Edges
    edge_result = tx.run(
        """
        MATCH (a:Concept)-[r:PREREQUISITE|RELATED_TO|BRIDGES]->(b:Concept)
        RETURN a.id AS source, b.id AS target, type(r) AS type,
               coalesce(r.strength, 1.0) AS strength
        """
    )
    edges = [dict(r) for r in edge_result]

    # Stats
    total_concepts = len(nodes)
    domains = {n["domain"] for n in nodes}
    bridge_count = sum(1 for e in edges if e["type"] == "BRIDGES")
    frontier_count = sum(1 for n in nodes if n["is_frontier"])
    mastered_count = sum(
        1 for n in nodes if n["mastery"] is not None and n["mastery"] >= 0.9
    )

    return {
        "nodes": nodes,
        "edges": edges,
        "stats": {
            "total_concepts": total_concepts,
            "total_domains": len(domains),
            "total_bridges": bridge_count,
            "frontier_count": frontier_count,
            "mastered_count": mastered_count,
        },
    }


def get_frontier_concepts(tx, user_id: str | None = None) -> list[dict]:
    """Frontier = concepts with mastery IS NULL adjacent to known concepts
    whose prerequisites are all met."""
    result = tx.run(
        """
        MATCH (known:Concept)-[:RELATED_TO|PREREQUISITE]->(frontier:Concept)
        WHERE known.mastery IS NOT NULL AND known.mastery > 0.3
          AND frontier.mastery IS NULL
          AND NOT EXISTS {
            MATCH (frontier)-[:PREREQUISITE]->(prereq:Concept)
            WHERE prereq.mastery IS NULL OR prereq.mastery < 0.3
          }
        WITH frontier,
             collect(DISTINCT known.id) AS known_neighbors
        MATCH (d:Domain)-[:CONTAINS]->(frontier)
        RETURN frontier.id AS id, frontier.name AS name,
               d.name AS domain, d.color AS domain_color,
               frontier.difficulty AS difficulty,
               size(known_neighbors) AS connections,
               true AS is_frontier, false AS is_bridge
        ORDER BY connections DESC
        """
    )
    return [dict(r) for r in result]


def get_bridge_edges(tx, user_id: str | None = None) -> list[dict]:
    result = tx.run(
        """
        MATCH (a:Concept)-[r:BRIDGES]->(b:Concept)
        RETURN a.id AS source, b.id AS target, type(r) AS type,
               coalesce(r.strength, 1.0) AS strength
        """
    )
    return [dict(r) for r in result]


def update_mastery(tx, user_id: str, concept_id: str,
                   new_mastery: float) -> dict:
    result = tx.run(
        """
        MATCH (c:Concept {id: $cid})
        SET c.mastery = $m, c.last_seen = $now,
            c.times_seen = coalesce(c.times_seen, 0) + 1
        WITH c
        MATCH (d:Domain)-[:CONTAINS]->(c)
        OPTIONAL MATCH (u:User {id: $uid})
        FOREACH (_ IN CASE WHEN u IS NOT NULL THEN [1] ELSE [] END |
            MERGE (u)-[k:KNOWS]->(c)
            SET k.mastery = $m, k.last_reviewed = $now
        )
        RETURN c {.*, domain: d.name, domain_color: d.color} AS concept
        """,
        cid=concept_id, uid=user_id, m=new_mastery, now=_now(),
    )
    rec = result.single()
    return rec["concept"] if rec else {}


def store_audio(tx, concept_id: str, audio_url: str, duration_seconds: int) -> dict:
    """Store audio URL on the Resource node linked to a concept.

    Matches via the Concept→LEARNED_FROM→Resource relationship so we don't
    need to know the exact Resource id.
    """
    result = tx.run(
        """
        MATCH (c:Concept {id: $cid})-[:LEARNED_FROM]->(r:Resource)
        SET r.audio_url = $url,
            r.duration_seconds = $dur,
            r.audio_generated_at = datetime()
        RETURN r {.*} AS resource
        ORDER BY r.created_at DESC
        LIMIT 1
        """,
        cid=concept_id, url=audio_url, dur=duration_seconds,
    )
    rec = result.single()
    return rec["resource"] if rec else {}


def get_audio_library(tx, user_id: str | None = None) -> list[dict]:
    result = tx.run(
        """
        MATCH (c:Concept)-[:LEARNED_FROM]->(r:Resource)
        WHERE r.audio_url IS NOT NULL
        MATCH (d:Domain)-[:CONTAINS]->(c)
        RETURN r.id AS id, c.id AS concept_id, c.name AS concept_name,
               d.name AS domain, d.color AS domain_color,
               r.audio_url AS audio_url,
               coalesce(r.duration_seconds, coalesce(r.duration_minutes, 0) * 60) AS duration_seconds,
               r.created_at AS generated_at
        ORDER BY r.created_at DESC
        """
    )
    return [dict(r) for r in result]


def store_quiz(tx, quiz_id: str, concept_id: str, concept_name: str,
               questions_json: str) -> dict:
    """Store a quiz as a Quiz node linked to its Concept."""
    result = tx.run(
        """
        MERGE (q:Quiz {id: $qid})
        ON CREATE SET q.concept_id = $cid, q.concept_name = $cname,
                      q.questions = $questions, q.created_at = $now
        WITH q
        MATCH (c:Concept {id: $cid})
        MERGE (c)-[:HAS_QUIZ]->(q)
        RETURN q {.*} AS quiz
        """,
        qid=quiz_id, cid=concept_id, cname=concept_name,
        questions=questions_json, now=_now(),
    )
    rec = result.single()
    return rec["quiz"] if rec else {}


def get_quiz_for_concept(tx, concept_id: str) -> dict | None:
    """Fetch the most recent quiz for a concept."""
    result = tx.run(
        """
        MATCH (c:Concept {id: $cid})-[:HAS_QUIZ]->(q:Quiz)
        RETURN q {.*, concept_id: c.id, concept_name: c.name} AS quiz
        ORDER BY q.created_at DESC
        LIMIT 1
        """,
        cid=concept_id,
    )
    rec = result.single()
    return rec["quiz"] if rec else None


def get_quiz_by_id(tx, quiz_id: str) -> dict | None:
    """Fetch a quiz by its ID."""
    result = tx.run(
        """
        MATCH (q:Quiz {id: $qid})
        RETURN q {.*} AS quiz
        """,
        qid=quiz_id,
    )
    rec = result.single()
    return rec["quiz"] if rec else None


def get_lesson_for_concept(tx, concept_id: str) -> dict | None:
    """Fetch the most recent lesson Resource for a concept."""
    result = tx.run(
        """
        MATCH (c:Concept {id: $cid})-[:LEARNED_FROM]->(r:Resource)
        WHERE r.content_md IS NOT NULL
        RETURN r {.*,
            concept_id: c.id,
            concept_name: c.name
        } AS lesson
        ORDER BY r.created_at DESC
        LIMIT 1
        """,
        cid=concept_id,
    )
    rec = result.single()
    return rec["lesson"] if rec else None


def search_concepts(tx, query: str) -> list[dict]:
    result = tx.run(
        """
        MATCH (d:Domain)-[:CONTAINS]->(c:Concept)
        WHERE toLower(c.name) CONTAINS toLower($q)
        RETURN c {.*, domain: d.name, domain_color: d.color} AS concept
        ORDER BY c.name
        LIMIT 20
        """,
        q=query,
    )
    return [r["concept"] for r in result]


def get_domain_stats(tx, user_id: str | None = None) -> list[dict]:
    result = tx.run(
        """
        MATCH (d:Domain)-[:CONTAINS]->(c:Concept)
        WITH d, count(c) AS total,
             avg(CASE WHEN c.mastery IS NOT NULL THEN c.mastery END) AS avg_mastery,
             sum(CASE WHEN c.mastery IS NOT NULL AND c.mastery >= 0.9 THEN 1 ELSE 0 END) AS mastered
        RETURN d.id AS id, d.name AS name, d.color AS color,
               total, coalesce(avg_mastery, 0.0) AS avg_mastery, mastered
        ORDER BY d.name
        """
    )
    return [dict(r) for r in result]
