# Hackathon Tool Catalog

Quick reference for every tool available at the hackathon. Use this to mix-and-match when designing architectures.

---

## Required: AWS Infrastructure (pick at least 1)

### Amazon Bedrock — Foundation Models API

| | |
|---|---|
| **What** | Unified API to call foundation models (Claude, Titan, Llama, Mistral) |
| **Think of it as** | OpenAI API but multi-model, on AWS |
| **Key API** | `bedrock-runtime` → `converse()` / `converse_stream()` |
| **Install** | `pip install boto3` |
| **Latency** | ~1-3s first token (streaming), varies by model |
| **Cost** | Pay per token. Claude Sonnet ~$3/M input, $15/M output |

**Available Models:**

| Model | ID | Best For | Speed | Cost |
|-------|-----|----------|-------|------|
| Claude 3.5 Sonnet v2 | `anthropic.claude-3-5-sonnet-20241022-v2:0` | Main agent brain, complex reasoning | Medium | $$ |
| Claude 3 Haiku | `anthropic.claude-3-haiku-20240307-v1:0` | Fast classification, extraction, routing | Fast | $ |
| Titan Embeddings v2 | `amazon.titan-embed-text-v2:0` | Vector embeddings for RAG | Fast | $ |
| Titan Image Generator | `amazon.titan-image-generator-v2:0` | Image generation | Slow | $$ |
| Llama 3.1 70B | `meta.llama3-1-70b-instruct-v1:0` | Open-source alternative LLM | Medium | $$ |
| Mistral Large | `mistral.mistral-large-2407-v1:0` | European alternative, good at code | Medium | $$ |

**Key capabilities:**
- Tool use / function calling (native)
- Streaming responses
- Guardrails (content filtering)
- Prompt caching (reduce cost on repeated system prompts)

**Quick start:**
```python
import boto3
bedrock = boto3.client("bedrock-runtime", region_name="us-east-1")
response = bedrock.converse(
    modelId="anthropic.claude-3-5-sonnet-20241022-v2:0",
    messages=[{"role": "user", "content": [{"text": "Hello"}]}],
    inferenceConfig={"maxTokens": 512}
)
print(response["output"]["message"]["content"][0]["text"])
```

**Gotchas:**
- Must enable model access in console first (Bedrock → Model Access)
- Use `us-east-1` or `us-west-2` for best model availability
- Throttling happens — use Haiku for high-volume, Sonnet for reasoning

---

### Strands Agents — Agent Framework

| | |
|---|---|
| **What** | Open-source Python SDK for building AI agents |
| **Think of it as** | LangChain but simpler, model-driven, AWS-native |
| **Install** | `pip install strands-agents strands-agents-tools` |
| **GitHub** | https://github.com/strands-agents/sdk-python |
| **Docs** | https://strandsagents.com/latest/ |

**What you get:**
- 3-line agent creation
- `@tool` decorator — auto-generates JSON schema from type hints
- Concurrent tool execution by default
- Multi-agent: Graph (deterministic pipeline) + Swarm (autonomous handoffs)
- Native MCP support (connect to any MCP server)
- Session persistence (file, S3)
- Hooks system (intercept any lifecycle event)

**Quick start:**
```python
from strands import Agent, tool
from strands.models.bedrock import BedrockModel

@tool
def search(query: str) -> str:
    """Search for information."""
    return f"Results for: {query}"

model = BedrockModel(model_id="anthropic.claude-3-5-sonnet-20241022-v2:0", region_name="us-east-1")
agent = Agent(model=model, tools=[search], system_prompt="You are a helpful assistant.")
response = agent("Find information about X")
```

**Multi-agent:**
```python
from strands.multiagent.swarm import Swarm
swarm = Swarm(nodes=[agent_a, agent_b, agent_c], entry_point=agent_a)
result = swarm("Do the thing")
```

**When to use:** Always. This is your agent framework. Everything else plugs into it.

---

### Amazon Bedrock AgentCore — Managed Agent Infrastructure

| | |
|---|---|
| **What** | Serverless platform for deploying agents in production |
| **Think of it as** | Lambda/Fargate but for AI agents |
| **Cost** | Pay-per-use |

**9 Services (use independently):**

| Service | What it does | Hackathon value |
|---------|-------------|-----------------|
| **Runtime** | Serverless agent execution (Firecracker microVMs) | Medium — overkill for demo |
| **Memory** | Short-term + long-term + episodic memory | HIGH — managed persistent memory |
| **Gateway** | Turn any API into MCP tool (no code) | HIGH — instant tool creation |
| **Identity** | Agent auth (Cognito, Okta, Entra) | Low — skip for hackathon |
| **Code Interpreter** | Sandboxed Python/JS execution | Medium — useful if agent writes code |
| **Browser** | Cloud Playwright browser for agents | Medium — useful for web scraping |
| **Observability** | OpenTelemetry tracing → CloudWatch | Low — using Datadog instead |
| **Evaluations** (preview) | Automated agent quality testing | Low — nice to have |
| **Policy** (preview) | Cedar-based guardrails on tool calls | Low — skip for hackathon |

**Best hackathon use:** Cherry-pick **Memory** (persistent cross-session memory) and **Gateway** (instant API→MCP tool conversion). Skip the rest.

```python
# AgentCore Memory with Strands
from strands_community.session_managers.agentcore_memory import AgentCoreMemorySessionManager
session_manager = AgentCoreMemorySessionManager(config=memory_config)
agent = Agent(session_manager=session_manager, ...)
```

---

### Kiro — Agentic IDE

| | |
|---|---|
| **What** | AI-powered IDE (VS Code fork) with spec-driven development |
| **Think of it as** | Cursor but it writes specs before code |
| **Download** | https://kiro.dev/ |

**Key features:**

| Feature | What it does | Hackathon value |
|---------|-------------|-----------------|
| **Specs** | Describe a feature → get formal requirements + architecture + task list before code | HIGH — rapid scoping |
| **Steering Files** | `.kiro/steering/*.md` — persistent project context for the AI | HIGH — keeps agent on-track |
| **Agent Hooks** | Auto-trigger actions on IDE events (e.g., auto-test on save) | Medium |
| **Kiro Powers** | Domain-expert plugin bundles (MCP tools + steering + hooks) | Medium |

**Best hackathon use:** Use Kiro AS your IDE to build faster. The spec-driven approach prevents going in circles on complex features. Define steering files at the start with your tech stack + conventions.

**Not a runtime dependency** — Kiro helps you BUILD, it doesn't ship with your product.

---

## Required: Datadog Observability

### Datadog LLM Observability

| | |
|---|---|
| **What** | Tracing, monitoring, and evaluation for LLM applications |
| **Think of it as** | Langfuse but with production alerting + infrastructure monitoring |
| **Install** | `pip install ddtrace` |
| **Docs** | https://docs.datadoghq.com/llm_observability/ |
| **You have** | API key + username |

**Three integration levels:**

| Level | Effort | What you get |
|-------|--------|-------------|
| `ddtrace-run python app.py` | Zero code | Auto-traces all Bedrock calls |
| `@llm` / `@agent` / `@workflow` decorators | 5 min | Named spans, nested traces |
| `LLMObs.annotate()` | 15 min | Custom evaluations, quality scores |

**Quick start (zero effort):**
```bash
export DD_API_KEY="<key>"
export DD_SITE="datadoghq.com"
export DD_LLMOBS_ENABLED=1
export DD_LLMOBS_ML_APP="hackathon-agent"
export DD_LLMOBS_AGENTLESS_ENABLED=1
ddtrace-run python your_app.py
```

**Manual tracing:**
```python
from ddtrace.llmobs.decorators import llm, agent, workflow

@agent(name="my-agent")
def my_agent(input: str) -> str:
    result = call_llm(input)
    return result
```

**What judges see:**
- Trace waterfall (nested spans for every LLM call, tool use, agent step)
- Token usage + cost tracking
- Latency breakdown
- Error rates
- Custom dashboard with live metrics

### Datadog MCP — Agent Queries Datadog

| | |
|---|---|
| **What** | Let your agent query Datadog metrics/logs as a tool |
| **Install** | `pip install datadog-api-client` |

```python
from datadog_api_client.v1.api.metrics_api import MetricsApi
# Query: "avg:llmobs.request.duration{ml_app:hackathon-agent}"
```

**Hackathon angle:** Agent that monitors its OWN performance via Datadog = meta + impressive for judges.

---

## Partner Tools (pick 1-2 for extra prize tracks)

### Neo4j — Graph Database

| | |
|---|---|
| **What** | Native graph database for connected data |
| **Think of it as** | SQL for relationships. Postgres stores rows, Neo4j stores connections. |
| **Install** | `pip install neo4j` |
| **Free cloud** | https://neo4j.com/cloud/aura-free/ (AuraDB Free) |
| **Query language** | Cypher |
| **Docs** | https://neo4j.com/docs/ |
| **Prize** | Neo4j cloud credits, Bose headphones, and more |

**When Neo4j beats a regular DB:**
- Multi-hop queries: "Find all people connected to X within 3 degrees"
- Relationship-heavy data: social networks, knowledge graphs, dependency trees
- Path finding: shortest path, all paths, weighted paths
- Pattern matching: "Find all A→B→C where B happened before C"

**When NOT to use Neo4j:** Simple CRUD, flat data, no relationships = just use SQLite.

**Key Python APIs:**

```python
from neo4j import GraphDatabase

driver = GraphDatabase.driver("bolt://localhost:7687", auth=("neo4j", "password"))

# Create nodes + relationships
with driver.session() as session:
    session.run("""
        MERGE (p:Person {name: $name})
        MERGE (c:Company {name: $company})
        MERGE (p)-[:WORKS_AT {since: $since}]->(c)
    """, name="Sarah", company="Stripe", since="2026-01")

# Query: shortest path between two people
with driver.session() as session:
    result = session.run("""
        MATCH path = shortestPath(
            (a:Person {name: $from})-[*]-(b:Person {name: $to})
        )
        RETURN path
    """, **{"from": "Me", "to": "Target"})
```

**GraphRAG pattern:**
```python
from neo4j_graphrag.retrievers import VectorCypherRetriever
# Combine vector similarity + graph traversal for context retrieval
```

**Free hosting options:**
- Neo4j AuraDB Free — 200K nodes, 400K relationships (plenty for hackathon)
- Local Docker: `docker run -p 7474:7474 -p 7687:7687 neo4j`

---

### MiniMax — Multimodal AI (Text, Voice, Video, Image, Music)

| | |
|---|---|
| **What** | AI model provider with text, TTS, voice cloning, video gen, image gen, music gen |
| **Think of it as** | OpenAI + ElevenLabs + Runway in one API |
| **API Docs** | https://platform.minimax.io/docs |
| **MCP Server** | https://github.com/MiniMax-AI/MiniMax-MCP |
| **Free credits** | Submit form: https://forms.gle/Fazk8r87QmudNLNd6 |
| **Prize** | $12K cash pool (shared with TestSprite, CopilotKit) |

**Available APIs:**

| API | Model | What it does | Speed | Hackathon wow |
|-----|-------|-------------|-------|---------------|
| **Text** | MiniMax-M1, M2 | Chat/reasoning (1M token context) | Fast | Low (use Bedrock) |
| **Text-to-Speech** | Speech-2.6 | Natural voice synthesis | Real-time | HIGH |
| **Voice Cloning** | Speech-2.6 | Clone a voice from audio sample | ~30s setup | VERY HIGH |
| **Text-to-Video** | Hailuo-02 | Generate 1080p video from text | ~60-120s | VERY HIGH |
| **Image-to-Video** | Hailuo-02 | Animate a still image | ~60-120s | HIGH |
| **Text-to-Image** | Image API | Generate images from text | ~5-10s | Medium |
| **Music** | Music-1.5 | Generate music from text | ~10-30s | Medium |

**Key differentiator:** One API key for text + voice + video + image + music. Nobody else offers this.

**Quick start (TTS):**
```python
import requests

response = requests.post(
    "https://api.minimax.chat/v1/t2a_v2",
    headers={"Authorization": f"Bearer {API_KEY}", "Content-Type": "application/json"},
    json={
        "model": "speech-02-hd",
        "text": "Good morning! Here's your weekly briefing.",
        "voice_setting": {"voice_id": "English_Male_Calm"}
    }
)
audio_data = response.json()["data"]["audio"]  # base64 encoded
```

**Quick start (Video Generation):**
```python
# Step 1: Submit video generation task
response = requests.post(
    "https://api.minimax.chat/v1/video_generation",
    headers={"Authorization": f"Bearer {API_KEY}"},
    json={
        "model": "T2V-01",
        "prompt": "A knowledge graph visualization growing and connecting nodes"
    }
)
task_id = response.json()["task_id"]

# Step 2: Poll for completion (takes 60-120s)
# Step 3: Download video URL from result
```

**MCP Server (for Strands agents):**
```bash
# Install MiniMax MCP server
pip install minimax-mcp
# Your Strands agent can now call TTS, video gen, etc. as tools
```

**Best hackathon uses:**
- Voice briefings / narration (TTS) — most practical, instant wow
- Video summaries / explainers (video gen) — biggest wow, but slow generation
- Voice cloning — clone YOUR voice for personalized output

---

### TestSprite — Autonomous AI Testing Agent

| | |
|---|---|
| **What** | AI that reads your code + requirements, generates tests, runs them, self-heals flaky tests |
| **Think of it as** | A QA engineer that never sleeps |
| **Integration** | MCP server (`@testsprite/testsprite-mcp`) |
| **Works with** | Cursor, VS Code, Claude Code, any MCP client |
| **Docs** | https://docs.testsprite.com/ |
| **Prize** | Part of $12K cash pool |

**The loop:**
```
Your code + PRD
      ↓
TestSprite reads codebase
      ↓
Generates test plan
      ↓
Writes test code (UI, API, E2E)
      ↓
Executes in cloud sandbox (parallel)
      ↓
Returns: pass/fail + bug vs flaky classification
      ↓
Auto-heals fragile tests
      ↓
Reports back to your coding agent
```

**Key stat:** Boosted AI-generated code pass rates from **42% → 93%** after one iteration.

**Integration via MCP:**
```json
// In your MCP config
{
  "mcpServers": {
    "testsprite": {
      "command": "npx",
      "args": ["@testsprite/testsprite-mcp"]
    }
  }
}
```

**With Strands:**
```python
from strands.tools.mcp import MCPClient
from mcp import stdio_client, StdioServerParameters

testsprite = MCPClient(
    lambda: stdio_client(StdioServerParameters(
        command="npx", args=["@testsprite/testsprite-mcp"]
    ))
)
with testsprite:
    agent = Agent(tools=testsprite.list_tools_sync())
    agent("Test my API endpoints and fix any failures")
```

**Best hackathon uses:**
- Auto-test your project during development (genuinely useful, not just for show)
- Build a "self-healing code" demo where agent writes → TestSprite tests → agent fixes
- Show test pass rate climbing on Datadog dashboard

---

### CopilotKit — In-App AI Copilot Framework

| | |
|---|---|
| **What** | Open-source React SDK for embedding AI agents into your app's UI |
| **Think of it as** | Drop-in AI sidebar that can READ and ACT on your app state |
| **Install** | `npm install @copilotkit/react-core @copilotkit/react-ui` |
| **GitHub** | https://github.com/CopilotKit/CopilotKit |
| **Docs** | https://docs.copilotkit.ai/ |
| **Prize** | Part of $12K cash pool |

**What makes it different from a chat widget:**
| Regular chat UI | CopilotKit |
|----------------|------------|
| Sends messages back and forth | AI reads your app's live state |
| Returns text only | AI can call functions in your app |
| Isolated from your app | AI renders real React components |
| No human-in-the-loop | Built-in confirmation flows |

**Key APIs:**

```tsx
// 1. Wrap your app
<CopilotKit runtimeUrl="/api/copilotkit">
  <YourApp />
</CopilotKit>

// 2. Give AI context (it can now "see" this data)
useCopilotReadable("user's relationship graph", graphData);

// 3. Let AI take actions in your app
useCopilotAction({
  name: "addPerson",
  description: "Add a person to the knowledge graph",
  parameters: [
    { name: "name", type: "string" },
    { name: "relationship", type: "string" }
  ],
  handler: ({ name, relationship }) => addNodeToGraph(name, relationship)
});

// 4. Drop in the chat UI
<CopilotSidebar />  // or <CopilotPopup /> or <CopilotChat />
```

**Setup time:** ~30 min to working demo with chat sidebar that reads/writes your app.

**Best hackathon uses:**
- Instant AI-powered UI for any web app
- The agent can manipulate the UI directly (add nodes to a graph visualization, update a dashboard, etc.)
- Human-in-the-loop: agent proposes action, user confirms
- If your project has a React frontend, this saves hours of UI work

**Skip if:** Your project is pure backend, CLI-only, or not using React/Next.js.

---

## Your Assets

| Asset | Status |
|-------|--------|
| AWS Account | ✅ Ready |
| Datadog API Key + Username | ✅ Ready |
| MiniMax Credits | Apply: https://forms.gle/Fazk8r87QmudNLNd6 |
| Neo4j AuraDB Free | Sign up: https://neo4j.com/cloud/aura-free/ |
| TestSprite | Free via MCP server |
| CopilotKit | Open source, free |
| Kiro IDE | Free download: https://kiro.dev/ |

---

## Supporting Infrastructure (bring your own)

### Databases

| Tool | When to use | Install |
|------|------------|---------|
| **SQLite** | Simple structured data, local-first | Built into Python |
| **PostgreSQL** | Need proper relational DB | `brew install postgresql` |
| **Redis** | Caching, session store, pub/sub | `brew install redis` |
| **Pinecone / Chroma** | Vector search for RAG | `pip install chromadb` |

### Web Frameworks

| Tool | When to use | Install |
|------|------------|---------|
| **FastAPI** | Python API backend | `pip install fastapi uvicorn` |
| **Next.js** | React frontend + API routes (pairs with CopilotKit) | `npx create-next-app` |
| **Streamlit** | Quick Python UI / dashboard | `pip install streamlit` |
| **Gradio** | Quick ML demo UI | `pip install gradio` |

### Speech / Audio

| Tool | What | Install |
|------|------|---------|
| **Whisper** | Speech-to-text (local) | `pip install openai-whisper` |
| **Deepgram** | Speech-to-text (API, real-time) | `pip install deepgram-sdk` |
| **MiniMax TTS** | Text-to-speech (see above) | API calls |

### Deployment

| Tool | When to use |
|------|------------|
| **AWS Lambda** | Serverless functions |
| **AWS Fargate** | Containerized services |
| **Vercel** | Next.js frontend (free tier) |
| **AgentCore Runtime** | Managed agent hosting |

---

## Architecture Building Blocks — Mix & Match

### Pattern: Agent with Tools
```
User Input → Strands Agent (Bedrock) → Tools → Response
                                         ↑
                              Neo4j / APIs / MiniMax / etc.
```

### Pattern: Agent + Observability
```
User Input → Strands Agent → Response
                  ↓
            ddtrace auto-instrumentation
                  ↓
            Datadog LLM Observability
                  ↓
            Dashboard + Alerts
```

### Pattern: Agent + Knowledge Graph
```
Input → LLM extracts entities + relationships → Neo4j
                                                  ↑
Query → Strands Agent → Cypher query → Neo4j → Context → LLM → Response
```

### Pattern: Agent + Voice I/O
```
Voice In → Whisper/Deepgram (STT) → Strands Agent → MiniMax TTS → Voice Out
```

### Pattern: Agent + React UI
```
React App (CopilotKit)
    ↕ useCopilotReadable / useCopilotAction
CopilotRuntime → Strands Agent (Bedrock) → Tools
```

### Pattern: Multi-Agent Pipeline
```
User → Orchestrator Agent
           ↓
    ┌──────┼──────┐
    ↓      ↓      ↓
 Agent A  Agent B  Agent C
 (research)(build) (test)
    ↓      ↓      ↓
    └──────┼──────┘
           ↓
      Final Response
```

### Pattern: Self-Testing Agent
```
Strands Agent writes code
        ↓
TestSprite MCP generates + runs tests
        ↓
Results back to agent
        ↓
Agent fixes failures → re-test loop
```

---

## Quick Decision Matrix

**"Which partner tools should I use?"**

| If your project involves... | Use | Prize tracks |
|----|------|------|
| Relationships, connections, paths, dependencies | **Neo4j** | Neo4j Award |
| Voice output, narration, briefings | **MiniMax TTS** | MiniMax cash |
| Video generation, visual summaries | **MiniMax Video** | MiniMax cash |
| Web UI with AI interaction | **CopilotKit** | CopilotKit cash |
| Auto-testing, code quality, self-healing | **TestSprite** | TestSprite cash |
| Faster development, spec-driven | **Kiro** (as your IDE) | — |
| Persistent agent memory | **AgentCore Memory** | — |
| Turning existing APIs into agent tools | **AgentCore Gateway** | — |
