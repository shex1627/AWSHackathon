# Hackathon Ideas v3 — Built From Personal Assistant Skills

Combining the highest-scoring skills from `skill-feasibility-evaluation.ipynb` with the required hackathon stack.

---

## The Key Insight

Your feasibility analysis already identified the winning pattern:

> **Tier 1 skills that need a relationship graph = Neo4j is essential, not bolted on.**

These skills all score 3.7+ AND inherently need graph traversal:
- `stay-in-touch` (3.9) — relationship frequency tracking
- `important-moments` (4.0) — temporal edges on life events
- `gift-oracle` (3.3) — passive signal capture linked to people
- `network-nurturer` (3.7) — shortest-path through social graph
- `negotiation-scripts` (4.6) — context about relationships + history
- `difficult-email` (4.6) — relationship context shapes tone

A flat database can't do "who's connected to who, what did they mention 3 months ago, and how does that relate to what's happening now." That's a graph problem.

---

## Idea A: "Second Brain" — Personal Knowledge Graph That Actually Knows You

**One-liner:** An AI that remembers everything you tell it, builds a knowledge graph of your life, and proactively surfaces the right memory at the right moment.

### How it works

**1. Ingestion — everything becomes nodes + edges in Neo4j:**
```
User says: "Had coffee with Sarah today, she mentioned
            she's switching jobs to Stripe and her
            daughter just started kindergarten"

LLM extracts → Neo4j:
  (You) -[MET_WITH {date: 2/20, location: coffee}]-> (Sarah)
  (Sarah) -[WORKS_AT {status: transitioning}]-> (Stripe)
  (Sarah) -[PARENT_OF]-> (Sarah's daughter)
  (Sarah's daughter) -[STARTED {date: ~Sep 2025}]-> (Kindergarten)
  (Sarah) -[PREVIOUSLY_WORKED_AT]-> (Previous Company)
```

**2. The graph grows with every interaction:**
- Text conversations → entity + relationship extraction
- Calendar events → who, when, where, what
- Notes/voice memos → parsed into structured facts
- User corrections → graph updates

**3. Proactive intelligence — graph traversal powers the nudges:**

```
WEEKLY RELATIONSHIP REVIEW (cron):

Query: MATCH (me)-[r]->(person)
       WHERE r.last_contact < date() - person.ideal_frequency
       RETURN person, r, connected_events

Result: "You haven't talked to Sarah in 6 weeks.
         She was starting her new job at Stripe around now.
         Her daughter would be settling into kindergarten.
         Good time to check in?"

Query: MATCH (person)-[r]->(event)
       WHERE event.date IS UPCOMING
       AND person.importance >= 'inner_circle'

Result: "Mike's 1-year sobriety anniversary is next Tuesday.
         He might appreciate hearing from you."
```

**4. Cross-domain connections — the graph enables what flat memory can't:**

```
User: "I need a warm intro to someone at Stripe"

Query: MATCH (me)-[*1..3]-(person)-[:WORKS_AT]->(Stripe)
       RETURN path ORDER BY length(path)

Result: "Sarah works at Stripe. You had coffee 6 weeks ago.
         She'd probably intro you — especially since you
         helped her with interview prep last year."
         (That fact was 8 months ago in conversation history.
          A vector search would never find it.)
```

### Tech Stack

| Component | Tool | Role |
|-----------|------|------|
| Agent brain | **Bedrock** (Claude Sonnet) via **Strands Agents** | Entity extraction, reasoning, response generation |
| Life graph | **Neo4j** | People, events, facts, relationships, temporal edges |
| Voice I/O | **MiniMax TTS** | Voice memos in → voice briefings out. "Here's your week: Sarah started at Stripe, Mom's birthday is Thursday, you promised Dave you'd review his resume" |
| Observability | **Datadog** | LLM trace quality, graph query latency, nudge engagement rates, extraction accuracy |

### Multi-Agent Architecture (Strands)

```
┌─────────────────────────────────────────────┐
│              Orchestrator Agent              │
│  Routes user input to the right specialist  │
└──────────┬──────────┬──────────┬────────────┘
           │          │          │
    ┌──────▼───┐ ┌────▼────┐ ┌──▼──────────┐
    │ Memory   │ │ Recall  │ │ Proactive   │
    │ Agent    │ │ Agent   │ │ Agent       │
    │          │ │         │ │             │
    │ Extracts │ │ Queries │ │ Cron-based  │
    │ entities │ │ Neo4j   │ │ graph scans │
    │ + rels   │ │ for     │ │ for nudges, │
    │ from     │ │ relevant│ │ reminders,  │
    │ input    │ │ context │ │ connections │
    └──────────┘ └─────────┘ └─────────────┘
```

### Why this works for the hackathon

- **Neo4j is essential** — the graph IS the product, not a storage layer
- **Datadog is organic** — track extraction accuracy, graph growth, nudge quality
- **MiniMax adds tangibility** — voice briefings make the demo memorable
- **It's deeply human** — matches your vision: "artificial thoughtfulness"
- **Demo-able in 5 minutes** — feed it some life facts, show the graph growing, show it making a connection you didn't ask for
- **Builds on YOUR prior work** — you've already designed the architecture for stay-in-touch, gift-oracle, etc.

### Demo Script (5 min)

1. "Let me tell the agent about my week" → feed 5-6 life facts via chat/voice
2. Show Neo4j graph visualization growing in real-time
3. "Who should I reach out to this week?" → agent traverses graph, gives contextual suggestions
4. "I need to reach someone at Company X" → warm intro path through the graph
5. Show Datadog dashboard: extraction accuracy, graph query latency, token usage
6. Play a MiniMax voice briefing: "Good morning. Here's what I noticed..."

### Feasibility: HIGH

All core components scored well in your evaluation:
- Entity extraction from text: 99.5% on clean input
- Graph storage: well-understood
- Proactive nudges: cron + date math + graph query
- Voice synthesis: MiniMax TTS is production-ready
- Error tolerance: high (bad nudge ≠ disaster)

---

## Idea B: "Negotiation Sparring Partner" — Practice Hard Conversations with a Voice AI

**One-liner:** Describe a negotiation or difficult conversation → agent researches context, builds a strategy, then you PRACTICE it live with a voice AI playing the other person.

### How it works

1. User: "I need to negotiate my rent increase from $2000 to $1800"
2. **Research agent** (Strands) → gathers comparable rents, vacancy rates, user's leverage
3. **Strategy agent** → builds negotiation brief (your feasibility doc's `negotiation-scripts` architecture)
4. **Knowledge graph** (Neo4j) → stores negotiation context: parties involved, relationship history, past interactions, known constraints, leverage points
5. **Voice sparring** (MiniMax TTS + voice cloning):
   - AI plays the landlord with a realistic voice
   - User practices their pitch out loud
   - AI responds adversarially (trained to push back like a real counterparty)
   - After the session: feedback on tone, arguments used, missed opportunities
6. **Datadog** → tracks practice session metrics, argument effectiveness, user confidence over time

### Tech Stack

| Component | Tool | Role |
|-----------|------|------|
| Strategy | **Bedrock** (Claude) via **Strands** | Research, strategy generation, feedback |
| Context graph | **Neo4j** | Negotiation knowledge: parties, leverage, history, comparable data |
| Voice sparring | **MiniMax TTS** | Realistic voice for the counterparty. User speaks, AI responds as landlord/boss/etc. |
| Observability | **Datadog** | Session quality metrics, argument coverage, practice-to-outcome tracking |

### Why this works

- `negotiation-scripts` scored **4.6** — highest in Money category
- `difficult-email` scored **4.6** — same pattern applies to verbal conversations
- Voice interaction is the key differentiator — writing an email is easy, SAYING the words is hard
- Neo4j stores negotiation intelligence that compounds: "Last time you negotiated with Comcast, the 'I'll switch to Verizon' argument worked. Try that again."
- Nobody is doing this. Negotiation prep tools exist, voice practice doesn't.

### Feasibility: MEDIUM-HIGH

- Text strategy generation: proven (your architecture already designed)
- Voice synthesis: MiniMax handles this well
- Adversarial roleplay: LLMs are good at playing characters
- Speech-to-text for user input: existing APIs (Whisper, Deepgram)
- Risk: real-time voice conversation latency might be clunky in demo

---

## Idea C: "Life Changelog" — Automatic Life Documentation + Reflection

**One-liner:** Your life, documented like a well-maintained codebase — every relationship, decision, milestone tracked in a graph with weekly "release notes" generated as video summaries.

### How it works

1. Throughout the week, user drops in life updates (text, voice, photos):
   - "Got promoted to senior engineer"
   - "Mom's health checkup went well"
   - "Started learning piano"
   - "Had a fight with roommate about dishes"

2. **Memory agent** extracts entities + relationships → Neo4j graph:
   - Career: promotion event, linked to company node, linked to skills
   - Family: health event, linked to mom, linked to ongoing health journey
   - Growth: new hobby node, linked to goals
   - Relationships: conflict event, linked to roommate, linked to living situation

3. **Weekly "release notes"** generated by traversing the graph:
   ```
   ## Week of Feb 17, 2026

   ### Wins
   - Promoted to Senior Engineer (Career)
   - Mom's health looking good (Family)

   ### In Progress
   - Piano: 3 practice sessions this week (Growth)
   - Apartment situation still tense (Relationships)

   ### Upcoming
   - Mom's birthday next Thursday — gift idea: she mentioned wanting a Kindle
   - 1:1 with new manager Monday — prep: bring up project ownership goals
   ```

4. **MiniMax generates a video recap** of your week — narrated highlights with contextual visuals

5. **Over months/years**, the graph becomes a searchable life history:
   - "When did I start at this company?"
   - "What was going on in my life last March?"
   - "Show me my career progression graph"

### Tech Stack

Same as Idea A (Bedrock + Neo4j + MiniMax + Datadog) but with a different UX framing.

### Why this works

- Combines `journal-prompter` (4.8) + `resume-keeper` (4.3) + `important-moments` (4.0) + `annual-review`
- The "life changelog" framing is fresh — developers get it instantly
- Video weekly recap is a killer demo moment (MiniMax video gen)
- The graph visualization over time is beautiful
- **Your vision doc literally says**: "annual-review: here's what you accomplished, how you grew, patterns worth noting"

### Feasibility: MEDIUM

- Same core as Idea A (entity extraction + Neo4j)
- Video generation adds complexity but huge wow factor
- Could simplify to text/voice-only recap if video is too slow to generate in demo

---

## Comparison

| | Second Brain (A) | Negotiation Sparring (B) | Life Changelog (C) |
|---|---|---|---|
| Core value | "It remembers so you don't have to" | "Practice the hard conversation before it matters" | "Your life, documented and narrated" |
| Neo4j role | Essential — relationship graph IS the product | Strong — negotiation context + history | Essential — life event graph |
| MiniMax role | Voice briefings | Voice roleplay (the main feature) | Video weekly recaps |
| Datadog role | Extraction accuracy, nudge quality | Session quality, argument coverage | Memory accuracy, engagement |
| Novelty | Medium-High | Very High (voice practice!) | High |
| Demo wow | High (graph visualization + voice) | Very High (live voice sparring) | Very High (video recap of your week) |
| Feasibility (24h) | High | Medium (voice latency risk) | Medium (video gen time) |
| Matches your vision | Perfectly — "artificial thoughtfulness" | Partially — one skill deeply | Strongly — life documentation |

---

## My Recommendation

**Build Idea A (Second Brain) as the core, with elements of C (Life Changelog) for the demo.**

Here's why:

1. **It's your thesis** — your entire vision doc argues for an AI that "remembers meaning, not just data" and is "proactive, not reactive." This IS that.

2. **Neo4j is genuinely essential** — not bolted on. The graph traversal for multi-hop relationship queries ("who do I know at Stripe through 2 degrees") is something no vector DB can do.

3. **It's a platform, not a feature** — in 5 minutes you can demo: memory ingestion, graph growth, proactive nudges, warm intro finding, weekly voice briefing. That's 5 features, not 1.

4. **The weekly recap (from C) makes the demo unforgettable** — at the end, generate a MiniMax voice/video "here's your week" summary from the graph. Judges will remember that.

5. **It's scoped for 24 hours** — the core loop (text in → extract entities → store in Neo4j → query graph → generate nudges) is well within your feasibility scoring.

6. **Prize track alignment:**
   - Core requirement: Bedrock + Datadog ✅
   - Neo4j Award: graph is the product ✅
   - MiniMax: voice briefings + potential video recap ✅
   - Datadog Observability Award: track extraction quality, graph health, nudge effectiveness ✅

### If you add TestSprite

Use it to auto-test the extraction pipeline: feed sample text → verify extracted entities match expected schema → catch regressions when you change prompts during the hackathon. That's genuinely useful during development, not just for show.
