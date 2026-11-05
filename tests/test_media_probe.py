"""
Unit Tests for MediaProbe Engine
"""

import subprocess
import pytest
from pathlib import Path
from autocut.core.media_probe import MediaProbe, MediaMetadata


@pytest.fixture
def sample_video(tmp_path) -> Path:
    """Generates a synthetic 3-second 1920x1080 test video with audio using FFmpeg."""
    vid = tmp_path / "test_sample.mp4"
    cmd = [
        "ffmpeg",
        "-y",
        "-f", "lavfi",
        "-i", "testsrc=duration=3:size=1920x1080:rate=30",
        "-f", "lavfi",
        "-i", "sine=frequency=1000:duration=3",
        "-c:v", "libx264",
        "-c:a", "aac",
        "-pix_fmt", "yuv420p",
        str(vid)
    ]
    subprocess.run(cmd, capture_output=True, check=True)
    return vid


def test_media_probe_inspect(sample_video):
    meta = MediaProbe.inspect(sample_video)
    assert isinstance(meta, MediaMetadata)
    assert meta.width == 1920
    assert meta.height == 1080
    assert meta.fps == 30.0
    assert not meta.is_vertical
    assert meta.duration_seconds >= 2.9
    assert meta.video_codec == "h264"
    assert meta.audio_codec == "aac"

