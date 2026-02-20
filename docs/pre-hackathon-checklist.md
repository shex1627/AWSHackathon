# Pre-Hackathon Checklist

Do all of this BEFORE the hackathon starts. Each item takes 5-15 minutes but will save you hours of debugging under pressure.

---

## 1. AWS Bedrock — Model Access

```bash
# Log into AWS Console → Bedrock → Model access → Request access
# Region: us-east-1 (or us-west-2)
# Models needed: Claude Sonnet (claude-sonnet-4-5-20250929)
```

**Test it works:**
```python
import boto3
client = boto3.client("bedrock-runtime", region_name="us-east-1")
response = client.converse(
    modelId="us.anthropic.claude-sonnet-4-5-v2-20250929",
    messages=[{"role": "user", "content": [{"text": "Say hello"}]}],
    inferenceConfig={"maxTokens": 100}
)
print(response["output"]["message"]["content"][0]["text"])
```

If this prints a response, you're good. If you get `AccessDeniedException`, your model access request hasn't been approved yet.

**Also verify:**
- [ ] AWS credentials configured (`aws configure` or env vars `AWS_ACCESS_KEY_ID`, `AWS_SECRET_ACCESS_KEY`)
- [ ] Region is set correctly
- [ ] Your IAM user/role has `bedrock:InvokeModel` permission

---

## 2. Neo4j — Instance Ready

**Option A: AuraDB Free (cloud, recommended for demo)**
```
1. Go to https://neo4j.com/cloud/aura-free/
2. Create a free instance
3. Save the connection URI, username, password
4. Test connection:
```

```python
from neo4j import GraphDatabase
driver = GraphDatabase.driver("neo4j+s://xxxx.databases.neo4j.io", auth=("neo4j", "your-password"))
with driver.session() as session:
    result = session.run("RETURN 'connected' AS status")
    print(result.single()["status"])
driver.close()
```

**Option B: Docker (local, faster for development)**
```bash
docker run -d \
  --name neo4j \
  -p 7474:7474 -p 7687:7687 \
  -e NEO4J_AUTH=neo4j/testpassword \
  neo4j:5
```

Test at http://localhost:7474 (browser UI) and bolt://localhost:7687 (driver).

**Verify:**
- [ ] Can connect from Python (`neo4j` driver)
- [ ] Can create and query a test node
- [ ] Know your connection URI, username, password

---

## 3. MiniMax — API Access + TTS Test

```
1. Sign up at https://www.minimax.io/ (or the partner-provided signup link)
2. Get API key
3. Request free credits via hackathon partner form (if available)
```

**Test TTS:**
```python
import httpx

response = httpx.post(
    "https://api.minimax.chat/v1/t2a_v2",
    headers={"Authorization": f"Bearer {MINIMAX_API_KEY}"},
    json={
        "model": "speech-02-hd",
        "text": "Hello, this is a test of the MiniMax text to speech API.",
        "voice_setting": {"voice_id": "English_Male_1"}
    }
)
# Save the audio response
with open("test_audio.mp3", "wb") as f:
    f.write(response.content)
```

**Verify:**
- [ ] API key works
- [ ] Can generate audio and play it back
- [ ] Know the voice IDs you want to use
- [ ] Understand the response format (binary audio? URL? base64?)

---

## 4. Datadog — LLM Observability

```
1. Have your DD_API_KEY and DD_SITE ready
2. Install: pip install ddtrace
```

**Test auto-instrumentation:**
```python
# Run any Python script with:
# DD_API_KEY=xxx DD_SITE=datadoghq.com ddtrace-run python your_script.py

# Or programmatically:
from ddtrace.llmobs import LLMObs
LLMObs.enable(
    ml_app="pomodorino-test",
    api_key="your-dd-api-key",
    site="datadoghq.com",
    agentless_enabled=True,
)
```

**Verify:**
- [ ] Traces appear in Datadog → LLM Observability section
- [ ] Auto-instrumentation captures Bedrock calls (if used with `ddtrace-run`)
- [ ] Know the dashboard URL for demo

---

## 5. Strands Agents — Install + Verify

```bash
pip install strands-agents strands-agents-tools
```

**Test basic agent:**
```python
from strands import Agent

agent = Agent(
    system_prompt="You are a helpful assistant. Respond briefly.",
    model_id="us.anthropic.claude-sonnet-4-5-v2-20250929"
)
response = agent("What is 2+2?")
print(response)
```

**Verify:**
- [ ] `strands-agents` installs without errors
- [ ] Agent can call Bedrock and get a response
- [ ] `@tool` decorator works for custom tools

---

## 6. YouTube Data API (Optional — for Discovery Agent)

```
1. Google Cloud Console → APIs & Services → Enable YouTube Data API v3
2. Create an API key (no OAuth needed for search)
```

**Test:**
```python
from googleapiclient.discovery import build

youtube = build("youtube", "v3", developerKey="YOUR_API_KEY")
request = youtube.search().list(q="cooking basics", part="snippet", maxResults=3, type="video")
response = request.execute()
for item in response["items"]:
    print(item["snippet"]["title"])
```

**Verify:**
- [ ] API key works
- [ ] Search returns results
- [ ] Know your daily quota (10,000 units, search = 100 units each = ~100 searches/day)

---

## 7. Development Environment

```bash
# Python
python3 --version  # Need 3.11+
python3 -m venv .venv
source .venv/bin/activate

# Node.js
node --version  # Need 18+
npm --version

# Docker (for local Neo4j)
docker --version
```

**Verify:**
- [ ] Python 3.11+ installed
- [ ] Node.js 18+ installed
- [ ] Docker running (if using local Neo4j)
- [ ] Git configured

---

## 8. Project Skeleton (see parallel-workstreams.md for full setup)

Before the hackathon, have the skeleton committed:

```
pomodorino/
├── backend/
│   ├── app/
│   │   ├── __init__.py
│   │   ├── agents/
│   │   ├── graph/
│   │   ├── api/
│   │   └── core/
│   ├── main.py
│   ├── requirements.txt
│   └── .env.example
├── frontend/
│   ├── src/
│   ├── package.json
│   └── next.config.js
└── docs/
```

**Verify:**
- [ ] `pip install -r requirements.txt` succeeds
- [ ] `npm install` succeeds in frontend/
- [ ] `npm run dev` starts Next.js on localhost:3000
- [ ] FastAPI starts with `uvicorn main:app`
- [ ] `.env.example` has all needed variables documented

---

## 9. Pre-Seed Demo Data (optional but recommended)

Create a script that populates Neo4j with a realistic-looking graph:
- 2-3 domains (Cooking, Chemistry)
- 30-40 concept nodes with mastery levels
- Prerequisite and related edges
- 1 bridge (Maillard Reaction)
- A few frontier nodes

This way your demo starts with a beautiful graph, not an empty screen.

---

## Quick Validation Script

Run this the night before the hackathon:

```python
"""
Pre-hackathon validation — run this to confirm everything works.
"""
import asyncio

def check_bedrock():
    import boto3
    client = boto3.client("bedrock-runtime", region_name="us-east-1")
    response = client.converse(
        modelId="us.anthropic.claude-sonnet-4-5-v2-20250929",
        messages=[{"role": "user", "content": [{"text": "Say 'ready'"}]}],
        inferenceConfig={"maxTokens": 10}
    )
    text = response["output"]["message"]["content"][0]["text"]
    print(f"  Bedrock: ✓ ({text.strip()})")

def check_neo4j():
    from neo4j import GraphDatabase
    import os
    driver = GraphDatabase.driver(
        os.getenv("NEO4J_URI"),
        auth=(os.getenv("NEO4J_USER", "neo4j"), os.getenv("NEO4J_PASSWORD"))
    )
    with driver.session() as session:
        session.run("RETURN 1")
    driver.close()
    print("  Neo4j: ✓")

def check_minimax():
    import httpx, os
    # Just check the API key is valid with a minimal request
    response = httpx.post(
        "https://api.minimax.chat/v1/t2a_v2",
        headers={"Authorization": f"Bearer {os.getenv('MINIMAX_API_KEY')}"},
        json={"model": "speech-02-hd", "text": "test", "voice_setting": {"voice_id": "English_Male_1"}}
    )
    assert response.status_code == 200
    print("  MiniMax TTS: ✓")

def check_datadog():
    import os
    assert os.getenv("DD_API_KEY"), "DD_API_KEY not set"
    print(f"  Datadog: ✓ (key present)")

def check_strands():
    from strands import Agent
    print("  Strands: ✓ (import works)")

if __name__ == "__main__":
    from dotenv import load_dotenv
    load_dotenv()

    print("Pre-hackathon checks:")
    for name, fn in [
        ("Bedrock", check_bedrock),
        ("Neo4j", check_neo4j),
        ("MiniMax", check_minimax),
        ("Datadog", check_datadog),
        ("Strands", check_strands),
    ]:
        try:
            fn()
        except Exception as e:
            print(f"  {name}: ✗ ({e})")

    print("\nDone. Fix any ✗ before the hackathon.")
```

---

## Summary Checklist

| Service | What to do | Time |
|---------|-----------|------|
| **Bedrock** | Request model access, test `converse()` | 10 min |
| **Neo4j** | Create AuraDB instance or Docker, test connection | 10 min |
| **MiniMax** | Sign up, get API key, test TTS | 10 min |
| **Datadog** | Have API key, test `ddtrace-run` | 10 min |
| **Strands** | Install, test basic agent | 5 min |
| **YouTube API** | Enable API, get key, test search | 10 min |
| **Dev env** | Python 3.11+, Node 18+, Docker | 5 min |
| **Skeleton** | Project structure, deps installed | 15 min |
| **Demo seed** | Script to populate Neo4j with sample graph | 30 min |

Total: ~1.5 hours. Do it the night before.
