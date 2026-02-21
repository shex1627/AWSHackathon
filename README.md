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
Frontend (Next.js + React)  →  Backend (FastAPI)  →  Neo4j (Knowledge Graph)
                                    ↓
                              5 AI Agents (Bedrock Claude)
                              - Discovery: finds concepts + resources
                              - Generation: creates lessons
                              - Quiz: generates assessments
                              - Audio: text-to-speech (MiniMax)
                              - Recommendation: what to learn next
```

## Tech Stack

- **Frontend**: Next.js 16, React 19, Zustand, react-force-graph-2d, Tailwind CSS
- **Backend**: FastAPI, Pydantic, boto3 (AWS Bedrock)
- **Database**: Neo4j Aura (graph DB)
- **AI**: Claude Sonnet via AWS Bedrock
- **TTS**: MiniMax API
- **Observability**: Datadog LLM Observability

## Quick Start

```bash
# Backend
cd backend
pip install -r requirements.txt
uvicorn main:app --reload --port 8000

# Frontend
cd frontend
npm install
npm run dev
```

The app runs fully with mock data — no credentials needed for local dev.

## Team

Built at the SF Hackathon 2026.
