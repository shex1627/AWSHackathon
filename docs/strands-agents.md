# Strands Agents SDK — Research Notes

## Overview

Strands is AWS's **open-source agent framework** (Apache 2.0). It takes a **model-driven approach**: you give the LLM tools + a system prompt, and the model's own reasoning drives the planning and execution. No complex orchestration code needed.

- GitHub: https://github.com/strands-agents/sdk-python
- Docs: https://strandsagents.com/latest/
- Used in production by AWS for **Amazon Q**, **Kiro**, and **AWS Glue**

## Minimal Example

```python
from strands import Agent
from strands_tools import calculator

agent = Agent(tools=[calculator])
agent("What is the square root of 1764")
```

## Core Architecture — The Agent Loop

```
User prompt
    |
    v
+-> Send messages + tool specs to LLM (Bedrock converse_stream)
|       |
|   Model responds with either:
|     - stop_reason="end_turn"  ->  Return final answer
|     - stop_reason="tool_use"  ->  Execute tool(s)
|                                      |
|                                  Tool results appended to conversation
+--------------------------------------+  (recurse)
```

The model keeps looping — calling tools, reading results, reasoning, calling more tools — until it decides it's done. No developer-defined state machine needed.

### Detailed Loop (from source code)

1. Fire `BeforeInvocationEvent` hook
2. Append user messages to conversation
3. Call model via `model.stream(messages, tool_specs, system_prompt)`
4. Process streaming chunks (text, tool_use, reasoning, citations)
5. Inspect `stop_reason`:
   - `"end_turn"` → return final result
   - `"max_tokens"` → raise MaxTokensReachedException
   - `"tool_use"` → execute tools → append results → **recurse**
6. Fire `AfterInvocationEvent` hook
7. Apply ConversationManager (sliding window, summarization)
8. Return `AgentResult(stop_reason, message, metrics, state)`

## Key Concepts

### Agent

Central orchestrator. Constructor parameters:
- `model`: Any Model provider (defaults to BedrockModel with Claude Sonnet)
- `tools`: List of `@tool` functions, `AgentTool` instances, or MCP client tools
- `system_prompt`: String or list of SystemContentBlock
- `conversation_manager`: Controls message history (sliding window, summarizing, or null)
- `session_manager`: Pluggable persistence (file, S3, or custom)
- `hooks`: Event-driven lifecycle callbacks
- `tool_executor`: ConcurrentToolExecutor (default) or SequentialToolExecutor
- `structured_output_model`: Pydantic BaseModel for typed responses
- `state`: AgentState — mutable dict for carrying state across invocations

### Tool System

Three ways to define tools:

**1. `@tool` decorator (most common)**

```python
from strands import tool

@tool
def get_weather(city: str, units: str = "celsius") -> dict:
    """Get current weather for a city.

    Args:
        city: City name to look up
        units: Temperature units (celsius or fahrenheit)
    """
    return {"temperature": 22, "condition": "sunny"}
```

The decorator auto-generates JSON schema from type hints + docstring. No manual schema definition needed.

**2. MCP (Model Context Protocol) tools**

```python
from strands.tools.mcp import MCPClient
from mcp import stdio_client, StdioServerParameters

client = MCPClient(
    lambda: stdio_client(StdioServerParameters(command="uvx", args=["some-mcp-server"]))
)
with client:
    agent = Agent(tools=client.list_tools_sync())
```

**3. Custom AgentTool subclass** — implement `stream()` method.

### Tool Execution Flow

1. Model returns `stop_reason="tool_use"` with `toolUse` content blocks
2. `ConcurrentToolExecutor` runs all requested tools **in parallel** (asyncio)
3. For each tool: validate input via Pydantic, inject special params (ToolContext), run function
4. Tool results assembled into a user message and appended to conversation
5. Recursive call sends updated conversation back to model

### Sessions

`SessionManager` implementations:
- `FileSessionManager`: Local file-based persistence
- `S3SessionManager`: AWS S3-based persistence
- `RepositorySessionManager`: Generic repository pattern

### Hooks (Event System)

Key lifecycle events:
- `AgentInitializedEvent`
- `BeforeInvocationEvent` / `AfterInvocationEvent`
- `BeforeModelCallEvent` / `AfterModelCallEvent`
- `BeforeToolCallEvent` / `AfterToolCallEvent`
- `MessageAddedEvent`

Hooks can cancel tool calls, retry model calls, or modify behavior at any lifecycle point.

## Bedrock Integration

Bedrock is the **default model provider**. If no model is specified, agent uses Claude Sonnet on Bedrock.

```python
from strands.models import BedrockModel

model = BedrockModel(
    model_id="us.anthropic.claude-sonnet-4-20250514-v1:0",
    streaming=True,
    temperature=0.3,
    max_tokens=4096,
    guardrail_id="my-guardrail-id",       # Bedrock Guardrails
    cache_config=CacheConfig(strategy="auto"),  # Prompt caching
)
```

Bedrock-specific features:
- **Guardrails**: Native content filtering with input/output redaction
- **Prompt caching**: Auto-injects cache points for system prompts and tools
- **Context overflow handling**: Auto-trims conversation and retries
- **Throttling retry**: Exponential backoff (6 attempts, 4s initial, 240s max)

## Multi-Agent Patterns

### 1. Graph — Deterministic Pipeline

```python
from strands.multiagent.graph import GraphBuilder

builder = GraphBuilder()
r_node = builder.add_node(researcher, "research")
w_node = builder.add_node(writer, "write")
v_node = builder.add_node(reviewer, "review")

builder.add_edge(r_node, w_node)
builder.add_edge(w_node, v_node)
# Conditional loop-back
builder.add_edge(v_node, w_node,
    condition=lambda state: "needs_revision" in str(state.results.get("review", "")))

builder.set_max_node_executions(10)
graph = builder.build()
result = graph("Write an article about AI agents")
```

Features: parallel node execution, conditional edges, cyclic graphs, nested graphs.

### 2. Swarm — Self-Organizing Team

```python
from strands.multiagent.swarm import Swarm

swarm = Swarm(
    nodes=[researcher, writer, editor],
    entry_point=researcher,
    max_handoffs=20,
    execution_timeout=900.0,
)
result = swarm("Write a blog post about quantum computing")
```

How it works: Strands injects a `handoff_to_agent` tool into every agent. The model decides who to hand off to. SharedContext allows agents to share key-value data.

### 3. A2A (Agent-to-Agent Protocol)

Experimental remote agent-to-agent communication over HTTP.

## Unique Features

1. **Native MCP Support** — first-class integration with MCP servers
2. **Tool Hot Reloading** — `load_tools_from_directory=True` watches `./tools/` for changes
3. **Concurrent Tool Execution** — multiple tools run in parallel by default
4. **Human-in-the-Loop** — tools can raise `InterruptException` to pause and request human input
5. **Structured Output** — pass `structured_output_model=MyPydanticModel` for typed responses
6. **Direct Tool Access** — `agent.tool.calculator(expression="2+2")` bypasses the LLM
7. **Bidirectional Streaming** (experimental) — real-time voice via BidiAgent

## vs LangChain / CrewAI

| | Strands | LangChain/LangGraph | CrewAI |
|---|---|---|---|
| Philosophy | Model-driven | Code-driven graph | Role-based teams |
| Boilerplate | 3-5 lines | Significant | Moderate |
| Agent loop | Automatic recursive | Build state machine | Task delegation |
| AWS integration | Native | Third-party | Third-party |
| Tool definition | Auto from type hints | Explicit schema | Custom wrappers |

## Install

```bash
pip install strands-agents strands-agents-tools
```
