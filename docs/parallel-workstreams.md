# Parallel Workstreams — Pomodorino Hackathon Build

## How to Run Parallel Sessions

### Same folder, same branch, different files.

All 4 Claude Code sessions work on the **same project folder** on the **same branch**. Each session owns specific files — no two sessions ever touch the same file, so there are no conflicts.

**Setup:** Open 4 VS Code windows on `/Users/shadowclone/Desktop/Code/sfhackathon`. Each window runs its own Claude Code instance with its own briefing.

**Rule:** Each session is told "YOUR FILES (only touch these)". As long as file ownership is respected, there's zero conflict.

### Project Skeleton (do this once, before the hackathon)

```bash
cd /Users/shadowclone/Desktop/Code/sfhackathon

# 1. Initialize git
git init
git add -A
git commit -m "initial: docs + planning"

# 2. Create the project skeleton
mkdir -p backend/app/{agents,graph,api/routes,core}
mkdir -p backend/tests
mkdir -p backend/static/audio
mkdir -p frontend

# Python package init files
touch backend/app/__init__.py
touch backend/app/agents/__init__.py
touch backend/app/graph/__init__.py
touch backend/app/api/__init__.py
touch backend/app/api/routes/__init__.py
touch backend/app/core/__init__.py

# 3. Create requirements.txt
cat > backend/requirements.txt << 'EOF'
# Core
fastapi==0.115.*
uvicorn[standard]==0.34.*
pydantic==2.*
pydantic-settings==2.*
python-dotenv==1.*

# AWS / AI
boto3==1.*
strands-agents==0.*
strands-agents-tools==0.*

# Neo4j
neo4j==5.*

# HTTP
httpx==0.28.*
aiohttp==3.*

# YouTube
google-api-python-client==2.*

# Observability
ddtrace==2.*

# Audio storage
python-multipart==0.*

# Dev
pytest==8.*
pytest-asyncio==0.*
EOF

# 4. Set up Python venv
cd backend
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
cd ..

# 5. Create Next.js frontend
npx create-next-app@latest frontend --typescript --tailwind --eslint --app --src-dir --no-import-alias
cd frontend
npm install react-force-graph-2d zustand swr recharts framer-motion
npm install -D @types/react-force-graph-2d
cd ..

# 6. Create .env.example
cat > backend/.env.example << 'EOF'
# AWS Bedrock
AWS_ACCESS_KEY_ID=
AWS_SECRET_ACCESS_KEY=
AWS_DEFAULT_REGION=us-east-1

# Neo4j
NEO4J_URI=neo4j+s://xxxx.databases.neo4j.io
NEO4J_USER=neo4j
NEO4J_PASSWORD=

# MiniMax
MINIMAX_API_KEY=
MINIMAX_GROUP_ID=

# Datadog
DD_API_KEY=
DD_SITE=datadoghq.com

# YouTube (optional)
YOUTUBE_API_KEY=

# App
APP_ENV=development
AUDIO_STORAGE_PATH=./static/audio
EOF

# 7. Commit skeleton
git add -A
git commit -m "skeleton: project structure + dependencies"
```

### Starting sessions

Open **4 VS Code windows** on the same folder:
```
/Users/shadowclone/Desktop/Code/sfhackathon
```

Each window gets its own Claude Code instance. Copy-paste the briefing template (see below) for each session. The briefing tells the agent exactly which files it owns.

### After each phase: commit + notify

```bash
# After Phase 1 — commit everything, then tell each session to proceed to Phase 2
cd /Users/shadowclone/Desktop/Code/sfhackathon
git add -A
git commit -m "phase 1 complete"

# Each session can now see other sessions' files for Phase 2 imports
```

No merging needed — everything is already on the same branch.

---

## File Ownership (no overlaps)

| Session | Owns these files (nobody else touches them) |
|---------|---------------------------------------------|
| A — Neo4j | `app/graph/connection.py`, `app/graph/schema.py`, `app/graph/queries.py`, `app/graph/operations.py`, `scripts/seed_demo.py` |
| B — Agents | `app/core/config.py`, `app/agents/base.py`, `app/agents/discovery.py`, `app/agents/generation.py`, `app/agents/quiz.py`, `app/agents/recommendation.py`, `app/agents/audio.py` |
| C — API | `main.py`, `app/api/schemas.py`, `app/api/dependencies.py`, `app/api/routes/interests.py`, `app/api/routes/concepts.py`, `app/api/routes/lessons.py`, `app/api/routes/quizzes.py`, `app/api/routes/audio.py`, `app/api/routes/graph.py` |
| D — Frontend | Everything in `frontend/src/` |

---

## Dependency Graph

```
                       Phase 1: Foundations (all independent)
         ┌──────────────────┬──────────────────┬──────────────────┐
         │                  │                  │                  │
  ┌──────▼──────┐   ┌──────▼──────┐   ┌──────▼──────┐   ┌──────▼──────┐
  │ graph/      │   │ agents/     │   │ api/        │   │ frontend/   │
  │ connection  │   │ base.py     │   │ schemas.py  │   │ layout      │
  │ schema.py   │   │ config.py   │   │ main.py     │   │ KnowledgeGraph│
  │ (CRUD)      │   │             │   │ route stubs │   │ (mock data) │
  └──────┬──────┘   └──────┬──────┘   └──────┬──────┘   └──────┬──────┘
         │                  │                  │                  │
─────────┼──────────────────┼──────────────────┼──────────────────┼──────
         │                  │                  │                  │
         │   Phase 2: Core Logic (needs Phase 1 from own session)
         │                  │                  │                  │
  ┌──────▼──────┐   ┌──────▼──────┐   ┌──────▼──────┐   ┌──────▼──────┐
  │ graph/      │   │ agents/     │   │ api/routes  │   │ All pages   │
  │ queries.py  │   │ discovery   │   │ (real logic │   │ Dashboard   │
  │ operations  │   │ generation  │   │  with mock  │   │ Lesson      │
  │ (frontier,  │   │ quiz        │   │  graph/agent│   │ Quiz        │
  │  bridges,   │   │ recommend   │   │  calls)     │   │ Results     │
  │  merge)     │   │ audio       │   │             │   │ AudioLib    │
  │             │   │             │   │ Datadog     │   │ Commute     │
  │ seed_demo   │   │             │   │ setup       │   │ AddInterest │
  └──────┬──────┘   └──────┬──────┘   └──────┬──────┘   └──────┬──────┘
         │                  │                  │                  │
─────────┼──────────────────┼──────────────────┼──────────────────┼──────
         │                  │                  │                  │
         └────────────┬─────┘──────────┬───────┘                 │
                      │                │                          │
         Phase 3: Integration (converge)                         │
                      │                │                          │
               ┌──────▼────────────────▼──────┐                  │
               │ Wire API ↔ Neo4j ↔ Agents    │                  │
               │ End-to-end flow test         │──────────────────┘
               │ Pre-seed demo graph          │  Frontend → real API
               │ Datadog dashboard            │
               │ Demo rehearsal               │
               └──────────────────────────────┘
```

---

## 4 Parallel Sessions, 3 Phases

### Phase 1: Foundations (no dependencies between sessions)

Everything here is leaf-node code. Pure data models, connections, stubs. No session depends on another. All 4 start immediately.

**Session A — Neo4j Connection + Schema**
```
Files:
  backend/app/graph/connection.py    Neo4j driver wrapper (connect, close, session helper)
  backend/app/graph/schema.py        Schema creation: constraints, indexes, node labels

Context to give this session:
  - docs/product-doc.md (Data Model section)
  - backend/.env.example

Create:
1. app/graph/connection.py — Neo4jConnection class:
   - __init__(uri, user, password) from env vars
   - get_session() context manager
   - close()
   - health_check() → bool

2. app/graph/schema.py — SchemaManager:
   - create_constraints() → uniqueness on Concept.id, Domain.id, Resource.id, etc.
   - create_indexes() → index on Concept.name, Domain.name
   - init_schema() → runs all constraints + indexes
   - drop_all() → for testing/reset

Test: connect to Neo4j, create schema, create a test Concept node, query it back.

Done when:
  - Can connect to Neo4j from Python
  - Schema constraints and indexes created
  - Can CRUD a single node

Estimated time: ~15 min
```

**Session B — Config + Agent Base Class**
```
Files:
  backend/app/core/config.py         Pydantic Settings (all env vars)
  backend/app/agents/base.py         Base agent with Bedrock client

Context to give this session:
  - docs/product-doc.md (Agents section + Interface Contracts)
  - docs/strands-agents.md
  - backend/.env.example

Create:
1. app/core/config.py — Settings class (pydantic-settings):
   - AWS config (region, model_id)
   - Neo4j config (uri, user, password)
   - MiniMax config (api_key, group_id)
   - Datadog config (api_key, site)
   - YouTube config (api_key)
   - App config (env, audio_storage_path)
   - get_settings() singleton

2. app/agents/base.py — BaseAgent class:
   - Uses Strands Agent with Bedrock
   - _call_llm(system_prompt, user_prompt, max_tokens) → str
   - _parse_json(raw_text) → dict (handles markdown fences, bare JSON)
   - _validate_output(data, required_fields) → bool
   - Error handling with retries (max 2 retries on parse failure)

Test: create a BaseAgent, call Bedrock with a simple prompt, parse JSON response.

Done when:
  - Config loads from .env
  - BaseAgent can call Bedrock and get a response
  - JSON parsing handles fenced code blocks and bare JSON
  - Retry logic works on parse failure

Estimated time: ~20 min
```

**Session C — FastAPI Skeleton + Schemas**
```
Files:
  backend/main.py                           FastAPI app + CORS + startup/shutdown
  backend/app/api/schemas.py                All Pydantic request/response models
  backend/app/api/dependencies.py           Dependency injection (get_db, get_agent)
  backend/app/api/routes/interests.py       POST /interests, GET /interests
  backend/app/api/routes/concepts.py        GET /concepts/{id}, GET /concepts/{id}/neighborhood
  backend/app/api/routes/lessons.py         POST /lessons/generate, GET /lessons/{id}
  backend/app/api/routes/quizzes.py         POST /quizzes/generate, POST /quizzes/{id}/submit
  backend/app/api/routes/audio.py           POST /audio/generate, GET /audio/library, GET /audio/{id}/stream
  backend/app/api/routes/graph.py           GET /graph/full, GET /graph/frontier, GET /graph/bridges

Context to give this session:
  - docs/product-doc.md (Interface Contracts + Hackathon Scope)
  - docs/ui-spec.md (to understand what the frontend needs)

Create:
1. main.py — FastAPI app:
   - CORS middleware (allow all origins for hackathon)
   - Startup: connect Neo4j, init schema
   - Shutdown: close Neo4j
   - Include all routers

2. app/api/schemas.py — ALL request/response Pydantic models:
   - InterestCreate(interest: str, priority: int, session_minutes: int, clarification: str | None)
   - ConceptResponse(id, name, domain, mastery, difficulty, image_url, ...)
   - LessonRequest(concept_id: str)
   - LessonResponse(concept_id, content_md, format, image_urls, duration_minutes, audio_url | None)
   - QuizRequest(concept_id: str, content_md: str)
   - QuizResponse(questions: list[QuizQuestion])
   - QuizSubmission(quiz_id: str, answers: list[str])
   - QuizResult(score: float, correct: int, total: int, mastery_update: float, new_frontiers: list)
   - AudioRequest(concept_id: str, content_md: str)
   - AudioResponse(audio_url: str, duration_seconds: int)
   - GraphResponse(nodes: list[dict], edges: list[dict], stats: dict)
   - RecommendationResponse(concept_id, name, reason, domain, duration_minutes, lesson_type)
   - DiscoveryStatus(status: str, concepts_found: int, connections: int)

3. All route files — with STUB implementations that return mock data:
   - Each endpoint has the correct path, method, request/response types
   - Returns realistic-looking mock data (not empty)
   - TODO comments where real logic will be wired in Phase 3

Test: start FastAPI, hit every endpoint with curl/httpie, verify mock responses.

Done when:
  - `uvicorn main:app --reload` starts without errors
  - Every endpoint returns properly typed mock data
  - OpenAPI docs at /docs show all endpoints with schemas
  - CORS works (frontend can call API)

Estimated time: ~30 min
```

**Session D — Frontend Shell + Graph Visualization**
```
Files:
  frontend/src/app/layout.tsx                Root layout + navigation
  frontend/src/app/page.tsx                  Dashboard (home)
  frontend/src/app/graph/page.tsx            Graph Explorer
  frontend/src/app/lesson/[id]/page.tsx      Lesson view (stub)
  frontend/src/app/quiz/[id]/page.tsx        Quiz view (stub)
  frontend/src/app/commute/page.tsx          Commute mode (stub)
  frontend/src/app/progress/page.tsx         Progress view (stub)
  frontend/src/components/graph/KnowledgeGraph.tsx    Force-directed graph
  frontend/src/components/ui/Navigation.tsx            Bottom tab bar
  frontend/src/lib/types.ts                  TypeScript types matching API schemas
  frontend/src/lib/api.ts                    API client (fetch wrappers)
  frontend/src/lib/mock-data.ts              Hardcoded graph data for development

Context to give this session:
  - docs/ui-spec.md (the FULL spec — all screens, all mockups)
  - docs/product-doc.md (Visual Language + Graph Visualization sections)

CRITICAL — Start with the graph visualization:
1. lib/mock-data.ts — Hardcoded graph with:
   - 3 domains (Cooking=green, Chemistry=blue, Music=purple)
   - ~30 concept nodes with varying mastery levels
   - Prerequisite + related edges
   - 1 bridge (Maillard Reaction → Organic Chemistry)
   - 5 frontier nodes
   - 2 decaying nodes

2. components/graph/KnowledgeGraph.tsx — Using react-force-graph-2d:
   - Custom node rendering: color by domain, opacity by mastery, size by connections
   - Frontier nodes: dashed border, pulse animation
   - Bridge edges: gold color, thicker
   - Click handler: show node detail panel
   - View toggle: Universe / Domains / Frontier / Bridges / Decay
   - Zoom to domain on filter

3. Layout + Navigation:
   - Bottom tab bar: Home, Graph, Commute, Progress
   - Responsive (desktop sidebar, mobile bottom tabs)
   - Color system from ui-spec

4. Dashboard page with mock data:
   - Mini graph preview
   - Stats panel (concepts learned, quizzes passed, etc.)
   - Recommendation cards with [Read] and [Listen] buttons

THIS IS THE HIGHEST PRIORITY SESSION.
The graph visualization IS the demo. If it looks bad, nothing else matters.
Spend extra time making the graph beautiful with the hardcoded data.

Test: `npm run dev` → navigate all pages → graph looks good with mock data.

Done when:
  - Graph renders beautifully with mock data
  - Nodes are colored by domain, sized by connections, opacity by mastery
  - Frontier nodes pulse, bridge edges are gold
  - Click a node → detail panel appears
  - Dashboard shows stats + recommendation cards
  - Navigation works across all pages
  - Responsive layout (desktop + mobile widths)

Estimated time: ~45 min (graph viz takes time to look good)
```

---

### Phase 2: Core Logic (sessions need Phase 1 from their own session)

Still parallelizable — the 4 streams don't depend on each other yet. Each session builds on its own Phase 1 work.

**Session A → Complex Queries + Operations + Demo Seed**
```
Files:
  backend/app/graph/queries.py       Cypher query library
  backend/app/graph/operations.py    High-level graph operations
  backend/scripts/seed_demo.py       Pre-seed script for demo

Depends on (from Phase 1):
  - app/graph/connection.py, app/graph/schema.py

Create:
1. app/graph/queries.py — All Cypher queries as functions:
   - get_frontier(user_id) → frontier concepts with prereqs met
   - get_bridges(user_id) → cross-domain edges
   - get_concept_neighborhood(concept_id, depth=1) → subgraph
   - get_domain_stats(user_id) → per-domain node counts + mastery averages
   - get_recommendations(user_id, limit=5) → scored concept list
   - get_audio_library(user_id) → resources with audio_url set
   - get_full_graph(user_id) → all nodes + edges for visualization
   - search_concepts(query) → text search on concept names

2. app/graph/operations.py — High-level operations:
   - merge_subgraph(concepts, edges, resources) → deduplicates by name, uses MERGE
   - update_mastery(user_id, concept_id, quiz_score) → recalculate mastery
   - add_interest(user_id, interest_name, priority, domain_color) → create domain + stub
   - add_journal_entry(user_id, concept_id, notes) → create Journal node
   - get_graph_for_visualization() → format nodes/edges for react-force-graph

3. scripts/seed_demo.py — Creates a beautiful demo graph:
   - Cooking domain: 15 concepts (knife skills, heat control, sauces, etc.)
   - Chemistry domain: 8 concepts (molecular bonds, reactions, etc.)
   - Music domain: 5 concepts (rhythm, scales, etc.)
   - 1 bridge: Maillard Reaction ↔ Organic Chemistry
   - Various mastery levels (some mastered, some developing, some frontier)
   - 2 resources with content_md filled in
   - 1 resource with audio_url set

Done when:
  - Frontier detection returns correct nodes (adjacent to known, prereqs met)
  - Bridge detection finds cross-domain edges
  - merge_subgraph deduplicates correctly (case-insensitive name matching)
  - seed_demo.py creates a graph that looks great in Neo4j Browser
  - get_graph_for_visualization() returns data in react-force-graph format

Estimated time: ~35 min
```

**Session B → All 5 Agents**
```
Files:
  backend/app/agents/discovery.py       Discovery Agent
  backend/app/agents/generation.py      Generation Agent
  backend/app/agents/quiz.py            Quiz Agent
  backend/app/agents/recommendation.py  Recommendation Agent
  backend/app/agents/audio.py           Audio Agent (MiniMax TTS)

Depends on (from Phase 1):
  - app/agents/base.py, app/core/config.py

Create each agent with execute() method following the interface contracts:

1. discovery.py — DiscoveryAgent:
   Input:  { interest: str, context_graph: dict | None, clarification: str | None }
   Output: { concepts: list[dict], edges: list[dict], resources: list[dict] }
   - System prompt: "You are a learning path designer..."
   - User prompt includes interest + optional context of existing graph
   - Output: 10-20 concepts with name, description, difficulty, domain
   - Output: edges with source, target, type (PREREQUISITE, RELATED_TO, BRIDGES)
   - Output: resources with title, type, url (for videos), duration_minutes
   - Validate: all concepts have names, all edges reference valid concept names

2. generation.py — GenerationAgent:
   Input:  { concept: dict, neighbors: list[dict], user_mastery: dict }
   Output: { content_md: str, format: str, image_urls: list, key_concepts: list }
   - Infer format from concept name (tutorial, guide, comparison, etc.)
   - Content references what user already knows from neighbors
   - Calibrated to ~150 words/minute for target duration
   - Returns 3-5 key concepts for quiz agent

3. quiz.py — QuizAgent:
   Input:  { content_md: str, concept_name: str, key_concepts: list }
   Output: { questions: list[dict] }
   - 4 questions, each with: question, options (A-D), correct_answer, explanation
   - No "all of the above", no negative questions
   - Validate: exactly 4 questions, each with exactly 4 options

4. recommendation.py — RecommendationAgent:
   Input:  { frontier_concepts: list[dict], user_context: dict }
   Output: { concept_id: str, name: str, reason: str, domain: str, duration_minutes: int }
   - Scores frontier concepts by: bridge potential, cluster density, time fit
   - Uses LLM to generate human-readable reason
   - Returns top recommendation

5. audio.py — AudioAgent:
   Input:  { content_md: str, concept_name: str }
   Output: { audio_url: str, duration_seconds: int }
   - Strip markdown formatting from content
   - Adapt for spoken format (shorter sentences, add verbal signposts)
   - Call MiniMax TTS API
   - Save audio file to AUDIO_STORAGE_PATH
   - Return local file path (served by FastAPI static files)

Test each agent independently with hardcoded input.

Done when:
  - Discovery Agent returns valid JSON with concepts + edges for "cooking"
  - Generation Agent produces a 7-min lesson for "Maillard Reaction"
  - Quiz Agent generates 4 valid questions from that lesson
  - Recommendation Agent picks a frontier concept and explains why
  - Audio Agent generates an audio file from lesson content
  - All agents handle LLM parse failures gracefully (retry)

Estimated time: ~45 min
```

**Session C → Datadog Instrumentation + Route Logic Prep**
```
Files:
  Update: backend/main.py (add Datadog init)
  Update: backend/app/api/routes/*.py (replace mock data with real call signatures)
  New: backend/app/api/middleware.py (request timing, error handling)

Depends on (from Phase 1):
  - main.py, api/schemas.py, api/routes/*.py

Create:
1. Add Datadog LLM Observability init to main.py:
   - LLMObs.enable() in startup
   - ddtrace auto-instrumentation for Bedrock calls
   - Custom spans for graph queries

2. Update each route to have the REAL function signature ready:
   - Import placeholders for graph operations and agent calls
   - Replace mock returns with: call graph → call agent → return response
   - Use dependency injection for Neo4j session and agent instances
   - Add proper error handling (404 for missing concepts, 500 for agent failures)

3. Add middleware:
   - Request timing logging
   - Error response formatting
   - CORS (already exists, verify)

4. Add custom Datadog metrics:
   - graph_growth_rate (nodes added per request)
   - agent_latency (per agent type)
   - quiz_accuracy (per domain)
   - audio_generation_time

The routes won't fully work until Phase 3 (when graph + agents are wired in),
but the code structure will be ready for drop-in integration.

Done when:
  - Datadog traces appear for API requests
  - Route code is structured for real graph/agent calls (just needs imports updated)
  - Custom metrics are defined and sent to Datadog
  - Error handling is consistent

Estimated time: ~25 min
```

**Session D → All Pages**
```
Files:
  frontend/src/app/lesson/[id]/page.tsx      Full lesson view (read + audio modes)
  frontend/src/app/quiz/[id]/page.tsx        Quiz flow (question → answer → explanation)
  frontend/src/app/commute/page.tsx          Commute mode + audio library
  frontend/src/app/progress/page.tsx         Stats + charts
  frontend/src/app/interests/new/page.tsx    Add interest flow + intent clarification
  frontend/src/components/lesson/LessonReader.tsx    Markdown renderer + graph context bar
  frontend/src/components/lesson/AudioPlayer.tsx     Persistent audio player
  frontend/src/components/quiz/QuizCard.tsx           Single question card
  frontend/src/components/quiz/QuizResults.tsx        Results + graph diff (before/after)
  frontend/src/components/dashboard/RecommendationCard.tsx  (upgrade from Phase 1)
  frontend/src/stores/useStore.ts            Zustand store for app state

Depends on (from Phase 1):
  - Layout, navigation, graph component, mock data, types

All pages work with mock data initially. API calls go through lib/api.ts
which returns mock data when API is unavailable.

Build each page matching the ASCII mockups in docs/ui-spec.md:

1. Lesson View:
   - Read mode: markdown content + graph context bar (shows where this concept fits)
   - Audio mode: big play button, progress bar, speed controls (1x, 1.5x, 2x)
   - Toggle between modes with top-right button
   - "Take Quiz" button at bottom

2. Quiz View:
   - Single question at a time, 4 options
   - Tap to select → Confirm → Show correct/incorrect + explanation
   - Progress bar (Q1 of 4)
   - After last question → Results page

3. Quiz Results + Graph Update:
   - Score (3/4 correct)
   - Mastery change (0.0 → 0.65)
   - Before/after graph diff (show new node, new bridge, new frontier nodes)
   - "Explore Chemistry →" and "Back to Dashboard" buttons

4. Add Interest:
   - Text input + priority slider + time per session
   - Submit → Intent Clarification screen (3-4 options + skip)
   - → Discovery loading state (animated checklist)
   - → Discovery complete (graph preview + module list with checkboxes)

5. Commute Mode:
   - Audio-first: big play button, minimal UI
   - Queue: up-next lesson list
   - Audio Library: list of all generated audio, filterable by domain

6. Progress View:
   - Knowledge growth chart (Recharts line chart)
   - Domain breakdown bars
   - Mastery distribution
   - Bridges found list

Done when:
  - Every page renders and is navigable
  - Lesson view toggles between read and audio
  - Quiz flow works end-to-end (with mock data)
  - Results page shows before/after graph diff
  - Add Interest flow shows all 4 steps
  - Commute mode has audio player + library
  - All pages match the ui-spec mockups

Estimated time: ~50 min
```

---

### Phase 3: Integration (everything converges)

**Commit everything first:**
```bash
cd /Users/shadowclone/Desktop/Code/sfhackathon
git add -A
git commit -m "phase 2 complete"
```

All code is already on the same branch. Split integration work:

**Session A → Wire API ↔ Neo4j ↔ Agents (CRITICAL PATH)**
```
This is the integration session. Wire everything together.

1. Update api/dependencies.py:
   - get_neo4j() → returns Neo4jConnection singleton
   - get_discovery_agent() → returns DiscoveryAgent instance
   - (same for all agents)

2. Update each route to call real services:
   - POST /interests → DiscoveryAgent.execute() → graph.merge_subgraph()
   - POST /lessons/generate → GenerationAgent.execute()
   - POST /quizzes/generate → QuizAgent.execute()
   - POST /quizzes/{id}/submit → graph.update_mastery()
   - GET /graph/full → graph.get_graph_for_visualization()
   - GET /graph/frontier → graph.get_frontier()
   - POST /audio/generate → AudioAgent.execute()
   - GET /audio/library → graph.get_audio_library()
   - GET /recommendations → RecommendationAgent.execute()

3. Test end-to-end:
   - Add interest "cooking" → verify graph has new nodes
   - Generate lesson for "Heat Control" → verify content returned
   - Generate quiz → verify 4 questions
   - Submit quiz answers → verify mastery updated in Neo4j
   - Generate audio → verify file saved and playable
   - Get recommendations → verify frontier-based suggestion

4. Run seed_demo.py to populate demo graph

Done when:
  - Full flow works: interest → discovery → lesson → quiz → mastery update
  - Graph API returns real data that renders in frontend
  - Audio generation saves file and returns URL

Estimated time: ~40 min
```

**Session B → Frontend ↔ Real API**
```
1. Update lib/api.ts to call real backend (localhost:8000)
2. Remove mock data fallbacks (or keep as loading states)
3. Test each page with real API responses
4. Fix any data format mismatches between API and frontend expectations
5. Make graph update after quiz completion (re-fetch graph data)
6. Audio player plays real generated audio files

Done when:
  - Frontend shows real graph from Neo4j
  - Can add interest → see graph grow
  - Can take lesson → quiz → see mastery update
  - Audio plays from backend

Estimated time: ~30 min
```

**Session C → Datadog Dashboard + Demo Polish**
```
1. Verify Datadog traces show full pipeline:
   - API request → Agent call → Bedrock LLM → Neo4j query
2. Build Datadog dashboard with:
   - Agent pipeline latency (Discovery, Generation, Quiz, Audio)
   - Graph growth rate (nodes/edges per session)
   - Quiz accuracy by domain
   - Audio generation latency
   - LLM token usage per agent
   - Error rate
3. Take screenshots for the presentation

Done when:
  - Dashboard shows real metrics from test runs
  - Can explain each metric to judges

Estimated time: ~20 min
```

**Session D → Demo Rehearsal + Edge Cases**
```
1. Run through the full demo script (see below)
2. Fix any broken flows or ugly UI states
3. Add loading spinners for slow agent calls
4. Handle error states gracefully (agent timeout → show friendly message)
5. Pre-generate audio for 2-3 lessons (don't rely on live generation in demo)
6. Make sure graph looks beautiful with real data from seed script

Done when:
  - 5-minute demo runs smoothly
  - No broken states or ugly loading screens
  - Pre-generated audio ready for demo

Estimated time: ~25 min
```

---

## Timeline

```
         Session A          Session B          Session C          Session D
         Neo4j              Agents             API                Frontend
         ─────────          ─────────          ─────────          ─────────

Phase 1  Connection         Config             FastAPI skeleton   Layout + Nav
(0:00)   Schema             Base agent         Schemas            KnowledgeGraph
         Basic CRUD         Bedrock test       Route stubs        (mock data!)
         │                  │                  │                  │
         ~15 min            ~20 min            ~30 min            ~45 min ★
         │                  │                  │                  │
─────────▼──────────────────▼──────────────────▼──────────────────▼──────────
MERGE. Update all worktrees.
─────────▼──────────────────▼──────────────────▼──────────────────▼──────────

Phase 2  Frontier query     Discovery agent    Datadog setup      All pages
(0:45)   Bridge detection   Generation agent   Route logic prep   Lesson view
         merge_subgraph     Quiz agent         Custom metrics     Quiz flow
         operations.py      Recommendation     Error handling     Results
         seed_demo.py       Audio agent                           Add Interest
         │                  │                  │                  Commute
         ~35 min            ~45 min ★          ~25 min            Audio Library
         │                  │                  │                  │
         │                  │                  │                  ~50 min ★
─────────▼──────────────────▼──────────────────▼──────────────────▼──────────
MERGE. Update all worktrees. Now everyone has everyone's code.
─────────▼──────────────────▼──────────────────▼──────────────────▼──────────

Phase 3  Wire API ↔ Neo4j   Frontend ↔ API     Datadog dashboard  Demo rehearsal
(1:45)   ↔ Agents           Real data          Screenshots        Edge cases
         End-to-end test    Fix mismatches     Presentation       Pre-gen audio
         Seed demo graph    │                  │                  │
         │                  │                  │                  │
         ~40 min ★          ~30 min            ~20 min            ~25 min
─────────▼──────────────────▼──────────────────▼──────────────────▼──────────

DONE     ~2:45 total wall clock time
         (with 4 parallel sessions)

★ = critical path items (longest in each phase)
```

---

## Session Briefing Templates

Copy-paste these when starting each Claude Code session.

### Phase 1 — Session A (Neo4j)
```
You are implementing the Neo4j graph database layer for Pomodorino, a knowledge graph learning app.

Project root: /Users/shadowclone/Desktop/Code/sfhackathon
Activate venv: source backend/.venv/bin/activate

Read these files first:
  - docs/product-doc.md (Data Model section — Neo4j schema with all node types and relationships)
  - backend/.env.example

YOUR FILES (only touch these):
  - backend/app/graph/__init__.py
  - backend/app/graph/connection.py
  - backend/app/graph/schema.py

Create:
1. connection.py — Neo4jConnection class:
   - __init__() loads NEO4J_URI, NEO4J_USER, NEO4J_PASSWORD from env
   - get_session() → context manager yielding a neo4j Session
   - close() → closes driver
   - health_check() → runs "RETURN 1" to verify connection
   - Use the `neo4j` Python driver

2. schema.py — SchemaManager class:
   - create_constraints() → uniqueness constraints on all node IDs
   - create_indexes() → indexes on Concept.name, Domain.name, Resource.title
   - init_schema(driver) → runs all constraints + indexes
   - The full schema (from product-doc.md):
     - Nodes: User, Domain, Concept, Resource, Quiz, QuizAttempt, Journal
     - Relationships: STUDIES, CONTAINS, PREREQUISITE, RELATED_TO, BRIDGES,
       LEARNED_FROM, ASSESSED_BY, EXPERIENCED, ATTEMPTED, FOR, KNOWS, WROTE

Write a small test script that:
  1. Connects to Neo4j
  2. Creates schema
  3. Creates a test Domain + Concept
  4. Queries it back
  5. Cleans up
```

### Phase 1 — Session B (Agents)
```
You are implementing the config and base agent class for Pomodorino, a knowledge graph learning app that uses AWS Bedrock via Strands Agents.

Project root: /Users/shadowclone/Desktop/Code/sfhackathon
Activate venv: source backend/.venv/bin/activate

Read these files first:
  - docs/product-doc.md (Agents section + Interface Contracts)
  - docs/strands-agents.md
  - backend/.env.example

YOUR FILES (only touch these):
  - backend/app/core/__init__.py
  - backend/app/core/config.py
  - backend/app/agents/__init__.py
  - backend/app/agents/base.py

Create:
1. config.py — Settings class using pydantic-settings:
   - Load from .env file
   - AWS: aws_region, bedrock_model_id (default "us.anthropic.claude-sonnet-4-5-v2-20250929")
   - Neo4j: neo4j_uri, neo4j_user, neo4j_password
   - MiniMax: minimax_api_key, minimax_group_id
   - Datadog: dd_api_key, dd_site
   - YouTube: youtube_api_key (optional)
   - App: app_env, audio_storage_path
   - get_settings() → cached singleton

2. base.py — BaseAgent class:
   - __init__(system_prompt: str) stores prompt
   - async execute(input_data: dict) → dict (abstract, override in subclasses)
   - async _call_llm(user_prompt: str, max_tokens: int = 4096) → str
     - Uses boto3 bedrock-runtime converse() API
     - System prompt from __init__, user prompt from parameter
     - Temperature 0.7
   - _parse_json(raw_text: str) → dict
     - Handles: ```json ... ``` fences, bare JSON, JSON with trailing text
     - Returns parsed dict/list
   - _validate_output(data: dict, required_fields: list[str]) → bool
   - _call_with_retry(user_prompt, max_tokens, required_fields, max_retries=2) → dict
     - Calls LLM, parses JSON, validates, retries if invalid

Write a test script that:
  1. Creates a BaseAgent subclass with a simple system prompt
  2. Calls Bedrock with "Return a JSON object with keys: name, age"
  3. Parses the response
  4. Prints the result
```

### Phase 1 — Session C (API)
```
You are implementing the FastAPI backend skeleton for Pomodorino, a knowledge graph learning app.

Project root: /Users/shadowclone/Desktop/Code/sfhackathon
Activate venv: source backend/.venv/bin/activate

Read these files first:
  - docs/product-doc.md (Interface Contracts section — all input/output types)
  - docs/ui-spec.md (to understand what data the frontend needs)

YOUR FILES (only touch these):
  - backend/main.py
  - backend/app/api/__init__.py
  - backend/app/api/schemas.py
  - backend/app/api/dependencies.py
  - backend/app/api/routes/__init__.py
  - backend/app/api/routes/interests.py
  - backend/app/api/routes/concepts.py
  - backend/app/api/routes/lessons.py
  - backend/app/api/routes/quizzes.py
  - backend/app/api/routes/audio.py
  - backend/app/api/routes/graph.py

Create:
1. main.py — FastAPI app with CORS, startup/shutdown hooks, include all routers
2. schemas.py — ALL Pydantic models for requests and responses (see product doc Interface Contracts)
3. dependencies.py — Stub dependency injection functions
4. Route files — Every endpoint with MOCK data responses:

   POST /api/interests           → returns mock DiscoveryStatus
   GET  /api/interests           → returns list of domains
   GET  /api/concepts/{id}       → returns mock ConceptResponse
   GET  /api/concepts/{id}/neighborhood → returns mock subgraph
   POST /api/lessons/generate    → returns mock LessonResponse with markdown content
   GET  /api/lessons/{id}        → returns mock LessonResponse
   POST /api/quizzes/generate    → returns mock QuizResponse with 4 questions
   POST /api/quizzes/{id}/submit → returns mock QuizResult
   POST /api/audio/generate      → returns mock AudioResponse
   GET  /api/audio/library       → returns mock list of audio resources
   GET  /api/audio/{id}/stream   → returns placeholder
   GET  /api/graph/full          → returns mock GraphResponse (nodes + edges)
   GET  /api/graph/frontier      → returns mock frontier concepts
   GET  /api/graph/bridges       → returns mock bridge edges
   GET  /api/recommendations     → returns mock RecommendationResponse

IMPORTANT: Mock data should be realistic and match the cooking/chemistry example from the product doc.
The frontend will develop against these mocks.

Test: `cd backend && uvicorn main:app --reload` → hit /docs → verify all endpoints.
```

### Phase 1 — Session D (Frontend)
```
You are implementing the frontend for Pomodorino, a knowledge graph learning app.

Project root: /Users/shadowclone/Desktop/Code/sfhackathon
Working directory: /Users/shadowclone/Desktop/Code/sfhackathon/frontend

Read these files first:
  - docs/ui-spec.md (THE COMPLETE UI SPECIFICATION — follow it closely)
  - docs/product-doc.md (Visual Language + Graph Visualization sections)

YOUR FILES: everything in frontend/src/

THE GRAPH IS THE DEMO. IT MUST LOOK BEAUTIFUL.

Priority order:
1. KnowledgeGraph component with mock data — spend the most time here
2. Layout + bottom navigation
3. Dashboard page
4. Other pages can be stubs initially

For the graph, use react-force-graph-2d:
  - Color nodes by domain (Cooking=#22C55E, Chemistry=#3B82F6, Music=#A855F7)
  - Node opacity = mastery level (0% opacity = frontier, 100% = mastered)
  - Frontier nodes: dashed stroke + subtle pulse animation
  - Bridge edges: gold color (#EAB308), thicker than normal edges
  - Node size: based on number of connections
  - Click node → popover with concept details
  - View tabs: Universe, Domains, Frontier, Bridges, Decay

Create mock data in lib/mock-data.ts:
  - Cooking domain: 15 nodes (Knife Skills, Heat Control, Sauces, Maillard Reaction, etc.)
  - Chemistry domain: 8 nodes (Molecular Bonds, Organic Chemistry, etc.)
  - Music domain: 5 nodes
  - Various mastery levels: some at 0.9, some at 0.5, some at 0
  - 1 bridge edge between Maillard Reaction and Organic Chemistry
  - 5 frontier nodes (mastery = null, adjacent to known nodes)

Tech: Next.js 14 App Router, Tailwind CSS, Zustand for state, TypeScript.

Test: npm run dev → graph renders beautifully → click nodes → navigate pages.
```

---

### Phase 2 Briefings

**Phase 2 — Session A (Neo4j Queries)**
```
Continuing Neo4j work. Phase 1 is complete (connection + schema working).

Read your Phase 1 files, then read:
  - docs/product-doc.md (Frontier Detection Cypher query, Mastery Model)

YOUR FILES:
  - backend/app/graph/queries.py
  - backend/app/graph/operations.py
  - backend/scripts/seed_demo.py

Create queries.py with all Cypher queries (see product doc for frontier query example).
Create operations.py with high-level functions (merge_subgraph, update_mastery, etc.).
Create seed_demo.py that populates a beautiful demo graph.

The merge_subgraph function is critical — it must:
  - Normalize concept names (lowercase, trim whitespace)
  - Use MERGE (not CREATE) to avoid duplicates
  - Handle new edges between existing and new concepts
  - Return stats: { nodes_created, edges_created, duplicates_skipped }
```

**Phase 2 — Session B (All Agents)**
```
Continuing agent work. Phase 1 is complete (config + base agent working).

Read your Phase 1 files, then read:
  - docs/product-doc.md (all agent descriptions + interface contracts)

YOUR FILES:
  - backend/app/agents/discovery.py
  - backend/app/agents/generation.py
  - backend/app/agents/quiz.py
  - backend/app/agents/recommendation.py
  - backend/app/agents/audio.py

Implement all 5 agents. Each has an async execute(input_data: dict) → dict method.
Follow the interface contracts EXACTLY — the API layer depends on these signatures.

For the Audio Agent:
  - MiniMax TTS API: POST https://api.minimax.chat/v1/t2a_v2
  - Save audio to config.audio_storage_path / {concept_id}.mp3
  - Return the file path (API will serve it as static file)

Test each agent independently with hardcoded input.
```

**Phase 2 — Session C (Datadog + Route Logic)**
```
Continuing API work. Phase 1 is complete (skeleton + mocks working).

YOUR FILES:
  - Update: backend/main.py (add Datadog init)
  - Update: backend/app/api/routes/*.py (prep for real service calls)
  - New: backend/app/api/middleware.py

Add Datadog LLM Observability. Update routes so they're ready for Phase 3 wiring.
Add custom metrics. Don't wire to real services yet — those aren't merged in.
```

**Phase 2 — Session D (All Pages)**
```
Continuing frontend work. Phase 1 is complete (graph + layout working).

Read: docs/ui-spec.md (all remaining screen mockups)

YOUR FILES: everything in frontend/src/

Build ALL remaining pages with mock data:
  - Lesson View (read mode + audio mode toggle)
  - Quiz View (question → confirm → explanation → next)
  - Quiz Results (score + before/after graph diff)
  - Add Interest (input → intent clarification → discovery loading → complete)
  - Commute Mode (audio player + queue + library)
  - Progress View (charts + stats)

Use Zustand for state management. All pages work with mock data via lib/api.ts.
```

---

### Phase 3 Briefings

**Phase 3 — Session A (Integration)**
```
INTEGRATION SESSION. All code is now merged on main.

Wire the API routes to real Neo4j operations and agent calls:
  1. Update dependencies.py with real service instances
  2. Update each route to call graph operations + agents
  3. Test end-to-end: add interest → lesson → quiz → mastery update
  4. Run seed_demo.py to populate the demo graph
  5. Verify the graph API returns data that react-force-graph can render
```

**Phase 3 — Session B (Frontend → Real API)**
```
All code is merged. Frontend needs to call the real backend.

  1. Update lib/api.ts to point to http://localhost:8000/api
  2. Remove or gate mock data
  3. Test each page with real responses
  4. Fix any type mismatches between frontend types and API responses
  5. Handle loading states for slow agent calls
```

**Phase 3 — Session C (Datadog Dashboard)**
```
All code is merged. Build the Datadog dashboard.

  1. Run a few end-to-end flows to generate trace data
  2. Build dashboard: agent latency, graph growth, quiz accuracy, audio gen time
  3. Take screenshots for presentation
```

**Phase 3 — Session D (Demo Polish)**
```
All code is merged. Prepare for the demo.

  1. Run the 5-minute demo script top to bottom
  2. Fix broken flows, ugly states, missing loading spinners
  3. Pre-generate audio for 2-3 lessons
  4. Verify graph looks beautiful with seeded data
  5. Test on a clean browser (incognito)
```

---

## Demo Script (5 minutes)

```
0:00 — Open app. Show the pre-seeded knowledge graph (Cooking + Chemistry).
        "This is my knowledge universe. 30 concepts, 2 domains,
         and one bridge I discovered between cooking and chemistry."

0:30 — Zoom into the graph. Click a mastered node (Heat Control).
        Show the detail panel: mastery 0.85, connected concepts.

0:45 — Click a frontier node (Caramelization).
        "This is at my frontier — I don't know it yet, but I know
         everything it requires. The app recommends it."

1:00 — Tap "Start Lesson." Show the generated lesson content.
        "Content is personalized — it references heat control, which
         I already know, to explain caramelization."

1:30 — Toggle to audio mode. Play the MiniMax-generated audio.
        "Same lesson, but audio. For my commute."
        (Play 10 seconds, then pause)

2:00 — Take the quiz. Answer 3/4 correctly.
        Show the results page: mastery went from 0 to 0.65.

2:30 — GRAPH UPDATE MOMENT. Show the before/after.
        "My graph just grew. Caramelization is now developing.
         And look — 3 new frontier nodes just appeared."

3:00 — "Let me add a new interest."
        Type "automatic blinds" → Intent clarification appears.
        Pick "I'm shopping for new blinds."
        → Discovery agent runs → new subgraph appears in the graph.
        "13 new concepts, connected to my existing knowledge."

3:30 — Show the audio library.
        "Every lesson I've listened to is stored. I can re-listen anytime."

4:00 — Switch to the Datadog dashboard.
        "Here's our observability. Every agent call traced.
         Discovery agent averages 12 seconds. Graph is growing at
         15 nodes per session. Quiz accuracy is 78% in cooking,
         but only 45% in chemistry — I need to study more."

4:30 — Back to the graph. Zoom out to show the full universe.
        "This is what learning looks like. Not a list of courses.
         Not a progress bar. A living graph that shows the shape
         of everything I know, and where to go next."

5:00 — End.
```

---

## Critical Path

```
Critical path:
  Phase 1: Frontend graph viz (~45 min) — longest Phase 1 item
    → Phase 2: Agents (~45 min) or Frontend pages (~50 min)
      → Phase 3: Integration (~40 min)

Total critical path: ~2:15 wall clock

Non-critical work fills the remaining time:
  - Neo4j (15 + 35 = 50 min) finishes well before Phase 3
  - API (30 + 25 = 55 min) finishes before Phase 3
  - Datadog dashboard (20 min) is Phase 3 only
```

---

## What "Done" Looks Like

A user can:
1. Open the app → see a knowledge graph with pre-seeded data
2. Click nodes → see concept details, mastery, connections
3. Start a lesson → read generated content that references existing knowledge
4. Toggle to audio → hear MiniMax TTS version of the lesson
5. Take a quiz → answer 4 questions → see mastery update + graph growth
6. Add a new interest → agent discovers concepts → graph grows in real-time
7. Browse audio library → re-listen to previous lessons
8. View Datadog dashboard → see agent traces, graph metrics, quiz accuracy

The content won't be perfect — prompt tuning is iterative. But the full loop works, the graph is beautiful, and the observability tells a story.
