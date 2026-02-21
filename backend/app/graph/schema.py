"""Schema manager — constraints, indexes, and initialisation for Neo4j."""

from __future__ import annotations

import logging
from neo4j import Driver

logger = logging.getLogger(__name__)

# ── Constraints ─────────────────────────────────────────────────────────────
# Uniqueness on every node type's id property.
_CONSTRAINTS: list[str] = [
    "CREATE CONSTRAINT user_id        IF NOT EXISTS FOR (n:User)        REQUIRE n.id IS UNIQUE",
    "CREATE CONSTRAINT domain_id      IF NOT EXISTS FOR (n:Domain)      REQUIRE n.id IS UNIQUE",
    "CREATE CONSTRAINT concept_id     IF NOT EXISTS FOR (n:Concept)     REQUIRE n.id IS UNIQUE",
    "CREATE CONSTRAINT resource_id    IF NOT EXISTS FOR (n:Resource)    REQUIRE n.id IS UNIQUE",
    "CREATE CONSTRAINT quiz_id        IF NOT EXISTS FOR (n:Quiz)        REQUIRE n.id IS UNIQUE",
    "CREATE CONSTRAINT quiz_attempt_id IF NOT EXISTS FOR (n:QuizAttempt) REQUIRE n.id IS UNIQUE",
    "CREATE CONSTRAINT journal_id     IF NOT EXISTS FOR (n:Journal)     REQUIRE n.id IS UNIQUE",
]

# ── Indexes ─────────────────────────────────────────────────────────────────
_INDEXES: list[str] = [
    "CREATE INDEX concept_name  IF NOT EXISTS FOR (n:Concept)  ON (n.name)",
    "CREATE INDEX domain_name   IF NOT EXISTS FOR (n:Domain)   ON (n.name)",
    "CREATE INDEX resource_title IF NOT EXISTS FOR (n:Resource) ON (n.title)",
]


class SchemaManager:
    """Create / drop Neo4j constraints and indexes."""

    def __init__(self, driver: Driver) -> None:
        self._driver = driver

    # -- public API ----------------------------------------------------------

    def create_constraints(self) -> int:
        """Run all uniqueness constraints. Return count executed."""
        return self._run_statements(_CONSTRAINTS, "constraint")

    def create_indexes(self) -> int:
        """Run all index statements. Return count executed."""
        return self._run_statements(_INDEXES, "index")

    def init_schema(self) -> dict[str, int]:
        """Run all constraints + indexes. Return summary dict."""
        constraints = self.create_constraints()
        indexes = self.create_indexes()
        logger.info(
            "Schema initialised: %d constraints, %d indexes", constraints, indexes
        )
        return {"constraints": constraints, "indexes": indexes}

    def drop_all(self) -> None:
        """Drop every constraint and index (for testing / reset)."""
        with self._driver.session() as session:
            # drop constraints
            for rec in session.run("SHOW CONSTRAINTS"):
                session.run(f"DROP CONSTRAINT {rec['name']}")
            # drop indexes
            for rec in session.run("SHOW INDEXES"):
                if rec["type"] != "LOOKUP":  # keep default lookup indexes
                    session.run(f"DROP INDEX {rec['name']}")
            # delete all nodes and relationships
            session.run("MATCH (n) DETACH DELETE n")
        logger.info("All constraints, indexes, and data dropped")

    # -- internals -----------------------------------------------------------

    def _run_statements(self, stmts: list[str], label: str) -> int:
        with self._driver.session() as session:
            for stmt in stmts:
                session.run(stmt)
                logger.debug("Applied %s: %s", label, stmt.split("FOR")[0].strip())
        return len(stmts)
