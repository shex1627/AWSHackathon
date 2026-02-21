"""Lesson generation and retrieval endpoints."""

import logging

from fastapi import APIRouter, Depends, HTTPException

from app.api.dependencies import get_neo4j, get_generation_agent
from app.api.metrics import track_agent
from app.api.schemas import LessonRequest, LessonResponse

logger = logging.getLogger(__name__)
router = APIRouter(prefix="/api/lessons", tags=["lessons"])

# In-memory lesson cache — keyed by lesson_id, survives until server restart
_lesson_cache: dict[str, LessonResponse] = {}


@router.post("/generate", response_model=LessonResponse)
async def generate_lesson(
    body: LessonRequest,
    db=Depends(get_neo4j),
    agent=Depends(get_generation_agent),
):
    """Generate a lesson for a concept. Returns cached/stored version if available."""
    lesson_id = f"lesson-{body.concept_id}"

    # 1. Check in-memory cache
    if lesson_id in _lesson_cache:
        logger.info("Lesson cache hit (memory) for %s", body.concept_id)
        return _lesson_cache[lesson_id]

    # 2. Check Neo4j for previously stored lesson
    if db is not None:
        try:
            stored = db.get_lesson(body.concept_id)
            if stored and stored.get("content_md"):
                concept = db.get_concept(body.concept_id) or {}
                lesson = LessonResponse(
                    id=stored.get("id", lesson_id),
                    concept_id=body.concept_id,
                    concept_name=stored.get("concept_name", body.concept_id.replace("-", " ").title()),
                    domain=concept.get("domain", "Unknown"),
                    content_md=stored["content_md"],
                    format=stored.get("format", "article"),
                    image_urls=stored.get("image_urls") or [],
                    duration_minutes=stored.get("duration_minutes", 7),
                    key_concepts=[],
                )
                _lesson_cache[lesson_id] = lesson
                logger.info("Lesson cache hit (Neo4j) for %s", body.concept_id)
                return lesson
        except Exception as exc:
            logger.warning("Neo4j lesson lookup failed: %s", exc)

    # 3. Generate with agent
    if agent is None:
        raise HTTPException(status_code=503, detail="Generation agent not available. Check AWS credentials.")

    try:
        concept = None
        neighbors = []
        if db is not None:
            concept = db.get_concept(body.concept_id)
            hood = db.get_concept_neighborhood(body.concept_id)
            neighbors = hood.get("nodes", []) if hood else []
        if concept is None:
            concept = {"id": body.concept_id, "name": body.concept_id.replace("-", " ").title(), "domain": "Unknown", "difficulty": 5}
        with track_agent("generation"):
            result = await agent.execute({
                "concept": concept,
                "neighbors": neighbors,
                "user_mastery": {},
            })
        lesson = LessonResponse(
            id=lesson_id,
            concept_id=body.concept_id,
            concept_name=concept["name"],
            domain=concept.get("domain", "Unknown"),
            content_md=result["content_md"],
            format=result.get("format", "article"),
            image_urls=result.get("image_urls", []),
            duration_minutes=7,
            key_concepts=result.get("key_concepts", []),
        )
        _lesson_cache[lesson_id] = lesson

        # Persist to Neo4j
        if db is not None:
            try:
                db.store_lesson(body.concept_id, lesson.model_dump())
                logger.info("Lesson persisted to Neo4j for %s", body.concept_id)
            except Exception as exc:
                logger.warning("Failed to persist lesson to Neo4j: %s", exc)

        return lesson
    except HTTPException:
        raise
    except Exception as exc:
        logger.error("Generation failed for %s: %s", body.concept_id, exc)
        raise HTTPException(status_code=500, detail=f"Generation agent failed: {exc}")


@router.get("/{lesson_id}", response_model=LessonResponse)
async def get_lesson(lesson_id: str, db=Depends(get_neo4j)):
    """Retrieve a previously generated lesson."""
    if lesson_id in _lesson_cache:
        return _lesson_cache[lesson_id]

    if db is not None and lesson_id.startswith("lesson-"):
        concept_id = lesson_id[len("lesson-"):]
        try:
            stored = db.get_lesson(concept_id)
            if stored and stored.get("content_md"):
                concept = db.get_concept(concept_id) or {}
                lesson = LessonResponse(
                    id=stored.get("id", lesson_id),
                    concept_id=concept_id,
                    concept_name=stored.get("concept_name", concept_id.replace("-", " ").title()),
                    domain=concept.get("domain", "Unknown"),
                    content_md=stored["content_md"],
                    format=stored.get("format", "article"),
                    image_urls=stored.get("image_urls") or [],
                    duration_minutes=stored.get("duration_minutes", 7),
                    key_concepts=[],
                )
                _lesson_cache[lesson_id] = lesson
                return lesson
        except Exception as exc:
            logger.warning("Neo4j lesson retrieval failed: %s", exc)

    raise HTTPException(status_code=404, detail=f"Lesson '{lesson_id}' not found. Generate it first via POST /api/lessons/generate.")
