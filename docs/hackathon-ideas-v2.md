# Hackathon Ideas v2 — Less Boring

Must use: **AWS Bedrock** + **Datadog** + at least 1-2 of **Neo4j, MiniMax, TestSprite**

---

## Idea 1: "Who Knows Who" — Warm Intro Finder

**Pitch:** Paste a LinkedIn profile or company name you want to reach → agent maps the shortest relationship path from YOU to THEM through your network, then drafts a personalized warm intro chain and voice-coaches you through it.

**How it works:**
1. Import your contacts (LinkedIn export CSV, email contacts, calendar history) → Neo4j graph of people, companies, shared events, mutual connections
2. User says: "I want to meet the CTO of Stripe"
3. Strands agent:
   - Traverses Neo4j to find the shortest path: You → Alex (college friend) → Jamie (works at Stripe) → CTO
   - Uses Claude on Bedrock to draft personalized outreach for each hop in the chain
   - MiniMax **voice clones YOUR voice** to rehearse the pitch (you hear yourself saying the intro naturally)
4. Datadog: tracks graph query performance, path lengths, success rates

**Why it's different:** It's a tool people would actually use TODAY. The voice clone rehearsal is a memorable demo moment. Graph traversal is the actual algorithm, not a gimmick.

**Partners:** Neo4j + MiniMax

---

## Idea 2: "Plot Holes" — Story/Script Consistency Checker

**Pitch:** Upload a screenplay, novel draft, or game narrative → agent builds a knowledge graph of characters, timelines, locations, and plot events → finds contradictions, dead-end storylines, and plot holes → generates a video report narrating the issues.

**How it works:**
1. Ingest the manuscript → Claude on Bedrock extracts entities: characters (traits, motivations, relationships), events (timestamps, locations, participants), objects (ownership changes, locations)
2. Everything stored in Neo4j with temporal edges (Chapter 3: Alice has the key → Chapter 7: Bob has the key → but no transfer event exists = plot hole)
3. Strands multi-agent:
   - **Timeline agent** — checks chronological consistency
   - **Character agent** — checks personality/motivation consistency across scenes
   - **Logic agent** — finds impossible states (character in two places, dead character speaking)
4. MiniMax generates a **video walkthrough** of each plot hole with narration: "In chapter 3, Alice is described as having never left Portland, but in chapter 12 she references her childhood in Tokyo..."
5. Datadog: tracks extraction accuracy, number of entities per document, processing time

**Why it's different:** Creative industry tool, not another enterprise bot. The graph is genuinely necessary (timeline + character consistency = relationship queries). Video output makes the demo cinematic.

**Partners:** Neo4j + MiniMax

---

## Idea 3: "Vibe Check" — Autonomous App Builder That Tests Its Own Vibes

**Pitch:** Describe an app idea in one sentence → multi-agent system designs it, builds it, tests it, watches it fail, fixes it, and keeps looping until it works — all live on screen. A fully autonomous build-test-fix loop with real-time observability.

**How it works:**
1. User types: "A pomodoro timer that roasts you when you skip a break"
2. Strands multi-agent swarm:
   - **Architect** — designs the app (components, routes, data flow)
   - **Builder** — writes the actual code
   - **TestSprite MCP** — auto-generates tests + runs them
   - **Fixer** — reads failures, patches code, re-submits
   - **Roast agent** — uses MiniMax TTS to **narrate the build process with commentary** ("Ah, a classic undefined is not a function. Bold choice.")
3. The loop runs autonomously: build → test → fail → fix → test → pass
4. **Datadog dashboard shows the whole thing LIVE**: iteration count, test pass rate climbing from 0% → 100%, LLM token burn rate, time per iteration, agent handoff graph
5. The real demo: the Datadog dashboard IS the presentation. Audience watches the metrics climb in real-time.

**Why it's different:** The "meta" angle — the observability IS the demo. You're not just building something, you're showing the entire autonomous process with full transparency. The roast narration keeps the audience entertained.

**Partners:** TestSprite + MiniMax

---

## Idea 4: "Contagion Map" — Idea/Trend Propagation Tracker

**Pitch:** Track how ideas, memes, narratives, or trends spread across the internet — map the propagation graph in real-time and predict where they'll spread next.

**How it works:**
1. Pick a topic (a meme, a news story, a tech trend, a stock narrative)
2. Strands agent scrapes/ingests sources (Reddit, HN, Twitter/X, news sites, blogs)
3. Claude on Bedrock extracts: who said what, when, who they reference, sentiment, framing
4. Neo4j builds a **propagation graph**: Source A → influenced → Source B → influenced → Source C, with timestamps and sentiment shifts
5. Agent analyzes the graph to find:
   - **Patient zero** — original source
   - **Super-spreaders** — nodes with highest downstream influence
   - **Mutation points** — where the narrative changed meaning
   - **Prediction** — which communities will pick it up next (based on graph patterns)
6. MiniMax generates a **time-lapse video** showing the idea spreading across the graph
7. Datadog: real-time ingestion rate, graph growth metrics, prediction accuracy

**Why it's different:** Genuinely novel application of graph + LLM. The time-lapse video of idea propagation is an incredible demo visual. Applicable to journalism, marketing, misinformation research.

**Partners:** Neo4j + MiniMax

---

## Idea 5: "Ship It" — PR Review Agent That Finds the Blast Radius

**Pitch:** Point it at a PR → agent maps every function, service, and test affected by the change through a dependency graph → auto-generates targeted tests for the blast radius → gives a ship/no-ship verdict with confidence score.

**How it works:**
1. Neo4j stores the **full dependency graph** of a codebase: function calls, imports, database queries, API endpoints, test coverage mapping
2. When a PR comes in, Strands agent:
   - Parses the diff → identifies changed functions/files
   - Traverses Neo4j to find the **blast radius**: everything that directly or transitively depends on the changes
   - Uses Claude on Bedrock to assess risk: "This changes the auth middleware. 47 endpoints depend on it. 12 have no tests."
   - TestSprite MCP generates and runs **targeted tests** for the uncovered blast radius
   - Returns: confidence score, risk assessment, auto-generated tests, ship/no-ship
3. Datadog: tracks blast radius size vs actual failures, prediction accuracy over time, test generation speed

**Why it's different:** Not "another code review bot." The graph-based blast radius analysis is genuinely more useful than LLM-only review. TestSprite fills the testing gaps automatically. It's a tool senior engineers would actually want.

**Partners:** Neo4j + TestSprite

---

## Idea 6: "Rabbit Hole" — Interactive Learning Agent That Maps Your Knowledge

**Pitch:** Pick any topic → agent teaches you through conversation → builds a live knowledge graph of what you know, what you're confused about, and what's connected → adapts its teaching based on the graph → generates short explainer videos for the hard parts.

**How it works:**
1. User picks a topic: "Explain distributed consensus algorithms"
2. Strands agent:
   - Builds a **curriculum graph** in Neo4j: concepts, prerequisites, difficulty levels, connections
   - Teaches concepts one at a time, asks comprehension questions
   - Updates the graph: marks concepts as `understood`, `confused`, `not_seen`
   - Uses graph traversal to pick the next concept (prioritize prerequisites of confused topics)
   - For hard concepts, uses MiniMax to generate a **short video explanation** with visual metaphors
3. The Neo4j graph is visible to the user — they can see their knowledge map growing in real-time
4. Datadog: learning velocity, confusion rates by topic, video generation latency, session engagement

**Why it's different:** Adaptive learning with a visible knowledge graph is compelling. The graph isn't hidden infrastructure — it's the UI. Video generation for hard concepts adds real value. Judges can try it themselves during the demo.

**Partners:** Neo4j + MiniMax

---

## Idea 7: "Forkbomb" — Repo Forking Strategy Agent

**Pitch:** Give it any open source repo → agent analyzes the contribution graph, identifies maintainer bottleneck risk, suggests which components to fork/vendor, and auto-tests that the forked version works.

**How it works:**
1. Ingest a GitHub repo's full history → Neo4j graph of: contributors, files they own, dependencies between modules, bus factor per component, PR merge patterns
2. Strands agent:
   - Identifies **bus factor risks**: "auth module: 1 contributor, last commit 8 months ago, 34 dependents"
   - Suggests a forking strategy: which modules to vendor, which to keep upstream
   - TestSprite auto-generates tests to verify the forked components still work in isolation
3. MiniMax TTS narrates the risk report
4. Datadog: tracks analysis time, graph complexity, test coverage of forked modules

**Partners:** Neo4j + TestSprite (+ optional MiniMax)

---

## Quick Comparison

| # | Idea | Novelty | Demo Wow | Feasibility | Partners |
|---|------|---------|----------|-------------|----------|
| 1 | Warm Intro Finder | High | High (voice clone) | Easy-Med | Neo4j + MiniMax |
| 2 | Plot Hole Detector | Very High | Very High (video) | Medium | Neo4j + MiniMax |
| 3 | Autonomous App Builder | High | Very High (live dashboard) | Medium | TestSprite + MiniMax |
| 4 | Contagion Map | Very High | Very High (time-lapse) | Hard | Neo4j + MiniMax |
| 5 | Blast Radius PR Review | High | High | Medium | Neo4j + TestSprite |
| 6 | Knowledge Map Tutor | High | High (visible graph) | Medium | Neo4j + MiniMax |
| 7 | Fork Strategy Agent | Medium-High | Medium | Medium | Neo4j + TestSprite |

## My Picks

**If you want to WIN:** Idea 4 (Contagion Map) or Idea 2 (Plot Holes) — both are genuinely novel and the video demos will be unforgettable. Contagion Map is harder to build though.

**If you want SAFE + IMPRESSIVE:** Idea 3 (Autonomous App Builder) — the live Datadog dashboard as the demo is a power move for the Datadog award. Judges watch metrics climb in real-time.

**If you want to SHIP something people actually use after:** Idea 1 (Warm Intro Finder) or Idea 5 (Blast Radius PR Review) — real tools for real problems.
