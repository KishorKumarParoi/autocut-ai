#!/usr/bin/env bash
# AutoCut AI — Single-Command Bootstrap & Deployment Script
set -euo pipefail

echo "⚡ [AutoCut AI] Initiating Enterprise Video Engine Deployment..."

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
cd "$SCRIPT_DIR"

# 1. Check prerequisites
command -v ffmpeg >/dev/null 2>&1 || { echo >&2 "❌ FFmpeg is required but not installed. Aborting."; exit 1; }
command -v ffprobe >/dev/null 2>&1 || { echo >&2 "❌ FFprobe is required but not installed. Aborting."; exit 1; }

# 2. Setup Virtual Environment
if [ ! -d ".venv" ]; then
    echo "📦 Creating dedicated Python virtual environment..."
    python3 -m venv .venv
    ./.venv/bin/pip install --upgrade pip
    ./.venv/bin/pip install -r requirements.txt
fi

# 3. Create Storage Directories
mkdir -p storage/{uploads,exports,temp,thumbnails}

# 4. Execute Self-Test Suite
echo "🧪 Running pre-flight automated test harness..."
PYTHONPATH=. ./.venv/bin/pytest tests/ --quiet

# 5. Launch Service
echo "🚀 Booting AutoCut AI Studio on http://0.0.0.0:8000..."
echo "📊 Dashboard: http://localhost:8000"
echo "📖 Swagger API: http://localhost:8000/docs"

exec ./.venv/bin/uvicorn autocut.api.app:app --host 0.0.0.0 --port 8000

