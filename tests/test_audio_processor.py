"""
Unit Tests for Audio Processor & DSP Pipeline
"""

from pathlib import Path
from autocut.core.audio_processor import AudioProcessor


def test_synthetic_bgm_generation(tmp_path):
    bgm = tmp_path / "test_synthwave.wav"
    out = AudioProcessor.generate_synthetic_synthwave_bgm(bgm, duration_seconds=3.0)
    assert out.exists()
    assert out.stat().st_size > 1000


def test_loudness_normalization(tmp_path):
    bgm = tmp_path / "raw.wav"
    norm = tmp_path / "norm.wav"
    AudioProcessor.generate_synthetic_synthwave_bgm(bgm, duration_seconds=2.0)
    out = AudioProcessor.normalize_loudness(bgm, norm, target_lufs=-14.0)
    assert out.exists()

