# Amazon Bedrock AgentCore — Research Notes

## Overview

Amazon Bedrock AgentCore is a **managed, serverless infrastructure platform** for deploying, scaling, and operating AI agents in production. GA since October 2025.

It solves the gap between "agent works on my laptop" and "agent runs reliably in production at enterprise scale."

- Docs: https://docs.aws.amazon.com/bedrock-agentcore/latest/devguide/what-is-bedrock-agentcore.html
- Product page: https://aws.amazon.com/bedrock/agentcore/

## Key Point: AgentCore is NOT an Agent Framework

AgentCore is **infrastructure**, not a framework. It doesn't define agent logic — it runs agents built with ANY framework:
- Strands Agents
- LangGraph
- CrewAI
- LlamaIndex
- OpenAI Agents SDK
- Google ADK

And any model provider (Bedrock, OpenAI, Anthropic, Gemini, Llama, Mistral).

## The Analogy

```
Strands Agents  =  Flask / Django     (the code you write)
AgentCore       =  Lambda / Fargate   (where it runs)
```

## 9 Modular Services

Each can be used independently or composed together:

| Service | What It Does |
|---|---|
| **Runtime** | Serverless execution with Firecracker microVM isolation per session. Fast cold starts, bidirectional streaming, async support. |
| **Memory** | Short-term (conversation) + long-term (cross-session) + episodic memory with semantic retrieval. Shared memory between agents. |
| **Gateway** | Converts existing APIs, Lambda functions, and services into MCP-compatible tools. Pre-built connectors for Salesforce, Zoom, JIRA, Slack. |
| **Identity** | Agent-level auth. Integrates with Cognito, Okta, Microsoft Entra ID, Auth0. |
| **Code Interpreter** | Sandboxed Python/JS/TS execution by agents. |
| **Browser** | Cloud browser runtime for web interaction. Integrates with Playwright and BrowserUse. |
| **Observability** | Unified tracing/debugging/monitoring via OpenTelemetry. Integrates with CloudWatch. |
| **Evaluations** (preview) | Automated agent assessment — task execution, edge cases, output reliability. |
| **Policy** (preview) | Deterministic guardrails using natural language or Cedar policy rules. Intercepts tool calls before execution. |

## Architecture

```
Agent Framework (Strands / LangGraph / CrewAI / etc.)
        |
        v
  AgentCore Runtime  (serverless Firecracker microVM per session)
        |
   +---------+---------+---------+
   |         |         |         |
   v         v         v         v
 Memory   Identity   Policy   Gateway --> External APIs / MCP Servers
                                  |
                              +---+---+
                              |       |
                              v       v
                        Code Interp  Browser
                              |
                              v
                    Observability + Evaluations
```

## Strands + AgentCore Together

They're designed to be **complementary**:

### Development Phase (Strands only)
```python
from strands import Agent
from strands.models import BedrockModel

agent = Agent(
    model=BedrockModel(model_id="anthropic.claude-sonnet-4-20250514"),
    system_prompt="You are a helpful assistant...",
    tools=[my_tool_1, my_tool_2]
)
# Run locally
response = agent("Help me analyze this data")
```

### Production Phase (Strands + AgentCore)

1. **Package** Strands agent into a container
2. **Deploy to AgentCore Runtime** — serverless scaling, session isolation
3. **Connect AgentCore Memory** — persistent cross-session memory:
   ```python
   from strands_community.session_managers.agentcore_memory import AgentCoreMemorySessionManager

   memory_config = AgentCoreMemoryConfig(
       memory_id="my-memory-store",
       session_id=session_id,
       actor_id=user_id
   )
   session_manager = AgentCoreMemorySessionManager(config=memory_config)
   agent = Agent(session_manager=session_manager, ...)
   ```
4. **Use AgentCore Gateway** — expose APIs as MCP tools
5. **Enable Identity** — authenticate users via existing IdP
6. **Set up Policy** — guardrails on tool calls
7. **Enable Observability** — tracing in CloudWatch
8. **Run Evaluations** — automated quality assessment

AWS provides `bedrock-agentcore-starter-toolkit` CLI for streamlined deployment.

## Strands vs AgentCore — Side-by-Side

| Dimension | Strands Agents SDK | Bedrock AgentCore |
|---|---|---|
| **What it is** | Open-source agent framework | Managed infrastructure platform |
| **Layer** | Application (defines agent logic) | Infrastructure (runs agents) |
| **Open source?** | Yes (Apache 2.0) | No (managed service) |
| **Framework lock-in** | You use Strands | Framework-agnostic |
| **Deployment** | Anywhere (laptop, Lambda, AgentCore) | AWS (serverless microVMs) |
| **Memory** | Basic session management | Full managed memory (STM, LTM, episodic, semantic) |
| **Security** | You implement it | Built-in (Firecracker, Identity, Policy) |
| **Observability** | OpenTelemetry hooks; bring your own backend | Managed service + CloudWatch |
| **Multi-agent** | Native primitives (handoffs, swarms, graphs, A2A) | Runtime supports it; no orchestration primitives |
| **Cost** | Free | Pay-per-use |

### What AgentCore provides that Strands doesn't:
- Managed serverless runtime with microVM isolation
- Enterprise identity management (Cognito, Okta, Entra ID)
- Managed persistent memory (long-term, episodic, semantic)
- API-to-MCP Gateway (turn any API into MCP tool, no code)
- Policy enforcement (Cedar-based guardrails)
- Managed browser and code interpreter sandboxes
- Agent evaluations service
- Auto-scaling to thousands of concurrent sessions

### What Strands provides that AgentCore doesn't:
- Agent logic and orchestration (the reasoning loop)
- Multi-agent primitives (handoffs, swarms, graphs, A2A)
- Local development (run on laptop with Ollama)
- Open source (inspect, modify, contribute)
- Provider flexibility (switch models with zero code changes)
- 20+ pre-built tools

## For the Hackathon

**Recommended approach:**
- Build with **Strands** (fast to prototype, model-driven, minimal boilerplate)
- Run locally during development
- Optionally deploy to **AgentCore** if you want managed memory, identity, or the gateway features
- If you don't use AgentCore, that's fine — Strands works standalone

AgentCore is most valuable when you need:
- Persistent memory across sessions
- Enterprise auth integration
- The API Gateway (turning existing APIs into MCP tools)
- Production scaling

For a hackathon demo, Strands locally + Datadog observability is likely sufficient.
