export default function handler(req, res) {
  res.setHeader("Cache-Control", "public, max-age=3600");
  res.setHeader("Access-Control-Allow-Origin", "*");

  if (req.method === "OPTIONS") {
    return res.status(200).end();
  }

  const presets = {
    instagram_reels: {
      name: "Instagram Reels",
      aspect_ratio: "9:16",
      width: 1080,
      height: 1920,
      fps: 30,
      bitrate: "8500k",
      loudness_lufs: -14.0,
      subtitle_style: {
        font: "Plus Jakarta Sans Bold",
        font_size: 44,
        primary_color: "#00E5FF", // Neon Cyan
        highlight_color: "#FBBF24", // Amber Gold
        outline_color: "#000000",
        outline_width: 3.5,
        position: "bottom-third-safe"
      },
      safe_zones: {
        top_px: 220,
        bottom_px: 340,
        sides_px: 60
      }
    },
    youtube_shorts: {
      name: "YouTube Shorts",
      aspect_ratio: "9:16",
      width: 1080,
      height: 1920,
      fps: 60,
      bitrate: "12000k",
      loudness_lufs: -14.0,
      subtitle_style: {
        font: "Plus Jakarta Sans ExtraBold",
        font_size: 46,
        primary_color: "#FFFFFF",
        highlight_color: "#00E5FF",
        outline_color: "#000000",
        outline_width: 4.0,
        position: "center-lower"
      },
      safe_zones: {
        top_px: 180,
        bottom_px: 280,
        sides_px: 60
      }
    },
    tiktok: {
      name: "TikTok Viral",
      aspect_ratio: "9:16",
      width: 1080,
      height: 1920,
      fps: 30,
      bitrate: "8000k",
      loudness_lufs: -14.0,
      subtitle_style: {
        font: "JetBrains Mono Bold",
        font_size: 42,
        primary_color: "#00E5FF",
        highlight_color: "#FB7185", // Neon Rose
        outline_color: "#000000",
        outline_width: 3.5,
        position: "middle-third"
      },
      safe_zones: {
        top_px: 160,
        bottom_px: 360,
        sides_px: 80
      }
    },
    linkedin: {
      name: "LinkedIn Executive",
      aspect_ratio: "1:1",
      width: 1080,
      height: 1080,
      fps: 30,
      bitrate: "5000k",
      loudness_lufs: -16.0,
      subtitle_style: {
        font: "Plus Jakarta Sans SemiBold",
        font_size: 36,
        primary_color: "#FFFFFF",
        highlight_color: "#38BDF8",
        outline_color: "#0F172A",
        outline_width: 3.0,
        position: "lower-third"
      },
      safe_zones: {
        top_px: 140,
        bottom_px: 140,
        sides_px: 40
      }
    },
    x: {
      name: "X / Twitter",
      aspect_ratio: "1:1",
      width: 1080,
      height: 1080,
      fps: 30,
      bitrate: "6000k",
      loudness_lufs: -14.0,
      subtitle_style: {
        font: "Plus Jakarta Sans Bold",
        font_size: 38,
        primary_color: "#FFFFFF",
        highlight_color: "#FBBF24",
        outline_color: "#000000",
        outline_width: 3.0,
        position: "bottom-center"
      },
      safe_zones: {
        top_px: 80,
        bottom_px: 80,
        sides_px: 40
      }
    },
    youtube: {
      name: "YouTube Landscape Master",
      aspect_ratio: "16:9",
      width: 1920,
      height: 1080,
      fps: 30,
      bitrate: "18000k",
      loudness_lufs: -14.0,
      subtitle_style: {
        font: "Plus Jakarta Sans Bold",
        font_size: 38,
        primary_color: "#FFFFFF",
        highlight_color: "#00E5FF",
        outline_color: "#000000",
        outline_width: 3.0,
        position: "bottom-center"
      },
      safe_zones: {
        top_px: 60,
        bottom_px: 100,
        sides_px: 80
      }
    }
  };

  return res.status(200).json({
    presets,
    count: Object.keys(presets).length,
    audio_ducking: {
      attack_ms: 20,
      release_ms: 350,
      duck_reduction_db: -18.0,
      music_genre: "Retro Synthwave / Cyberpunk Chords"
    }
  });
}

