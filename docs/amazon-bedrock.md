# Amazon Bedrock — Research Notes

## Overview

Amazon Bedrock is a fully managed service for accessing foundation models (FMs) via API. It provides a unified API to call models from Anthropic (Claude), Meta (Llama), Amazon (Titan), Mistral, and others.

- Docs: https://docs.aws.amazon.com/bedrock/
- Pricing: https://aws.amazon.com/bedrock/pricing/

## Setup

### Enable Model Access

1. AWS Console -> Amazon Bedrock -> Model access (left sidebar)
2. Click **Manage model access**
3. Enable desired models:
   - **Claude 3.5 Sonnet v2** — best for agents
   - **Claude 3 Haiku** — fast/cheap sub-tasks
   - **Amazon Titan Embeddings v2** — vector search/RAG
   - **Meta Llama 3.1 70B** — alternative LLM
4. Save changes (usually instant for Claude)

**Region matters:** Use `us-east-1` or `us-west-2` for most model availability.

### Configure AWS CLI

```bash
aws configure
# AWS Access Key ID, Secret Access Key, Region (us-east-1), Output (json)
```

### Install

```bash
pip install boto3
```

## API Options

### Option 1: invoke_model (Low-level)

```python
import boto3, json

bedrock = boto3.client("bedrock-runtime", region_name="us-east-1")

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

### Option 2: converse API (Recommended — Simpler)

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

### Option 3: Streaming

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

## Tool Use (Function Calling)

```python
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
if response["stopReason"] == "tool_use":
    tool_use = response["output"]["message"]["content"][1]
    print(f"Tool: {tool_use['toolUse']['name']}, Input: {tool_use['toolUse']['input']}")
```

## Model ID Reference

| Model | ID | Best For |
|-------|-----|----------|
| Claude 3.5 Sonnet v2 | `anthropic.claude-3-5-sonnet-20241022-v2:0` | Main agent brain |
| Claude 3 Haiku | `anthropic.claude-3-haiku-20240307-v1:0` | Fast/cheap sub-tasks |
| Titan Embeddings v2 | `amazon.titan-embed-text-v2:0` | Vector search/RAG |
| Llama 3.1 70B | `meta.llama3-1-70b-instruct-v1:0` | Alternative LLM |

## Common Pitfalls

- **Model not enabled** — Go to Bedrock console -> Model Access -> enable it
- **Wrong region** — Most models only in `us-east-1` and `us-west-2`
- **Throttling** — Use Haiku for high-volume calls, Sonnet for complex reasoning
- **Body format** — `invoke_model` needs model-specific JSON; `converse` is unified
