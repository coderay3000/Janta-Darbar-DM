"""
Integration tests for FastAPI endpoints: /health, /analyze, /analyze-text, and error handling.
"""

import io
import pytest
from PIL import Image
from fastapi.testclient import TestClient
from backend.main import app

client = TestClient(app)


def create_synthetic_image_bytes(text_content: str = "Test Grievance") -> bytes:
    """Create a minimal PNG in-memory image for upload testing."""
    img = Image.new("RGB", (300, 100), color=(255, 255, 255))
    buf = io.BytesIO()
    img.save(buf, format="PNG")
    buf.seek(0)
    return buf.read()


def test_health_endpoint():
    """Test GET /health returns 200 and healthy CPU configuration."""
    response = client.get("/health")
    assert response.status_code == 200
    data = response.json()
    assert data["status"] == "healthy"
    assert data["service"] == "Janta Darbar AI"
    assert data["cpu_friendly"] is True
    assert "Pension" in data["supported_categories"]


def test_categories_endpoint():
    """Test GET /api/categories returns supported categories."""
    response = client.get("/api/categories")
    assert response.status_code == 200
    data = response.json()
    assert "categories" in data
    assert len(data["categories"]) >= 3


def test_analyze_text_endpoint():
    """Test POST /analyze-text with sample grievance."""
    payload = {
        "text": "मेरी वृद्धावस्था पेंशन पिछले 6 महीने से बैंक खाते में नहीं आ रही है।"
    }
    response = client.post("/analyze-text", json=payload)
    assert response.status_code == 200
    data = response.json()
    assert data["success"] is True
    assert data["category"] == "Pension"
    assert data["language"] == "hindi"
    assert data["priority"] in ["High", "Critical", "Medium"]
    assert "suggested_action" in data
    assert "assigned_department" in data
    assert "verification_checklist" in data
    assert data["rag_status"] == "not_implemented_day1"
    assert data["llm_status"] == "not_implemented_day1"


def test_analyze_text_hinglish_endpoint():
    """Test POST /analyze-text with Hinglish input."""
    payload = {
        "text": "Gaon ki sadak par khadde hain aur ambulance nahi aa sakti turant madad karein"
    }
    response = client.post("/analyze-text", json=payload)
    assert response.status_code == 200
    data = response.json()
    assert data["success"] is True
    assert data["category"] == "Road / Infrastructure"
    assert data["priority"] in ["High", "Critical"]


def test_analyze_image_invalid_extension():
    """Test POST /analyze rejects unsupported extensions."""
    files = {
        "file": ("malicious_file.exe", b"executable binary data", "application/octet-stream")
    }
    response = client.post("/analyze", files=files)
    assert response.status_code == 400
    assert "Unsupported file format" in response.json()["detail"]


def test_analyze_image_empty_file():
    """Test POST /analyze rejects empty uploaded files."""
    files = {
        "file": ("empty.png", b"", "image/png")
    }
    response = client.post("/analyze", files=files)
    assert response.status_code == 400
    assert "empty" in response.json()["detail"].lower()
