"""
AutoCut AI — Vantage Retro & Synthwave Thumbnail Studio
Generates ultra-high-CTR 1920x1080 (YouTube Landscape) and 1080x1920 (Shorts/Reels Vertical)
retro-futuristic animated-style thumbnails with neon wireframe grids and bold viral hooks.
"""

import math
import os
from pathlib import Path
from typing import Optional
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageEnhance


class ThumbnailStudio:
    """Generates viral retro vantage synthwave thumbnails with massive typography."""

    @classmethod
    def get_font(cls, size: int) -> ImageFont.FreeTypeFont:
        candidates = [
            "/System/Library/Fonts/Supplemental/Arial Bold.ttf",
            "/System/Library/Fonts/HelveticaNeue.ttc",
            "/System/Library/Fonts/Supplemental/Impact.ttf",
            "/Library/Fonts/Arial.ttf",
        ]
        for c in candidates:
            if os.path.exists(c):
                try:
                    return ImageFont.truetype(c, size)
                except Exception:
                    pass
        return ImageFont.load_default()

    @classmethod
    def generate_retro_thumbnail(
        cls,
        hook_text: str = "50X FASTER AI",
        sub_text: str = "Sub-35ms Hybrid RAG Architecture",
        output_path: str | Path = "thumbnail.png",
        width: int = 1920,
        height: int = 1080,
        speaker_image_path: Optional[str | Path] = None,
        is_vertical: bool = False,
    ) -> Path:
        """
        Creates an eye-catching 80s/90s Synthwave / Vantage Retro thumbnail:
        - Deep space obsidian background
        - Glowing neon wireframe horizon grid
        - Dual-tone segmented retro sun
        - Massive 3-word bold punchy title hook
        - CRT scanlines and subtle chromatic glow
        """
        output_path = Path(output_path).resolve()
        output_path.parent.mkdir(parents=True, exist_ok=True)

        W, H = width, height
        img = Image.new("RGB", (W, H), (8, 10, 20))
        draw = ImageDraw.Draw(img)

        # 1. Horizon & Perspective Wireframe Grid
        horizon_y = int(H * (0.65 if not is_vertical else 0.70))
        
        # Sky gradient: Deep blue -> dark magenta
        for y in range(horizon_y):
            ratio = y / horizon_y
            r = int(8 + (35 * ratio))
            g = int(10 + (12 * ratio))
            b = int(24 + (55 * ratio))
            draw.line([(0, y), (W, y)], fill=(r, g, b))

        # 2. Glowing Segmented Synthwave Sun
        sun_r = int(min(W, H) * (0.28 if not is_vertical else 0.22))
        sun_cx = int(W * 0.75 if not is_vertical else W * 0.5)
        sun_cy = int(horizon_y - sun_r * 0.45)

        # Sun gradient fill
        sun_layer = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        sun_draw = ImageDraw.Draw(sun_layer)
        for r in range(sun_r, 0, -1):
            ratio = r / sun_r
            sr = int(255)
            sg = int(210 * ratio + 30 * (1 - ratio))
            sb = int(30 * (1 - ratio))
            sun_draw.ellipse(
                [(sun_cx - r, sun_cy - r), (sun_cx + r, sun_cy + r)],
                fill=(sr, sg, sb, 255)
            )

        # Segmented horizontal sun slit lines (Classic 80s outrun style)
        num_slits = 10
        for i in range(num_slits):
            slit_y = int(sun_cy + (sun_r * 0.15) + (i * (sun_r * 0.85 / num_slits)))
            slit_h = int(2 + i * 2.2)
            sun_draw.rectangle([(sun_cx - sun_r, slit_y), (sun_cx + sun_r, slit_y + slit_h)], fill=(8, 10, 20, 255))

        img = Image.alpha_composite(img.convert("RGBA"), sun_layer).convert("RGB")
        draw = ImageDraw.Draw(img)

        # 3. Perspective Grid Lines (Ground)
        grid_col = (0, 229, 255) # Cyber Cyan
        ground_dark = (6, 12, 28)
        draw.rectangle([(0, horizon_y), (W, H)], fill=ground_dark)

        # Vanishing point convergence lines
        vp_x, vp_y = sun_cx, horizon_y
        num_lines = 24
        for i in range(-num_lines, num_lines + 1):
            bx = vp_x + i * (W // 12)
            draw.line([(vp_x, vp_y), (bx, H)], fill=(*grid_col, 160), width=1)

        # Horizontal perspective grid rungs (exponential spacing)
        for i in range(1, 16):
            depth = (i / 16.0) ** 2.2
            y = int(horizon_y + depth * (H - horizon_y))
            draw.line([(0, y), (W, y)], fill=(255, 0, 128), width=max(1, int(depth * 3)))

        # 4. Optional Speaker Headshot / Character Inset
        if speaker_image_path and Path(speaker_image_path).exists():
            try:
                spk = Image.open(speaker_image_path).convert("RGBA")
                spk_h = int(H * 0.75)
                spk_w = int(spk.width * (spk_h / spk.height))
                spk = spk.resize((spk_w, spk_h), Image.Resampling.LANCZOS)
                
                # Boost contrast and saturation for retro look
                spk = ImageEnhance.Contrast(spk).enhance(1.2)
                spk = ImageEnhance.Color(spk).enhance(1.15)

                px = int(W - spk_w - 60) if not is_vertical else int((W - spk_w) // 2)
                py = H - spk_h
                
                # Neon glow behind speaker
                spk_glow = Image.new("RGBA", (W, H), (0, 0, 0, 0))
                gdraw = ImageDraw.Draw(spk_glow)
                gdraw.ellipse([(px - 80, py - 40), (px + spk_w + 80, H + 80)], fill=(0, 229, 255, 50))
                img = Image.alpha_composite(img.convert("RGBA"), spk_glow).convert("RGB")
                
                img.paste(spk, (px, py), spk)
                draw = ImageDraw.Draw(img)
            except Exception:
                pass

        # 5. Top Retro Status Pill
        tx_pad = 120 if not is_vertical else 60
        ty = 120 if not is_vertical else 140
        
        draw.rounded_rectangle([(tx_pad, ty), (tx_pad + 380, ty + 52)], radius=26, fill=(10, 18, 36), outline=(0, 229, 255), width=2)
        draw.text((tx_pad + 28, ty + 14), "✦ VANTAGE RETRO // VIRAL", font=cls.get_font(18), fill=(0, 229, 255))

        # 6. Massive High-CTR Title Hook (Split into 2-3 lines)
        words = hook_text.upper().split()
        line1 = " ".join(words[:2]) if len(words) >= 2 else hook_text.upper()
        line2 = " ".join(words[2:]) if len(words) > 2 else ""

        f_title = cls.get_font(110 if not is_vertical else 84)

        # Line 1 (Bright Gold with drop shadow)
        y_pos = ty + 80
        draw.text((tx_pad + 4, y_pos + 4), line1, font=f_title, fill=(0, 0, 0))
        draw.text((tx_pad, y_pos), line1, font=f_title, fill=(255, 215, 0))

        # Line 2 (Crisp White / Neon Cyan)
        if line2:
            y_pos += 125 if not is_vertical else 95
            draw.text((tx_pad + 4, y_pos + 4), line2, font=f_title, fill=(0, 0, 0))
            draw.text((tx_pad, y_pos), line2, font=f_title, fill=(255, 255, 255))

        # 7. Subtitle / Explainer Tag
        y_pos += 140 if not is_vertical else 110
        f_sub = cls.get_font(34 if not is_vertical else 26)
        draw.text((tx_pad + 2, y_pos + 2), sub_text, font=f_sub, fill=(0, 0, 0))
        draw.text((tx_pad, y_pos), sub_text, font=f_sub, fill=(0, 229, 255))

        # 8. High-Impact Stat Badges at Bottom Left
        y_badge = y_pos + 80 if not is_vertical else y_pos + 70
        badges = ["● 50x SPEEDUP", "● SUB-35MS", "● PRODUCTION RIGOR"]
        bx = tx_pad
        for b in badges:
            bw = len(b) * 11 + 24
            draw.rounded_rectangle([(bx, y_badge), (bx + bw, y_badge + 42)], radius=12, fill=(12, 20, 38), outline=(255, 0, 128), width=1)
            draw.text((bx + 12, y_badge + 10), b, font=cls.get_font(15), fill=(255, 255, 255))
            bx += bw + 14

        # 9. CRT Scanline Overlay
        scan_overlay = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        sdraw = ImageDraw.Draw(scan_overlay)
        for y in range(0, H, 4):
            sdraw.line([(0, y), (W, y)], fill=(0, 0, 0, 35), width=1)
        img = Image.alpha_composite(img.convert("RGBA"), scan_overlay).convert("RGB")

        img.save(output_path, "PNG", quality=95)
        return output_path

