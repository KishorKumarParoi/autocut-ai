"""
Unit Tests for Vantage Retro Thumbnail Generator
"""

from pathlib import Path
from PIL import Image
from autocut.core.thumbnail_generator import ThumbnailStudio


def test_generate_landscape_thumbnail(tmp_path):
    out = tmp_path / "thumb_16_9.png"
    ThumbnailStudio.generate_retro_thumbnail(
        hook_text="50X FASTER AI",
        sub_text="Sub-35ms Hybrid RAG",
        output_path=out,
        width=1920,
        height=1080,
        is_vertical=False
    )
    assert out.exists()
    img = Image.open(out)
    assert img.size == (1920, 1080)


def test_generate_vertical_thumbnail(tmp_path):
    out = tmp_path / "thumb_9_16.png"
    ThumbnailStudio.generate_retro_thumbnail(
        hook_text="RUST SIMD SPEED",
        sub_text="CapCut AI Video Studio",
        output_path=out,
        width=1080,
        height=1920,
        is_vertical=True
    )
    assert out.exists()
    img = Image.open(out)
    assert img.size == (1080, 1920)

