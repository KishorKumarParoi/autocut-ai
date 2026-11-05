"""
Integration Tests for FastAPI Endpoints
"""

from fastapi.testclient import TestClient
from autocut.api.app import app

client = TestClient(app)


def test_healthcheck():
    res = client.get("/api/v1/health")
    assert res.status_code == 200
    data = res.json()
    assert data["status"] == "healthy"
    assert "ffmpeg_available" in data


def test_presets_endpoint():
    res = client.get("/api/v1/presets")
    assert res.status_code == 200
    data = res.json()
    assert "instagram_reels" in data
    assert "youtube" in data
    assert "linkedin" in data
    assert data["instagram_reels"]["width"] == 1080
    assert data["instagram_reels"]["height"] == 1920

