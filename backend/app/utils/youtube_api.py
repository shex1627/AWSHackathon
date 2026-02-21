"""YouTube Data API helpers — search, video info, duration parsing."""

import re

from googleapiclient.discovery import build


def _parse_duration(iso_duration: str) -> str:
    """Convert ISO 8601 duration (PT1H2M3S) to human-readable (1:02:03)."""
    match = re.match(r"PT(?:(\d+)H)?(?:(\d+)M)?(?:(\d+)S)?", iso_duration)
    if not match:
        return iso_duration
    h, m, s = (int(x) if x else 0 for x in match.groups())
    if h:
        return f"{h}:{m:02d}:{s:02d}"
    return f"{m}:{s:02d}"


def search_videos(api_key: str, query: str, max_results: int = 5) -> list[dict]:
    """Search YouTube. Returns list of {video_id, title, channel, published_at, description_snippet}."""
    youtube = build("youtube", "v3", developerKey=api_key)
    response = (
        youtube.search()
        .list(q=query, part="snippet", type="video", maxResults=max_results)
        .execute()
    )

    results = []
    for item in response.get("items", []):
        results.append(
            {
                "video_id": item["id"]["videoId"],
                "title": item["snippet"]["title"],
                "channel": item["snippet"]["channelTitle"],
                "published_at": item["snippet"]["publishedAt"],
                "description_snippet": item["snippet"]["description"][:200],
            }
        )
    return results


def get_video_info(api_key: str, video_id: str) -> dict:
    """Get detailed video metadata."""
    youtube = build("youtube", "v3", developerKey=api_key)
    response = (
        youtube.videos()
        .list(id=video_id, part="snippet,contentDetails,statistics")
        .execute()
    )

    items = response.get("items", [])
    if not items:
        return {"error": f"Video not found: {video_id}"}

    item = items[0]
    snippet = item["snippet"]
    stats = item.get("statistics", {})
    content = item.get("contentDetails", {})

    return {
        "video_id": video_id,
        "title": snippet.get("title"),
        "description": snippet.get("description"),
        "channel": snippet.get("channelTitle"),
        "channel_id": snippet.get("channelId"),
        "published_at": snippet.get("publishedAt"),
        "duration": _parse_duration(content.get("duration", "")),
        "duration_raw": content.get("duration"),
        "view_count": int(stats.get("viewCount", 0)),
        "like_count": int(stats.get("likeCount", 0)),
        "comment_count": int(stats.get("commentCount", 0)),
        "tags": snippet.get("tags", []),
        "category_id": snippet.get("categoryId"),
        "thumbnail_url": snippet.get("thumbnails", {})
        .get("high", {})
        .get("url"),
    }


def get_video_description(api_key: str, video_id: str) -> str | None:
    """Get just the description text for a video."""
    info = get_video_info(api_key, video_id)
    return info.get("description")
