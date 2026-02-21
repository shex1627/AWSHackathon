"""Pomodorino — FastAPI backend entry point.

Launch with ddtrace-run for full Datadog instrumentation:
    DD_LLMOBS_ENABLED=1 DD_LLMOBS_ML_APP=pomodorino ddtrace-run uvicorn main:app --reload --port 8000
"""

from __future__ import annotations

import logging
from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles

from app.api.middleware import TimingMiddleware, ErrorHandlingMiddleware
from app.api.routes import interests, concepts, lessons, quizzes, audio, graph

logger = logging.getLogger("pomodorino")

# ── Logging ───────────────────────────────────────────────────────
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s %(name)s %(levelname)s %(message)s",
    datefmt="%H:%M:%S",
)


# ── Lifespan ──────────────────────────────────────────────────────

@asynccontextmanager
async def lifespan(app: FastAPI):
    # ── Startup ──
    logger.info("Pomodorino API starting up...")

    from app.api.dependencies import init_neo4j, close_neo4j
    try:
        init_neo4j()
        from app.api.dependencies import _neo4j_connection
        if _neo4j_connection is not None:
            from app.graph.schema import SchemaManager
            SchemaManager(_neo4j_connection._driver).init_schema()
            logger.info("Neo4j schema initialised")
    except Exception as exc:
        logger.warning("Neo4j startup failed (non-fatal, mock fallbacks active): %s", exc)

    yield

    # ── Shutdown ──
    logger.info("Pomodorino API shutting down...")
    close_neo4j()


# ── App ───────────────────────────────────────────────────────────

app = FastAPI(
    title="Pomodorino API",
    description="Knowledge graph learning platform — your knowledge has a shape.",
    version="0.1.0",
    lifespan=lifespan,
)

# ── Middleware (order matters: first added = outermost) ───────────
app.add_middleware(TimingMiddleware)
app.add_middleware(ErrorHandlingMiddleware)
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# ── Static files (audio) ─────────────────────────────────────────
app.mount("/static", StaticFiles(directory="static"), name="static")

# ── Routers ───────────────────────────────────────────────────────
app.include_router(interests.router)
app.include_router(concepts.router)
app.include_router(lessons.router)
app.include_router(quizzes.router)
app.include_router(audio.router)
app.include_router(graph.router)


@app.get("/api/health")
async def health():
    """Health check endpoint."""
    return {"status": "ok", "service": "pomodorino"}


# ── Datadog ASGI trace middleware (must wrap after all routes/mounts) ──
try:
    from ddtrace.contrib.asgi import TraceMiddleware
    app = TraceMiddleware(app)
    logger.info("Datadog TraceMiddleware wrapping app")
except ImportError:
    pass
