"""
Integration tests for FastAPI endpoints: /health, /api/categories, /analyze, /api/override-category.
Verifies the expanded 13-domain Text-Only MVP without OCR dependencies.
"""

import pytest
from fastapi.testclient import TestClient
from backend.main import app
import config

client = TestClient(app)


def test_health_endpoint():
    """Test GET /health returns 200, healthy CPU configuration, and supported languages."""
    response = client.get("/health")
    assert response.status_code == 200
    data = response.json()
    assert data["status"] == "healthy"
    assert data["service"] == "Janta Darbar AI"
    assert data["cpu_friendly"] is True
    assert any("Pension" in cat for cat in data["supported_categories"])
    assert "hindi" in data["supported_languages"]


def test_categories_endpoint():
    """Test GET /api/categories returns supported categories."""
    response = client.get("/api/categories")
    assert response.status_code == 200
    data = response.json()
    assert "categories" in data
    assert len(data["categories"]) >= 13


def test_analyze_endpoint_hindi():
    """Test POST /analyze with Hindi pension grievance."""
    payload = {
        "text": "मेरी वृद्धावस्था पेंशन पिछले 6 महीने से बैंक खाते में नहीं आ रही है।"
    }
    response = client.post("/analyze", json=payload)
    assert response.status_code == 200
    data = response.json()
    assert data["success"] is True
    assert data["category"] in ["Pension", "Pension / Social Welfare"]
    assert data["language"] == "hindi"
    assert data["priority"] in ["High", "Critical", "Medium"]
    assert "suggested_action" in data
    assert "assigned_department" in data
    assert "verification_checklist" in data
    assert len(data["verification_checklist"]) >= 4
    assert data["human_review_required"] is True
    assert "review_status" in data


def test_analyze_endpoint_hinglish():
    """Test POST /analyze with Hinglish road grievance."""
    payload = {
        "text": "Gaon ki sadak par bade khadde hain aur jalbhorav hai kripya jaldi banwayein"
    }
    response = client.post("/analyze", json=payload)
    assert response.status_code == 200
    data = response.json()
    assert data["success"] is True
    assert data["category"] == "Road / Infrastructure"
    assert data["priority"] in ["Medium", "High", "Critical"]


def test_analyze_electricity_endpoint():
    """Test POST /analyze with electricity complaint."""
    payload = {
        "text": "Gaon ka transformer phuk gaya hai pichle ek hafte se bijli nahi aa rahi hai."
    }
    response = client.post("/analyze", json=payload)
    assert response.status_code == 200
    data = response.json()
    assert data["success"] is True
    assert data["category"] == "Electricity"
    assert "DISCOM" in data["assigned_department"] or "Electricity" in data["assigned_department"]


def test_analyze_text_alias_endpoint():
    """Test POST /analyze-text backward compatibility alias."""
    payload = {
        "text": "Kotedar anaj dene se mana kar raha hai aur bolta hai biometric machine kharab hai"
    }
    response = client.post("/analyze-text", json=payload)
    assert response.status_code == 200
    data = response.json()
    assert data["success"] is True
    assert data["category"] in ["Ration", "Ration / Food Supply"]


def test_analyze_out_of_domain_fallback():
    """Test POST /analyze with out-of-domain input returns Other / Unknown."""
    payload = {
        "text": "I want to apply for a tourist visa to Canada and need travel itinerary assistance."
    }
    response = client.post("/analyze", json=payload)
    assert response.status_code == 200
    data = response.json()
    assert data["success"] is True
    assert data["category"] in ["Unknown / Out of Scope", "Other / Unknown"]
    assert data["human_review_required"] is True
    assert data["is_out_of_scope"] is True
    assert data["review_status"] == "Needs Officer Review"


def test_analyze_with_category_override():
    """Test POST /analyze with officer category override."""
    payload = {
        "text": "Random text without clear category",
        "category_override": "Water Supply"
    }
    response = client.post("/analyze", json=payload)
    assert response.status_code == 200
    data = response.json()
    assert data["category"] == "Water Supply"
    assert data["officer_override"] == "Water Supply"
    assert data["review_status"] == "Officer Overridden & Verified"
    assert "Jal" in data["assigned_department"]


def test_category_override_direct_api():
    """Test POST /api/override-category direct guidance lookup."""
    payload = {
        "category": "Healthcare",
        "priority": "High"
    }
    response = client.post("/api/override-category", json=payload)
    assert response.status_code == 200
    data = response.json()
    assert data["category"] == "Healthcare"
    assert "Chief Medical Officer" in data["designated_officer"]
    assert len(data["verification_checklist"]) >= 4


def test_analyze_blank_text_rejected():
    """Test POST /analyze rejects blank or whitespace text with 400 Bad Request."""
    response = client.post("/analyze", json={"text": "   "})
    assert response.status_code == 400
    assert "blank" in response.json()["detail"].lower()


def test_analyze_empty_payload_rejected():
    """Test POST /analyze rejects empty payload with 422 Unprocessable Entity."""
    response = client.post("/analyze", json={})
    assert response.status_code == 422


def test_no_ocr_in_active_pipeline():
    """Verify that GrievancePipeline does not load or expose OCR."""
    from src.pipeline import GrievancePipeline
    pipeline = GrievancePipeline()
    assert not hasattr(pipeline, "process_image")
