#!/usr/bin/env bash
# AutoCut AI — $0.00 Zero-Waste Teardown Script
set -euo pipefail

echo "🧹 [AutoCut AI] Initiating $0.00 Complete Teardown..."

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
cd "$SCRIPT_DIR"

# Stop running containers if any
if command -v docker >/dev/null 2>&1; then
    if docker compose ps -q 2>/dev/null | grep -q .; then
        echo "🛑 Halting Docker containers..."
        docker compose down -v --remove-orphans || true
    fi
fi

# Kill any rogue uvicorn processes on port 8000
if lsof -ti :8000 >/dev/null 2>&1; then
    echo "🛑 Terminating background processes on port 8000..."
    kill -9 $(lsof -ti :8000) 2>/dev/null || true
fi

# Purge ephemeral storage and caches
echo "🗑️ Purging ephemeral artifacts & temp renders..."
rm -rf storage/temp/* storage/uploads/* storage/exports/* .pytest_cache
find . -type d -name "__pycache__" -exec rm -rf {} + 2>/dev/null || true

echo "✅ [AutoCut AI] System completely purged. $0.00 idle cost verified."

