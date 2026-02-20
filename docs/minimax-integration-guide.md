# Hackathon Guide: MiniMax AI Integration

Quick-start guide for integrating MiniMax's multimodal AI platform into your hackathon project.

---

## Table of Contents

1. [What is MiniMax?](#what-is-minimax)
2. [Setup & API Keys](#setup--api-keys)
3. [Installation](#installation)
4. [Chat Completion (LLM)](#chat-completion-llm)
5. [Text-to-Speech](#text-to-speech)
6. [Video Generation](#video-generation)
7. [Image Generation](#image-generation)
8. [Music Generation](#music-generation)
9. [Pricing Quick Reference](#pricing-quick-reference)
10. [Hackathon Tips](#hackathon-tips)

---

## What is MiniMax?

MiniMax is a full-stack multimodal AI platform offering **five content types from a single API key**:

| Product | Model(s) | Capability |
|---------|----------|------------|
| **LLM / Chat** | MiniMax-M2.5, M2 | Text generation, code, reasoning, function calling |
| **Text-to-Speech** | speech-02-hd/turbo | Ultra-realistic voice, 40+ languages, 7 emotions, voice cloning |
| **Video Generation** | MiniMax-Hailuo-2.3 | Text-to-video, image-to-video, 1080p, camera control |
| **Image Generation** | image-01 | Text-to-image, subject reference (character preservation) |
| **Music Generation** | Music-2.5 | Lyrics-driven music, genre/mood control, full songs |

**Why MiniMax for a hackathon:** One API key gives you text, speech, video, image, AND music — no juggling multiple providers. Plus it's OpenAI SDK-compatible, so near-zero learning curve.

---

## Setup & API Keys

### Step 1: Create an Account

1. Go to [https://platform.minimax.io/login](https://platform.minimax.io/login)
2. Register and verify your email
3. Navigate to **Account Management > API Keys**
4. Create a **Pay-as-you-go key** (supports ALL modalities)
5. Copy the key immediately — it's shown only once

> New accounts receive free credits for testing.

### Step 2: Environment Variables

```bash
# For OpenAI-compatible SDK usage (recommended)
export OPENAI_BASE_URL=https://api.minimax.io/v1
export OPENAI_API_KEY=your_minimax_api_key_here

# For direct REST API / TTS / Video / Music
export MINIMAX_API_KEY=your_minimax_api_key_here
export MINIMAX_GROUP_ID=your_group_id_here
```

Or create a `.env` file:

```
MINIMAX_API_KEY=sk-xxxxxxxxxxxxxxxxxxxx
MINIMAX_GROUP_ID=your_project_group_id
OPENAI_BASE_URL=https://api.minimax.io/v1
OPENAI_API_KEY=sk-xxxxxxxxxxxxxxxxxxxx
```

> **Important:** Global API keys use `api.minimax.io`. China keys use `api.minimaxi.com`. Don't mix them.

---

## Installation

### Python

```bash
# OpenAI SDK (recommended — MiniMax is OpenAI-compatible)
pip install openai

# Or official MiniMax SDK
pip install minimax

# For direct REST calls
pip install requests python-dotenv
```

### JavaScript / Node.js

```bash
# OpenAI SDK (recommended)
npm install openai

# Or official MiniMax SDK
npm install minimax

# For direct REST calls
npm install axios dotenv
```

---

## Chat Completion (LLM)

### Using OpenAI SDK (Recommended)

```python
from openai import OpenAI

client = OpenAI(
    base_url="https://api.minimax.io/v1",
    api_key="your_minimax_api_key"
)

response = client.chat.completions.create(
    model="MiniMax-M2.5",
    messages=[
        {"role": "system", "content": "You are a helpful hackathon assistant."},
        {"role": "user", "content": "Give me 3 creative project ideas using multimodal AI."}
    ],
    temperature=0.7,
    max_completion_tokens=2048
)

print(response.choices[0].message.content)
```

### Using Direct REST API

```python
import os
import requests

API_KEY = os.getenv("MINIMAX_API_KEY")
url = "https://api.minimax.io/v1/text/chatcompletion_v2"
headers = {
    "Authorization": f"Bearer {API_KEY}",
    "Content-Type": "application/json"
}

payload = {
    "model": "MiniMax-M2.5",
    "messages": [
        {"role": "system", "content": "You are a helpful assistant."},
        {"role": "user", "content": "What are the top 3 Python web frameworks?"}
    ]
}

response = requests.post(url, json=payload, headers=headers)
data = response.json()
print(data["choices"][0]["message"]["content"])
```

### Streaming

```python
response = client.chat.completions.create(
    model="MiniMax-M2.5",
    messages=[
        {"role": "user", "content": "Write a haiku about coding"}
    ],
    stream=True
)

for chunk in response:
    if chunk.choices[0].delta.content:
        print(chunk.choices[0].delta.content, end="")
```

### Function Calling / Tool Use

```python
response = client.chat.completions.create(
    model="MiniMax-M2.5",
    messages=[
        {"role": "user", "content": "What's the weather in San Francisco?"}
    ],
    tools=[
        {
            "type": "function",
            "function": {
                "name": "get_weather",
                "description": "Get weather for a city",
                "parameters": {
                    "type": "object",
                    "properties": {
                        "city": {"type": "string", "description": "City name"}
                    },
                    "required": ["city"]
                }
            }
        }
    ]
)

# Check if the model wants to call a tool
choice = response.choices[0]
if choice.finish_reason == "tool_calls":
    tool_call = choice.message.tool_calls[0]
    print(f"Function: {tool_call.function.name}")
    print(f"Args: {tool_call.function.arguments}")
```

---

## Text-to-Speech

### Python

```python
import os
import requests

API_KEY = os.getenv("MINIMAX_API_KEY")
GROUP_ID = os.getenv("MINIMAX_GROUP_ID")

url = f"https://api.minimax.io/v1/t2a_v2?GroupId={GROUP_ID}"
headers = {
    "Authorization": f"Bearer {API_KEY}",
    "Content-Type": "application/json"
}

payload = {
    "text": "Welcome to the hackathon! Let's build something amazing.",
    "model": "speech-02-turbo",
    "voice_setting": {
        "voice_id": "English_US_Male",
        "speed": 1.0,
        "pitch": 0,
        "emotion": "happy"
    }
}

response = requests.post(url, json=payload, headers=headers)
audio_hex = response.json()["data"]["audio"]

with open("output.mp3", "wb") as f:
    f.write(bytes.fromhex(audio_hex))

print("Audio saved to output.mp3")
```

### Node.js

```javascript
require('dotenv').config();
const axios = require('axios');
const fs = require('fs');

const API_KEY = process.env.MINIMAX_API_KEY;
const GROUP_ID = process.env.MINIMAX_GROUP_ID;

(async () => {
  const url = `https://api.minimax.io/v1/t2a_v2?GroupId=${GROUP_ID}`;
  const payload = {
    text: "Hello! This is MiniMax AI speaking.",
    model: "speech-02-turbo",
    voice_setting: {
      voice_id: "English_US_Male",
      speed: 1.0,
      pitch: 0,
      emotion: "neutral"
    }
  };

  const response = await axios.post(url, payload, {
    headers: { Authorization: `Bearer ${API_KEY}` }
  });

  const audioBuffer = Buffer.from(response.data.data.audio, "hex");
  fs.writeFileSync("output.mp3", audioBuffer);
  console.log("Audio saved to output.mp3");
})();
```

**Available emotions:** `neutral`, `happy`, `sad`, `angry`, `fearful`, `disgusted`, `surprised`

**Supported formats:** mp3, pcm, flac, wav

**Character limit:** Up to 10,000 characters per request.

---

## Video Generation

Video generation is **asynchronous** — submit a task, then poll for the result.

### Text-to-Video

```python
import os
import time
import requests

API_KEY = os.getenv("MINIMAX_API_KEY")
BASE_URL = "https://api.minimax.io/v1"
headers = {
    "Authorization": f"Bearer {API_KEY}",
    "Content-Type": "application/json"
}

# Step 1: Submit video generation task
payload = {
    "model": "MiniMax-Hailuo-2.3",
    "prompt": "A robot walks through a neon-lit city at night [Tracking shot], rain falling.",
    "duration": 6,
    "resolution": "1080P"
}

response = requests.post(f"{BASE_URL}/video_generation", json=payload, headers=headers)
task_id = response.json()["task_id"]
print(f"Task submitted: {task_id}")

# Step 2: Poll for completion
while True:
    status_resp = requests.get(
        f"{BASE_URL}/query/video_generation?task_id={task_id}",
        headers=headers
    )
    status_data = status_resp.json()
    status = status_data.get("status")
    print(f"Status: {status}")

    if status == "Success":
        video_url = status_data["file_id"]
        print(f"Video ready: {video_url}")
        break
    elif status == "Fail":
        print("Generation failed:", status_data)
        break

    time.sleep(10)
```

### Image-to-Video

```python
payload = {
    "model": "MiniMax-Hailuo-2.3",
    "first_frame_image": "https://example.com/your_image.jpg",
    "prompt": "The character turns and smiles, wind blowing through hair.",
    "duration": 6,
    "resolution": "1080P"
}

response = requests.post(f"{BASE_URL}/video_generation", json=payload, headers=headers)
# ... then poll as above
```

### Camera Control Commands

Use these in brackets within your prompt (combine up to 3):

`[Truck]` `[Pan]` `[Push]` `[Pedestal]` `[Tilt]` `[Zoom]` `[Shake]` `[Tracking shot]` `[Static shot]`

---

## Image Generation

```python
import base64
import os
import requests

API_KEY = os.getenv("MINIMAX_API_KEY")
url = "https://api.minimax.io/v1/image_generation"
headers = {"Authorization": f"Bearer {API_KEY}"}

payload = {
    "model": "image-01",
    "prompt": "A futuristic hackathon venue with holographic displays, photorealistic, 8K",
    "aspect_ratio": "16:9",
    "response_format": "base64"
}

response = requests.post(url, headers=headers, json=payload)
images = response.json()["data"]["image_base64"]

for i, img_b64 in enumerate(images):
    with open(f"generated-{i}.jpeg", "wb") as f:
        f.write(base64.b64decode(img_b64))

print(f"Generated {len(images)} image(s)")
```

### Subject Reference (Consistent Characters)

```python
payload = {
    "model": "image-01",
    "prompt": "A girl stands by the library window, gazing into the distance",
    "aspect_ratio": "16:9",
    "subject_reference": [
        {
            "type": "character",
            "image_file": "https://example.com/reference-face.jpg"
        }
    ],
    "response_format": "base64"
}
```

---

## Music Generation

```python
import os
import requests

API_KEY = os.getenv("MINIMAX_API_KEY")
url = "https://api.minimax.io/v1/music_generation"
headers = {
    "Authorization": f"Bearer {API_KEY}",
    "Content-Type": "application/json"
}

payload = {
    "model": "music-2.5",
    "lyrics": """[Verse]
We're building through the night
Code and coffee, burning bright
[Chorus]
Hackathon dreams come alive
Innovation on overdrive""",
    "prompt": "Upbeat indie rock, energetic, modern, driving drums",
    "output_format": "url",
    "audio_setting": {
        "sample_rate": 44100,
        "bitrate": 256000,
        "format": "mp3"
    }
}

response = requests.post(url, json=payload, headers=headers)
data = response.json()

if data["data"]["status"] == 2:  # 2 = completed
    audio_url = data["data"]["audio"]
    print(f"Music URL (expires in 24h): {audio_url}")
```

**Supported lyric tags:** `[Verse]`, `[Chorus]`, `[Bridge]`, `[Intro]`, `[Interlude]`, `[Build-up]`, `[Hook]`, and more.

---

## Pricing Quick Reference

| Product | Model | Price |
|---------|-------|-------|
| **Text** | M2.5 | $0.30 / 1M input tokens, $1.20 / 1M output tokens |
| **Speech** | Turbo | ~$60 / 1M characters |
| **Speech** | HD | ~$100 / 1M characters |
| **Video** | Hailuo 2.3 (6s, 1080p) | ~$0.33 per video |
| **Image** | image-01 | ~$0.0035 per image |
| **Music** | Music-2.5 | Pay-per-generation |

---

## Hackathon Tips

### API Endpoints Quick Reference

| Feature | Endpoint | Method |
|---------|----------|--------|
| Chat (OpenAI-compat) | `https://api.minimax.io/v1/chat/completions` | POST |
| Chat (native) | `https://api.minimax.io/v1/text/chatcompletion_v2` | POST |
| Text-to-Speech | `https://api.minimax.io/v1/t2a_v2?GroupId={GROUP_ID}` | POST |
| Video Generation | `https://api.minimax.io/v1/video_generation` | POST |
| Video Status | `https://api.minimax.io/v1/query/video_generation?task_id={ID}` | GET |
| Image Generation | `https://api.minimax.io/v1/image_generation` | POST |
| Music Generation | `https://api.minimax.io/v1/music_generation` | POST |

### Project Ideas

- **AI Podcast Generator** — LLM writes the script, TTS generates character voices, Music-2.5 creates intro/outro
- **Storybook Creator** — LLM writes the story, image-01 generates consistent character illustrations, TTS narrates
- **AI Music Video Pipeline** — Music generates a song, image-01 creates key frames, Hailuo turns them into video
- **Interactive AI Character** — M2 for dialogue, speech for voice, image-01 for avatar

### Common Pitfalls

- **"Invalid API key"** — Make sure you're using the global key with `api.minimax.io`, not mixing with China endpoints
- **Video takes time** — Budget 1-3 minutes per video generation, poll every 10 seconds
- **Group ID required for TTS** — Get it from your MiniMax dashboard
- **OpenAI SDK base_url** — Must include `/v1` at the end

### Useful Links

- [MiniMax Platform](https://platform.minimax.io/)
- [MiniMax API Docs](https://platform.minimax.io/docs/guides/models-intro)
- [MiniMax Pricing](https://platform.minimax.io/docs/pricing/overview)
- [MiniMax GitHub](https://github.com/minimax-ai)
- [MiniMax MCP Server (Python)](https://github.com/MiniMax-AI/MiniMax-MCP)
- [MiniMax MCP Server (JS)](https://github.com/MiniMax-AI/MiniMax-MCP-JS)
