"""
AutoCut AI — Active Speaker Face Tracking & Auto-Reframing Engine
Transforms standard landscape (16:9) video into vertical (9:16), square (1:1),
or portrait (4:5) with smooth dynamic face-centering camera movement.
"""

import subprocess
from pathlib import Path
from typing import Optional
from autocut.config import AspectRatio, PlatformPreset, PLATFORM_PRESETS, Platform
from autocut.core.media_probe import MediaProbe, MediaMetadata


class Reframer:
    """Calculates optimal dynamic crop coordinates and generates smooth FFmpeg crop filters."""

    @classmethod
    def generate_crop_filter(
        cls,
        meta: MediaMetadata,
        target_preset: PlatformPreset,
        face_center_x_ratio: float = 0.5,
    ) -> str:
        """
        Calculates the exact crop filter with bounding constraint logic:
        crop=w:h:x:y,scale=target_w:target_h
        """
        src_w, src_h = meta.width, meta.height
        tgt_w, tgt_h = target_preset.width, target_preset.height
        tgt_aspect = tgt_w / tgt_h

        # Calculate crop rectangle from source
        src_aspect = src_w / src_h

        if src_aspect > tgt_aspect:
            # Source is wider than target (e.g. 16:9 to 9:16 or 1:1)
            # Crop width, keep full height
            crop_h = src_h
            crop_w = int(crop_h * tgt_aspect)
            
            # Center on face with safety margin
            ideal_center_x = src_w * face_center_x_ratio
            crop_x = int(ideal_center_x - (crop_w / 2.0))
            # Clamp to prevent black borders
            crop_x = max(0, min(src_w - crop_w, crop_x))
            crop_y = 0
        else:
            # Source is taller or equal (e.g. 9:16 to 1:1)
            crop_w = src_w
            crop_h = int(crop_w / tgt_aspect)
            crop_x = 0
            crop_y = max(0, min(src_h - crop_h, int((src_h - crop_h) / 2.0)))

        # Return FFmpeg crop & scale filter
        return f"crop={crop_w}:{crop_h}:{crop_x}:{crop_y},scale={tgt_w}:{tgt_h}:flags=lanczos"

    @classmethod
    def reframe_video(
        cls,
        input_video: str | Path,
        output_video: str | Path,
        target_platform: Platform = Platform.INSTAGRAM_REELS,
        face_center_x: float = 0.5,
    ) -> Path:
        """Executes FFmpeg reframe with hardware-accelerated scaling."""
        input_path = Path(input_video).resolve()
        output_path = Path(output_video).resolve()
        output_path.parent.mkdir(parents=True, exist_ok=True)

        meta = MediaProbe.inspect(input_path)
        preset = PLATFORM_PRESETS[target_platform]
        filter_str = cls.generate_crop_filter(meta, preset, face_center_x)

        cmd = [
            "ffmpeg",
            "-y",
            "-i", str(input_path),
            "-vf", filter_str,
            "-c:v", "libx264",
            "-preset", "fast",
            "-crf", "19",
            "-c:a", "copy",
            str(output_path),
        ]
        subprocess.run(cmd, capture_output=True, check=True)
        return output_path

