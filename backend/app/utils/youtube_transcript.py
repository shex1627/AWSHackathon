"""YouTube transcript extraction — no API key required."""

import re

from youtube_transcript_api import YouTubeTranscriptApi

from app.utils.youtube_api import get_video_description


def fetch_transcript(video_id: str, languages: list[str] | None = None) -> str:
    """Fetch transcript for a video. Returns formatted text with timestamps."""
    if languages is None:
        languages = ["en"]
    try:
        ytt_api = YouTubeTranscriptApi()
        fetched = ytt_api.fetch(video_id, languages=languages)

        lines = []
        for snippet in fetched:
            start = snippet.start
            minutes = int(start // 60)
            seconds = int(start % 60)
            timestamp = f"[{minutes}:{seconds:02d}]"
            lines.append(f"{timestamp} {snippet.text}")

        header = (
            f"Transcript for video {video_id}\n"
            f"Language: {fetched.language} ({fetched.language_code})\n"
            f"Auto-generated: {fetched.is_generated}\n"
            f"Snippets: {len(fetched)}\n"
            f"---\n"
        )
        return header + "\n".join(lines)

    except Exception as e:
        return f"Error fetching transcript: {e}"


def extract_chapters(api_key: str, video_id: str) -> list[dict]:
    """Extract chapters from video description by parsing timestamp patterns."""
    description = get_video_description(api_key, video_id)
    if not description:
        return []

    # Match timestamps at line start: 0:00, 1:23, 1:23:45
    pattern = r"(?:^|\n)\s*(?:(\d{1,2}):)?(\d{1,2}):(\d{2})\s+(.+?)(?:\n|$)"
    matches = re.findall(pattern, description)

    if not matches:
        return []

    chapters = []
    for hours, minutes, seconds, title in matches:
        h = int(hours) if hours else 0
        m = int(minutes)
        s = int(seconds)
        total_seconds = h * 3600 + m * 60 + s

        if h:
            timestamp = f"{h}:{m:02d}:{s:02d}"
        else:
            timestamp = f"{m}:{s:02d}"

        chapters.append(
            {
                "timestamp": timestamp,
                "start_seconds": total_seconds,
                "title": title.strip(),
            }
        )

    return chapters
