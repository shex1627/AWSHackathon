"""Recommendation Agent — scores frontier concepts and picks the best next lesson."""

from __future__ import annotations

import logging

from app.agents.base import BaseAgent

logger = logging.getLogger(__name__)

SYSTEM_PROMPT = """\
You are a learning coach for Pomodorino, a knowledge graph learning app.

Given a set of frontier concepts (concepts the user hasn't learned yet but whose \
prerequisites are met) and context about the user's knowledge, recommend the SINGLE \
best concept to study next.

SCORING FACTORS (in order of importance):
1. Bridge potential — Does this concept connect two knowledge domains? (+++)
2. Cluster density — How many known concepts point to it? (++)
3. Decay rescue — Does learning this reinforce fading knowledge? (+)
4. Time fit — Does the lesson duration fit the user's available time? (+)
5. Interest priority — Is this in a high-priority domain? (+)

OUTPUT FORMAT — respond with ONLY valid JSON:
{
  "concept_id": "id of the recommended concept",
  "name": "Concept Name",
  "reason": "2-3 sentence human-readable explanation of why this is the best next step. \
Reference what the user already knows and how this connects.",
  "domain": "Domain Name",
  "domain_color": "#hex",
  "duration_minutes": 5-10,
  "lesson_type": "new | review | bridge"
}
"""


class RecommendationAgent(BaseAgent):
    def __init__(self) -> None:
        super().__init__(system_prompt=SYSTEM_PROMPT)

    async def execute(self, input_data: dict) -> dict:
        """Recommend the best next concept to study.

        input_data:
            frontier_concepts (list[dict]): Concepts at the frontier.
                Each: {id, name, domain, domain_color, difficulty, description,
                       connected_known: [{name, mastery}], is_bridge: bool}
            user_context (dict): {
                available_minutes: int,
                domain_priorities: {domain_name: int (1-10)},
                decaying_concepts: [{name, mastery, last_seen}],
                total_concepts_known: int
            }

        Returns:
            {concept_id, name, reason, domain, domain_color, duration_minutes, lesson_type}
        """
        frontier = input_data.get("frontier_concepts", [])
        user_context = input_data.get("user_context", {})

        if not frontier:
            return self._fallback_recommendation()

        # Pre-score to find top candidates (avoid sending too many to LLM)
        scored = self._prescore(frontier, user_context)
        top_candidates = scored[:5]

        prompt = self._build_prompt(top_candidates, user_context)

        result = await self._acall_with_retry(
            prompt,
            required_fields=["concept_id", "name", "reason", "domain", "duration_minutes", "lesson_type"],
            max_tokens=1024,
        )

        return result

    @staticmethod
    def _prescore(
        frontier: list[dict], user_context: dict
    ) -> list[dict]:
        """Quick heuristic scoring to narrow candidates before LLM reasoning."""
        available = user_context.get("available_minutes", 10)
        priorities = user_context.get("domain_priorities", {})
        decaying_names = {
            c["name"] for c in user_context.get("decaying_concepts", [])
        }

        for concept in frontier:
            score = 0.0

            # Bridge potential: +0.30
            if concept.get("is_bridge"):
                score += 0.30

            # Cluster density: up to +0.25
            connected = concept.get("connected_known", [])
            density = min(len(connected) / 5.0, 1.0)
            score += density * 0.25

            # Decay rescue: +0.15 if this reinforces decaying concepts
            if any(c["name"] in decaying_names for c in connected):
                score += 0.15

            # Time fit: up to +0.15
            difficulty = concept.get("difficulty", 5)
            est_duration = 5 if difficulty <= 3 else 7 if difficulty <= 6 else 10
            ratio = est_duration / max(available, 1)
            if 0.5 <= ratio <= 1.0:
                score += 0.15
            elif 0.3 <= ratio <= 1.3:
                score += 0.08

            # Interest priority: up to +0.15
            domain = concept.get("domain", "")
            priority = priorities.get(domain, 5)
            score += (priority / 10.0) * 0.15

            concept["_score"] = score

        frontier.sort(key=lambda c: c.get("_score", 0), reverse=True)
        return frontier

    @staticmethod
    def _build_prompt(candidates: list[dict], user_context: dict) -> str:
        parts = ["Here are the top frontier concepts to choose from:\n"]

        for i, c in enumerate(candidates, 1):
            connected_str = ", ".join(
                f"{k['name']} ({k.get('mastery', 0):.0%})"
                for k in c.get("connected_known", [])
            )
            parts.append(
                f"{i}. **{c['name']}** (id: {c['id']})\n"
                f"   Domain: {c.get('domain', '?')} ({c.get('domain_color', '#888')})\n"
                f"   Difficulty: {c.get('difficulty', 5)}/10\n"
                f"   Description: {c.get('description', 'N/A')}\n"
                f"   Bridge: {'yes' if c.get('is_bridge') else 'no'}\n"
                f"   Connected known concepts: {connected_str or 'none'}"
            )

        available = user_context.get("available_minutes", 10)
        total = user_context.get("total_concepts_known", 0)
        parts.append(
            f"\nUser context: {total} concepts known, {available} minutes available."
        )

        decaying = user_context.get("decaying_concepts", [])
        if decaying:
            decay_str = ", ".join(c["name"] for c in decaying[:5])
            parts.append(f"Decaying concepts (need reinforcement): {decay_str}")

        parts.append(
            "\nPick the SINGLE best concept and explain why. "
            "Respond with ONLY the JSON object."
        )
        return "\n".join(parts)

    @staticmethod
    def _fallback_recommendation() -> dict:
        """Return a sensible default when no frontier concepts are available."""
        return {
            "concept_id": "",
            "name": "Explore a new interest",
            "reason": "You've explored all available frontier concepts! "
                      "Try adding a new interest to discover fresh learning paths.",
            "domain": "",
            "domain_color": "#888888",
            "duration_minutes": 5,
            "lesson_type": "new",
        }
