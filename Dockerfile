# AutoCut AI Production Container
FROM python:3.13-slim-bookworm AS base

# Install FFmpeg and system media utilities
RUN apt-get update && apt-get install -y --no-install-recommends \
    ffmpeg \
    fonts-dejavu-core \
    curl \
    && rm -rf /var/lib/apt/lists/*

WORKDIR /app

# Install Python dependencies
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Copy application source
COPY autocut/ ./autocut/
COPY web/ ./web/

# Create runtime storage directories
RUN mkdir -p storage/uploads storage/exports storage/temp storage/thumbnails

EXPOSE 8000

HEALTHCHECK --interval=30s --timeout=5s --start-period=5s --retries=3 \
  CMD curl -f http://localhost:8000/api/v1/health || exit 1

CMD ["uvicorn", "autocut.api.app:app", "--host", "0.0.0.0", "--port", "8000"]

