"""Smoke test: connect to Neo4j, create schema, CRUD a node, clean up."""

import sys
import uuid
from pathlib import Path

# Ensure backend/ is on sys.path when running as a script
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from dotenv import load_dotenv

# Load .env from project root
load_dotenv(Path(__file__).resolve().parent.parent.parent / ".env")

from app.graph.connection import Neo4jConnection
from app.graph.schema import SchemaManager


def main() -> None:
    conn = Neo4jConnection()

    # 1. Health check
    assert conn.health_check(), "Cannot reach Neo4j"
    print("[OK] Connected to Neo4j")

    schema = SchemaManager(conn._driver)

    # 2. Create schema
    result = schema.init_schema()
    print(f"[OK] Schema created: {result}")

    # 3. Create a test Domain + Concept
    domain_id = f"test-domain-{uuid.uuid4().hex[:8]}"
    concept_id = f"test-concept-{uuid.uuid4().hex[:8]}"

    with conn.get_session() as session:
        session.run(
            """
            CREATE (d:Domain {id: $did, name: 'Test Cooking', color: '#22C55E'})
            CREATE (c:Concept {id: $cid, name: 'Test Heat Control',
                               description: 'Managing heat sources',
                               difficulty: 3, mastery: null})
            CREATE (d)-[:CONTAINS]->(c)
            """,
            did=domain_id,
            cid=concept_id,
        )
    print(f"[OK] Created Domain({domain_id}) + Concept({concept_id})")

    # 4. Query it back
    with conn.get_session() as session:
        record = session.run(
            """
            MATCH (d:Domain {id: $did})-[:CONTAINS]->(c:Concept {id: $cid})
            RETURN d.name AS domain, c.name AS concept, c.difficulty AS difficulty
            """,
            did=domain_id,
            cid=concept_id,
        ).single()

    assert record is not None, "Query returned no results"
    assert record["domain"] == "Test Cooking"
    assert record["concept"] == "Test Heat Control"
    assert record["difficulty"] == 3
    print(f"[OK] Queried back: {record['domain']} -> {record['concept']}")

    # 5. Clean up test data
    with conn.get_session() as session:
        session.run(
            "MATCH (d:Domain {id: $did})-[r:CONTAINS]->(c:Concept {id: $cid}) DELETE r, d, c",
            did=domain_id,
            cid=concept_id,
        )
    print("[OK] Cleaned up test data")

    conn.close()
    print("\n=== All tests passed ===")


if __name__ == "__main__":
    main()
