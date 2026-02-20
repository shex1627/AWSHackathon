# Hackathon Guide: Amazon Bedrock + Datadog Observability

Quick-start guide for building a production-ready GenAI agent with observability.

---

## Table of Contents

1. [Prerequisites](#prerequisites)
2. [AWS Setup — Amazon Bedrock](#aws-setup--amazon-bedrock)
3. [Strands Agents (AWS Agent Framework)](#strands-agents)
4. [Datadog Setup — LLM Observability](#datadog-setup--llm-observability)
5. [Datadog MCP Integration](#datadog-mcp-integration)
6. [Putting It All Together](#putting-it-all-together)
7. [Hackathon Tips](#hackathon-tips)

---

## Prerequisites

| Tool | Status |
|------|--------|
| AWS Account | ✅ You have this |
| Datadog API Key + Username | ✅ You have this |
| Python 3.10+ | Install if needed |
| AWS CLI v2 | Install below |
| Boto3 (AWS SDK for Python) | Install below |

### Install core tools

```bash
# AWS CLI
brew install awscli

# Python dependencies
pip install boto3 strands-agents strands-agents-tools ddtrace

# Datadog agent (optional, for infra monitoring)
DD_API_KEY=<your-api-key> DD_SITE="datadoghq.com" bash -c "$(curl -L https://install.datadoghq.com/scripts/install_mac_os.sh)"
```

### Configure AWS CLI

```bash
aws configure
# Enter: AWS Access Key ID, Secret Access Key, Region (us-east-1 or us-west-2), Output format (json)
```

---

## AWS Setup — Amazon Bedrock

### Step 1: Enable Model Access

1. Go to **AWS Console** → **Amazon Bedrock** → **Model access** (left sidebar)
2. Click **Manage model access**
3. Enable the models you want (recommended for hackathon):
   - **Anthropic Claude 3.5 Sonnet / Claude 3 Haiku** — best for agents
   - **Amazon Titan** — embeddings
   - **Meta Llama 3** — alternative LLM
4. Click **Save changes** (approval is usually instant for Claude models)

> **Region matters:** Use `us-east-1` or `us-west-2` — they have the most models available.

### Step 2: Basic Bedrock API Call (Python)

```python
import boto3
import json

# Create Bedrock Runtime client
bedrock = boto3.client("bedrock-runtime", region_name="us-east-1")

# Invoke Claude via Bedrock
response = bedrock.invoke_model(
    modelId="anthropic.claude-3-5-sonnet-20241022-v2:0",
    contentType="application/json",
    accept="application/json",
    body=json.dumps({
        "anthropic_version": "bedrock-2023-05-31",
        "max_tokens": 1024,
        "messages": [
            {"role": "user", "content": "What is Amazon Bedrock?"}
        ]
    })
)

result = json.loads(response["body"].read())
print(result["content"][0]["text"])
```

### Step 3: Bedrock Converse API (Simpler, Recommended)

```python
import boto3

bedrock = boto3.client("bedrock-runtime", region_name="us-east-1")

response = bedrock.converse(
    modelId="anthropic.claude-3-5-sonnet-20241022-v2:0",
    messages=[
        {"role": "user", "content": [{"text": "Explain AI agents in 2 sentences."}]}
    ],
    inferenceConfig={"maxTokens": 512, "temperature": 0.7}
)

print(response["output"]["message"]["content"][0]["text"])
```

### Step 4: Streaming Responses

```python
response = bedrock.converse_stream(
    modelId="anthropic.claude-3-5-sonnet-20241022-v2:0",
    messages=[
        {"role": "user", "content": [{"text": "Write a haiku about coding."}]}
    ],
    inferenceConfig={"maxTokens": 256}
)

for event in response["stream"]:
    if "contentBlockDelta" in event:
        print(event["contentBlockDelta"]["delta"]["text"], end="")
```

### Bedrock Tool Use (Function Calling)

```python
# Define tools
tool_config = {
    "tools": [
        {
            "toolSpec": {
                "name": "get_weather",
                "description": "Get weather for a city",
                "inputSchema": {
                    "json": {
                        "type": "object",
                        "properties": {
                            "city": {"type": "string", "description": "City name"}
                        },
                        "required": ["city"]
                    }
                }
            }
        }
    ]
}

response = bedrock.converse(
    modelId="anthropic.claude-3-5-sonnet-20241022-v2:0",
    messages=[
        {"role": "user", "content": [{"text": "What's the weather in SF?"}]}
    ],
    toolConfig=tool_config,
    inferenceConfig={"maxTokens": 512}
)

# Check if model wants to use a tool
stop_reason = response["stopReason"]
if stop_reason == "tool_use":
    tool_use = response["output"]["message"]["content"][1]  # tool call block
    print(f"Tool: {tool_use['toolUse']['name']}, Input: {tool_use['toolUse']['input']}")
```

---

## Strands Agents

Strands is AWS's open-source agent framework. It simplifies building agents on Bedrock.

### Install

```bash
pip install strands-agents strands-agents-tools
```

### Basic Agent

```python
from strands import Agent
from strands.models.bedrock import BedrockModel

# Create a Bedrock-backed model
model = BedrockModel(
    model_id="anthropic.claude-3-5-sonnet-20241022-v2:0",
    region_name="us-east-1"
)

# Create an agent
agent = Agent(
    model=model,
    system_prompt="You are a helpful assistant for a hackathon project."
)

# Chat with the agent
response = agent("What are the best practices for building AI agents?")
print(response)
```

### Agent with Tools

```python
from strands import Agent, tool
from strands.models.bedrock import BedrockModel

# Define a custom tool
@tool
def search_database(query: str) -> str:
    """Search the project database for relevant information."""
    # Your implementation here
    return f"Results for: {query}"

@tool
def calculate(expression: str) -> str:
    """Evaluate a math expression."""
    return str(eval(expression))  # Use a safe evaluator in production

model = BedrockModel(
    model_id="anthropic.claude-3-5-sonnet-20241022-v2:0",
    region_name="us-east-1"
)

agent = Agent(
    model=model,
    tools=[search_database, calculate],
    system_prompt="You are a data analyst agent. Use tools to help users."
)

response = agent("What is 42 * 17 and search for 'revenue Q4'?")
print(response)
```

### Multi-Agent Orchestration

```python
from strands import Agent
from strands.models.bedrock import BedrockModel

model = BedrockModel(model_id="anthropic.claude-3-5-sonnet-20241022-v2:0", region_name="us-east-1")

# Specialized agents
researcher = Agent(model=model, system_prompt="You research topics and provide facts.")
writer = Agent(model=model, system_prompt="You write clear summaries from research notes.")

# Orchestrate
research_result = researcher("Research the impact of AI agents on software development")
summary = writer(f"Summarize this research:\n{research_result}")
print(summary)
```

---

## Datadog Setup — LLM Observability

### Step 1: Set Environment Variables

```bash
export DD_API_KEY="<your-datadog-api-key>"
export DD_SITE="datadoghq.com"          # or datadoghq.eu, etc.
export DD_LLMOBS_ENABLED=1
export DD_LLMOBS_ML_APP="hackathon-agent"  # Name your app
export DD_LLMOBS_AGENTLESS_ENABLED=1       # No Datadog Agent needed
```

### Step 2: Auto-Instrumentation with ddtrace (Easiest)

`ddtrace` automatically traces Bedrock calls with zero code changes.

```bash
# Run your app with ddtrace
ddtrace-run python your_app.py
```

That's it — all Bedrock API calls are automatically traced and sent to Datadog.

### Step 3: Manual LLM Observability (More Control)

```python
from ddtrace.llmobs import LLMObs

# Initialize LLM Observability
LLMObs.enable(
    ml_app="hackathon-agent",
    api_key="<your-dd-api-key>",
    site="datadoghq.com",
    agentless_enabled=True
)
```

#### Trace an LLM call

```python
from ddtrace.llmobs import LLMObs
from ddtrace.llmobs.decorators import llm, workflow, task, agent

@llm(model_name="claude-3-5-sonnet", model_provider="bedrock")
def call_bedrock(prompt: str) -> str:
    """This function is automatically traced as an LLM span."""
    import boto3, json
    bedrock = boto3.client("bedrock-runtime", region_name="us-east-1")
    response = bedrock.converse(
        modelId="anthropic.claude-3-5-sonnet-20241022-v2:0",
        messages=[{"role": "user", "content": [{"text": prompt}]}],
        inferenceConfig={"maxTokens": 512}
    )
    return response["output"]["message"]["content"][0]["text"]

@agent(name="hackathon-agent")
def my_agent(user_input: str) -> str:
    """Top-level agent span groups all sub-operations."""
    result = call_bedrock(user_input)
    return result

# Run
output = my_agent("Explain quantum computing")
LLMObs.flush()  # Ensure traces are sent
```

#### Trace a multi-step workflow

```python
@workflow(name="research-and-summarize")
def research_workflow(topic: str) -> str:
    research = call_bedrock(f"Research: {topic}")
    summary = call_bedrock(f"Summarize: {research}")
    return summary
```

### Step 4: View in Datadog

1. Go to **Datadog** → **LLM Observability** (under APM or Software Delivery)
2. Find your app name (`hackathon-agent`)
3. You'll see:
   - **Traces** — every LLM call with input/output
   - **Latency** — how long each call takes
   - **Token usage** — input/output tokens per call
   - **Error rates** — failed calls
   - **Cost estimates** — per-model cost tracking

### Step 5: Create a Dashboard

1. Go to **Datadog** → **Dashboards** → **New Dashboard**
2. Add widgets for:
   - LLM request latency (timeseries)
   - Token usage per model (bar chart)
   - Error rate (query value)
   - Top prompts by frequency (top list)
3. Use metrics like:
   - `llmobs.request.duration`
   - `llmobs.tokens.input`
   - `llmobs.tokens.output`
   - `llmobs.request.error`

---

## Datadog MCP Integration

Datadog MCP (Model Context Protocol) lets AI agents query Datadog for observability data.

### Setup

```bash
pip install datadog-api-client
```

### Use Datadog as an Agent Tool

```python
from datadog_api_client import Configuration, ApiClient
from datadog_api_client.v1.api.metrics_api import MetricsApi
import time

# Configure Datadog API client
config = Configuration()
config.api_key["apiKeyAuth"] = "<your-dd-api-key>"
config.api_key["appKeyAuth"] = "<your-dd-app-key>"  # Create in Datadog UI → Organization Settings → App Keys

def query_datadog_metrics(query: str, minutes_back: int = 60) -> dict:
    """Query Datadog metrics — use as an agent tool."""
    now = int(time.time())
    start = now - (minutes_back * 60)

    with ApiClient(config) as api_client:
        api = MetricsApi(api_client)
        result = api.query_metrics(start=start, end=now, query=query)
        return result.to_dict()

# Example: Query your LLM metrics
metrics = query_datadog_metrics("avg:llmobs.request.duration{ml_app:hackathon-agent}")
```

### Wire It Into Your Agent

```python
from strands import Agent, tool
from strands.models.bedrock import BedrockModel

@tool
def check_system_health() -> str:
    """Check system health metrics from Datadog."""
    metrics = query_datadog_metrics("avg:system.cpu.user{*}")
    # Parse and return relevant info
    return f"System metrics: {metrics}"

@tool
def check_llm_performance() -> str:
    """Check LLM performance metrics from Datadog."""
    metrics = query_datadog_metrics("avg:llmobs.request.duration{ml_app:hackathon-agent}")
    return f"LLM performance: {metrics}"

model = BedrockModel(model_id="anthropic.claude-3-5-sonnet-20241022-v2:0", region_name="us-east-1")

agent = Agent(
    model=model,
    tools=[check_system_health, check_llm_performance],
    system_prompt="You are an SRE agent. Monitor system health using Datadog tools."
)
```

---

## Putting It All Together

Here's a complete example: an agent with Bedrock + tools + Datadog observability.

```python
"""
Hackathon Agent — Bedrock + Strands + Datadog
Run with: ddtrace-run python agent.py
"""
import os
from strands import Agent, tool
from strands.models.bedrock import BedrockModel
from ddtrace.llmobs import LLMObs

# --- Config ---
os.environ["DD_LLMOBS_ENABLED"] = "1"
os.environ["DD_LLMOBS_ML_APP"] = "hackathon-agent"
os.environ["DD_LLMOBS_AGENTLESS_ENABLED"] = "1"

# --- Tools ---
@tool
def lookup_info(query: str) -> str:
    """Look up information from our knowledge base."""
    # Replace with real implementation (DB, API, vector store, etc.)
    return f"Found info about: {query}"

@tool
def take_action(action: str, target: str) -> str:
    """Execute an action on a target system."""
    # Replace with real implementation
    return f"Executed {action} on {target}"

# --- Agent ---
model = BedrockModel(
    model_id="anthropic.claude-3-5-sonnet-20241022-v2:0",
    region_name="us-east-1"
)

agent = Agent(
    model=model,
    tools=[lookup_info, take_action],
    system_prompt="""You are a production-ready AI agent for [YOUR USE CASE].
    Use your tools to help users. Be concise and accurate."""
)

# --- Main Loop ---
if __name__ == "__main__":
    print("Agent ready. Type 'quit' to exit.\n")
    while True:
        user_input = input("You: ")
        if user_input.lower() == "quit":
            break
        response = agent(user_input)
        print(f"\nAgent: {response}\n")

    LLMObs.flush()
```

### Run it

```bash
# Set env vars
export AWS_DEFAULT_REGION=us-east-1
export DD_API_KEY="<your-key>"
export DD_SITE="datadoghq.com"

# Run with auto-instrumentation
ddtrace-run python agent.py
```

---

## Hackathon Tips

### Judging Criteria Checklist

- [ ] **Uses AWS Infrastructure** — Bedrock / Strands / AgentCore / Kiro
- [ ] **Datadog Observability** — Dashboards, LLM Observability, or MCP
- [ ] **Production-ready** — Error handling, logging, monitoring
- [ ] **Functional agent** — Actually does something useful end-to-end

### Quick Wins for Observability (Impress Judges)

1. **`ddtrace-run`** — instant auto-instrumentation, zero effort
2. **Custom dashboard** — 10 min to set up, shows you care about prod-readiness
3. **Trace annotations** — tag traces with user ID, session, intent
4. **Error alerting** — set up a Datadog monitor for agent failures

### Useful Bedrock Model IDs

| Model | ID | Best For |
|-------|-----|----------|
| Claude 3.5 Sonnet v2 | `anthropic.claude-3-5-sonnet-20241022-v2:0` | Main agent brain |
| Claude 3 Haiku | `anthropic.claude-3-haiku-20240307-v1:0` | Fast/cheap sub-tasks |
| Titan Embeddings v2 | `amazon.titan-embed-text-v2:0` | Vector search/RAG |
| Llama 3.1 70B | `meta.llama3-1-70b-instruct-v1:0` | Alternative LLM |

### Common Pitfalls

- **Model not enabled** → Go to Bedrock console → Model Access → enable it
- **Wrong region** → Most models only in `us-east-1` and `us-west-2`
- **Throttling** → Use Haiku for high-volume calls, Sonnet for complex reasoning
- **DD traces not showing** → Check `DD_API_KEY` is set, call `LLMObs.flush()` before exit

### Useful Links

- [Amazon Bedrock Docs](https://docs.aws.amazon.com/bedrock/)
- [Strands Agents GitHub](https://github.com/strands-agents/sdk-python)
- [Datadog LLM Observability](https://docs.datadoghq.com/llm_observability/)
- [Bedrock Pricing](https://aws.amazon.com/bedrock/pricing/)
- [ddtrace Bedrock Integration](https://docs.datadoghq.com/tracing/trace_collection/library_config/python/)
