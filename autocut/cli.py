"""
AutoCut AI — Command Line Interface
Terminal entrypoint for video analysis, kinetic captioning, and multi-platform batch export.
"""

from pathlib import Path
from typing import Optional
import typer
from rich.console import Console
from rich.table import Table
from rich.panel import Panel
from rich.progress import Progress, SpinnerColumn, TextColumn

from autocut.config import PLATFORM_PRESETS, Platform, settings
from autocut.core.compositor import Compositor
from autocut.core.media_probe import MediaProbe
from autocut.core.thumbnail_generator import ThumbnailStudio
from autocut.core.transcriber import Transcriber
from autocut.core.viral_analyzer import ViralAnalyzer

app = typer.Typer(
    name="autocut",
    help="AutoCut AI — CapCut-Grade Autonomous Multi-Platform AI Video Editor",
    add_completion=False,
)
console = Console()


@app.command("info")
def inspect_media(video_path: Path):
    """Probes video and displays technical telemetry."""
    if not video_path.exists():
        console.print(f"[red]Error: File not found {video_path}[/red]")
        raise typer.Exit(1)

    meta = MediaProbe.inspect(video_path)
    table = Table(title="🎬 Video Telemetry Scorecard", style="cyan")
    table.add_column("Property", style="bold white")
    table.add_column("Value", style="yellow")

    table.add_row("Resolution", f"{meta.width} x {meta.height}")
    table.add_row("Aspect Ratio", meta.aspect_ratio)
    table.add_row("Duration", f"{meta.duration_seconds:.2f} seconds")
    table.add_row("Framerate", f"{meta.fps} FPS")
    table.add_row("Video Codec", meta.video_codec)
    table.add_row("Audio Codec", meta.audio_codec or "None")
    table.add_row("Audio Sample Rate", f"{meta.audio_sample_rate or 0} Hz")
    table.add_row("Bitrate", f"{meta.bitrate_kbps or 0} kbps")
    table.add_row("Orientation", "Vertical (9:16)" if meta.is_vertical else "Landscape (16:9)")

    console.print(table)


@app.command("viral-score")
def viral_score(video_path: Path):
    """Evaluates video transcript and outputs virality score (0-100) + social copy."""
    with Progress(SpinnerColumn(), TextColumn("[progress.description]{task.description}")) as prog:
        prog.add_task(description="Extracting speech & computing virality heuristics...", total=None)
        wav_path = settings.temp_dir / f"{video_path.stem}.wav"
        from autocut.core.audio_processor import AudioProcessor
        AudioProcessor.extract_audio(video_path, wav_path)
        
        transcriber = Transcriber()
        transcript = transcriber.transcribe(wav_path)
        clips = ViralAnalyzer.analyze(transcript)
        top = clips[0]

    console.print(Panel(
        f"[bold green]✦ Virality Potential Score: {top.virality_score}/100[/bold green]\n"
        f"[bold white]Top Hook Title:[/bold white] {top.hook_title}\n"
        f"[bold cyan]Thumbnail 3-Word Hook:[/bold cyan] {top.thumbnail_hook_3_words}\n"
        f"[bold yellow]Optimal Duration:[/bold yellow] {top.duration_seconds}s\n\n"
        f"[bold magenta]Instagram Hook:[/bold magenta] {top.instagram_copy.title}\n"
        f"[bold blue]LinkedIn Teaser:[/bold blue] {top.linkedin_copy.title}",
        title="🔥 Viral Clip Intelligence",
        border_style="gold1"
    ))


@app.command("thumbnail")
def generate_thumbnail(
    hook_text: str = typer.Option("50X FASTER AI", "--hook", "-h", help="3-word viral title hook"),
    sub_text: str = typer.Option("Sub-35ms Hybrid RAG Architecture", "--sub", "-s"),
    output: Path = typer.Option(Path("./thumbnail_vantage_retro.png"), "--output", "-o"),
    vertical: bool = typer.Option(False, "--vertical", "-v", help="Generate 9:16 vertical thumbnail"),
):
    """Generates an ultra-high-CTR Vantage Retro Synthwave thumbnail."""
    w, h = (1080, 1920) if vertical else (1920, 1080)
    out = ThumbnailStudio.generate_retro_thumbnail(
        hook_text=hook_text,
        sub_text=sub_text,
        output_path=output,
        width=w,
        height=h,
        is_vertical=vertical
    )
    console.print(f"[bold green]✅ Vantage Retro Thumbnail saved to: {out}[/bold green]")


@app.command("render")
def render_all(
    video_path: Path = typer.Argument(..., help="Source video file"),
    output_dir: Path = typer.Option(Path("./exports"), "--output-dir", "-o"),
    all_platforms: bool = typer.Option(True, "--all", help="Render all 6 platform presets"),
):
    """Renders video across YouTube, Instagram Reels, TikTok, Shorts, LinkedIn & X."""
    if not video_path.exists():
        console.print(f"[red]Error: Source video not found: {video_path}[/red]")
        raise typer.Exit(1)

    compositor = Compositor()
    with Progress() as progress:
        task = progress.add_task("[cyan]Processing video...", total=100)

        def on_progress(msg: str, pct: int):
            progress.update(task, completed=pct, description=f"[cyan]{msg}")

        result = compositor.process_and_render_all(
            input_video_path=video_path,
            output_dir=output_dir,
            progress_callback=on_progress
        )

    console.print(Panel(
        f"[bold green]🚀 Complete Multi-Platform Package Exported Successfully![/bold green]\n\n"
        f"📂 [bold white]Output Directory:[/bold white] {output_dir.resolve()}\n"
        f"📊 [bold yellow]Virality Score:[/bold yellow] {result['virality_score']}/100\n"
        f"💎 [bold cyan]Hook Title:[/bold cyan] {result['hook_title']}\n\n"
        f"📱 [bold magenta]Generated Formats:[/bold magenta]\n"
        f"  • YouTube Landscape (16:9 4K/1080p)\n"
        f"  • Instagram Reels (9:16 Vertical with Kinetic Captions)\n"
        f"  • YouTube Shorts (9:16 Vertical)\n"
        f"  • TikTok Viral Reel (9:16 Vertical)\n"
        f"  • LinkedIn Executive Square (1:1 with Top Headline Banner)\n"
        f"  • X / Twitter Square (1:1 High Bitrate)\n"
        f"  • Vantage Retro Synthwave Thumbnails (16:9 & 9:16)",
        title="✨ AutoCut AI Video Studio",
        border_style="cyan"
    ))


@app.command("server")
def start_server(
    host: str = typer.Option("0.0.0.0", "--host", "-h"),
    port: int = typer.Option(8000, "--port", "-p"),
    reload: bool = typer.Option(False, "--reload"),
):
    """Starts the FastAPI Web Studio & REST API."""
    import uvicorn
    console.print(f"[bold cyan]Starting AutoCut AI Web Studio on http://{host}:{port}...[/bold cyan]")
    uvicorn.run("autocut.api.app:app", host=host, port=port, reload=reload)


if __name__ == "__main__":
    app()

