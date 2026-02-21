"""High-level graph operations — merge subgraphs, mastery updates, viz data."""

from __future__ import annotations

import logging
import uuid
from typing import Any

from app.graph.connection import Neo4jConnection
from app.graph import queries

logger = logging.getLogger(__name__)


def _norm(name: str) -> str:
    """Normalise a concept name for dedup: lowercase, strip whitespace."""
    return name.strip().lower()


def _make_id(name: str) -> str:
    """Deterministic slug id from a concept name."""
    return _norm(name).replace(" ", "-").replace("&", "and")


class GraphOperations:
    """Facade over queries.py that owns the Neo4jConnection."""

    def __init__(self, connection: Neo4jConnection) -> None:
        self._conn = connection

    # ── merge_subgraph ──────────────────────────────────────────────────────

    def merge_subgraph(
        self,
        user_id: str,
        domain_name: str,
        domain_color: str,
        concepts: list[dict],
        edges: list[dict],
        resources: list[dict] | None = None,
    ) -> dict:
        """Merge discovery-agent output into Neo4j.

        Deduplicates concepts by normalised name (case-insensitive).
        Uses MERGE so running twice is idempotent.

        Returns ``{nodes_created, edges_created, duplicates_skipped}``.
        """
        resources = resources or []
        stats = {"nodes_created": 0, "edges_created": 0, "duplicates_skipped": 0}

        with self._conn.get_session() as session:
            # Ensure user + domain exist
            session.execute_write(queries.create_user, user_id, "default")
            domain_id = _make_id(domain_name)
            session.execute_write(
                queries.create_domain, domain_id, domain_name, domain_color,
            )
            session.execute_write(queries.link_user_to_domain, user_id, domain_id)

            # Build a lookup of existing concepts (normalised name → id)
            existing = self._existing_concept_names(session)

            # ── Concepts ────────────────────────────────────────────────
            name_to_id: dict[str, str] = {}
            for c in concepts:
                norm = _norm(c["name"])
                if norm in existing:
                    name_to_id[norm] = existing[norm]
                    stats["duplicates_skipped"] += 1
                    continue

                cid = c.get("id") or _make_id(c["name"])
                session.execute_write(
                    queries.create_concept,
                    cid,
                    c["name"],
                    c.get("description", ""),
                    c.get("difficulty", 5),
                    domain_id,
                    mastery=c.get("mastery"),
                    image_url=c.get("image_url"),
                )
                name_to_id[norm] = cid
                existing[norm] = cid
                stats["nodes_created"] += 1

                # Link user → concept if mastery present
                if c.get("mastery") is not None:
                    session.execute_write(
                        queries.link_user_knows_concept,
                        user_id, cid, c["mastery"],
                    )

            # ── Edges ───────────────────────────────────────────────────
            for e in edges:
                src = name_to_id.get(_norm(e.get("source_name", ""))) or e.get("source")
                tgt = name_to_id.get(_norm(e.get("target_name", ""))) or e.get("target")
                if not src or not tgt:
                    continue
                session.execute_write(
                    queries.create_relationship,
                    src, tgt,
                    e.get("type", "RELATED_TO"),
                    {k: v for k, v in e.items()
                     if k not in ("source", "target", "source_name",
                                  "target_name", "type")},
                )
                stats["edges_created"] += 1

            # ── Resources ───────────────────────────────────────────────
            for r in resources:
                concept_ref = name_to_id.get(_norm(r.get("concept_name", ""))) or r.get("concept_id")
                if not concept_ref:
                    continue
                rid = r.get("id") or f"res-{uuid.uuid4().hex[:8]}"
                session.execute_write(
                    queries.create_resource,
                    rid,
                    r.get("title", "Untitled"),
                    r.get("type", "generated"),
                    concept_ref,
                    url=r.get("url"),
                    duration_minutes=r.get("duration_minutes"),
                    content_md=r.get("content_md"),
                    fmt=r.get("format", "article"),
                    image_urls=r.get("image_urls"),
                    audio_url=r.get("audio_url"),
                )

        logger.info("merge_subgraph complete: %s", stats)
        return stats

    # ── Visualisation ──────────────────────────────────────────────────────

    def get_graph_for_visualization(self, user_id: str | None = None) -> dict:
        """Return ``{nodes, edges, stats}`` ready for react-force-graph."""
        with self._conn.get_session() as session:
            return session.execute_read(queries.get_full_graph, user_id)

    def get_frontier(self, user_id: str | None = None) -> list[dict]:
        with self._conn.get_session() as session:
            return session.execute_read(queries.get_frontier_concepts, user_id)

    def get_bridges(self, user_id: str | None = None) -> list[dict]:
        with self._conn.get_session() as session:
            return session.execute_read(queries.get_bridge_edges, user_id)

    # ── Mastery ─────────────────────────────────────────────────────────────

    def update_concept_mastery(self, user_id: str, concept_id: str,
                               quiz_score: float) -> dict:
        """Recalculate mastery from quiz score and update the graph.

        Simple formula: new_mastery = old * 0.4 + quiz_score * 0.6
        (first attempt just uses quiz_score directly).
        """
        with self._conn.get_session() as session:
            existing = session.execute_read(queries.get_concept_by_id, concept_id)
            old_mastery = (existing or {}).get("mastery") or 0.0
            new_mastery = round(old_mastery * 0.4 + quiz_score * 0.6, 2)
            new_mastery = max(0.0, min(1.0, new_mastery))
            updated = session.execute_write(
                queries.update_mastery, user_id, concept_id, new_mastery,
            )
            return {
                "mastery_before": old_mastery,
                "mastery_after": new_mastery,
                "concept": updated,
            }

    # ── Audio ───────────────────────────────────────────────────────────────

    def store_audio(self, concept_id: str, audio_url: str,
                    duration_seconds: int) -> dict:
        """Store audio metadata on the Resource node for a concept."""
        with self._conn.get_session() as session:
            return session.execute_write(
                queries.store_audio, concept_id, audio_url, duration_seconds,
            )

    def get_audio_library(self, user_id: str | None = None) -> list[dict]:
        with self._conn.get_session() as session:
            return session.execute_read(queries.get_audio_library, user_id)

    # ── Quizzes ──────────────────────────────────────────────────────────────

    def store_quiz(self, quiz_id: str, concept_id: str, concept_name: str,
                   questions_json: str) -> dict:
        """Persist a generated quiz to Neo4j."""
        with self._conn.get_session() as session:
            return session.execute_write(
                queries.store_quiz, quiz_id, concept_id, concept_name, questions_json,
            )

    def get_quiz_for_concept(self, concept_id: str) -> dict | None:
        """Retrieve the most recent quiz for a concept."""
        with self._conn.get_session() as session:
            return session.execute_read(queries.get_quiz_for_concept, concept_id)

    def get_quiz_by_id(self, quiz_id: str) -> dict | None:
        """Retrieve a quiz by ID."""
        with self._conn.get_session() as session:
            return session.execute_read(queries.get_quiz_by_id, quiz_id)

    # ── Lessons ──────────────────────────────────────────────────────────────

    def store_lesson(self, concept_id: str, lesson: dict) -> dict:
        """Persist a generated lesson as a Resource node linked to its Concept."""
        rid = lesson.get("id") or f"lesson-{concept_id}"
        with self._conn.get_session() as session:
            return session.execute_write(
                queries.create_resource,
                rid,
                lesson.get("concept_name", concept_id),
                "lesson",
                concept_id,
                content_md=lesson.get("content_md"),
                fmt=lesson.get("format", "article"),
                image_urls=lesson.get("image_urls"),
                duration_minutes=lesson.get("duration_minutes", 7),
            )

    def get_lesson(self, concept_id: str) -> dict | None:
        """Retrieve the most recent lesson for a concept from Neo4j."""
        with self._conn.get_session() as session:
            return session.execute_read(queries.get_lesson_for_concept, concept_id)

    # ── Concept lookup ─────────────────────────────────────────────────────

    def get_concept(self, concept_id: str) -> dict | None:
        with self._conn.get_session() as session:
            return session.execute_read(queries.get_concept_by_id, concept_id)

    def get_concept_neighborhood(self, concept_id: str,
                                  depth: int = 1) -> dict:
        with self._conn.get_session() as session:
            return session.execute_read(
                queries.get_concept_neighborhood, concept_id, depth,
            )

    def get_user_domains(self, user_id: str) -> list[dict]:
        with self._conn.get_session() as session:
            return session.execute_read(queries.get_user_domains, user_id)

    def get_domain_stats(self, user_id: str | None = None) -> list[dict]:
        with self._conn.get_session() as session:
            return session.execute_read(queries.get_domain_stats, user_id)

    def search_concepts(self, query: str) -> list[dict]:
        with self._conn.get_session() as session:
            return session.execute_read(queries.search_concepts, query)

    # ── private helpers ────────────────────────────────────────────────────

    def _existing_concept_names(self, session) -> dict[str, str]:
        """Return {normalised_name: id} for all concepts in the DB."""
        result = session.run("MATCH (c:Concept) RETURN c.id AS id, c.name AS name")
        return {_norm(r["name"]): r["id"] for r in result}
