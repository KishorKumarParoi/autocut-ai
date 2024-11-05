"""
AutoCut AI — FastAPI Production Application
Serves REST endpoints for video uploads, asynchronous rendering pipelines,
live progress tracking, and static web studio dashboard.
"""

import asyncio
import shutil
import uuid
from pathlib import Path
from typing import Optional
from fastapi import FastAPI, File, Form, HTTPException, UploadFile, BackgroundTasks
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse, JSONResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel

from autocut import __version__
from autocut.config import PLATFORM_PRESETS, Platform, settings
from autocut.core.compositor import Compositor
from autocut.core.media_probe import MediaProbe


app = FastAPI(
    title="AutoCut AI Video Studio API",
    description="Enterprise Multi-Platform AI Video Editor with Kinetic Subtitles & Retro Thumbnails",
    version=__version__,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# In-memory job state tracking (backed by SQLite/JSON in production)
JOBS: dict[str, dict] = {}


class JobStatus(BaseModel):
    job_id: str
    status: str  # queued, processing, completed, failed
    progress_percentage: int
    current_step: str
    metadata: Optional[dict] = None
    error: Optional[str] = None


@app.get("/api/v1/health")
def healthcheck():
    return {
        "status": "healthy",
        "service": "AutoCut AI Video Studio",
        "version": __version__,
        "ffmpeg_available": shutil.which("ffmpeg") is not None,
    }


@app.get("/api/v1/presets")
def get_presets():
    """Lists all available social media platform encoding targets."""
    return {p.value: preset.model_dump() for p, preset in PLATFORM_PRESETS.items()}


@app.post("/api/v1/process")
async def create_process_job(
    background_tasks: BackgroundTasks,
    video: UploadFile = File(...),
    platforms: Optional[str] = Form(None), # comma-separated list
    hook_text: Optional[str] = Form(None),
):
    """
    Accepts video upload and queues asynchronous multi-platform transformation.
    """
    job_id = str(uuid.uuid4())[:8]
    job_dir = settings.output_dir / job_id
    job_dir.mkdir(parents=True, exist_ok=True)

    input_file = settings.upload_dir / f"{job_id}_{video.filename}"
    with open(input_file, "wb") as f:
        shutil.copyfileobj(video.file, f)

    # Parse target platforms
    target_platforms = None
    if platforms:
        try:
            target_platforms = [Platform(p.strip()) for p in platforms.split(",") if p.strip()]
        except ValueError as e:
            raise HTTPException(status_code=400, detail=f"Invalid platform specified: {e}")

    JOBS[job_id] = {
        "job_id": job_id,
        "status": "queued",
        "progress_percentage": 0,
        "current_step": "Queued for processing",
        "metadata": None,
        "error": None,
        "input_path": str(input_file),
        "output_dir": str(job_dir),
    }

    background_tasks.add_task(
        run_video_pipeline,
        job_id=job_id,
        input_path=input_file,
        output_dir=job_dir,
        platforms=target_platforms
    )

    return {"job_id": job_id, "status": "queued", "message": "Video queued for multi-platform AI rendering"}


def run_video_pipeline(job_id: str, input_path: Path, output_dir: Path, platforms: Optional[list[Platform]]):
    """Worker task executing complete video transformation."""
    JOBS[job_id]["status"] = "processing"

    def progress_callback(msg: str, pct: int):
        JOBS[job_id]["current_step"] = msg
        JOBS[job_id]["progress_percentage"] = pct

    try:
        compositor = Compositor()
        meta = compositor.process_and_render_all(
            input_video_path=input_path,
            output_dir=output_dir,
            platforms=platforms,
            progress_callback=progress_callback
        )
        JOBS[job_id]["status"] = "completed"
        JOBS[job_id]["progress_percentage"] = 100
        JOBS[job_id]["current_step"] = "Transformation complete!"
        JOBS[job_id]["metadata"] = meta
    except Exception as e:
        JOBS[job_id]["status"] = "failed"
        JOBS[job_id]["error"] = str(e)
        JOBS[job_id]["current_step"] = f"Failed: {e}"


@app.get("/api/v1/status/{job_id}", response_model=JobStatus)
def get_job_status(job_id: str):
    if job_id not in JOBS:
        raise HTTPException(status_code=404, detail="Job not found")
    return JOBS[job_id]


@app.get("/api/v1/download/{job_id}/{filename}")
def download_file(job_id: str, filename: str):
    file_path = settings.output_dir / job_id / filename
    if not file_path.exists():
        raise HTTPException(status_code=404, detail="Requested file not found")
    return FileResponse(file_path, filename=filename)


# Mount static web studio dashboard
web_dir = Path(__file__).resolve().parent.parent.parent / "web"
if web_dir.exists():
    app.mount("/", StaticFiles(directory=str(web_dir), html=True), name="web")
