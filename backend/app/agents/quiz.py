"""Quiz Agent — generates 4 validated multiple-choice questions from lesson content."""

from __future__ import annotations

import logging
import uuid

from app.agents.base import BaseAgent

logger = logging.getLogger(__name__)

SYSTEM_PROMPT = """\
You are an expert quiz creator for Pomodorino, a knowledge graph learning app.

Given lesson content and key concepts, generate exactly 4 multiple-choice questions.

QUESTION QUALITY REQUIREMENTS:
- Test understanding and application, not just recall.
- One clearly correct answer per question.
- Plausible distractors (wrong answers that seem reasonable).
- Unambiguous and clearly worded.
- Cover the key concepts from the content.
- Include one question that tests connection to a related concept the user already knows.

QUESTION TYPES (mix these):
1. Conceptual — test understanding of core ideas
2. Application — "Which would you use when..."
3. Comparison — "What's the difference between X and Y?"
4. Process — "What's the correct order/sequence?"

AVOID:
- Negative questions ("Which is NOT true?")
- "All of the above" or "None of the above"
- Multiple correct answers
- Trivially obvious answers
- Obscure details not in the content

OUTPUT FORMAT — respond with ONLY valid JSON:
{
  "questions": [
    {
      "question": "Question text?",
      "options": ["Option A", "Option B", "Option C", "Option D"],
      "correct_answer": "A",
      "explanation": "Brief explanation of why A is correct."
    }
  ]
}

You MUST return EXACTLY 4 questions. Each must have EXACTLY 4 options.
correct_answer must be one of: "A", "B", "C", "D".
"""


class QuizAgent(BaseAgent):
    def __init__(self) -> None:
        super().__init__(system_prompt=SYSTEM_PROMPT)

    async def execute(self, input_data: dict) -> dict:
        """Generate a quiz for lesson content.

        input_data:
            content_md (str): The lesson markdown content.
            concept_name (str): Name of the concept being tested.
            key_concepts (list[str]): Key takeaways from the lesson.

        Returns:
            {questions: [{id, question, options, correct_answer, explanation}, ...]}
        """
        content_md = input_data["content_md"]
        concept_name = input_data.get("concept_name", "this topic")
        key_concepts = input_data.get("key_concepts", [])

        prompt = self._build_prompt(content_md, concept_name, key_concepts)

        result = await self._acall_with_retry(
            prompt,
            required_fields=["questions"],
            max_tokens=2048,
        )

        # Validate and clean questions
        result["questions"] = self._validate_questions(result.get("questions", []))

        # Assign IDs
        for q in result["questions"]:
            q["id"] = str(uuid.uuid4())

        return result

    @staticmethod
    def _build_prompt(
        content_md: str, concept_name: str, key_concepts: list[str]
    ) -> str:
        parts = [
            f"Generate a 4-question quiz for the concept: **{concept_name}**",
        ]

        if key_concepts:
            parts.append(
                "Key concepts to test:\n"
                + "\n".join(f"- {kc}" for kc in key_concepts)
            )

        # Truncate very long content to avoid token overflows
        max_content_chars = 6000
        if len(content_md) > max_content_chars:
            content_md = content_md[:max_content_chars] + "\n\n[content truncated]"

        parts.append(f"Lesson content:\n\n{content_md}")
        parts.append("Respond with ONLY the JSON object containing exactly 4 questions.")
        return "\n\n".join(parts)

    @staticmethod
    def _validate_questions(questions: list) -> list:
        """Filter questions for quality — keeps only well-formed ones."""
        valid = []
        for q in questions:
            if not isinstance(q, dict):
                continue
            if not all(
                k in q for k in ("question", "options", "correct_answer", "explanation")
            ):
                continue
            if not isinstance(q["options"], list) or len(q["options"]) != 4:
                continue
            if q["correct_answer"] not in ("A", "B", "C", "D"):
                continue
            if len(q["question"]) < 10:
                continue
            if any(len(str(opt)) < 2 for opt in q["options"]):
                continue
            valid.append(q)
        return valid
