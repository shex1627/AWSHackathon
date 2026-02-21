# Pomodorino

An AI-powered micro-learning platform that turns any topic of interest into a personalized knowledge graph of bite-sized lessons, quizzes, and audio content — designed for learning in fragmented time like commutes and short breaks, instead of mindless scrolling.

## How It Works

1. **Tell it what you're curious about** — e.g. "cooking", "music theory"
2. **AI agents discover concepts** — finding related topics, YouTube resources, and connections
3. **A knowledge graph grows** — showing how ideas link across domains
4. **Bite-sized content is generated** — 5-10 min lessons, quizzes, and audio
5. **Learn on the go** — audio lessons for commutes, quizzes to test retention

## Architecture

```
Streamlit Demo UI  →  Backend (FastAPI)  →  Neo4j (Knowledge Graph)
                            ↓
                      5 AI Agents (Bedrock Claude)
                      - Discovery: finds concepts + resources
                      - Generation: creates lessons
                      - Quiz: generates assessments
                      - Audio: text-to-speech (MiniMax)
                      - Recommendation: what to learn next
```

## Tech Stack

- **Frontend**: Streamlit
- **Backend**: FastAPI, Pydantic, boto3 (AWS Bedrock)
- **Database**: Neo4j Aura (graph DB)
- **AI**: Claude Sonnet via AWS Bedrock
- **TTS**: MiniMax API
- **Observability**: Datadog LLM Observability

## Quick Start

```bash
cd backend
pip install -r requirements.txt

# Set up credentials in .env
cp .env.example .env  # then fill in your keys

# API server
uvicorn main:app --reload --port 8000

# Demo UI
streamlit run streamlit_demo.py
```

Requires AWS Bedrock, Neo4j Aura, and MiniMax API credentials to run.

## Team

Built at the SF Hackathon 2026.
