# Hackathon Project Ideas

Must use: **AWS Bedrock** + **Datadog** + at least 1-2 of **Neo4j, MiniMax, TestSprite**

---

## Idea 1: Incident Investigation Agent (Neo4j + MiniMax)

**Pitch:** An SRE/DevOps agent that investigates production incidents by traversing a knowledge graph of your infrastructure.

**How it works:**
1. Neo4j stores a **knowledge graph of your system** — services, dependencies, deployments, past incidents, runbooks, on-call owners
2. When an incident fires, the Strands agent:
   - Queries Datadog metrics/logs via Datadog MCP to gather symptoms
   - Traverses the Neo4j graph to find related services, recent deploys, similar past incidents
   - Uses Claude on Bedrock for reasoning ("deploy X went out 10min ago, service Y depends on X, Y is throwing 500s")
   - Generates a root cause analysis
3. MiniMax TTS narrates a **voice summary** of the incident for the on-call engineer (hands-free briefing)
4. Datadog dashboard shows agent performance, investigation latency, accuracy

**Why it's strong:**
- Very "production-ready" feel — judges love DevOps/SRE stories
- Neo4j is natural here (infra = graph of dependencies)
- Datadog integration is organic (the agent uses Datadog AND is monitored by Datadog)
- MiniMax voice adds a tangible demo moment
- Eligible for: Datadog Observability Award + Neo4j Award

**Tech stack:**
- Bedrock (Claude Sonnet) via Strands Agents
- Neo4j: infrastructure knowledge graph
- MiniMax: TTS voice briefings
- Datadog: both as a data source (metrics/logs) AND for LLM observability
- TestSprite (optional): auto-test the agent's API endpoints

---

## Idea 2: Codebase Knowledge Agent with Auto-QA (Neo4j + TestSprite)

**Pitch:** An agent that deeply understands your codebase via a knowledge graph, answers questions about it, writes code, and auto-validates with TestSprite.

**How it works:**
1. Parse a codebase into Neo4j: functions, classes, imports, dependencies, call graphs, test coverage
2. Strands agent uses **GraphRAG** over the code knowledge graph to answer questions:
   - "What functions call the payment API?"
   - "What would break if I change this schema?"
   - "Write a new endpoint for X" — agent uses graph context to write code that fits the codebase
3. After writing code, TestSprite MCP auto-generates and runs tests
4. If tests fail, agent reads failures, fixes code, re-tests (autonomous loop)
5. Datadog traces every step — LLM calls, graph queries, test runs, fix iterations

**Why it's strong:**
- Shows a complete **agentic coding loop**: understand → write → test → fix
- Neo4j makes the "understanding" step way better than naive RAG
- TestSprite integration is the "production-ready" angle (auto-QA)
- Great demo: show the agent writing code that passes tests on first or second try

**Tech stack:**
- Bedrock (Claude Sonnet) via Strands Agents
- Neo4j: code knowledge graph (AST parsing → graph)
- TestSprite MCP: autonomous test generation + execution
- Datadog: LLM observability + dashboard of test pass rates over time

---

## Idea 3: AI News/Research Analyst with Video Reports (Neo4j + MiniMax)

**Pitch:** An agent that ingests articles/papers, builds a knowledge graph of entities and relationships, answers complex research questions, and generates video report summaries.

**How it works:**
1. Ingest documents (news articles, research papers, company filings) → LLM extracts entities + relationships → stored in Neo4j
2. User asks complex questions: "How is Company X connected to Technology Y?" or "What are the geopolitical risks in sector Z?"
3. Strands agent:
   - Runs GraphRAG over Neo4j to find multi-hop connections
   - Uses Claude on Bedrock to synthesize an analysis
   - Uses MiniMax to generate a **video explainer** or **voice narration** of the findings
4. Datadog monitors: query latency, graph traversal depth, LLM token usage, video generation time

**Why it's strong:**
- Video output is a huge demo wow-factor (MiniMax video gen is strong)
- Knowledge graph makes it genuinely better than vanilla RAG for relationship questions
- Applicable to finance, intelligence, journalism, research

**Tech stack:**
- Bedrock (Claude Sonnet) via Strands Agents for reasoning + entity extraction
- Neo4j: entity-relationship knowledge graph
- MiniMax: video generation (text-to-video) + TTS narration
- Datadog: full pipeline observability

---

## Idea 4: Self-Healing API Builder (TestSprite + MiniMax)

**Pitch:** Describe an API in plain English → agent builds it, tests it, fixes it, and generates video documentation.

**How it works:**
1. User describes what they want: "Build a REST API for a todo app with auth"
2. Strands multi-agent pipeline:
   - **Architect agent** → designs the API spec + data models
   - **Builder agent** → writes the code (FastAPI/Express)
   - **TestSprite MCP** → auto-generates integration tests + runs them
   - **Fixer agent** → reads test failures, patches code, re-submits to TestSprite
   - **Docs agent** → generates API docs + uses MiniMax TTS for a voice walkthrough
3. Loop continues until all tests pass
4. Datadog traces the entire pipeline — how many iterations, where failures occur, LLM reasoning quality

**Why it's strong:**
- End-to-end automation from English → working, tested API
- TestSprite is the hero (42% → 93% pass rate story)
- Multi-agent orchestration with Strands shows technical depth
- MiniMax voice/video docs adds polish

**Tech stack:**
- Bedrock (Claude Sonnet) via Strands Agents (multi-agent: architect, builder, fixer, docs)
- TestSprite MCP: test generation + execution loop
- MiniMax: TTS for voice documentation
- Datadog: pipeline observability + test pass rate dashboard

---

## Idea 5: Customer Support Agent with Memory (Neo4j + MiniMax)

**Pitch:** A customer support agent that remembers every interaction in a knowledge graph, understands product relationships, and can speak responses.

**How it works:**
1. Neo4j stores: customer profiles, tickets, product catalog, feature relationships, known issues, resolution history
2. Customer asks a question → Strands agent:
   - Looks up customer in Neo4j (past tickets, product usage, history)
   - Traverses product knowledge graph to find relevant info
   - Uses Claude on Bedrock to generate a personalized response
   - MiniMax TTS delivers response as natural speech (accessibility / phone support)
3. After resolution, agent updates the knowledge graph with the new interaction
4. Datadog: response quality metrics, resolution time, escalation rates, LLM cost per ticket

**Why it's strong:**
- Very relatable use case everyone understands
- Neo4j adds genuine value (personalization through relationship traversal)
- Voice output via MiniMax makes it feel like a real product
- Easy to demo with fake customer data

---

## Idea 6: Multi-Agent Security Scanner (TestSprite + Neo4j)

**Pitch:** Agents that scan a codebase for vulnerabilities, map attack surfaces in a graph, and auto-generate security tests.

**How it works:**
1. **Scanner agent** analyzes code for OWASP top 10 vulnerabilities using Claude on Bedrock
2. Findings stored in Neo4j as an **attack surface graph**: vulnerability → affected function → data flow → entry point
3. **Test agent** uses TestSprite MCP to generate and run security-focused test cases (SQL injection, XSS, etc.)
4. **Reporter agent** traverses the graph to generate a prioritized security report
5. Datadog: scan coverage metrics, vulnerability discovery rate, false positive rate

**Why it's strong:**
- Security is always a hot topic
- Graph visualization of attack surfaces is compelling for demo
- TestSprite auto-generates security tests (novel use)
- Multi-agent shows Strands capabilities

---

## Quick Comparison

| Idea | Partners Used | Demo Wow | Feasibility (24h) | Prize Tracks |
|------|--------------|----------|-------------------|--------------|
| 1. Incident Investigation | Neo4j + MiniMax | High (voice briefing) | Medium | Datadog + Neo4j |
| 2. Codebase Knowledge + QA | Neo4j + TestSprite | High (auto-fix loop) | Medium | Neo4j + TestSprite |
| 3. Research Analyst + Video | Neo4j + MiniMax | Very High (video!) | Medium-Hard | Neo4j + MiniMax |
| 4. Self-Healing API Builder | TestSprite + MiniMax | High (English→API) | Medium | TestSprite + MiniMax |
| 5. Customer Support | Neo4j + MiniMax | Medium-High | Easy-Medium | Neo4j + MiniMax |
| 6. Security Scanner | TestSprite + Neo4j | High (graph viz) | Medium-Hard | Neo4j + TestSprite |

## My Recommendations

**Safest bet:** Idea 5 (Customer Support) — easiest to build, very demo-able, uses all required tech naturally.

**Best wow-factor:** Idea 3 (Research Analyst + Video) — MiniMax video generation will make jaws drop during the demo.

**Most technically impressive:** Idea 2 (Codebase Knowledge + QA) — the auto-test-fix loop is a strong story for "production-ready."

**Best for Datadog award:** Idea 1 (Incident Investigation) — Datadog is both the data source AND the monitoring layer, which is very meta and will impress the Datadog judges.
