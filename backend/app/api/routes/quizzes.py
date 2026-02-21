"""Quiz generation and submission endpoints."""

import json
import logging

from fastapi import APIRouter, Depends, HTTPException

from app.api.dependencies import get_neo4j, get_quiz_agent
from app.api.metrics import track_agent, record_quiz_result
from app.api.schemas import (
    QuizRequest,
    QuizResponse,
    QuizQuestion,
    QuizSubmission,
    QuizResult,
    FrontierConcept,
)

logger = logging.getLogger(__name__)
router = APIRouter(prefix="/api/quizzes", tags=["quizzes"])

# In-memory quiz store — also checks Neo4j for persistence across restarts
_quiz_store: dict[str, QuizResponse] = {}


def _quiz_from_neo4j(stored: dict) -> QuizResponse | None:
    """Reconstruct a QuizResponse from a Neo4j Quiz node."""
    questions_raw = stored.get("questions")
    if not questions_raw:
        return None
    try:
        questions = json.loads(questions_raw) if isinstance(questions_raw, str) else questions_raw
        return QuizResponse(
            quiz_id=stored["id"],
            concept_id=stored.get("concept_id", ""),
            concept_name=stored.get("concept_name", ""),
            questions=[QuizQuestion(**q) for q in questions],
        )
    except Exception:
        return None


@router.post("/generate", response_model=QuizResponse)
async def generate_quiz(
    body: QuizRequest,
    db=Depends(get_neo4j),
    agent=Depends(get_quiz_agent),
):
    """Generate a 4-question quiz for a concept based on lesson content."""
    quiz_id = f"quiz-{body.concept_id}-live"

    # 1. Check in-memory cache
    if quiz_id in _quiz_store:
        logger.info("Quiz cache hit (memory) for %s", body.concept_id)
        return _quiz_store[quiz_id]

    # 2. Check Neo4j
    if db is not None:
        try:
            stored = db.get_quiz_for_concept(body.concept_id)
            if stored:
                quiz = _quiz_from_neo4j(stored)
                if quiz:
                    _quiz_store[quiz.quiz_id] = quiz
                    logger.info("Quiz cache hit (Neo4j) for %s", body.concept_id)
                    return quiz
        except Exception as exc:
            logger.warning("Neo4j quiz lookup failed: %s", exc)

    # 3. Generate with agent
    if agent is None:
        raise HTTPException(status_code=503, detail="Quiz agent not available. Check AWS credentials.")

    try:
        concept_name = body.concept_id.replace("-", " ").title()
        if db is not None:
            concept = db.get_concept(body.concept_id)
            if concept:
                concept_name = concept.get("name", concept_name)

        with track_agent("quiz"):
            result = await agent.execute({
                "content_md": body.content_md,
                "concept_name": concept_name,
                "key_concepts": [],
            })
        quiz = QuizResponse(
            quiz_id=quiz_id,
            concept_id=body.concept_id,
            concept_name=concept_name,
            questions=[QuizQuestion(**q) for q in result.get("questions", [])],
        )
        _quiz_store[quiz.quiz_id] = quiz

        # Persist to Neo4j
        if db is not None:
            try:
                questions_json = json.dumps([q.model_dump() for q in quiz.questions])
                db.store_quiz(quiz_id, body.concept_id, concept_name, questions_json)
                logger.info("Quiz persisted to Neo4j for %s", body.concept_id)
            except Exception as exc:
                logger.warning("Failed to persist quiz to Neo4j: %s", exc)

        return quiz
    except HTTPException:
        raise
    except Exception as exc:
        logger.error("Quiz generation failed: %s", exc)
        raise HTTPException(status_code=500, detail=f"Quiz agent failed: {exc}")


@router.post("/{quiz_id}/submit", response_model=QuizResult)
async def submit_quiz(
    quiz_id: str,
    body: QuizSubmission,
    db=Depends(get_neo4j),
):
    """Submit quiz answers and get results + mastery update."""
    quiz = _quiz_store.get(quiz_id)

    # Try Neo4j if not in memory
    if quiz is None and db is not None:
        try:
            stored = db.get_quiz_by_id(quiz_id)
            if stored:
                quiz = _quiz_from_neo4j(stored)
                if quiz:
                    _quiz_store[quiz_id] = quiz
        except Exception as exc:
            logger.warning("Neo4j quiz lookup failed: %s", exc)

    if quiz is None:
        raise HTTPException(status_code=404, detail=f"Quiz '{quiz_id}' not found. Generate it first.")

    correct_answers = [q.correct_answer for q in quiz.questions]
    correct = sum(1 for a, c in zip(body.answers, correct_answers) if a == c)
    total = len(correct_answers)
    score = correct / total if total > 0 else 0.0
    mastery_after = round(score * 0.85, 2)

    record_quiz_result(domain=quiz.concept_name, score=score, correct=correct, total=total)

    mastery_before = 0.0
    if db is not None:
        try:
            mastery_result = db.update_concept_mastery("default", quiz.concept_id, score)
            mastery_before = mastery_result.get("mastery_before", 0.0)
            mastery_after = mastery_result.get("mastery_after", mastery_after)
        except Exception as exc:
            logger.warning("Neo4j mastery update failed: %s", exc)

    # Fetch real frontier concepts from Neo4j
    new_frontiers = []
    if db is not None:
        try:
            frontier = db.get_frontier("default")
            if frontier:
                new_frontiers = [
                    FrontierConcept(id=f["id"], name=f["name"], domain=f.get("domain", ""))
                    for f in frontier[:5]
                ]
        except Exception as exc:
            logger.warning("Neo4j frontier query failed: %s", exc)

    return QuizResult(
        quiz_id=quiz_id,
        score=score,
        correct=correct,
        total=total,
        mastery_before=mastery_before,
        mastery_after=mastery_after,
        new_frontiers=new_frontiers,
        message=f"Nice! You got {correct}/{total} correct. Mastery updated to {mastery_after}.",
    )
