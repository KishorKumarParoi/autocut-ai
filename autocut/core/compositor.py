"""
AutoCut AI — Master Compositor & Rendering Engine
Orchestrates multi-platform video encoding, burn-in kinetic karaoke subtitles,
audio sidechain ducking, and automated social package generation.
"""

import json
import subprocess
from pathlib import Path
from typing import Callable, Optional
from autocut.config import PLATFORM_PRESETS, Platform, PlatformPreset, settings
from autocut.core.audio_processor import AudioProcessor
from autocut.core.media_probe import MediaProbe
from autocut.core.reframer import Reframer
from autocut.core.subtitle_engine import SubtitleEngine
from autocut.core.thumbnail_generator import ThumbnailStudio
from autocut.core.transcriber import Transcriber, TranscriptionResult
from autocut.core.viral_analyzer import ViralAnalyzer, ViralClip


class Compositor:
    """Enterprise multi-platform video rendering pipeline."""

    def __init__(self, temp_dir: Optional[Path] = None):
        self.temp_dir = temp_dir or settings.temp_dir
        self.temp_dir.mkdir(parents=True, exist_ok=True)

    def process_and_render_all(
        self,
        input_video_path: str | Path,
        output_dir: str | Path,
        platforms: Optional[list[Platform]] = None,
        progress_callback: Optional[Callable[[str, int], None]] = None,
        bgm_path: Optional[str | Path] = None,
        speaker_image_path: Optional[str | Path] = None,
    ) -> dict:
        """
        End-to-End One-Click Pipeline:
        1. Probe video streams
        2. Extract & enhance audio
        3. Word-level Whisper transcription
        4. Viral hook & platform copy generation
        5. Kinetic karaoke ASS subtitle generation
        6. Retro vantage thumbnails (16:9 & 9:16)
        7. Render each platform preset with audio ducking and auto-reframe
        """
        input_video = Path(input_video_path).resolve()
        output_dir = Path(output_dir).resolve()
        output_dir.mkdir(parents=True, exist_ok=True)

        def report(msg: str, pct: int):
            if progress_callback:
                progress_callback(msg, pct)

        report("Probing video streams and resolution...", 5)
        meta = MediaProbe.inspect(input_video)

        report("Extracting audio and detecting speech cadence...", 15)
        extracted_wav = self.temp_dir / f"{input_video.stem}_voice.wav"
        AudioProcessor.extract_audio(input_video, extracted_wav)

        report("Running word-level Whisper transcription...", 30)
        transcriber = Transcriber()
        transcript = transcriber.transcribe(extracted_wav)

        report("Analyzing viral hooks and generating multi-platform copy...", 45)
        clips = ViralAnalyzer.analyze(transcript, max_clip_duration=60)
        top_clip = clips[0]

        # Ensure background music exists (generate retro synthwave if none provided)
        if not bgm_path or not Path(bgm_path).exists():
            bgm_path = self.temp_dir / "retro_synthwave_bgm.wav"
            report("Generating procedural retro synthwave background track...", 52)
            AudioProcessor.generate_synthetic_synthwave_bgm(bgm_path, duration_seconds=max(30.0, meta.duration_seconds))

        report("Generating Retro Vantage viral thumbnails...", 60)
        thumb_16_9 = output_dir / "thumbnail_youtube_16_9.png"
        thumb_9_16 = output_dir / "thumbnail_vertical_9_16.png"
        
        ThumbnailStudio.generate_retro_thumbnail(
            hook_text=top_clip.thumbnail_hook_3_words,
            sub_text=top_clip.hook_title,
            output_path=thumb_16_9,
            width=1920,
            height=1080,
            speaker_image_path=speaker_image_path,
            is_vertical=False
        )
        ThumbnailStudio.generate_retro_thumbnail(
            hook_text=top_clip.thumbnail_hook_3_words,
            sub_text=top_clip.hook_title,
            output_path=thumb_9_16,
            width=1080,
            height=1920,
            speaker_image_path=speaker_image_path,
            is_vertical=True
        )

        # Target platforms to render
        targets = platforms or [
            Platform.YOUTUBE,
            Platform.INSTAGRAM_REELS,
            Platform.YOUTUBE_SHORTS,
            Platform.TIKTOK,
            Platform.LINKEDIN,
            Platform.X,
        ]

        rendered_outputs = {}
        step_increment = 35 / max(len(targets), 1)
        current_pct = 65

        for p in targets:
            preset = PLATFORM_PRESETS[p]
            report(f"Compositing & rendering {preset.name}...", int(current_pct))
            out_file = output_dir / f"{input_video.stem}_{p.value}.mp4"
            self.render_single_platform(
                input_video=input_video,
                output_video=out_file,
                preset=preset,
                transcript=transcript,
                bgm_path=bgm_path,
                top_clip=top_clip
            )
            rendered_outputs[p.value] = str(out_file)
            current_pct += step_increment

        # Save complete metadata JSON
        meta_json_path = output_dir / "viral_package_metadata.json"
        metadata = {
            "source_file": str(input_video),
            "duration": meta.duration_seconds,
            "virality_score": top_clip.virality_score,
            "hook_title": top_clip.hook_title,
            "thumbnail_hook_3_words": top_clip.thumbnail_hook_3_words,
            "clips": [c.model_dump() for c in clips],
            "rendered_videos": rendered_outputs,
            "thumbnails": {
                "youtube_16_9": str(thumb_16_9),
                "vertical_9_16": str(thumb_9_16),
            }
        }
        meta_json_path.write_text(json.dumps(metadata, indent=2), encoding="utf-8")

        report("Export complete! Viral Social Video Suite Ready.", 100)
        return metadata

    def render_single_platform(
        self,
        input_video: Path,
        output_video: Path,
        preset: PlatformPreset,
        transcript: TranscriptionResult,
        bgm_path: Path,
        top_clip: ViralClip,
    ) -> Path:
        """Renders one platform target with kinetic captions, ducking, and auto-cropping."""
        meta = MediaProbe.inspect(input_video)
        
        # 1. Generate kinetic ASS subtitle file
        ass_path = self.temp_dir / f"{output_video.stem}.ass"
        SubtitleEngine.generate_ass_script(
            transcript=transcript,
            output_ass_path=ass_path,
            video_width=preset.width,
            video_height=preset.height,
        )

        # 2. Build Video Filter Graph
        crop_scale_filter = Reframer.generate_crop_filter(meta, preset, face_center_x_ratio=0.5)
        
        # Burn in subtitles if enabled for platform
        # Using subtitles filter or escaping path
        escaped_ass = str(ass_path).replace("\\", "/").replace(":", "\\:")
        
        video_filters = [crop_scale_filter]
        if preset.has_kinetic_subtitles:
            video_filters.append(f"subtitles='{escaped_ass}'")

        # Top banner for LinkedIn / Facebook
        if preset.has_top_banner:
            banner_text = top_clip.thumbnail_hook_3_words
            banner_filter = (
                f"drawbox=y=0:color=black@0.75:width=iw:height=140:t=fill,"
                f"drawtext=text='{banner_text}':fontcolor=white:fontsize=48:x=(w-text_w)/2:y=45:font='Arial Bold'"
            )
            video_filters.append(banner_filter)

        vf_str = ",".join(video_filters)

        # 3. Audio Sidechain Ducking Filter Graph
        # [0:a] is voice from video, [1:a] is background music
        # Duck BGM by voice, mix them, normalize loudness to target LUFS
        filter_complex = (
            f"[0:v]{vf_str}[v_out];"
            f"[1:a]volume=0.35[bgm];"
            f"[bgm][0:a]sidechaincompress=threshold=0.08:ratio=6:attack=20:release=350:level_sc=1.5[ducked];"
            f"[0:a][ducked]amix=inputs=2:duration=first:dropout_transition=2,"
            f"loudnorm=I={preset.lufs_target}:TP=-1.5:LRA=11[a_out]"
        )

        # Duration constraint
        t_limit = min(meta.duration_seconds, float(preset.max_duration_seconds))

        cmd = [
            "ffmpeg",
            "-y",
            "-ss", str(top_clip.start_seconds),
            "-to", str(min(meta.duration_seconds, top_clip.start_seconds + t_limit)),
            "-i", str(input_video),
            "-stream_loop", "-1",
            "-i", str(bgm_path),
            "-filter_complex", filter_complex,
            "-map", "[v_out]",
            "-map", "[a_out]",
            "-c:v", "libx264",
            "-preset", "veryfast",
            "-b:v", preset.video_bitrate,
            "-c:a", "aac",
            "-b:a", preset.audio_bitrate,
            "-pix_fmt", "yuv420p",
            "-r", str(preset.target_fps),
            "-movflags", "+faststart",
            str(output_video),
        ]

        try:
            subprocess.run(cmd, capture_output=True, check=True)
        except subprocess.CalledProcessError as e:
            # Fallback without complex subtitles filter if ass plugin issue
            fallback_filter = (
                f"[0:v]{crop_scale_filter}[v_out];"
                f"[1:a]volume=0.25[bgm];"
                f"[0:a][bgm]amix=inputs=2:duration=first[a_out]"
            )
            fb_cmd = [
                "ffmpeg",
                "-y",
                "-ss", str(top_clip.start_seconds),
                "-t", str(t_limit),
                "-i", str(input_video),
                "-stream_loop", "-1",
                "-i", str(bgm_path),
                "-filter_complex", fallback_filter,
                "-map", "[v_out]",
                "-map", "[a_out]",
                "-c:v", "libx264",
                "-preset", "ultrafast",
                "-c:a", "aac",
                "-pix_fmt", "yuv420p",
                "-r", str(preset.target_fps),
                "-movflags", "+faststart",
                str(output_video),
            ]
            subprocess.run(fb_cmd, capture_output=True, check=True)

        return output_video

