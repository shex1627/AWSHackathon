"""Audio generation, library, and streaming endpoints."""

import logging
import time
from pathlib import Path

from fastapi import APIRouter, Depends, HTTPException
from fastapi.responses import FileResponse, JSONResponse

from app.api.dependencies import get_neo4j, get_audio_agent, get_generation_agent
from app.api.metrics import track_agent, record_audio_generation
from app.api.schemas import AudioRequest, AudioResponse, AudioLibraryItem

logger = logging.getLogger(__name__)
router = APIRouter(prefix="/api/audio", tags=["audio"])


@router.post("/generate", response_model=AudioResponse)
async def generate_audio(
    body: AudioRequest,
    db=Depends(get_neo4j),
    agent=Depends(get_audio_agent),
    gen_agent=Depends(get_generation_agent),
):
    """Generate TTS audio for lesson content using MiniMax. Returns cached if exists.

    If content_md is not provided, auto-generates a lesson first.
    """
    # Check if audio already exists on disk
    audio_dir = Path("static/audio")
    audio_path = audio_dir / f"{body.concept_id}.mp3"
    if audio_path.exists():
        logger.info("Audio cache hit (disk) for %s", body.concept_id)
        return AudioResponse(
            audio_url=f"/static/audio/{body.concept_id}.mp3",
            duration_seconds=0,
            concept_id=body.concept_id,
            concept_name=body.concept_id.replace("-", " ").title(),
        )

    # Auto-generate lesson content if not provided
    content_md = body.content_md
    if not content_md:
        content_md = await _generate_lesson_content(body.concept_id, db, gen_agent)

    if agent is None:
        raise HTTPException(status_code=503, detail="Audio agent not available. Check MiniMax credentials.")

    try:
        start = time.perf_counter()
        with track_agent("audio"):
            result = await agent.execute({
                "content_md": content_md,
                "concept_name": body.concept_id.replace("-", " ").title(),
                "concept_id": body.concept_id,
            })
        gen_ms = (time.perf_counter() - start) * 1000
        record_audio_generation(
            concept_id=body.concept_id,
            duration_seconds=result.get("duration_seconds", 0),
            generation_ms=gen_ms,
        )
        if db is not None:
            try:
                db.store_audio(body.concept_id, result["audio_url"], result["duration_seconds"])
            except Exception as exc:
                logger.warning("Failed to persist audio metadata to Neo4j: %s", exc)
        return AudioResponse(
            audio_url=result["audio_url"],
            duration_seconds=result["duration_seconds"],
            concept_id=body.concept_id,
            concept_name=body.concept_id.replace("-", " ").title(),
        )
    except HTTPException:
        raise
    except Exception as exc:
        logger.error("Audio generation failed: %s", exc)
        raise HTTPException(status_code=500, detail=f"Audio agent failed: {exc}")


async def _generate_lesson_content(concept_id: str, db, gen_agent) -> str:
    """Auto-generate lesson content when content_md is not provided."""
    # Check lesson cache first
    from app.api.routes.lessons import _lesson_cache
    lesson_id = f"lesson-{concept_id}"
    if lesson_id in _lesson_cache:
        logger.info("Using cached lesson for audio generation: %s", concept_id)
        return _lesson_cache[lesson_id].content_md

    # Check Neo4j for a stored lesson
    if db is not None:
        try:
            stored = db.get_lesson(concept_id)
            if stored and stored.get("content_md"):
                logger.info("Using Neo4j lesson for audio generation: %s", concept_id)
                return stored["content_md"]
        except Exception as exc:
            logger.warning("Neo4j lesson lookup failed: %s", exc)

    # Generate a new lesson via the generation agent
    if gen_agent is None:
        raise HTTPException(
            status_code=503,
            detail="No lesson content provided and generation agent not available.",
        )

    concept = None
    neighbors = []
    if db is not None:
        concept = db.get_concept(concept_id)
        hood = db.get_concept_neighborhood(concept_id)
        neighbors = hood.get("nodes", []) if hood else []
    if concept is None:
        concept = {
            "id": concept_id,
            "name": concept_id.replace("-", " ").title(),
            "domain": "Unknown",
            "difficulty": 5,
        }

    logger.info("Auto-generating lesson for audio: %s", concept_id)
    with track_agent("generation"):
        result = await gen_agent.execute({
            "concept": concept,
            "neighbors": neighbors,
            "user_mastery": {},
        })

    content_md = result["content_md"]

    # Cache the lesson for future use
    from app.api.schemas import LessonResponse
    lesson = LessonResponse(
        id=lesson_id,
        concept_id=concept_id,
        concept_name=concept["name"],
        domain=concept.get("domain", "Unknown"),
        content_md=content_md,
        format=result.get("format", "article"),
        image_urls=result.get("image_urls", []),
        duration_minutes=7,
        key_concepts=result.get("key_concepts", []),
    )
    _lesson_cache[lesson_id] = lesson

    # Persist to Neo4j
    if db is not None:
        try:
            db.store_lesson(concept_id, lesson.model_dump())
        except Exception as exc:
            logger.warning("Failed to persist auto-generated lesson: %s", exc)

    return content_md


@router.get("/library", response_model=list[AudioLibraryItem])
async def get_audio_library(db=Depends(get_neo4j)):
    """List all generated audio lessons."""
    if db is not None:
        try:
            library = db.get_audio_library("default")
            return [AudioLibraryItem(**item) for item in library]
        except Exception as exc:
            logger.warning("Neo4j audio library query failed: %s", exc)

    return []


@router.get("/{audio_id}/stream")
async def stream_audio(audio_id: str):
    """Stream an audio file."""
    audio_dir = Path("static/audio")
    for candidate in [f"{audio_id}.mp3", f"{audio_id.replace('audio-', '')}.mp3"]:
        path = audio_dir / candidate
        if path.exists():
            return FileResponse(path, media_type="audio/mpeg")

    return JSONResponse(
        content={"message": f"Audio file not yet generated for '{audio_id}'. Use POST /api/audio/generate first."},
        status_code=404,
    )
