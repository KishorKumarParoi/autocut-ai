"""
AutoCut AI — Kinetic Karaoke Subtitle Engine
Generates CapCut / Alex Hormozi style dynamic animated word-by-word karaoke subtitles.
Outputs stylized ASS (Advanced SubStation Alpha) scripts with bouncing color highlights.
"""

from pathlib import Path
from autocut.config import settings
from autocut.core.transcriber import TranscriptionResult, WordToken


# Keyword to emoji mapping for viral kinetic animation
EMOJI_TRIGGERS = {
    "speed": "⚡",
    "faster": "⚡",
    "money": "💰",
    "dollar": "💵",
    "million": "💎",
    "cost": "📉",
    "scale": "🚀",
    "grow": "📈",
    "fire": "🔥",
    "hot": "🔥",
    "system": "⚙️",
    "code": "💻",
    "architecture": "🏛️",
    "rust": "🦀",
    "python": "🐍",
    "secret": "🤫",
    "warning": "⚠️",
    "ai": "🤖",
    "bot": "🤖",
}


class SubtitleEngine:
    """Generates broadcast-grade kinetic karaoke subtitles in ASS format."""

    @classmethod
    def generate_ass_script(
        cls,
        transcript: TranscriptionResult,
        output_ass_path: str | Path,
        video_width: int = 1080,
        video_height: int = 1920,
        words_per_batch: int = 4,
    ) -> Path:
        """
        Creates an ASS script where current active word is highlighted in glowing gold/cyan,
        with black outline stroke and drop shadow.
        """
        output_path = Path(output_ass_path).resolve()
        output_path.parent.mkdir(parents=True, exist_ok=True)

        header = f"""[Script Info]
Title: AutoCut AI Kinetic Karaoke Subtitles
ScriptType: v4.00+
PlayResX: {video_width}
PlayResY: {video_height}
ScaledBorderAndShadow: yes

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: Default,{settings.karaoke_font_name},{settings.karaoke_font_size},{settings.karaoke_primary_color},{settings.karaoke_active_color},{settings.karaoke_outline_color},&H64000000&,1,0,0,0,100,100,1,0,1,5.0,3.0,2,40,40,{int(video_height * 0.28)},1
Style: Highlight,{settings.karaoke_font_name},{int(settings.karaoke_font_size * 1.1)},{settings.karaoke_active_color},{settings.karaoke_primary_color},{settings.karaoke_outline_color},&H64000000&,1,0,0,0,105,105,1,0,1,6.0,4.0,2,40,40,{int(video_height * 0.28)},1

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
"""
        events = []
        all_words = transcript.all_words

        if not all_words:
            # Fallback single event
            events.append("Dialogue: 0,0:00:00.00,0:00:05.00,Default,,0,0,0,,AutoCut AI Kinetic Engine")
        else:
            # Group into chunks of 3-4 words for fast modern TikTok/Reels pacing
            for i in range(0, len(all_words), words_per_batch):
                batch = all_words[i : i + words_per_batch]
                if not batch:
                    continue
                batch_start_ms = batch[0].start_ms
                batch_end_ms = batch[-1].end_ms

                # For each word in the batch, generate a frame where that word is active/highlighted
                for active_idx, target_word in enumerate(batch):
                    t_start = cls._ms_to_ass_time(target_word.start_ms)
                    t_end = cls._ms_to_ass_time(target_word.end_ms)

                    # Build text line with active word highlighted
                    text_parts = []
                    for w_idx, w in enumerate(batch):
                        word_str = w.word.upper()
                        # Check emoji
                        clean_word = w.word.lower().strip(",.!?")
                        emoji = EMOJI_TRIGGERS.get(clean_word, "")
                        display_text = f"{word_str} {emoji}".strip()

                        if w_idx == active_idx:
                            # Highlighted word with glowing color and slight scale
                            text_parts.append(r"{\c&H00E5FF&\t(0,80,\fscx112\fscy112)}" + display_text + r"{\r}")
                        else:
                            # Inactive words in batch (crisp white)
                            text_parts.append(r"{\c&H00FFFFFF&}" + display_text + r"{\r}")

                    line_text = " ".join(text_parts)
                    events.append(f"Dialogue: 0,{t_start},{t_end},Default,,0,0,0,,{line_text}")

        script_content = header + "\n".join(events) + "\n"
        output_path.write_text(script_content, encoding="utf-8")
        return output_path

    @staticmethod
    def _ms_to_ass_time(ms: int) -> str:
        """Converts milliseconds into ASS timestamp format: H:MM:SS.cs"""
        hours = ms // 3600000
        ms %= 3600000
        minutes = ms // 60000
        ms %= 60000
        seconds = ms // 1000
        centiseconds = (ms % 1000) // 10
        return f"{hours}:{minutes:02d}:{seconds:02d}.{centiseconds:02d}"

    @classmethod
    def generate_srt(cls, transcript: TranscriptionResult, output_srt_path: str | Path) -> Path:
        """Generates standard clean SRT for accessibility and closed captions."""
        output_path = Path(output_srt_path).resolve()
        output_path.parent.mkdir(parents=True, exist_ok=True)

        lines = []
        for idx, s in enumerate(transcript.segments, start=1):
            t_start = cls._sec_to_srt_time(s.start_seconds)
            t_end = cls._sec_to_srt_time(s.end_seconds)
            lines.append(f"{idx}\n{t_start} --> {t_end}\n{s.text}\n")

        output_path.write_text("\n".join(lines), encoding="utf-8")
        return output_path

    @staticmethod
    def _sec_to_srt_time(seconds: float) -> str:
        ms = int(seconds * 1000)
        h = ms // 3600000
        ms %= 3600000
        m = ms // 60000
        ms %= 60000
        s = ms // 1000
        ms %= 1000
        return f"{h:02d}:{m:02d}:{s:02d},{ms:03d}"

