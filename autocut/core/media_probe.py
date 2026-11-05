"""
AutoCut AI — Media Probe Engine
FFprobe wrapper extracting granular stream telemetry, resolution, duration, and audio profiles.
"""

import json
import subprocess
from pathlib import Path
from typing import Optional
from pydantic import BaseModel


class MediaMetadata(BaseModel):
    filepath: str
    duration_seconds: float
    width: int
    height: int
    aspect_ratio: str
    fps: float
    video_codec: str
    audio_codec: Optional[str] = None
    audio_sample_rate: Optional[int] = None
    audio_channels: Optional[int] = None
    bitrate_kbps: Optional[int] = None
    is_vertical: bool = False


class MediaProbe:
    """Inspects multimedia files using ffprobe with strict error handling."""

    @staticmethod
    def inspect(filepath: str | Path) -> MediaMetadata:
        filepath = Path(filepath).resolve()
        if not filepath.exists():
            raise FileNotFoundError(f"Media file not found: {filepath}")

        cmd = [
            "ffprobe",
            "-v", "quiet",
            "-print_format", "json",
            "-show_format",
            "-show_streams",
            str(filepath),
        ]

        result = subprocess.run(cmd, capture_output=True, text=True, check=True)
        data = json.loads(result.stdout)

        video_stream = None
        audio_stream = None

        for stream in data.get("streams", []):
            if stream.get("codec_type") == "video" and not video_stream:
                video_stream = stream
            elif stream.get("codec_type") == "audio" and not audio_stream:
                audio_stream = stream

        if not video_stream:
            raise ValueError(f"No video stream found in {filepath}")

        width = int(video_stream.get("width", 0))
        height = int(video_stream.get("height", 0))

        # Check rotation tags
        tags = video_stream.get("tags", {})
        rotation = int(tags.get("rotate", 0))
        if rotation in (90, 270):
            width, height = height, width

        duration = float(data.get("format", {}).get("duration", 0.0))
        if duration == 0.0 and "duration" in video_stream:
            duration = float(video_stream["duration"])

        # FPS calculation
        fps_raw = video_stream.get("r_frame_rate", "30/1")
        if "/" in fps_raw:
            num, den = fps_raw.split("/")
            fps = round(float(num) / float(den), 2) if float(den) > 0 else 30.0
        else:
            fps = float(fps_raw)

        bitrate = int(data.get("format", {}).get("bit_rate", 0)) // 1000

        aspect_ratio = f"{round(width / max(height, 1), 2)}:1"
        is_vertical = height > width

        return MediaMetadata(
            filepath=str(filepath),
            duration_seconds=duration,
            width=width,
            height=height,
            aspect_ratio=aspect_ratio,
            fps=fps,
            video_codec=video_stream.get("codec_name", "unknown"),
            audio_codec=audio_stream.get("codec_name") if audio_stream else None,
            audio_sample_rate=int(audio_stream.get("sample_rate", 0)) if audio_stream else None,
            audio_channels=int(audio_stream.get("channels", 0)) if audio_stream else None,
            bitrate_kbps=bitrate if bitrate > 0 else None,
            is_vertical=is_vertical,
        )

