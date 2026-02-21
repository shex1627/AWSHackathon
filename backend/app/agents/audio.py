"""Audio Agent — converts lesson content to speech via MiniMax TTS."""

from __future__ import annotations

import asyncio
import logging
import re

import httpx

from app.agents.base import BaseAgent
from app.core.config import get_settings

logger = logging.getLogger(__name__)

SYSTEM_PROMPT = """\
You are a spoken-word content adapter. Your job is to take written lesson content \
(markdown) and rewrite it for a listener, not a reader.

RULES:
- Remove all markdown formatting (headers, bold, links, images, code blocks).
- Convert lists and tables into flowing sentences.
- Use shorter sentences. Add verbal signposts ("First,", "Now,", "Here's the key point:").
- Keep the same information — don't remove content, just adapt the style.
- Add a brief intro ("Today we're learning about…") and outro ("To recap,…").
- Do NOT add sound effects, music cues, or stage directions.

OUTPUT FORMAT — respond with ONLY valid JSON:
{
  "spoken_text": "The full spoken-word script ready for TTS."
}
"""

# MiniMax TTS settings
MINIMAX_TTS_URL = "https://api.minimax.io/v1/t2a_v2"
MINIMAX_VOICE_ID = "male-qn-qingse"
MINIMAX_MODEL = "speech-02-hd"


def _strip_markdown(text: str) -> str:
    """Quick-and-dirty markdown stripping for fallback use."""
    text = re.sub(r"#{1,6}\s+", "", text)        # headers
    text = re.sub(r"\*\*(.+?)\*\*", r"\1", text)  # bold
    text = re.sub(r"\*(.+?)\*", r"\1", text)       # italic
    text = re.sub(r"`(.+?)`", r"\1", text)         # inline code
    text = re.sub(r"```[\s\S]*?```", "", text)      # code blocks
    text = re.sub(r"!\[.*?\]\(.*?\)", "", text)     # images
    text = re.sub(r"\[(.+?)\]\(.*?\)", r"\1", text) # links
    text = re.sub(r"\n{3,}", "\n\n", text)          # excess newlines
    return text.strip()


class AudioAgent(BaseAgent):
    def __init__(self) -> None:
        super().__init__(system_prompt=SYSTEM_PROMPT)
        self._settings = get_settings()

    async def execute(self, input_data: dict) -> dict:
        """Generate an audio lesson from markdown content.

        input_data:
            content_md (str): Lesson markdown.
            concept_name (str): Name of the concept.
            concept_id (str): ID used for the filename.

        Returns:
            {audio_url: str, duration_seconds: int}
        """
        content_md = input_data["content_md"]
        concept_name = input_data.get("concept_name", "lesson")
        concept_id = input_data.get("concept_id", "audio")

        # Step 1 — adapt content for spoken delivery
        spoken_text = await self._adapt_for_speech(content_md, concept_name)

        # Step 2 — call MiniMax TTS
        audio_bytes, duration_seconds = await asyncio.to_thread(
            self._call_minimax, spoken_text
        )

        # Step 3 — save the audio file
        audio_path = self._save_audio(concept_id, audio_bytes)

        # Return a URL path relative to static mount
        audio_url = f"/static/audio/{concept_id}.mp3"
        return {
            "audio_url": audio_url,
            "duration_seconds": duration_seconds,
        }

    async def _adapt_for_speech(self, content_md: str, concept_name: str) -> str:
        """Use the LLM to rewrite content for spoken delivery."""
        try:
            prompt = (
                f"Adapt this lesson about '{concept_name}' for spoken audio delivery.\n\n"
                f"Lesson content:\n{content_md}"
            )
            result = await self._acall_with_retry(
                prompt,
                required_fields=["spoken_text"],
                max_tokens=4096,
            )
            return result["spoken_text"]
        except Exception as exc:
            logger.warning("Speech adaptation failed, using stripped markdown: %s", exc)
            return _strip_markdown(content_md)

    def _call_minimax(self, text: str) -> tuple[bytes, int]:
        """Call MiniMax TTS API and return (audio_bytes, duration_seconds)."""
        api_key = self._settings.minimax_api_key
        group_id = self._settings.minimax_group_id

        if not api_key or not group_id:
            raise RuntimeError(
                "MiniMax credentials not configured "
                "(MINIMAX_API_KEY and MINIMAX_GROUP_ID required)"
            )

        response = httpx.post(
            f"{MINIMAX_TTS_URL}?GroupId={group_id}",
            headers={
                "Authorization": f"Bearer {api_key}",
                "Content-Type": "application/json",
            },
            json={
                "model": MINIMAX_MODEL,
                "text": text,
                "voice_setting": {"voice_id": MINIMAX_VOICE_ID},
            },
            timeout=60,
        )
        response.raise_for_status()
        data = response.json()

        status = data.get("base_resp", {}).get("status_code", -1)
        if status != 0:
            msg = data.get("base_resp", {}).get("status_msg", "unknown error")
            raise RuntimeError(f"MiniMax TTS error: {msg}")

        audio_hex = data["data"]["audio"]
        audio_bytes = bytes.fromhex(audio_hex)

        extra = data.get("extra_info", {})
        # audio_length is in milliseconds
        duration_ms = extra.get("audio_length", 0)
        duration_seconds = max(1, duration_ms // 1000)

        return audio_bytes, duration_seconds

    def _save_audio(self, concept_id: str, audio_bytes: bytes) -> str:
        """Write audio bytes to disk and return the file path."""
        audio_dir = self._settings.audio_dir
        file_path = audio_dir / f"{concept_id}.mp3"
        file_path.write_bytes(audio_bytes)
        logger.info("Saved audio: %s (%d bytes)", file_path, len(audio_bytes))
        return str(file_path)
