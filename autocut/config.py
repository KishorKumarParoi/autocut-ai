"""
AutoCut AI — Global Configuration & Platform Presets
Pydantic v2 Settings for encoding parameters, aspect ratios, and models.
"""

from enum import Enum
from pathlib import Path
from pydantic import BaseModel, Field
from pydantic_settings import BaseSettings, SettingsConfigDict


class Platform(str, Enum):
    YOUTUBE = "youtube"
    INSTAGRAM_REELS = "instagram_reels"
    TIKTOK = "tiktok"
    YOUTUBE_SHORTS = "youtube_shorts"
    LINKEDIN = "linkedin"
    FACEBOOK = "facebook"
    X = "x"


class AspectRatio(str, Enum):
    LANDSCAPE_16_9 = "16:9"
    PORTRAIT_9_16 = "9:16"
    SQUARE_1_1 = "1:1"
    PORTRAIT_4_5 = "4:5"


class PlatformPreset(BaseModel):
    name: str
    aspect_ratio: AspectRatio
    width: int
    height: int
    target_fps: int = 30
    video_bitrate: str = "6000k"
    audio_bitrate: str = "192k"
    lufs_target: float = -14.0  # EBU R128 standard
    max_duration_seconds: int = 60
    has_kinetic_subtitles: bool = True
    has_top_banner: bool = False
    has_progress_bar: bool = False


# Enterprise Platform Presets
PLATFORM_PRESETS: dict[Platform, PlatformPreset] = {
    Platform.YOUTUBE: PlatformPreset(
        name="YouTube Long-Form (Master)",
        aspect_ratio=AspectRatio.LANDSCAPE_16_9,
        width=1920,
        height=1080,
        target_fps=60,
        video_bitrate="12000k",
        audio_bitrate="256k",
        lufs_target=-14.0,
        max_duration_seconds=7200,
        has_kinetic_subtitles=False,
    ),
    Platform.INSTAGRAM_REELS: PlatformPreset(
        name="Instagram Reels (Viral 9:16)",
        aspect_ratio=AspectRatio.PORTRAIT_9_16,
        width=1080,
        height=1920,
        target_fps=30,
        video_bitrate="8000k",
        audio_bitrate="192k",
        lufs_target=-14.0,
        max_duration_seconds=90,
        has_kinetic_subtitles=True,
    ),
    Platform.TIKTOK: PlatformPreset(
        name="TikTok Viral Video",
        aspect_ratio=AspectRatio.PORTRAIT_9_16,
        width=1080,
        height=1920,
        target_fps=30,
        video_bitrate="8000k",
        audio_bitrate="192k",
        lufs_target=-14.0,
        max_duration_seconds=180,
        has_kinetic_subtitles=True,
    ),
    Platform.YOUTUBE_SHORTS: PlatformPreset(
        name="YouTube Shorts",
        aspect_ratio=AspectRatio.PORTRAIT_9_16,
        width=1080,
        height=1920,
        target_fps=60,
        video_bitrate="8500k",
        audio_bitrate="192k",
        lufs_target=-14.0,
        max_duration_seconds=60,
        has_kinetic_subtitles=True,
    ),
    Platform.LINKEDIN: PlatformPreset(
        name="LinkedIn Executive Feed",
        aspect_ratio=AspectRatio.SQUARE_1_1,
        width=1080,
        height=1080,
        target_fps=30,
        video_bitrate="5000k",
        audio_bitrate="160k",
        lufs_target=-16.0,
        max_duration_seconds=120,
        has_kinetic_subtitles=True,
        has_top_banner=True,
        has_progress_bar=True,
    ),
    Platform.FACEBOOK: PlatformPreset(
        name="Facebook Video Feed",
        aspect_ratio=AspectRatio.PORTRAIT_4_5,
        width=1080,
        height=1350,
        target_fps=30,
        video_bitrate="6000k",
        audio_bitrate="192k",
        lufs_target=-14.0,
        max_duration_seconds=300,
        has_kinetic_subtitles=True,
        has_top_banner=True,
    ),
    Platform.X: PlatformPreset(
        name="X / Twitter High Retention",
        aspect_ratio=AspectRatio.SQUARE_1_1,
        width=1080,
        height=1080,
        target_fps=30,
        video_bitrate="5500k",
        audio_bitrate="160k",
        lufs_target=-14.0,
        max_duration_seconds=140,
        has_kinetic_subtitles=True,
    ),
}


class Settings(BaseSettings):
    app_name: str = "AutoCut AI"
    environment: str = "production"
    debug: bool = False
    
    # Storage Paths
    base_dir: Path = Path(__file__).resolve().parent.parent
    upload_dir: Path = base_dir / "storage" / "uploads"
    output_dir: Path = base_dir / "storage" / "exports"
    temp_dir: Path = base_dir / "storage" / "temp"
    thumbnails_dir: Path = base_dir / "storage" / "thumbnails"
    assets_dir: Path = base_dir / "autocut" / "assets"
    
    # Audio & Subtitle styling
    karaoke_active_color: str = "&H00E5FF&"    # Neon Cyan (#00E5FF)
    karaoke_primary_color: str = "&H00FFFFFF&"  # Pure White
    karaoke_outline_color: str = "&H00000000&"  # Black Outline
    karaoke_font_size: int = 54
    karaoke_font_name: str = "Arial Black"
    
    # Audio ducking
    ducking_speech_threshold: float = -28.0  # dB
    ducking_attenuation_db: float = -18.0     # Reduce BGM by 18dB during voice
    
    # API & Workers
    api_host: str = "0.0.0.0"
    api_port: int = 8000
    cors_origins: list[str] = ["*"]

    model_config = SettingsConfigDict(env_prefix="AUTOCUT_")


settings = Settings()

# Ensure directories exist
for path in [settings.upload_dir, settings.output_dir, settings.temp_dir, settings.thumbnails_dir]:
    path.mkdir(parents=True, exist_ok=True)
