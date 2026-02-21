#!/usr/bin/env python3
"""Seed Neo4j with demo data matching the API mock graph.

Usage:
    cd backend
    source .venv/bin/activate
    python scripts/seed_demo.py          # seed (idempotent)
    python scripts/seed_demo.py --reset  # wipe + re-seed
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from dotenv import load_dotenv
load_dotenv(Path(__file__).resolve().parent.parent.parent / ".env")

import argparse
from app.graph.connection import Neo4jConnection
from app.graph.schema import SchemaManager
from app.graph.operations import GraphOperations

# ── Default user ───────────────────────────────────────────────────────────
USER_ID = "demo-user"

# ── Domains ────────────────────────────────────────────────────────────────
DOMAINS = [
    {"id": "cooking",   "name": "Cooking",   "color": "#22C55E", "description": "Culinary arts and food preparation"},
    {"id": "chemistry", "name": "Chemistry", "color": "#3B82F6", "description": "Study of matter and reactions"},
    {"id": "music",     "name": "Music",     "color": "#A855F7", "description": "Theory and practice of music"},
]

# ── Concepts ───────────────────────────────────────────────────────────────
# IDs match the mock data in api/routes/graph.py
CONCEPTS = [
    # Cooking — mastered / strong
    {"id": "knife-skills",        "name": "Knife Skills",        "domain": "cooking", "mastery": 0.92, "difficulty": 3, "description": "Proper knife handling, cuts, and techniques"},
    {"id": "heat-control",        "name": "Heat Control",        "domain": "cooking", "mastery": 0.85, "difficulty": 4, "description": "Managing heat sources: high vs low heat, direct vs indirect"},
    {"id": "sauteing",            "name": "Sautéing",            "domain": "cooking", "mastery": 0.70, "difficulty": 4, "description": "Quick cooking in a small amount of fat over high heat"},
    {"id": "braising",            "name": "Braising",            "domain": "cooking", "mastery": 0.45, "difficulty": 5, "description": "Slow cooking in liquid at low temperature"},
    {"id": "sauces",              "name": "Sauces",              "domain": "cooking", "mastery": 0.60, "difficulty": 6, "description": "Foundation sauces and derivatives"},
    {"id": "roux",                "name": "Roux",                "domain": "cooking", "mastery": 0.55, "difficulty": 5, "description": "Fat + flour base for thickening sauces"},
    {"id": "emulsification",      "name": "Emulsification",      "domain": "cooking", "mastery": 0.40, "difficulty": 6, "description": "Combining immiscible liquids (oil + water)"},
    {"id": "flavor-profiles",     "name": "Flavor Profiles",     "domain": "cooking", "mastery": 0.75, "difficulty": 5, "description": "Balancing sweet, sour, salty, bitter, umami"},
    {"id": "maillard-reaction",   "name": "Maillard Reaction",   "domain": "cooking", "mastery": 0.65, "difficulty": 6, "description": "Chemical browning reaction between amino acids and sugars"},
    {"id": "vegetable-prep",      "name": "Vegetable Prep",      "domain": "cooking", "mastery": 0.88, "difficulty": 3, "description": "Washing, peeling, cutting vegetables"},
    {"id": "meat-cuts",           "name": "Meat Cuts",           "domain": "cooking", "mastery": 0.50, "difficulty": 4, "description": "Understanding primal and sub-primal cuts"},
    {"id": "baking-fundamentals", "name": "Baking Fundamentals", "domain": "cooking", "mastery": 0.30, "difficulty": 5, "description": "Flour, leavening, oven fundamentals"},
    {"id": "seasoning",           "name": "Seasoning",           "domain": "cooking", "mastery": 0.80, "difficulty": 3, "description": "Salt, pepper, herbs, spice layering"},
    {"id": "stock-making",        "name": "Stock Making",        "domain": "cooking", "mastery": 0.55, "difficulty": 5, "description": "Building flavorful stocks and broths"},
    {"id": "food-safety",         "name": "Food Safety",         "domain": "cooking", "mastery": 0.90, "difficulty": 3, "description": "Temperature zones, cross-contamination, storage"},
    # Cooking — frontier
    {"id": "caramelization",      "name": "Caramelization",      "domain": "cooking", "mastery": None, "difficulty": 5, "description": "Browning sugar through heat — distinct from Maillard"},
    {"id": "smoke-points",        "name": "Smoke Points",        "domain": "cooking", "mastery": None, "difficulty": 4, "description": "Oil temperatures before burning and off-flavors"},
    {"id": "sous-vide",           "name": "Sous Vide",           "domain": "cooking", "mastery": None, "difficulty": 6, "description": "Precision temperature cooking in vacuum-sealed bags"},

    # Chemistry
    {"id": "molecular-bonds",     "name": "Molecular Bonds",     "domain": "chemistry", "mastery": 0.55, "difficulty": 6, "description": "Ionic, covalent, and metallic bonding"},
    {"id": "organic-chemistry",   "name": "Organic Chemistry",   "domain": "chemistry", "mastery": None, "difficulty": 7, "description": "Carbon-based compounds and their reactions"},
    {"id": "ph-and-acidity",      "name": "pH and Acidity",      "domain": "chemistry", "mastery": 0.40, "difficulty": 5, "description": "Acid-base scale and buffer systems"},
    {"id": "chemical-reactions",  "name": "Chemical Reactions",  "domain": "chemistry", "mastery": 0.45, "difficulty": 6, "description": "Types of reactions: synthesis, decomposition, exchange"},
    {"id": "solutions",           "name": "Solutions & Mixtures","domain": "chemistry", "mastery": 0.35, "difficulty": 5, "description": "Solutes, solvents, concentration, saturation"},
    {"id": "periodic-table",      "name": "Periodic Table",      "domain": "chemistry", "mastery": 0.60, "difficulty": 4, "description": "Element organization, groups, periods, trends"},
    {"id": "thermodynamics",      "name": "Thermodynamics",      "domain": "chemistry", "mastery": None, "difficulty": 7, "description": "Energy, entropy, and spontaneous reactions"},
    {"id": "catalysts",           "name": "Catalysts",           "domain": "chemistry", "mastery": 0.30, "difficulty": 6, "description": "Substances that speed reactions without being consumed"},

    # Music
    {"id": "rhythm",  "name": "Rhythm",  "domain": "music", "mastery": 0.60, "difficulty": 4, "description": "Time signatures, beats, tempo, syncopation"},
    {"id": "scales",  "name": "Scales",  "domain": "music", "mastery": 0.45, "difficulty": 5, "description": "Major, minor, pentatonic, modal scales"},
    {"id": "chords",  "name": "Chords",  "domain": "music", "mastery": 0.35, "difficulty": 5, "description": "Triads, 7ths, inversions, voicings"},
    {"id": "melody",  "name": "Melody",  "domain": "music", "mastery": 0.40, "difficulty": 5, "description": "Melodic lines, intervals, phrasing"},
    {"id": "harmony", "name": "Harmony", "domain": "music", "mastery": None, "difficulty": 6, "description": "Chord progressions, voice leading, counterpoint"},
]

# ── Edges ──────────────────────────────────────────────────────────────────
EDGES = [
    # Cooking internals
    {"source": "knife-skills",      "target": "vegetable-prep",       "type": "PREREQUISITE"},
    {"source": "knife-skills",      "target": "meat-cuts",            "type": "RELATED_TO"},
    {"source": "heat-control",      "target": "sauteing",             "type": "PREREQUISITE"},
    {"source": "heat-control",      "target": "braising",             "type": "PREREQUISITE"},
    {"source": "heat-control",      "target": "maillard-reaction",    "type": "PREREQUISITE"},
    {"source": "sauces",            "target": "roux",                 "type": "PREREQUISITE"},
    {"source": "sauces",            "target": "emulsification",       "type": "RELATED_TO"},
    {"source": "flavor-profiles",   "target": "seasoning",            "type": "RELATED_TO"},
    {"source": "flavor-profiles",   "target": "sauces",              "type": "RELATED_TO"},
    {"source": "sauteing",          "target": "flavor-profiles",      "type": "RELATED_TO"},
    {"source": "maillard-reaction", "target": "caramelization",       "type": "RELATED_TO"},
    {"source": "heat-control",      "target": "smoke-points",         "type": "RELATED_TO"},
    {"source": "heat-control",      "target": "sous-vide",            "type": "RELATED_TO"},
    {"source": "baking-fundamentals","target": "roux",                "type": "RELATED_TO"},
    {"source": "meat-cuts",         "target": "food-safety",          "type": "RELATED_TO"},
    {"source": "braising",          "target": "stock-making",         "type": "RELATED_TO"},

    # Chemistry internals
    {"source": "molecular-bonds",   "target": "chemical-reactions",   "type": "PREREQUISITE"},
    {"source": "molecular-bonds",   "target": "organic-chemistry",    "type": "PREREQUISITE"},
    {"source": "chemical-reactions", "target": "catalysts",           "type": "RELATED_TO"},
    {"source": "ph-and-acidity",    "target": "solutions",           "type": "RELATED_TO"},
    {"source": "periodic-table",    "target": "molecular-bonds",     "type": "PREREQUISITE"},
    {"source": "chemical-reactions", "target": "thermodynamics",      "type": "RELATED_TO"},

    # Music internals
    {"source": "rhythm",  "target": "melody",  "type": "RELATED_TO"},
    {"source": "scales",  "target": "chords",  "type": "PREREQUISITE"},
    {"source": "scales",  "target": "melody",  "type": "RELATED_TO"},
    {"source": "chords",  "target": "harmony", "type": "PREREQUISITE"},

    # Bridges: Cooking <-> Chemistry
    {"source": "maillard-reaction", "target": "organic-chemistry",  "type": "BRIDGES", "strength": 0.9},
    {"source": "emulsification",    "target": "solutions",          "type": "BRIDGES", "strength": 0.7},
]

# ── Sample resources (2 with content, 1 with audio) ───────────────────────
RESOURCES = [
    {
        "id": "res-maillard",
        "title": "Understanding the Maillard Reaction",
        "type": "generated",
        "concept_name": "Maillard Reaction",
        "format": "article",
        "duration_minutes": 7,
        "content_md": (
            "# The Maillard Reaction\n\n"
            "Yesterday you learned about heat control — knowing when to use "
            "high vs low heat. Today we go one level deeper: what actually "
            "happens to food at the molecular level when you apply heat.\n\n"
            "## What Is It?\n\n"
            "The Maillard reaction is a chemical reaction between amino acids "
            "and reducing sugars that gives browned food its distinctive flavor. "
            "Named after French chemist Louis-Camille Maillard, who first "
            "described it in 1912.\n\n"
            "## Why It Matters\n\n"
            "Every time you sear a steak, toast bread, or roast coffee beans, "
            "the Maillard reaction is creating hundreds of different flavor "
            "compounds. It's why grilled food tastes so much better than boiled.\n\n"
            "## Key Concepts\n\n"
            "- **Temperature threshold**: 280°F (140°C) minimum\n"
            "- **Moisture matters**: Surface must be dry for browning\n"
            "- **Not caramelization**: That's a different reaction (sugar-only)\n"
            "- **pH sensitivity**: Slightly alkaline conditions speed it up\n"
        ),
    },
    {
        "id": "res-heat-control",
        "title": "Heat Control Fundamentals",
        "type": "generated",
        "concept_name": "Heat Control",
        "format": "tutorial",
        "duration_minutes": 8,
        "content_md": (
            "# Heat Control\n\n"
            "Heat control is the foundation of all cooking. Understanding "
            "when and how to apply heat is the difference between a home cook "
            "and a confident cook.\n\n"
            "## The Three Zones\n\n"
            "- **Low (200-300°F)**: Braising, slow roasting, rendering fat\n"
            "- **Medium (300-400°F)**: Baking, sautéing, simmering sauces\n"
            "- **High (400°F+)**: Searing, stir-frying, deep frying\n"
        ),
        "audio_url": "/static/audio/heat-control.mp3",
    },
]


def seed(conn: Neo4jConnection, *, reset: bool = False) -> None:
    if reset:
        print("[RESET] Dropping all data…")
        schema = SchemaManager(conn._driver)
        schema.drop_all()
        schema.init_schema()
        print("[RESET] Schema re-created")

    ops = GraphOperations(conn)

    # Pass 1: Seed concepts per domain (no edges yet — avoids cross-domain misses)
    for domain in DOMAINS:
        domain_concepts = [c for c in CONCEPTS if c["domain"] == domain["id"]]
        domain_resources = [r for r in RESOURCES
                           if any(_matches(r, c) for c in domain_concepts)]

        stats = ops.merge_subgraph(
            user_id=USER_ID,
            domain_name=domain["name"],
            domain_color=domain["color"],
            concepts=domain_concepts,
            edges=[],  # edges in pass 2
            resources=domain_resources,
        )
        print(f"  [{domain['name']}] concepts: {stats}")

    # Pass 2: Create all edges (all concepts exist now, including cross-domain)
    edge_stats = ops.merge_subgraph(
        user_id=USER_ID,
        domain_name=DOMAINS[0]["name"],
        domain_color=DOMAINS[0]["color"],
        concepts=[],  # already created
        edges=EDGES,
        resources=[],
    )
    print(f"  [Edges] {edge_stats}")

    print("\n[OK] Demo data seeded successfully!")

    # Quick verification
    viz = ops.get_graph_for_visualization()
    s = viz["stats"]
    print(f"  Graph: {s['total_concepts']} concepts, {s['total_domains']} domains, "
          f"{s['total_bridges']} bridges, {s['frontier_count']} frontier, "
          f"{s['mastered_count']} mastered")

    frontier = ops.get_frontier()
    print(f"  Frontier concepts: {[f['name'] for f in frontier]}")

    bridges = ops.get_bridges()
    print(f"  Bridge edges: {[(b['source'], b['target']) for b in bridges]}")


def _matches(resource: dict, concept: dict) -> bool:
    return resource.get("concept_name", "").lower() == concept["name"].lower()


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--reset", action="store_true",
                        help="Wipe all data before seeding")
    args = parser.parse_args()

    conn = Neo4jConnection()
    try:
        assert conn.health_check(), "Cannot reach Neo4j"
        print("[OK] Connected to Neo4j")
        seed(conn, reset=args.reset)
    finally:
        conn.close()
