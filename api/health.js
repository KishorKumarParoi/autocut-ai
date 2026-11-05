export default function handler(req, res) {
  res.setHeader("Cache-Control", "no-cache, no-store, must-revalidate");
  res.setHeader("Access-Control-Allow-Origin", "*");
  res.setHeader("Access-Control-Allow-Methods", "GET, OPTIONS");

  if (req.method === "OPTIONS") {
    return res.status(200).end();
  }

  return res.status(200).json({
    status: "ok",
    service: "AutoCut AI Enterprise Studio",
    version: "2.4.0",
    engine: "Vercel Serverless Edge / Web DSP Compositor",
    presets_supported: [
      "instagram_reels",
      "youtube_shorts",
      "tiktok",
      "linkedin",
      "x",
      "youtube"
    ],
    audio_ducking: "Dynamic Sidechain DSP (-18dB speech duck)",
    karaoke_format: "Advanced SubStation Alpha (ASS) \k Kinetic Bounce",
    timestamp: new Date().toISOString()
  });
}

