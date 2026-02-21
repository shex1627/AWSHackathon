"""Custom Datadog metrics for Pomodorino.

Metrics are sent via DogStatsD when Datadog is configured.
All functions are no-ops when DD_API_KEY is not set.
"""

from __future__ import annotations

import logging
import time
from contextlib import contextmanager
from functools import lru_cache

logger = logging.getLogger("pomodorino.metrics")


@lru_cache
def _get_statsd():
    """Get a DogStatsD client, or None if Datadog isn't configured."""
    try:
        from app.core.config import get_settings
        settings = get_settings()
        if not settings.dd_api_key:
            logger.info("DD_API_KEY not set — metrics disabled")
            return None

        from datadog import DogStatsd
        statsd = DogStatsd(
            host="localhost",
            port=8125,
            namespace="pomodorino",
        )
        return statsd
    except ImportError:
        logger.info("datadog package not installed — metrics disabled")
        return None
    except Exception as exc:
        logger.warning("Failed to init DogStatsD: %s", exc)
        return None


# ── Request metrics ───────────────────────────────────────────────

def record_request(method: str, path: str, status: int, duration_ms: float) -> None:
    """Record an API request's latency and status."""
    statsd = _get_statsd()
    if not statsd:
        return
    tags = [f"method:{method}", f"path:{path}", f"status:{status}"]
    statsd.histogram("api.request.duration_ms", duration_ms, tags=tags)
    statsd.increment("api.request.count", tags=tags)


# ── Agent metrics ─────────────────────────────────────────────────

@contextmanager
def track_agent(agent_name: str):
    """Context manager to time agent execution and record metrics.

    Usage:
        with track_agent("discovery"):
            result = await agent.execute(input_data)
    """
    statsd = _get_statsd()
    start = time.perf_counter()
    try:
        yield
    except Exception as exc:
        duration_ms = (time.perf_counter() - start) * 1000
        if statsd:
            statsd.histogram(
                "agent.duration_ms", duration_ms,
                tags=[f"agent:{agent_name}", "status:error"],
            )
            statsd.increment(
                "agent.error.count", tags=[f"agent:{agent_name}"],
            )
        raise
    else:
        duration_ms = (time.perf_counter() - start) * 1000
        if statsd:
            statsd.histogram(
                "agent.duration_ms", duration_ms,
                tags=[f"agent:{agent_name}", "status:ok"],
            )
        logger.info("Agent %s completed in %.1fms", agent_name, duration_ms)


# ── Graph metrics ─────────────────────────────────────────────────

def record_graph_growth(nodes_created: int, edges_created: int, duplicates_skipped: int = 0) -> None:
    """Record graph growth after a discovery/merge operation."""
    statsd = _get_statsd()
    if not statsd:
        return
    statsd.gauge("graph.nodes_created", nodes_created)
    statsd.gauge("graph.edges_created", edges_created)
    statsd.gauge("graph.duplicates_skipped", duplicates_skipped)
    statsd.increment("graph.merge.count")


# ── Quiz metrics ──────────────────────────────────────────────────

def record_quiz_result(domain: str, score: float, correct: int, total: int) -> None:
    """Record quiz outcome for accuracy tracking."""
    statsd = _get_statsd()
    if not statsd:
        return
    tags = [f"domain:{domain}"]
    statsd.histogram("quiz.score", score, tags=tags)
    statsd.gauge("quiz.correct", correct, tags=tags)
    statsd.gauge("quiz.total", total, tags=tags)
    statsd.increment("quiz.attempt.count", tags=tags)


# ── Audio metrics ─────────────────────────────────────────────────

def record_audio_generation(concept_id: str, duration_seconds: int, generation_ms: float) -> None:
    """Record audio generation latency and output duration."""
    statsd = _get_statsd()
    if not statsd:
        return
    statsd.histogram("audio.generation_ms", generation_ms)
    statsd.histogram("audio.duration_seconds", duration_seconds)
    statsd.increment("audio.generated.count")
