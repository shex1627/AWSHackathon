"""Discovery Agent — decomposes an interest into a concept subgraph."""

from __future__ import annotations

import json
import logging
import uuid

from app.agents.base import BaseAgent
from app.core.config import get_settings

logger = logging.getLogger(__name__)

SYSTEM_PROMPT = """\
You are a knowledge graph architect and learning path designer for Pomodorino, \
a personal knowledge graph learning app.

Your job: given a learning interest (and optional clarification about intent), \
produce a structured subgraph of concepts, relationships, and learning resources.

OUTPUT FORMAT — respond with ONLY valid JSON:
{
  "concepts": [
    {
      "name": "Concept Name",
      "description": "One-sentence description",
      "difficulty": 1-10,
      "domain": "Domain Name",
      "domain_color": "#hex"
    }
  ],
  "edges": [
    {
      "source": "Concept A Name",
      "target": "Concept B Name",
      "type": "PREREQUISITE | RELATED_TO | BRIDGES",
      "strength": 0.0-1.0
    }
  ],
  "resources": [
    {
      "title": "Resource Title",
      "type": "video | article | tutorial | guide",
      "url": "https://...",
      "duration_minutes": 5-15,
      "concept_name": "Which concept this teaches",
      "image_url": "https://..." or null
    }
  ]
}

RULES:
- Generate 10-20 concepts per interest.
- Each concept must belong to a domain with a consistent hex colour.
- Create PREREQUISITE edges for concepts that require prior knowledge.
- Create RELATED_TO edges for concepts that reinforce each other.
- Create BRIDGES edges ONLY for genuine cross-domain connections.
- Every edge source and target must reference a concept name from your list.
- Assign difficulty 1-3 for beginner, 4-6 for intermediate, 7-10 for advanced.
- If context_graph is provided, connect new concepts to existing ones where appropriate.
- If clarification is provided, tailor the subgraph to that intent.
- For visual topics (cooking, gardening, DIY), include image_url on resources when relevant.
"""


class DiscoveryAgent(BaseAgent):
    def __init__(self) -> None:
        super().__init__(system_prompt=SYSTEM_PROMPT)
        self._settings = get_settings()

    async def execute(self, input_data: dict) -> dict:
        """Discover a concept subgraph for a learning interest.

        input_data:
            interest (str): The learning interest.
            context_graph (dict | None): Existing graph context.
            clarification (str | None): User's intent clarification.

        Returns:
            {concepts: [...], edges: [...], resources: [...]}
        """
        interest = input_data["interest"]
        context_graph = input_data.get("context_graph")
        clarification = input_data.get("clarification")

        # Optionally enrich with YouTube resources
        youtube_context = self._search_youtube(interest)

        user_prompt = self._build_prompt(
            interest, context_graph, clarification, youtube_context
        )

        result = await self._acall_with_retry(
            user_prompt,
            required_fields=["concepts", "edges", "resources"],
            max_tokens=4096,
        )

        # Assign stable IDs to each concept
        for concept in result.get("concepts", []):
            concept["id"] = str(uuid.uuid4())

        # Build a name→id map so edges can reference IDs
        name_to_id = {c["name"]: c["id"] for c in result.get("concepts", [])}
        for edge in result.get("edges", []):
            edge["source_id"] = name_to_id.get(edge.get("source"))
            edge["target_id"] = name_to_id.get(edge.get("target"))

        # Assign IDs to resources and link concept_id
        for resource in result.get("resources", []):
            resource["id"] = str(uuid.uuid4())
            resource["concept_id"] = name_to_id.get(resource.get("concept_name"))

        # Merge YouTube resource metadata where available
        self._enrich_resources(result.get("resources", []), youtube_context)

        return result

    def _build_prompt(
        self,
        interest: str,
        context_graph: dict | None,
        clarification: str | None,
        youtube_context: list[dict],
    ) -> str:
        parts = [f'Learning interest: "{interest}"']

        if clarification:
            parts.append(f"User intent clarification: {clarification}")

        if context_graph:
            existing = json.dumps(context_graph, indent=2)
            parts.append(
                f"The user's existing knowledge graph (connect new concepts to these where appropriate):\n{existing}"
            )

        if youtube_context:
            yt_summary = "\n".join(
                f"- {v['title']} ({v.get('channel', 'unknown')}) — {v.get('duration', 'unknown')}"
                for v in youtube_context[:5]
            )
            parts.append(
                f"Relevant YouTube videos found (use these as resource references):\n{yt_summary}"
            )

        parts.append(
            "Generate the concept subgraph as specified. "
            "Respond with ONLY the JSON object."
        )
        return "\n\n".join(parts)

    def _search_youtube(self, interest: str) -> list[dict]:
        """Search YouTube for relevant videos. Returns empty list on failure."""
        api_key = self._settings.youtube_api_key
        if not api_key:
            logger.info("No YouTube API key configured — skipping video search")
            return []

        try:
            from app.utils.youtube_api import search_videos, get_video_info

            videos = search_videos(api_key, f"learn {interest}", max_results=5)
            enriched = []
            for v in videos:
                info = get_video_info(api_key, v["video_id"])
                enriched.append(
                    {
                        "video_id": v["video_id"],
                        "title": info.get("title", v["title"]),
                        "channel": info.get("channel", v.get("channel")),
                        "duration": info.get("duration", ""),
                        "thumbnail_url": info.get("thumbnail_url"),
                        "url": f"https://youtube.com/watch?v={v['video_id']}",
                    }
                )
            return enriched
        except Exception as exc:
            logger.warning("YouTube search failed: %s", exc)
            return []

    @staticmethod
    def _enrich_resources(
        resources: list[dict], youtube_context: list[dict]
    ) -> None:
        """Fill in URL/thumbnail from YouTube search when a resource has no URL."""
        yt_by_title = {v["title"].lower(): v for v in youtube_context}
        unused_yt = list(youtube_context)

        for resource in resources:
            if resource.get("url"):
                continue
            # Try title match
            matched = yt_by_title.get(resource.get("title", "").lower())
            if matched:
                resource["url"] = matched["url"]
                resource["image_url"] = resource.get("image_url") or matched.get(
                    "thumbnail_url"
                )
            elif unused_yt:
                yt = unused_yt.pop(0)
                resource["url"] = yt["url"]
                resource["image_url"] = resource.get("image_url") or yt.get(
                    "thumbnail_url"
                )
