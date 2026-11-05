export default async function handler(req, res) {
  res.setHeader("Access-Control-Allow-Origin", "*");
  res.setHeader("Access-Control-Allow-Methods", "POST, GET, OPTIONS");
  res.setHeader("Access-Control-Allow-Headers", "Content-Type");

  if (req.method === "OPTIONS") {
    return res.status(200).end();
  }

  let text = "AI Video Editing is completely broken. Watch how we scale viral video workflows 50x faster with autonomous reframing, kinetic subtitles, and synthwave ducking.";
  if (req.method === "POST" && req.body) {
    const body = typeof req.body === "string" ? JSON.parse(req.body) : req.body;
    if (body.text) text = body.text;
    if (body.title) text = body.title + " " + text;
  }

  // Virality Heuristic Scoring Engine
  const words = text.split(/\s+/).filter(Boolean);
  const wordCount = words.length;

  const powerWords = [
    "secret", "insane", "hacks", "proven", "scale", "viral", "money", "future", 
    "breakthrough", "transform", "fast", "speed", "unleash", "architect", "expert",
    "stop", "shocking", "million", "ultimate", "mastery"
  ];
  
  const foundPowerWords = words.filter(w => powerWords.includes(w.toLowerCase().replace(/[^a-z]/g, "")));
  
  let score = 70;
  score += Math.min(foundPowerWords.length * 6, 20);
  if (text.includes("?") || text.toLowerCase().includes("how") || text.toLowerCase().includes("why")) {
    score += 6;
  }
  if (wordCount >= 10 && wordCount <= 40) {
    score += 4;
  }
  score = Math.min(Math.max(score, 65), 98);

  const hookKeywords = ["SCALE OR DIE", "AI UNLEASHED", "STOP SCROLLING", "VIRAL IN 60S", "FUTURE IS NOW", "DON'T MISS THIS"];
  const thumbnailHook = hookKeywords[Math.floor(Math.random() * hookKeywords.length)];

  const responseData = {
    virality_score: score,
    hook_title: words.slice(0, 8).join(" ") + (wordCount > 8 ? "..." : ""),
    thumbnail_hook_3_words: thumbnailHook,
    power_words_detected: foundPowerWords,
    estimated_watch_retention_rate: `${Math.floor(score * 0.85)}%`,
    platform_copy: {
      instagram_reels: {
        caption: `Stop wasting 4 hours editing reels manually ⏳⚡\n\nAutoCut AI reframes to 9:16, burns kinetic karaoke captions, and adds retro synth ducking in seconds.\n\n👇 Drop "AUTOCUT" below and I'll send you the architecture blueprint!`,
        hashtags: ["#AIVideo", "#VideoEditing", "#ContentCreator", "#InstagramReels", "#ViralHacks", "#CapCutAI", "#VideoAutomation"]
      },
      youtube_shorts: {
        title: `${thumbnailHook} — How AI Video Editing Just Replaced 10 Freelancers 🤯 #Shorts`,
        description: `Autonomous video reframing, kinetic subtitles, and synthwave audio ducking built for creators. Check kishor.tech for full engineering specs.`,
        tags: ["shorts", "ai video editor", "video editing hacks", "content creator tools", "viral shorts"]
      },
      tiktok: {
        caption: `I let an AI edit my video and this happened... 💀🔥 #${thumbnailHook.replace(/\s+/g, "").toLowerCase()} #aieditor #editingtips #techtok`,
        sound_recommendation: "80s Retro Synthwave Neon Waves (Ducked -18dB)"
      },
      linkedin: {
        headline: "Why the modern Creator Economy is shifting to Autonomous Video Pipelines 🚀",
        body: `The highest ROI skill today is distribution velocity.

By automating video reframing, karaoke subtitle synchronization, and intelligent acoustic ducking, engineering teams can cut media production cycles from 3 hours to 15 seconds.

Full production blueprint & live studio: kishor.tech`,
        hashtags: ["#ArtificialIntelligence", "#Productivity", "#CreatorEconomy", "#VideoProduction", "#TechLeadership"]
      },
      x_twitter: {
        tweet: `The future of short-form video editing just dropped:

✅ Automatic 9:16 reframing
✅ Kinetic SubStation Alpha karaoke captions
✅ Dynamic -18dB synthwave ducking
✅ Vantage Retro 80s thumbnails

Try it live: https://autocut-ai.vercel.app 🚀`
      }
    }
  };

  return res.status(200).json(responseData);
}

