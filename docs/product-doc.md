# Pomodorino — Product Documentation

## Your Knowledge Has a Shape

Pomodorino is a personal learning system that turns everything you study into a living knowledge graph. Every concept, connection, and breakthrough gets mapped. Over time, you don't just accumulate facts — you build a visible, explorable universe of what you know.

---

## The Problem

You've read 50 articles about machine learning, watched 20 cooking videos, taken 3 online courses on finance. What do you actually **know**?

You can't answer that. Nobody can. Learning today is:
- **Scattered** — across apps, bookmarks, YouTube history, forgotten Kindle highlights
- **Flat** — no connections between what you learned in biology and what you're studying in cooking
- **Invisible** — no way to see your progress, gaps, or the shape of your knowledge
- **Passive** — you consume content but never get tested on it or guided on what to explore next

The result: you feel like you're always learning but never getting anywhere.

---

## The Solution

Pomodorino does three things:

### 1. Learns what you learn
Every topic you study gets decomposed into concepts and relationships by an AI, then stored in a knowledge graph. "Beef cuts" isn't a flat topic — it's connected to cooking temperatures, which connects to food safety, which connects to the chemistry of Maillard reactions.

### 2. Shows you the shape of your knowledge
Your graph is visual and explorable. You can see:
- **Domain islands** — clusters of related knowledge (Cooking, Programming, Music)
- **Bridges** — surprising connections between domains you didn't expect
- **Frontiers** — the glowing edge of what you almost know, one lesson away
- **Depth** — strong nodes (quizzed well) vs weak nodes (shaky understanding)

### 3. Guides what to explore next
Instead of "here's a random lesson," the graph tells you: "You know X and Y. Z connects them and you haven't explored it. 7-minute audio lesson ready for your commute."

---

## Real-World Use Cases

These aren't hypothetical — they're the actual scenarios driving the product design.

### Visual Learning: "Different types of garden hoses"
Learning materials **need images**. When you're comparing a soaker hose vs an expandable hose, text alone fails. The Discovery Agent pulls image URLs from resources. The Generation Agent embeds images inline. Graph nodes for visual topics display thumbnails.

**What this means technically:** `Resource` nodes have an `image_urls: [string]` property. Generated content includes markdown image references. The graph renderer shows node thumbnails on hover/tap.

### Intent-Aware Discovery: "Automatic blinds"
You say "I want to learn about automatic blinds." But WHY matters:
- Already have blinds → focus on smart motors, hub integration, HomeKit/Alexa setup
- Shopping for blinds → focus on types, materials, cleaning, light filtering, motorization options

The Discovery Agent asks 1-2 clarifying questions before generating the learning path. This isn't a chatbot — it's targeted disambiguation that changes which subgraph gets built.

### Comparison Mode: "Tiles vs epoxy coating for garage floor"
Some learning isn't "teach me a concept" — it's "help me compare options." The Generation Agent supports a **comparison format**: side-by-side breakdown of cost, durability, DIY difficulty, maintenance, aesthetics. The graph models this as two concept nodes with a `CONTRASTS` edge.

### Learning → Doing → Journaling: "Cooking beef cuts"
The most powerful loop:
```
Learn (ribeye basics, 7 min) → Cook (try it yourself)
  → Journal ("225°F, 2hrs, too much salt, next time less rub")
  → Reference (next time you cook, YOUR notes surface alongside the lesson)
```

Users can add **experience nodes** — personal entries linked back to the concepts they learned. Your cooking notes become first-class knowledge in the graph:
```
(Ribeye) ← LEARNED_FROM ← (Resource: "Beef Cuts Guide")
(Ribeye) ← EXPERIENCED ← (Journal: "My first reverse sear - 225°F 2hrs, too salty")
```

Over time, your graph contains both what you studied AND what you actually did.

### Hobby Content: "WoW dungeon boss strategies"
The product doesn't gatekeep "productive" learning. Gaming strategies, hobby trivia, niche interests — all valid. The graph treats all knowledge equally. Your WoW boss knowledge island exists alongside your cooking island, and if a bridge forms (reaction timing? resource management?) the system finds it.

### User-Directed Exploration: "I learned beef cuts, now I want to learn cooking methods"
After finishing a topic, the graph shows frontier nodes — but the user picks which direction to go. Not just "here's our recommendation" but "here are 4 frontier paths, which excites you?" The graph's frontier view becomes a menu of possibilities.

---

## User Experience

### First Use

```
You: "I want to learn about cooking"

Pomodorino:
  → Discovery agent finds subtopics: knife skills, heat control,
    flavor profiles, meat cuts, sauces, baking fundamentals
  → Each subtopic gets connected to prerequisites and related concepts
  → Your first knowledge graph appears: a small cluster of ~20 nodes

  "Here's your cooking knowledge map. I've found 6 starting points.
   Want to start with Knife Skills? It's foundational —
   everything else builds on it. 8-minute lesson."
```

### Daily Use (Commute)

```
You open the app at 8:15am, boarding the train.

Pomodorino:
  "Good morning. You have 25 minutes.

   Recommended: Maillard Reaction (7 min audio)
   Why: You learned about heat control yesterday.
   The Maillard reaction is how heat creates flavor —
   it connects your cooking knowledge to food chemistry.

   [Play Audio] [Show me other options] [Explore my graph]"

You tap Play. MiniMax-generated audio lesson plays:
  "Yesterday you learned about heat control — knowing when
   to use high vs low heat. Today we're going one level
   deeper: what actually happens to food at the molecular
   level when you apply heat..."

After the lesson, a 4-question quiz pops up.
You get 3/4 right.

Your graph updates:
  → (Maillard Reaction) node appears, connected to (Heat Control)
  → New frontier nodes glow: (Caramelization), (Smoke Points), (Browning Techniques)
  → (Heat Control) node gets stronger (reinforced by connected learning)
```

### Weekly Review

```
You open the graph view on Sunday.

Your knowledge universe shows:
  ┌─────────────────────────────────────────────┐
  │                                             │
  │   🟢🟢🟢        🔵🔵                       │
  │  🟢 COOKING 🟢   🔵 CHEMISTRY 🔵           │
  │   🟢🟢🟢        🔵🔵                       │
  │       ╲              ╱                      │
  │        ╲    🟡🟡   ╱                        │
  │         ── FOOD  ──                         │
  │            SCIENCE                          │
  │            🟡🟡                              │
  │                                             │
  │                          🟣🟣               │
  │                         🟣 MUSIC 🟣         │
  │                          🟣🟣               │
  │                    (no bridges yet)         │
  │                                             │
  │  ○○○ = frontier (unexplored, adjacent)     │
  │  ●●● = known (quizzed, strong)             │
  │  ◐◐◐ = weak (quizzed, struggled)           │
  └─────────────────────────────────────────────┘

Pomodorino:
  "This week: 12 concepts learned, 3 quizzes passed.
   Your cooking and chemistry islands are starting to
   merge through food science — that's a bridge forming.

   Music is isolated. Want me to find connections?
   (Fun fact: rhythm and cooking timing share pattern
   recognition skills. I can build that bridge.)"
```

### The "Aha" Moment

Six months in, your graph has 500+ nodes across 8 domains. You're studying photography and Pomodorino says:

> "You already understand color theory from your painting interest,
> exposure from your physics coursework, and composition from your
> architecture study. Photography connects all three.
> You're closer to understanding it than you think — you already
> know 60% of the prerequisites."

No flat learning app can do this. Only a graph can see that painting, physics, and architecture converge on photography.

---

## Core Concepts

### Knowledge Graph Structure

```
NODES (what you know):
  Concept     — a single learnable idea ("Maillard Reaction")
  Domain      — a top-level category ("Cooking", "Chemistry")
  Resource    — a learning resource (video, article, generated content)
  Quiz        — an assessment tied to a concept

EDGES (how things connect):
  CONTAINS        — Domain contains Concepts
  PREREQUISITE    — Concept A must come before Concept B
  RELATED_TO      — Concepts that reinforce each other
  BRIDGES         — Cross-domain connections
  LEARNED_FROM    — User learned Concept from Resource
  ASSESSED_BY     — Concept is tested by Quiz

NODE PROPERTIES:
  concept.mastery     — 0.0 to 1.0 (from quiz performance)
  concept.last_seen   — timestamp of last interaction
  concept.times_seen  — reinforcement count
  concept.difficulty  — estimated difficulty (1-10)

EDGE PROPERTIES:
  prerequisite.strength  — how strongly A is required for B (0-1)
  related_to.type        — "supports", "contrasts", "extends", "applies"
  bridges.discovered_by  — "system" or "user" (did AI find it or did you?)
```

### Mastery Model

Concepts aren't binary (known/unknown). Mastery is a spectrum:

| State | Mastery | Visual | Meaning |
|-------|---------|--------|---------|
| **Unseen** | — | Dim, no outline | Exists in graph but user hasn't encountered it |
| **Frontier** | — | Glowing outline | Adjacent to known concepts, recommended next |
| **Encountered** | 0.0-0.3 | Faded fill | Studied but not quizzed or scored poorly |
| **Developing** | 0.3-0.6 | Partial fill | Some quiz success, needs reinforcement |
| **Strong** | 0.6-0.9 | Solid fill | Consistently quizzes well |
| **Mastered** | 0.9-1.0 | Solid + glow | High quiz scores across multiple sessions |
| **Decaying** | Dropping | Fading fill | Haven't reviewed in a while, mastery declining |

Mastery decays over time (spaced repetition curve). Pomodorino will nudge you to revisit decaying nodes before they fade.

### Domain Islands

The graph naturally clusters into domains. Each domain is an "island" of densely connected concepts. The interesting parts are:

- **Bridges** — edges between islands. "Food Science" bridges Cooking and Chemistry. These are the most valuable learning moments.
- **Peninsulas** — concepts at the edge of an island, reaching toward another. "Color Theory" in Painting reaches toward Photography.
- **Archipelagos** — small isolated clusters that haven't connected to anything yet. Opportunities for bridge-building.

### Frontier Detection

The frontier is everything one hop away from your known concepts that you haven't learned yet. This is the most actionable part of the graph:

```cypher
// Find frontier concepts: unknown nodes adjacent to known ones
MATCH (known:Concept)-[:RELATED_TO|PREREQUISITE]->(frontier:Concept)
WHERE known.mastery > 0.3
  AND frontier.mastery IS NULL
  AND NOT EXISTS {
    MATCH (frontier)-[:PREREQUISITE]->(prereq:Concept)
    WHERE prereq.mastery < 0.3 OR prereq.mastery IS NULL
  }
RETURN frontier
ORDER BY SIZE([(k:Concept)-[:RELATED_TO|PREREQUISITE]->(frontier)
              WHERE k.mastery > 0.3 | k]) DESC
```

Translation: find concepts you haven't learned that are connected to things you know, where all prerequisites are met. Rank by how many known concepts connect to them (more connections = higher value to learn).

---

## The Four Agents

### 1. Discovery Agent
**Trigger:** User adds a new interest or explores a frontier node.

**What it does:**
1. Takes the concept/interest + surrounding graph context
2. **Asks 1-2 clarifying questions** if the intent is ambiguous (why are you learning this? what's your context?)
3. Searches for real resources (YouTube, articles, images)
4. Decomposes into sub-concepts with relationships
5. Returns a subgraph to merge into Neo4j

**Intent clarification example:**
```
User: "I want to learn about automatic blinds"

Agent: "Quick question — are you:
  A) Looking to automate blinds you already have (smart motors, hub setup)
  B) Researching what blinds to buy (types, materials, motorization options)
  C) Just curious about how they work in general"

User picks B → Agent builds a purchasing-oriented learning path
```

**Input:** `"I want to learn about sourdough baking"` + user's existing Cooking subgraph
**Output:** 15-20 new concept nodes, prerequisite/related edges, 5-10 resource nodes (with image URLs where visual learning matters)

### 2. Generation Agent
**Trigger:** User starts a lesson on a concept that needs generated content.

**What it does:**
1. Reads the concept node + its graph neighborhood (prerequisites, related concepts)
2. Checks what the user already knows (mastery of connected nodes)
3. Generates content calibrated to: user's existing knowledge, optimal duration, content format
4. Content references what the user already knows: "Remember heat control from last week? Sourdough fermentation is the opposite problem — you need to control temperature to slow a reaction, not speed one up."

**Content formats:** article, tutorial, checklist, guide, code walkthrough, **comparison** (side-by-side for decision-oriented learning like "tiles vs epoxy")

**Image support:** For visual topics (hose types, beef cuts, blind styles), content includes inline image URLs sourced during discovery. The resource node stores `image_urls` for reference.

**Key difference from v1:** Content is personalized based on graph context, not generic.

### 3. Quiz Agent
**Trigger:** After completing a lesson.

**What it does:**
1. Generates 4 multiple-choice questions from the content
2. Questions test both new concepts AND connections to existing knowledge
3. Results update the concept node's mastery score
4. Low scores on prerequisite connections trigger review recommendations

### 4. Recommendation Agent
**Trigger:** User opens the app or asks "what should I learn next?"

**What it does:**
Graph-first recommendation via traversal:

```
1. Find all frontier nodes (one hop from known, prerequisites met)
2. Score each by:
   - Bridge potential: does this connect two islands? (+++)
   - Cluster density: how many known nodes point to it? (++)
   - Decay rescue: does learning this reinforce decaying nodes? (+)
   - Time fit: does the lesson fit available time? (+)
   - Interest priority: user's stated priority for this domain (+)
3. Pick top recommendation
4. Generate human explanation: "This connects your cooking
   knowledge to chemistry — that's a new bridge forming."
```

### 5. Audio Agent (MiniMax)
**Trigger:** User requests audio or is in "commute mode."

**What it does:**
1. Takes generated content from the Generation Agent
2. Adapts it for spoken format (shorter sentences, more conversational, verbal signposts)
3. Sends to MiniMax TTS for natural speech synthesis
4. Optionally uses a consistent "teacher voice" (voice cloning)
5. **Stores the generated audio** — audio is persisted, not regenerated each time

**Audio Library:** Every generated audio lesson is saved and replayable. Users can go back to any lesson they've listened to before. The Resource node stores `audio_url` and `audio_generated_at`. The UI provides an audio history/library accessible from the Commute tab.

### 6. Journal / Experience Logging (User-Generated)
**Trigger:** User taps "Add My Experience" on any learned concept.

**What it does:**
This isn't an agent — it's a user input flow that creates experience nodes in the graph.

```
User finishes learning about Ribeye:
  → Taps "I tried this"
  → Writes: "Reverse seared at 225°F for 2 hours, used too much salt.
             Next time: less rub, pull at 120°F internal temp."
  → System creates:
     (Journal: "My first reverse sear") -[EXPERIENCED]-> (Ribeye)
     (Journal) has properties: {notes, date, rating, photos}
```

Next time the user studies a related topic (e.g., "Seasoning Ratios"), the Generation Agent can reference their journal: *"Last time you cooked ribeye, you noted the salt was too heavy. Here's a seasoning ratio framework..."*

This is what turns the knowledge graph from "stuff I read" into "stuff I actually know."

---

## Data Model (Neo4j)

### Schema

```
// User
(:User {id, name, created_at})

// Domains & Concepts
(:Domain {id, name, color, description})
(:Concept {id, name, description, difficulty, mastery, last_seen,
           times_seen, created_at, image_url})

// Learning Resources
(:Resource {id, title, type, url, duration_minutes, content_md,
            audio_url, audio_generated_at, image_urls, word_count, format})
  // format: "article"|"tutorial"|"checklist"|"guide"|"code_walkthrough"|"comparison"
  // type: "generated"|"video"|"article"|"external"

// Assessments
(:Quiz {id, questions_json, created_at})
(:QuizAttempt {id, score, answers_json, completed_at})

// User Experience Entries (personal journal)
(:Journal {id, notes, date, rating, photos, created_at})

// Relationships
(:User)-[:STUDIES]->(:Domain)
(:Domain)-[:CONTAINS]->(:Concept)
(:Concept)-[:PREREQUISITE {strength: 0.0-1.0}]->(:Concept)
(:Concept)-[:RELATED_TO {type: "supports"|"contrasts"|"extends"|"applies"}]->(:Concept)
(:Concept)-[:BRIDGES {discovered_by: "system"|"user"}]->(:Concept)  // cross-domain
(:Concept)-[:LEARNED_FROM]->(:Resource)
(:Concept)-[:ASSESSED_BY]->(:Quiz)
(:Concept)-[:EXPERIENCED]->(:Journal)  // user's personal experience linked to concept
(:User)-[:ATTEMPTED]->(:QuizAttempt)-[:FOR]->(:Quiz)
(:User)-[:KNOWS {mastery: 0.0-1.0, last_reviewed: datetime}]->(:Concept)
(:User)-[:WROTE]->(:Journal)
```

### Example Graph (After 2 Weeks of Cooking + Chemistry)

```
(Cooking)──CONTAINS──►(Knife Skills) ◄──PREREQUISITE── (Vegetable Prep)
    │                      │
    │                 RELATED_TO
    │                      │
    ├──CONTAINS──►(Heat Control)──PREREQUISITE──►(Maillard Reaction)
    │                                                    │
    │                                               BRIDGES
    │                                                    │
    │                                            (Organic Chemistry)
    │                                                    │
    │                                               CONTAINS
    │                                                    │
(Sauces)──RELATED_TO──►(Emulsification)◄──CONTAINS──(Chemistry)
    │                                                    │
    └──PREREQUISITE──►(Roux)                       CONTAINS
                                                         │
                                              (Molecular Bonds)
```

---

## Graph Visualization

### Visual Language

| Element | Meaning |
|---------|---------|
| Node size | Importance (number of connections) |
| Node color | Domain (cooking=green, chemistry=blue, etc.) |
| Node fill opacity | Mastery level (0% = outline only, 100% = solid) |
| Glowing outline | Frontier node (recommended to explore) |
| Pulsing node | Decaying mastery (needs review) |
| Edge thickness | Relationship strength |
| Edge color | Type (prerequisite=gray, related=domain color, bridge=gold) |
| Gold edges | Cross-domain bridges (highlighted — these are the magic) |

### Interaction

- **Tap a node** → see concept details, mastery history, connected resources
- **Tap a frontier node** → "Start this lesson?" with time estimate
- **Pinch to zoom** → zoom out to see domain islands, zoom in to see individual concepts
- **Tap a bridge** → "This connects [Domain A] and [Domain B] through [Concept]"
- **Swipe through time** → watch your graph grow from day 1 to today (time-lapse)

### Views

1. **Universe view** — full graph, domain islands visible, zoom in/out
2. **Domain view** — single domain deep-dive, all concepts + relationships
3. **Frontier view** — only shows the boundary of your knowledge + recommendations
4. **Bridges view** — highlights cross-domain connections (the "aha" moments)
5. **Decay view** — highlights fading knowledge that needs reinforcement

---

## Modes

### Explore Mode (Active — at desk)
Full graph interaction, read lessons, take quizzes, browse connections. Rich UI.

### Commute Mode (Passive — on the go)
Audio-only interface:
1. App recommends a lesson based on available time
2. MiniMax TTS plays audio lesson
3. Quick voice-based quiz at the end (or skip to quiz later)
4. Graph updates in background

### Review Mode (Spaced repetition)
Targets decaying nodes:
1. Identify concepts with dropping mastery
2. Quick 2-minute refresher + quiz
3. Reinforces weakening connections

---

## Technical Architecture

```
┌──────────────────────────────────────────────────────┐
│                    Frontend                           │
│  Next.js + react-force-graph (graph visualization)   │
│  Tailwind CSS + Framer Motion                        │
│  Audio player (MiniMax TTS output)                   │
└──────────────────┬──────────────────┬────────────────┘
                   │ REST API         │ WebSocket
                   │                  │ (graph updates)
┌──────────────────▼──────────────────▼────────────────┐
│                  Backend (FastAPI)                     │
│                                                       │
│  ┌─────────────────────────────────────────────────┐ │
│  │          Strands Agent Orchestrator              │ │
│  │  (routes to appropriate agent based on intent)   │ │
│  └──────┬────────┬────────┬────────┬───────────────┘ │
│         │        │        │        │                  │
│    Discovery Generation  Quiz  Recommendation        │
│    Agent     Agent      Agent    Agent               │
│         │        │        │        │                  │
│  ┌──────▼────────▼────────▼────────▼───────────────┐ │
│  │              Neo4j (Knowledge Graph)             │ │
│  └─────────────────────────────────────────────────┘ │
│                                                       │
│  ┌─────────────┐  ┌──────────────┐  ┌──────────────┐│
│  │ MiniMax TTS │  │ YouTube API  │  │ Web Search   ││
│  │ (audio gen) │  │ (discovery)  │  │ (discovery)  ││
│  └─────────────┘  └──────────────┘  └──────────────┘│
└──────────────────────────────────────────────────────┘
                   │
          ┌────────▼────────┐
          │  Datadog        │
          │  - LLM traces   │
          │  - Graph metrics │
          │  - Learn velocity│
          │  - Agent perf    │
          └─────────────────┘
```

### Datadog Observability

What to track (judges will see this dashboard):

| Metric | What it shows |
|--------|-------------|
| Agent pipeline latency | Time from "start lesson" to content + quiz ready |
| Graph growth rate | Nodes/edges added per session |
| Bridge discovery rate | How often cross-domain connections are found |
| Quiz accuracy by domain | Where the user is strong vs weak |
| Frontier size | How much unexplored territory remains |
| Mastery decay curve | How fast knowledge fades without review |
| Recommendation acceptance rate | Does the user follow suggestions? |
| Audio generation latency | MiniMax TTS response time |
| LLM token usage per agent | Cost per learning session |

---

## Hackathon Scope

### Constraint: Limited Hours, Multiple Coding Agents

Key insight: hackathon time is short, but you can run multiple AI coding agents in parallel on different components. The architecture is split into **independent workstreams** with clear interfaces between them.

### Parallel Workstreams

```
WORKSTREAM 1: Backend API (FastAPI)              ← Agent Session A
  - REST endpoints, request/response models
  - Routes: /interests, /concepts, /lessons, /quizzes, /audio
  - WebSocket for graph updates
  - Interface: consumes Neo4j layer, calls Agent layer

WORKSTREAM 2: Neo4j Layer                        ← Agent Session B
  - Schema creation (constraints, indexes)
  - Cypher query library (CRUD, frontier detection, bridge finding)
  - Graph operations (merge subgraph, update mastery, get recommendations)
  - Python driver wrapper
  - Interface: exposes functions called by API and Agents

WORKSTREAM 3: AI Agents (Strands/Bedrock)        ← Agent Session C
  - Discovery Agent (with intent clarification)
  - Generation Agent (with image URLs + comparison format)
  - Quiz Agent
  - Recommendation Agent (graph-traversal based)
  - Audio Agent (MiniMax TTS integration + storage)
  - Interface: each agent takes input dict, returns output dict

WORKSTREAM 4: Frontend (Next.js)                 ← Agent Session D
  - Graph visualization (react-force-graph-2d)
  - Dashboard, Lesson View, Quiz View, Audio Player
  - Commute mode
  - API client layer (SWR)
  - Interface: consumes REST API

WORKSTREAM 5: Observability (Datadog)            ← Can be done by any agent
  - ddtrace-run auto-instrumentation
  - Custom metrics (graph growth, bridge discovery, mastery)
  - Dashboard JSON import or API setup
```

### Interface Contracts (so agents don't conflict)

```python
# Agent Input/Output (Workstream 3 ↔ Workstream 1)
DiscoveryInput  = { interest: str, context_graph: dict, clarification: str | None }
DiscoveryOutput = { concepts: list[dict], edges: list[dict], resources: list[dict] }

GenerationInput  = { concept: dict, neighbors: list[dict], user_mastery: dict }
GenerationOutput = { content_md: str, format: str, image_urls: list, key_concepts: list }

QuizInput  = { content_md: str, concept_name: str, key_concepts: list }
QuizOutput = { questions: list[dict] }  # 4 questions, each with options A-D

RecommendationInput  = { user_id: str, available_minutes: int }
RecommendationOutput = { concept_id: str, reason: str, lesson_type: str }

AudioInput  = { content_md: str, concept_name: str }
AudioOutput = { audio_url: str, duration_seconds: int }

# Neo4j Operations (Workstream 2 ↔ Workstream 1)
graph.add_interest(user_id, interest, clarification) -> subgraph
graph.get_frontier(user_id) -> list[concept]
graph.get_bridges(user_id) -> list[edge]
graph.update_mastery(user_id, concept_id, quiz_score) -> updated_concept
graph.merge_subgraph(concepts, edges, resources) -> stats
graph.get_concept_neighborhood(concept_id, depth=1) -> subgraph
graph.get_audio_library(user_id) -> list[resource]
graph.add_journal_entry(user_id, concept_id, notes) -> journal_node
```

### Must Have (Demo-Ready)

1. **Neo4j knowledge graph** — schema, ingestion, Cypher queries for frontier/bridges
2. **Discovery Agent on Bedrock** — interest → clarification → subgraph (with image URLs)
3. **Generation Agent on Bedrock** — lesson content with graph context + comparison format
4. **Quiz Agent on Bedrock** — generates quiz, updates mastery
5. **Recommendation Agent** — graph traversal-based (frontier + bridges + time fit)
6. **Graph visualization** — force-directed graph (react-force-graph-2d), tap nodes, see frontiers
7. **MiniMax TTS** — audio generation + persistent storage (audio library)
8. **Audio library** — browse and re-listen to previously generated audio
9. **Datadog traces** — `ddtrace-run` auto-instrumentation + custom dashboard
10. **Basic frontend** — Dashboard, Graph Explorer, Lesson View (read + audio), Quiz, Results

### Nice to Have (If Time)

- Intent clarification step in Discovery Agent (fallback: skip, just discover broadly)
- Commute mode (audio queue that fits your available time)
- Journal/experience entries (user adds personal notes to concepts)
- Graph time-lapse animation
- Image thumbnails on graph nodes
- Bridge detection highlighting with gold edges
- User-directed frontier selection ("show me 4 paths, I pick")

### Skip for Hackathon

- User auth / multi-user
- Mobile app
- Spaced repetition decay engine
- Production deployment
- Voice input

---

## Post-Hackathon Roadmap

### Month 1: Core Product
- iOS app (SwiftUI) with graph visualization
- Persistent user accounts
- Full audio commute mode with MiniMax
- Spaced repetition engine
- 5+ content domains tested

### Month 2: Intelligence
- Cross-domain bridge detection algorithm improvements
- Personalized content difficulty calibration
- Social features: share your knowledge graph, compare with friends
- Content quality evaluation pipeline

### Month 3: Platform
- User-generated content (teach what you know, others learn from your graph)
- API for third-party learning content
- Integration with existing learning platforms (Kindle highlights, Coursera progress)
- Knowledge graph export/portability

---

## The Pitch (30 Seconds)

> "Every app teaches you something. None of them show you what you actually know.
>
> Pomodorino turns everything you learn into a knowledge graph — a visual map of your mind. It finds connections between cooking and chemistry that you'd never see on your own, recommends what to explore next based on what's adjacent to what you know, and generates audio lessons for your commute.
>
> Your knowledge has a shape. We show it to you."
