#!/usr/bin/env python3
"""Purge all data from the Neo4j database.

Usage:
    cd backend
    source .venv/bin/activate
    python scripts/purge_db.py              # interactive confirmation
    python scripts/purge_db.py --force      # skip confirmation
    python scripts/purge_db.py --dry-run    # show counts without deleting
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from dotenv import load_dotenv
load_dotenv(Path(__file__).resolve().parent.parent.parent / ".env")

import argparse
from app.graph.connection import Neo4jConnection


def get_counts(conn: Neo4jConnection) -> dict:
    """Return node and relationship counts."""
    with conn.get_session() as session:
        nodes = session.run("MATCH (n) RETURN count(n) AS c").single()["c"]
        rels = session.run("MATCH ()-[r]->() RETURN count(r) AS c").single()["c"]
        labels = session.run(
            "MATCH (n) RETURN DISTINCT labels(n) AS l, count(n) AS c ORDER BY c DESC"
        ).data()
    return {"nodes": nodes, "relationships": rels, "labels": labels}


def purge(conn: Neo4jConnection) -> None:
    """Delete all nodes and relationships in batches."""
    with conn.get_session() as session:
        # Drop constraints and indexes first
        constraints = session.run("SHOW CONSTRAINTS").data()
        for c in constraints:
            name = c.get("name")
            if name:
                session.run(f"DROP CONSTRAINT {name} IF EXISTS")
                print(f"  Dropped constraint: {name}")

        indexes = session.run("SHOW INDEXES").data()
        for idx in indexes:
            name = idx.get("name")
            # Skip lookup indexes (built-in, can't be dropped)
            if name and idx.get("type") != "LOOKUP":
                session.run(f"DROP INDEX {name} IF EXISTS")
                print(f"  Dropped index: {name}")

    # Delete in batches to avoid memory issues on large graphs
    total_deleted = 0
    batch_size = 10000
    while True:
        with conn.get_session() as session:
            result = session.run(
                f"MATCH (n) WITH n LIMIT {batch_size} DETACH DELETE n RETURN count(*) AS deleted"
            ).single()
            deleted = result["deleted"]
            total_deleted += deleted
            if deleted > 0:
                print(f"  Deleted {total_deleted} nodes so far...")
            if deleted < batch_size:
                break

    return total_deleted


def main():
    parser = argparse.ArgumentParser(description="Purge all data from Neo4j")
    parser.add_argument("--force", action="store_true", help="Skip confirmation prompt")
    parser.add_argument("--dry-run", action="store_true", help="Show counts without deleting")
    args = parser.parse_args()

    conn = Neo4jConnection()

    if not conn.health_check():
        print("ERROR: Cannot connect to Neo4j. Check your .env configuration.")
        sys.exit(1)

    counts = get_counts(conn)
    print(f"\nDatabase contents:")
    print(f"  Nodes:         {counts['nodes']}")
    print(f"  Relationships: {counts['relationships']}")
    if counts["labels"]:
        print(f"  Labels:")
        for item in counts["labels"]:
            print(f"    {', '.join(item['l'])}: {item['c']}")

    if counts["nodes"] == 0 and counts["relationships"] == 0:
        print("\nDatabase is already empty. Nothing to purge.")
        conn.close()
        return

    if args.dry_run:
        print("\n[dry-run] No changes made.")
        conn.close()
        return

    if not args.force:
        answer = input(f"\nThis will DELETE all {counts['nodes']} nodes and {counts['relationships']} relationships. Continue? [y/N] ")
        if answer.strip().lower() != "y":
            print("Aborted.")
            conn.close()
            return

    print("\nPurging database...")
    total = purge(conn)
    print(f"\nDone. Deleted {total} nodes (with all relationships).")

    # Verify
    after = get_counts(conn)
    print(f"Remaining: {after['nodes']} nodes, {after['relationships']} relationships")

    conn.close()


if __name__ == "__main__":
    main()