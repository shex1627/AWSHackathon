"""YouTube frame extraction — requires yt-dlp + ffmpeg."""

import base64
import os
import shutil
import subprocess
import sys
import tempfile


def _find_tool(name: str) -> str:
    """Find a tool binary, checking the current venv first."""
    venv_bin = os.path.join(os.path.dirname(sys.executable), name)
    if os.path.isfile(venv_bin):
        return venv_bin
    found = shutil.which(name)
    if found:
        return found
    raise FileNotFoundError(f"{name} not found in venv or PATH")


def _parse_timestamp_to_seconds(timestamp: str) -> float:
    """Parse H:MM:SS, M:SS, or SS into seconds."""
    parts = [float(p) for p in timestamp.strip().split(":")]
    if len(parts) == 3:
        return parts[0] * 3600 + parts[1] * 60 + parts[2]
    elif len(parts) == 2:
        return parts[0] * 60 + parts[1]
    return parts[0]


def extract_frame(video_id: str, timestamp: str) -> dict:
    """Extract a single frame from a YouTube video at the given timestamp.

    Uses yt-dlp to get the direct stream URL (no full download),
    then ffmpeg to extract one frame as PNG.
    """
    url = f"https://www.youtube.com/watch?v={video_id}"
    seconds = _parse_timestamp_to_seconds(timestamp)

    try:
        ytdlp = _find_tool("yt-dlp")
        ffmpeg = _find_tool("ffmpeg")

        result = subprocess.run(
            [ytdlp, "-f", "bestvideo[height<=1080]", "--get-url", url],
            capture_output=True,
            text=True,
            timeout=30,
        )
        if result.returncode != 0:
            return {"error": f"yt-dlp failed: {result.stderr.strip()[:300]}"}

        stream_url = result.stdout.strip()

        with tempfile.NamedTemporaryFile(suffix=".png", delete=False) as tmp:
            tmp_path = tmp.name

        ffmpeg_result = subprocess.run(
            [
                ffmpeg, "-y",
                "-ss", str(seconds),
                "-i", stream_url,
                "-frames:v", "1",
                "-q:v", "2",
                tmp_path,
            ],
            capture_output=True,
            text=True,
            timeout=60,
        )

        if ffmpeg_result.returncode != 0 or not os.path.exists(tmp_path):
            return {"error": f"ffmpeg failed: {ffmpeg_result.stderr.strip()[:300]}"}

        with open(tmp_path, "rb") as f:
            image_data = f.read()

        os.unlink(tmp_path)

        if len(image_data) == 0:
            return {"error": "ffmpeg produced an empty image file"}

        return {
            "image_base64": base64.b64encode(image_data).decode(),
            "format": "png",
            "video_id": video_id,
            "timestamp": timestamp,
        }

    except FileNotFoundError:
        return {
            "error": "yt-dlp or ffmpeg not found. Install with: pip install yt-dlp && brew install ffmpeg"
        }
    except subprocess.TimeoutExpired:
        return {"error": "Timed out — video may be unavailable or very long"}
    except Exception as e:
        return {"error": f"Frame extraction failed: {e}"}
