"""Generation Agent — produces personalized lesson content for a concept."""

from __future__ import annotations

import logging

from app.agents.base import BaseAgent

logger = logging.getLogger(__name__)

SYSTEM_PROMPT = """\
You are an expert educational content creator for Pomodorino, a knowledge graph \
learning app. You create micro-lessons (5-10 minutes) that are personalized \
based on what the learner already knows.

FORMAT INFERENCE RULES — pick the best format based on the concept name:
1. tutorial  — "how to", "exercise", "practice", "walkthrough", "step-by-step"
2. article   — "understanding", "learn about", "introduction", "overview"
3. guide     — "guide", "reference", "identification"
4. checklist — "checklist", "preparation", "setup", "requirements"
5. comparison — "vs", "versus", "compare", "comparison", "difference between"
6. code_walkthrough — "code", "implementation", "programming", "script"
Default to "article" if none match.

CONTENT QUALITY:
- Reference the learner's EXISTING knowledge from neighbors — weave in what they already know.
- Target ~150 words per minute (5 min ≈ 750 words, 8 min ≈ 1200, 10 min ≈ 1500).
- Use Markdown: headers, bold, lists, tables, code blocks as appropriate.
- Include 2-3 concrete examples.
- For visual topics, describe where images would appear (the image_urls field carries actual URLs).
- End with 3-5 key takeaways that the Quiz Agent will test on.

OUTPUT FORMAT — respond with ONLY valid JSON:
{
  "content_md": "# Lesson Title\\n\\nFull markdown content...",
  "format": "article | tutorial | comparison | guide | checklist | code_walkthrough",
  "image_urls": ["https://..."] or [],
  "key_concepts": ["concept1", "concept2", "concept3"]
}
"""

FORMAT_KEYWORDS: dict[str, list[str]] = {
    "tutorial": ["how to", "exercise", "practice", "walkthrough", "step-by-step"],
    "checklist": ["checklist", "preparation", "setup", "pre-", "requirements"],
    "guide": ["guide", "reference", "quick reference", "identification"],
    "comparison": ["vs", "versus", "compare", "comparison", "difference between"],
    "code_walkthrough": ["code", "implementation", "programming", "script", "build"],
    "article": [],  # default
}


def _infer_format(title: str) -> str:
    """Infer content format from concept name keywords."""
    lower = title.lower()
    for fmt, keywords in FORMAT_KEYWORDS.items():
        if any(kw in lower for kw in keywords):
            return fmt
    return "article"


class GenerationAgent(BaseAgent):
    def __init__(self) -> None:
        super().__init__(system_prompt=SYSTEM_PROMPT)

    async def execute(self, input_data: dict) -> dict:
        """Generate lesson content for a concept.

        input_data:
            concept (dict): {id, name, description, difficulty, domain, ...}
            neighbors (list[dict]): Connected concepts with mastery info.
            user_mastery (dict): {concept_name: mastery_float, ...}

        Returns:
            {content_md, format, image_urls, key_concepts}
        """
        concept = input_data["concept"]
        neighbors = input_data.get("neighbors", [])
        user_mastery = input_data.get("user_mastery", {})

        concept_name = concept.get("name", "Unknown")
        inferred_format = _infer_format(concept_name)

        # Build the user prompt
        prompt = self._build_prompt(concept, neighbors, user_mastery, inferred_format)

        result = await self._acall_with_retry(
            prompt,
            required_fields=["content_md", "format", "image_urls", "key_concepts"],
            max_tokens=4096,
        )

        # Ensure format falls back to the inferred one
        if not result.get("format"):
            result["format"] = inferred_format

        return result

    @staticmethod
    def _build_prompt(
        concept: dict,
        neighbors: list[dict],
        user_mastery: dict,
        inferred_format: str,
    ) -> str:
        parts: list[str] = []

        name = concept.get("name", "Unknown")
        desc = concept.get("description", "")
        difficulty = concept.get("difficulty", 5)
        domain = concept.get("domain", "")

        parts.append(
            f"Generate a lesson for the concept: **{name}**\n"
            f"Domain: {domain}\n"
            f"Description: {desc}\n"
            f"Difficulty: {difficulty}/10\n"
            f"Suggested format: {inferred_format}"
        )

        # Duration calibration based on difficulty
        if difficulty <= 3:
            duration = 5
        elif difficulty <= 6:
            duration = 7
        else:
            duration = 10
        word_target = duration * 150
        parts.append(f"Target duration: ~{duration} minutes (~{word_target} words)")

        # What the learner already knows
        if neighbors:
            known = []
            unknown = []
            for n in neighbors:
                m = user_mastery.get(n.get("name", ""), n.get("mastery"))
                if m is not None and m > 0.3:
                    known.append(f"- {n['name']} (mastery {m:.0%})")
                else:
                    unknown.append(f"- {n['name']}")

            if known:
                parts.append(
                    "The learner ALREADY KNOWS these related concepts (reference them):\n"
                    + "\n".join(known)
                )
            if unknown:
                parts.append(
                    "The learner has NOT yet studied these (don't assume knowledge of them):\n"
                    + "\n".join(unknown)
                )

        parts.append("Respond with ONLY the JSON object.")
        return "\n\n".join(parts)
