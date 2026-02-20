# Working Examples

## AWS Bedrock - Claude Sonnet 4.5

### Prerequisites

- Python 3.12+ with `boto3` installed (`pip install boto3`)
- AWS CLI installed (`brew install awscli`)
- AWS credentials configured (`aws configure`)
- Bedrock model access granted in AWS Console

### Configuration

| Setting | Value |
|---------|-------|
| Region | `us-west-2` |
| Model ID | `us.anthropic.claude-sonnet-4-5-20250929-v1:0` |

> **Important:** Use the `us.` prefix (cross-region inference profile). The base model ID `anthropic.claude-sonnet-4-5-20250929-v1:0` does **not** work with on-demand throughput.

### Quick Test

```python
import boto3

client = boto3.client("bedrock-runtime", region_name="us-west-2")
response = client.converse(
    modelId="us.anthropic.claude-sonnet-4-5-20250929-v1:0",
    messages=[{"role": "user", "content": [{"text": "Say hello"}]}],
    inferenceConfig={"maxTokens": 100}
)
print(response["output"]["message"]["content"][0]["text"])
```

### Multi-Turn Conversation

```python
import boto3

client = boto3.client("bedrock-runtime", region_name="us-west-2")
model_id = "us.anthropic.claude-sonnet-4-5-20250929-v1:0"

messages = [
    {"role": "user", "content": [{"text": "What is 2 + 2?"}]}
]

response = client.converse(
    modelId=model_id,
    messages=messages,
    inferenceConfig={"maxTokens": 200}
)

# Get assistant reply and append to conversation
assistant_msg = response["output"]["message"]
messages.append(assistant_msg)

# Continue the conversation
messages.append({"role": "user", "content": [{"text": "Now multiply that by 10"}]})

response = client.converse(
    modelId=model_id,
    messages=messages,
    inferenceConfig={"maxTokens": 200}
)
print(response["output"]["message"]["content"][0]["text"])
```

### With System Prompt

```python
import boto3

client = boto3.client("bedrock-runtime", region_name="us-west-2")

response = client.converse(
    modelId="us.anthropic.claude-sonnet-4-5-20250929-v1:0",
    system=[{"text": "You are a helpful coding assistant. Be concise."}],
    messages=[{"role": "user", "content": [{"text": "Write a Python function to reverse a string"}]}],
    inferenceConfig={"maxTokens": 300}
)
print(response["output"]["message"]["content"][0]["text"])
```

### Troubleshooting

| Error | Cause | Fix |
|-------|-------|-----|
| `ValidationException: model identifier is invalid` | Wrong model ID format | Use `us.anthropic.claude-sonnet-4-5-20250929-v1:0` |
| `ValidationException: on-demand throughput isn't supported` | Missing `us.` prefix | Add `us.` prefix for cross-region inference profile |
| `AccessDeniedException` | Model access not approved | AWS Console → Bedrock → Model access → Request access |
| `Unable to locate credentials` | No AWS credentials | Run `aws configure` with your access key and secret |

---

## Neo4j (AuraDB Free)

### Prerequisites

- Python 3.12+ with `neo4j` driver installed (`pip install neo4j`)
- Neo4j AuraDB Free instance (https://neo4j.com/cloud/aura-free/)

### Configuration

| Setting | Value |
|---------|-------|
| URI | `neo4j+s://af92e217.databases.neo4j.io` |
| Username | `neo4j` |
| Auth | Password stored in `.env` as `NEO4J_PASSWORD` |

### Quick Test

```python
import os
from dotenv import load_dotenv
from neo4j import GraphDatabase

load_dotenv()

URI = os.getenv("NEO4J_URI")
AUTH = (os.getenv("NEO4J_USERNAME"), os.getenv("NEO4J_PASSWORD"))

with GraphDatabase.driver(URI, auth=AUTH) as driver:
    driver.verify_connectivity()
    print("Connected!")

    with driver.session() as session:
        result = session.run("RETURN 'hello' AS msg")
        print(result.single()["msg"])
```

### Create and Query Nodes

```python
import os
from dotenv import load_dotenv
from neo4j import GraphDatabase

load_dotenv()

driver = GraphDatabase.driver(
    os.getenv("NEO4J_URI"),
    auth=(os.getenv("NEO4J_USERNAME"), os.getenv("NEO4J_PASSWORD"))
)

with driver.session() as session:
    # Create a node
    session.run(
        "CREATE (p:Person {name: $name, age: $age})",
        name="Alice", age=30
    )

    # Query nodes
    result = session.run("MATCH (p:Person) RETURN p.name AS name, p.age AS age")
    for record in result:
        print(f"{record['name']}, age {record['age']}")

    # Clean up
    session.run("MATCH (p:Person {name: 'Alice'}) DELETE p")

driver.close()
```

### Troubleshooting

| Error | Cause | Fix |
|-------|-------|-----|
| `ServiceUnavailable` | Wrong URI or instance paused | Check URI; resume instance in AuraDB console |
| `AuthError` | Wrong username/password | Verify credentials in `.env` |
| `ModuleNotFoundError: No module named 'neo4j'` | Driver not installed | `pip install neo4j` |

---

## MiniMax TTS (Text-to-Speech)

### Prerequisites

- Python 3.12+ with `httpx` installed (`pip install httpx`)
- MiniMax API key and Group ID (https://www.minimax.io/)

### Configuration

| Setting | Value |
|---------|-------|
| Endpoint | `https://api.minimax.io/v1/t2a_v2?GroupId={GROUP_ID}` |
| Model | `speech-02-hd` |
| Auth | Bearer token via `MINIMAX_API_KEY` in `.env` |
| Group ID | Stored in `.env` as `MINIMAX_GROUP_ID` |
| Response format | Hex-encoded MP3 in `response.json()["data"]["audio"]` |

> **Important:** The base URL is `api.minimax.io` (NOT `api.minimax.chat`). The Group ID is **required** as a query parameter.

### Quick Test

```python
import os
from dotenv import load_dotenv
import httpx

load_dotenv()

API_KEY = os.getenv("MINIMAX_API_KEY")
GROUP_ID = os.getenv("MINIMAX_GROUP_ID")

response = httpx.post(
    f"https://api.minimax.io/v1/t2a_v2?GroupId={GROUP_ID}",
    headers={
        "Authorization": f"Bearer {API_KEY}",
        "Content-Type": "application/json",
    },
    json={
        "model": "speech-02-hd",
        "text": "Hello, this is a test of the MiniMax text to speech API.",
        "voice_setting": {"voice_id": "male-qn-qingse"},
    },
    timeout=30,
)

data = response.json()
print(f"Status: {data['base_resp']['status_msg']}")

# Decode hex audio and save to MP3
audio_hex = data["data"]["audio"]
audio_bytes = bytes.fromhex(audio_hex)
with open("test_audio.mp3", "wb") as f:
    f.write(audio_bytes)

print(f"Saved test_audio.mp3 ({len(audio_bytes)} bytes)")
```

### Available Voice IDs

| Voice ID | Description |
|----------|-------------|
| `male-qn-qingse` | Male, youthful |
| `female-shaonv` | Female, young |
| `male-qn-jingying` | Male, mature |
| `female-yujie` | Female, mature |

> See MiniMax docs for the full list of voice IDs.

### Response Structure

```json
{
  "data": {
    "audio": "49443304...",  // hex-encoded MP3
    "status": 1,
    "ced": "..."
  },
  "extra_info": {
    "audio_length": 7596,
    "audio_sample_rate": 32000,
    "audio_size": 123422,
    "audio_format": "mp3"
  },
  "base_resp": {
    "status_code": 0,
    "status_msg": "success"
  }
}
```

### Troubleshooting

| Error | Cause | Fix |
|-------|-------|-----|
| `2049: invalid api key` | Wrong endpoint domain | Use `api.minimax.io` not `api.minimax.chat` |
| `2054: voice id not exist` | Invalid voice ID | Use a valid ID like `male-qn-qingse` |
| Missing Group ID | No `GroupId` query param | Append `?GroupId=YOUR_GROUP_ID` to the URL |
