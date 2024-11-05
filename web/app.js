// AutoCut AI Studio — Client-side Orchestrator

document.addEventListener("DOMContentLoaded", () => {
  const dropZone = document.getElementById("dropZone");
  const videoInput = document.getElementById("videoInput");
  const fileInfo = document.getElementById("fileInfo");
  const processBtn = document.getElementById("processBtn");

  const badgeStatus = document.getElementById("badgeStatus");
  const stepLabel = document.getElementById("stepLabel");
  const pctLabel = document.getElementById("pctLabel");
  const progressBar = document.getElementById("progressBar");

  const viralScoreBox = document.getElementById("viralScoreBox");
  const viralScoreValue = document.getElementById("viralScoreValue");
  const viralHookText = document.getElementById("viralHookText");

  const downloadsArea = document.getElementById("downloadsArea");
  const downloadsGrid = document.getElementById("downloadsGrid");

  const thumbnailCard = document.getElementById("thumbnailCard");
  const thumb169 = document.getElementById("thumb169");
  const thumb916 = document.getElementById("thumb916");

  let selectedFile = null;
  let activeJobId = null;
  let pollInterval = null;

  // Dropzone events
  dropZone.addEventListener("click", () => videoInput.click());
  
  dropZone.addEventListener("dragover", (e) => {
    e.preventDefault();
    dropZone.classList.add("border-cyan-400");
  });

  dropZone.addEventListener("dragleave", () => {
    dropZone.classList.remove("border-cyan-400");
  });

  dropZone.addEventListener("drop", (e) => {
    e.preventDefault();
    dropZone.classList.remove("border-cyan-400");
    if (e.dataTransfer.files && e.dataTransfer.files[0]) {
      handleFileSelected(e.dataTransfer.files[0]);
    }
  });

  videoInput.addEventListener("change", (e) => {
    if (e.target.files && e.target.files[0]) {
      handleFileSelected(e.target.files[0]);
    }
  });

  function handleFileSelected(file) {
    selectedFile = file;
    const mbSize = (file.size / (1024 * 1024)).toFixed(1);
    fileInfo.textContent = `Selected: ${file.name} (${mbSize} MB)`;
    fileInfo.classList.remove("text-gray-400");
    fileInfo.classList.add("text-cyan-400", "font-bold");
  }

  // Trigger Transformation Pipeline
  processBtn.addEventListener("click", async () => {
    if (!selectedFile) {
      alert("Please select a video file first!");
      return;
    }

    // Get selected platforms
    const checked = Array.from(document.querySelectorAll('input[name="platform"]:checked')).map(el => el.value);
    if (checked.length === 0) {
      alert("Please select at least one target social platform!");
      return;
    }

    processBtn.disabled = true;
    processBtn.classList.add("opacity-50", "cursor-not-allowed");
    
    badgeStatus.textContent = "UPLOADING";
    badgeStatus.className = "text-[10px] font-mono px-2.5 py-1 rounded-full bg-cyan-900/60 text-cyan-300 font-bold uppercase animate-pulse";
    stepLabel.textContent = "Uploading video to AutoCut AI Engine...";
    progressBar.style.width = "10%";
    pctLabel.textContent = "10%";

    const formData = new FormData();
    formData.append("video", selectedFile);
    formData.append("platforms", checked.join(","));

    try {
      const res = await fetch("/api/v1/process", {
        method: "POST",
        body: formData,
      });

      if (!res.ok) {
        throw new Error(`Upload failed: ${res.statusText}`);
      }

      const data = await res.json();
      activeJobId = data.job_id;
      badgeStatus.textContent = "PROCESSING";
      badgeStatus.className = "text-[10px] font-mono px-2.5 py-1 rounded-full bg-amber-900/60 text-amber-300 font-bold uppercase animate-pulse";

      // Start Polling Job Status
      startPolling(activeJobId);
    } catch (err) {
      alert(`Error starting pipeline: ${err.message}`);
      resetUI();
    }
  });

  function startPolling(jobId) {
    if (pollInterval) clearInterval(pollInterval);

    pollInterval = setInterval(async () => {
      try {
        const res = await fetch(`/api/v1/status/${jobId}`);
        if (!res.ok) return;

        const data = await res.json();
        
        stepLabel.textContent = data.current_step;
        pctLabel.textContent = `${data.progress_percentage}%`;
        progressBar.style.width = `${data.progress_percentage}%`;

        if (data.status === "completed") {
          clearInterval(pollInterval);
          handleCompleted(data.metadata);
        } else if (data.status === "failed") {
          clearInterval(pollInterval);
          badgeStatus.textContent = "FAILED";
          badgeStatus.className = "text-[10px] font-mono px-2.5 py-1 rounded-full bg-red-900/60 text-red-300 font-bold uppercase";
          stepLabel.textContent = `Error: ${data.error}`;
          processBtn.disabled = false;
          processBtn.classList.remove("opacity-50", "cursor-not-allowed");
        }
      } catch (e) {
        console.error("Polling error:", e);
      }
    }, 1000);
  }

  function handleCompleted(meta) {
    badgeStatus.textContent = "COMPLETED";
    badgeStatus.className = "text-[10px] font-mono px-2.5 py-1 rounded-full bg-emerald-900/60 text-emerald-300 border border-emerald-500/40 font-bold uppercase";
    
    // Virality score
    viralScoreBox.classList.remove("hidden");
    viralScoreValue.textContent = `${meta.virality_score}/100`;
    viralHookText.textContent = `Hook: "${meta.hook_title}" (${meta.thumbnail_hook_3_words})`;

    // Thumbnails
    thumbnailCard.classList.remove("hidden");
    thumb169.src = `/api/v1/download/${activeJobId}/thumbnail_youtube_16_9.png`;
    thumb916.src = `/api/v1/download/${activeJobId}/thumbnail_vertical_9_16.png`;

    // Download buttons
    downloadsArea.classList.remove("hidden");
    downloadsGrid.innerHTML = "";

    const platformIcons = {
      instagram_reels: "📸 Instagram Reels (9:16)",
      youtube_shorts: "🔴 YouTube Shorts (9:16)",
      tiktok: "🎵 TikTok Viral (9:16)",
      linkedin: "💼 LinkedIn Executive (1:1)",
      x: "𝕏 Twitter Fast (1:1)",
      youtube: "📺 YouTube Landscape (16:9)",
    };

    for (const [platform, path] of Object.entries(meta.rendered_videos)) {
      const filename = path.split("/").pop();
      const label = platformIcons[platform] || platform;

      const card = document.createElement("a");
      card.href = `/api/v1/download/${activeJobId}/${filename}`;
      card.download = filename;
      card.className = "flex items-center justify-between p-3.5 rounded-xl bg-black/50 border border-white/10 hover:border-cyan-400/50 hover:bg-cyan-950/30 transition text-xs font-medium text-white group";
      
      card.innerHTML = `
        <span class="font-bold">${label}</span>
        <span class="text-cyan-400 group-hover:scale-110 transition-transform">⬇️ Download</span>
      `;
      downloadsGrid.appendChild(card);
    }

    processBtn.disabled = false;
    processBtn.classList.remove("opacity-50", "cursor-not-allowed");
    processBtn.innerHTML = `<span>⚡ Process Another Video</span>`;
  }

  function resetUI() {
    processBtn.disabled = false;
    processBtn.classList.remove("opacity-50", "cursor-not-allowed");
    badgeStatus.textContent = "READY";
    stepLabel.textContent = "Awaiting video input...";
    progressBar.style.width = "0%";
    pctLabel.textContent = "0%";
  }
});
