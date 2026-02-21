"""Pydantic request/response models for all API endpoints."""

from __future__ import annotations

from datetime import datetime
from pydantic import BaseModel, Field


# ── Interests ──────────────────────────────────────────────────────

class InterestCreate(BaseModel):
    interest: str
    priority: int = Field(default=5, ge=1, le=10)
    session_minutes: int = Field(default=10, ge=5, le=60)
    clarification: str | None = None


class DiscoveredConcept(BaseModel):
    id: str
    name: str
    domain: str
    domain_color: str
    difficulty: int = 5
    description: str = ""


class DiscoveredEdge(BaseModel):
    source: str
    target: str
    type: str = "RELATED_TO"


class ClarificationOption(BaseModel):
    key: str
    label: str
    description: str


class DiscoveryStatus(BaseModel):
    status: str  # "discovering", "clarifying", "complete"
    concepts_found: int = 0
    connections: int = 0
    message: str | None = None
    clarification_options: list[ClarificationOption] | None = None
    concepts: list[DiscoveredConcept] = []
    edges: list[DiscoveredEdge] = []


class DomainSummary(BaseModel):
    id: str
    name: str
    color: str
    concept_count: int


# ── Concepts ───────────────────────────────────────────────────────

class ConceptResponse(BaseModel):
    id: str
    name: str
    domain: str
    domain_color: str
    mastery: float | None = None
    difficulty: int = Field(default=5, ge=1, le=10)
    description: str | None = None
    image_url: str | None = None
    last_seen: str | None = None
    times_seen: int = 0
    connections: list[ConceptConnection] = []


class ConceptConnection(BaseModel):
    id: str
    name: str
    relationship: str  # "PREREQUISITE", "RELATED_TO", "BRIDGES"
    mastery: float | None = None


class NeighborhoodResponse(BaseModel):
    center: ConceptResponse
    nodes: list[ConceptResponse]
    edges: list[GraphEdge]


# ── Lessons ────────────────────────────────────────────────────────

class LessonRequest(BaseModel):
    concept_id: str


class LessonResponse(BaseModel):
    id: str
    concept_id: str
    concept_name: str
    domain: str
    content_md: str
    format: str = "article"  # article, tutorial, comparison, guide, checklist
    image_urls: list[str] = []
    duration_minutes: int = 7
    audio_url: str | None = None
    key_concepts: list[str] = []


# ── Quizzes ────────────────────────────────────────────────────────

class QuizQuestion(BaseModel):
    id: str
    question: str
    options: list[str] = Field(..., min_length=4, max_length=4)
    correct_answer: str  # "A", "B", "C", or "D"
    explanation: str


class QuizRequest(BaseModel):
    concept_id: str
    content_md: str


class QuizResponse(BaseModel):
    quiz_id: str
    concept_id: str
    concept_name: str
    questions: list[QuizQuestion]


class QuizSubmission(BaseModel):
    quiz_id: str
    answers: list[str]  # ["A", "B", "D", "C"]


class QuizResult(BaseModel):
    quiz_id: str
    score: float
    correct: int
    total: int
    mastery_before: float
    mastery_after: float
    new_frontiers: list[FrontierConcept] = []
    message: str


class FrontierConcept(BaseModel):
    id: str
    name: str
    domain: str


# ── Audio ──────────────────────────────────────────────────────────

class AudioRequest(BaseModel):
    concept_id: str
    content_md: str | None = None


class AudioResponse(BaseModel):
    audio_url: str
    duration_seconds: int
    concept_id: str
    concept_name: str


class AudioLibraryItem(BaseModel):
    id: str
    concept_id: str
    concept_name: str
    domain: str
    domain_color: str
    audio_url: str
    duration_seconds: int
    generated_at: str
    last_played: str | None = None


# ── Graph ──────────────────────────────────────────────────────────

class GraphNode(BaseModel):
    id: str
    name: str
    domain: str
    domain_color: str
    mastery: float | None = None
    difficulty: int = 5
    connections: int = 0
    is_frontier: bool = False
    is_bridge: bool = False


class GraphEdge(BaseModel):
    source: str
    target: str
    type: str  # "PREREQUISITE", "RELATED_TO", "BRIDGES"
    strength: float = 1.0


class GraphStats(BaseModel):
    total_concepts: int
    total_domains: int
    total_bridges: int
    frontier_count: int
    mastered_count: int


class GraphResponse(BaseModel):
    nodes: list[GraphNode]
    edges: list[GraphEdge]
    stats: GraphStats


# ── Recommendations ───────────────────────────────────────────────

class RecommendationResponse(BaseModel):
    concept_id: str
    name: str
    reason: str
    domain: str
    domain_color: str
    duration_minutes: int
    lesson_type: str  # "new", "review", "bridge"


# Rebuild forward refs for models with forward references
NeighborhoodResponse.model_rebuild()