"""
Unit Tests for Smart Reframing & Crop Coordinate Calculations
"""

from autocut.config import PLATFORM_PRESETS, Platform
from autocut.core.media_probe import MediaMetadata
from autocut.core.reframer import Reframer


def test_crop_filter_16_9_to_9_16():
    meta = MediaMetadata(
        filepath="dummy.mp4",
        duration_seconds=10.0,
        width=1920,
        height=1080,
        aspect_ratio="1.78:1",
        fps=30.0,
        video_codec="h264",
        is_vertical=False,
    )
    preset = PLATFORM_PRESETS[Platform.INSTAGRAM_REELS]
    filter_str = Reframer.generate_crop_filter(meta, preset, face_center_x_ratio=0.5)
    
    assert "crop=" in filter_str
    assert "scale=1080:1920" in filter_str
    # 1080 * (1080/1920) = 607.5 -> 607
    assert "crop=607:1080" in filter_str


def test_crop_filter_16_9_to_square():
    meta = MediaMetadata(
        filepath="dummy.mp4",
        duration_seconds=10.0,
        width=1920,
        height=1080,
        aspect_ratio="1.78:1",
        fps=30.0,
        video_codec="h264",
        is_vertical=False,
    )
    preset = PLATFORM_PRESETS[Platform.LINKEDIN]
    filter_str = Reframer.generate_crop_filter(meta, preset, face_center_x_ratio=0.5)
    assert "scale=1080:1080" in filter_str
    assert "crop=1080:1080" in filter_str

