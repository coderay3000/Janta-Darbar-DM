"""
Unit & Integration Tests for Gemini LLM Interface, Graceful Fallback,
and Verified Official Government Portal Matching.
"""

import os
import json
import pytest
from unittest.mock import patch, MagicMock
from fastapi.testclient import TestClient

import config
from src.llm import analyze_grievance_with_llm, LLMGrievanceAnalysis
from src.portals import match_official_portals, OFFICIAL_PORTALS_REGISTRY
from src.pipeline import get_pipeline
from backend.main import app

client = TestClient(app)


def test_llm_fallback_when_api_key_empty():
    """Verify clean local fallback when API keys are not set."""
    with patch.object(config, "GEMINI_API_KEY", ""), \
         patch.object(config, "GROQ_API_KEY", ""), \
         patch.dict(os.environ, {"GEMINI_API_KEY": "", "GOOGLE_API_KEY": "", "GROQ_API_KEY": ""}):
        result = analyze_grievance_with_llm(
            grievance_text="मेरी पेंशन 4 महीने से नहीं मिली है",
            language="hi"
        )
        assert result["status"] == "fallback_no_api_key"
        assert result["analysis"] is None
        assert "not configured" in result["error"]


def test_llm_disabled_status():
    """Verify response when LLM_ENABLED is set to False."""
    with patch.object(config, "LLM_ENABLED", False):
        result = analyze_grievance_with_llm(
            grievance_text="Water supply broken in our village",
            language="en"
        )
        assert result["status"] == "disabled"
        assert result["analysis"] is None
        assert "disabled" in result["error"]


def test_llm_mocked_success_structured_output():
    """Verify that when Gemini client responds, output is parsed into structured schema."""
    fake_payload = {
        "category": "Pension / Social Welfare",
        "problem_summary": "Beneficiary has not received old-age pension for 6 months due to bank seeding failure.",
        "root_cause": "NPCI Aadhaar mandate de-linkage after bank merger.",
        "extracted_entities": ["6 months", "Varanasi", "Application #48291"],
        "missing_information": ["Bank passbook copy showing IFSC", "Aadhaar seeding consent slip"],
        "urgency_level": "HIGH",
        "urgency_reasons": ["Elderly citizen without alternative financial support"],
        "suggested_action": "Direct DSWO to review PFMS reject code and execute Aadhaar re-seeding.",
        "verification_checklist": [
            "Check PFMS bank validation status in SSPY portal",
            "Verify DBT mandate status on UIDAI/NPCI portal"
        ],
        "uncertainty_notes": None
    }

    mock_response = MagicMock()
    mock_response.text = json.dumps(fake_payload)

    with patch.object(config, "LLM_PROVIDER", "gemini"), \
         patch.object(config, "GROQ_API_KEY", ""), \
         patch.object(config, "GEMINI_API_KEY", "dummy_test_key_123"):
        with patch("google.genai.Client") as mock_client_cls:
            mock_client = MagicMock()
            mock_client.models.generate_content.return_value = mock_response
            mock_client_cls.return_value = mock_client

            result = analyze_grievance_with_llm(
                grievance_text="पेंशन नहीं मिल रही 6 महीने से",
                language="hi",
                classification={"category": "Pension / Social Welfare", "confidence": 0.85}
            )

            assert result["status"] == "success"
            assert result["error"] is None
            assert result["analysis"]["category"] == "Pension / Social Welfare"
            assert "6 months" in result["analysis"]["problem_summary"]
            assert len(result["analysis"]["verification_checklist"]) == 2
            assert result["analysis"]["urgency_level"] == "HIGH"


def test_pipeline_local_fallback_mode():
    """Verify end-to-end pipeline operates smoothly in local fallback mode without API key."""
    with patch.object(config, "GEMINI_API_KEY", ""), \
         patch.object(config, "GROQ_API_KEY", ""), \
         patch.dict(os.environ, {"GEMINI_API_KEY": "", "GOOGLE_API_KEY": "", "GROQ_API_KEY": ""}):
        pipeline = get_pipeline()
        res = pipeline.process_text(
            raw_text="पाइपलाइन टूट गई है और पीने का पानी नहीं आ रहा है",
            filename="water_complaint.txt"
        )
        assert res["success"] is True
        assert res["analysis_mode"] == "local_fallback"
        assert res["llm_status"] == "fallback_no_api_key"
        assert res["category"] == "Water Supply"
        assert len(res["official_portals"]) > 0
        # Ensure official portals contain Jansunwai UP
        urls = [p["url"] for p in res["official_portals"]]
        assert "https://jansunwai.up.nic.in/" in urls


def test_pipeline_cybercrime_portal_matching():
    """Verify cybercrime complaints match the 1930 cybercrime reporting portal."""
    pipeline = get_pipeline()
    res = pipeline.process_text(
        raw_text="Online fraud ho gaya account se 50000 kat gaye cyber crime 1930 par complain karna hai",
        filename="cyber_complaint.txt"
    )
    assert res["success"] is True
    urls = [p["url"] for p in res["official_portals"]]
    assert "https://cybercrime.gov.in/" in urls


def test_official_portals_registry_integrity():
    """Verify all registry portal URLs are authentic, secure HTTPS links."""
    for portal in OFFICIAL_PORTALS_REGISTRY:
        assert portal["url"].startswith("https://"), f"Portal {portal['name']} must use HTTPS"
        assert portal["verified"] is True
        assert len(portal["jurisdiction"]) > 0
        assert len(portal["purpose"]) > 0


def test_health_endpoint_metadata():
    """Verify /health endpoint returns LLM metadata without leaking credentials."""
    response = client.get("/health")
    assert response.status_code == 200
    data = response.json()
    assert "llm_enabled" in data
    assert "llm_provider" in data
    assert "llm_model" in data
    assert "has_gemini_api_key" in data
    assert isinstance(data["has_gemini_api_key"], bool)
    # Ensure no secret key is in response
    assert "GEMINI_API_KEY" not in str(data)


def test_portals_api_endpoint():
    """Verify /api/portals endpoint returns verified official portals."""
    response = client.get("/api/portals")
    assert response.status_code == 200
    data = response.json()
    assert "portals" in data
    assert data["count"] == len(OFFICIAL_PORTALS_REGISTRY)
    assert any(p["id"] == "cpgrams" for p in data["portals"])
