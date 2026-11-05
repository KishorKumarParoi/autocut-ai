export default function handler(req, res) {
  res.setHeader("Access-Control-Allow-Origin", "*");
  const { title = "SCALE OR DIE", format = "16:9" } = req.query;

  const isVertical = format === "9:16";
  const width = isVertical ? 1080 : 1920;
  const height = isVertical ? 1920 : 1080;

  return res.status(200).json({
    format,
    width,
    height,
    title,
    theme: "Vantage Retro / 80s Synthwave",
    palette: {
      background_top: "#0d0221",
      background_bottom: "#240046",
      sun_top: "#ff007f",
      sun_bottom: "#ffbe0b",
      grid_lines: "#00e5ff",
      text_glow: "#00e5ff",
      badge_bg: "rgba(255, 0, 127, 0.3)"
    },
    wireframe_grid: {
      horizon_ratio: 0.58,
      vertical_lines: 24,
      horizontal_lines: 16
    },
    scanlines: {
      interval_px: 6,
      opacity: 0.15
    }
  });
}

