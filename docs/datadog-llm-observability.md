# Datadog LLM Observability — Research Notes

## Overview

Datadog's LLM Observability is their equivalent to Langfuse — a UI and tracing platform for monitoring LLM-powered applications. It provides trace visualization, token/cost tracking, latency monitoring, and evaluation capabilities.

- Docs: https://docs.datadoghq.com/llm_observability/
- ddtrace Bedrock integration: https://docs.datadoghq.com/tracing/trace_collection/library_config/python/

## Setup

### Environment Variables

```bash
export DD_API_KEY="<your-datadog-api-key>"
export DD_SITE="datadoghq.com"          # or datadoghq.eu
export DD_LLMOBS_ENABLED=1
export DD_LLMOBS_ML_APP="hackathon-agent"  # Name your app
export DD_LLMOBS_AGENTLESS_ENABLED=1       # No Datadog Agent needed
```

### Install

```bash
pip install ddtrace
```

## Method 1: Auto-Instrumentation (Easiest)

Zero code changes — `ddtrace` automatically traces all Bedrock calls:

```bash
ddtrace-run python your_app.py
```

All Bedrock API calls are automatically captured and sent to Datadog. This is the fastest path for the hackathon.

## Method 2: Manual LLM Observability (More Control)

### Initialize

```python
from ddtrace.llmobs import LLMObs

LLMObs.enable(
    ml_app="hackathon-agent",
    api_key="<your-dd-api-key>",
    site="datadoghq.com",
    agentless_enabled=True
)
```

### Decorators

```python
from ddtrace.llmobs.decorators import llm, workflow, task, agent

@llm(model_name="claude-3-5-sonnet", model_provider="bedrock")
def call_bedrock(prompt: str) -> str:
    """Automatically traced as an LLM span."""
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

@workflow(name="research-and-summarize")
def research_workflow(topic: str) -> str:
    """Groups multiple steps into a workflow span."""
    research = call_bedrock(f"Research: {topic}")
    summary = call_bedrock(f"Summarize: {research}")
    return summary
```

### Annotations (Evaluations)

```python
from ddtrace.llmobs import LLMObs

# Annotate a span with evaluation scores
LLMObs.annotate(
    span=current_span,
    input_data="user question",
    output_data="agent response",
    tags={"user_id": "123", "session": "abc"},
    metrics={"quality_score": 0.95}
)
```

### Flush Before Exit

```python
LLMObs.flush()  # Ensure all traces are sent before process exits
```

## Datadog UI — Where to Find Things

1. Log into https://app.datadoghq.com
2. Left sidebar -> **LLM Observability** (under APM section)
3. Views available:
   - **Traces** — list of all agent invocations with latency, status, token count
   - **Trace detail** — click to see nested span tree: `agent -> workflow -> llm call -> tool call` with full I/O
   - **Clusters** — groups similar prompts together
   - **Evaluations** — quality scores on traces

## Comparison with Langfuse

| Feature | Langfuse | Datadog LLM Observability |
|---------|----------|--------------------------|
| Trace waterfall UI | Yes | Yes |
| Input/output logging | Yes | Yes |
| Token usage & cost tracking | Yes | Yes |
| Latency breakdown | Yes | Yes |
| Agent/chain/tool span nesting | Yes | Yes |
| Evaluations & scoring | Yes | Yes (via LLMObs.annotate) |
| Prompt management | Yes | No |
| Dashboards & alerting | Basic | Much stronger |
| Infra + APM + LLM in one place | No | Yes (main advantage) |
| Self-hostable | Yes | No (SaaS only) |

Datadog is stronger on **production monitoring** (alerts, dashboards, infra correlation).
Langfuse is stronger on **development** (prompt iteration, dataset management).

## Creating a Dashboard

1. **Datadog** -> **Dashboards** -> **New Dashboard**
2. Add widgets:
   - LLM request latency (timeseries)
   - Token usage per model (bar chart)
   - Error rate (query value)
   - Top prompts by frequency (top list)
3. Useful metrics:
   - `llmobs.request.duration`
   - `llmobs.tokens.input`
   - `llmobs.tokens.output`
   - `llmobs.request.error`

## Datadog MCP — Agent Queries Datadog

Let your agent query Datadog for observability data:

```python
from datadog_api_client import Configuration, ApiClient
from datadog_api_client.v1.api.metrics_api import MetricsApi
import time

config = Configuration()
config.api_key["apiKeyAuth"] = "<your-dd-api-key>"
config.api_key["appKeyAuth"] = "<your-dd-app-key>"

def query_datadog_metrics(query: str, minutes_back: int = 60) -> dict:
    """Query Datadog metrics — use as an agent tool."""
    now = int(time.time())
    start = now - (minutes_back * 60)
    with ApiClient(config) as api_client:
        api = MetricsApi(api_client)
        result = api.query_metrics(start=start, end=now, query=query)
        return result.to_dict()
```

## Quick Wins for Hackathon (Impress Judges)

1. **`ddtrace-run`** — instant auto-instrumentation, zero effort
2. **Custom dashboard** — 10 min to set up, shows production-readiness
3. **Trace annotations** — tag traces with user ID, session, intent
4. **Error alerting** — set up a Datadog monitor for agent failures

## Troubleshooting

- **Traces not showing** — check `DD_API_KEY` is set, call `LLMObs.flush()`
- **Wrong site** — ensure `DD_SITE` matches your Datadog account region
- **Agentless mode** — set `DD_LLMOBS_AGENTLESS_ENABLED=1` if not running Datadog Agent
