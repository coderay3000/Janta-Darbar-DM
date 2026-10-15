"""
Comprehensive test suite verifying all 13 government domains + Out-of-Scope handling.
Tests language diversity (Hindi, English, Hinglish), recommendations, and urgency.
"""

import pytest
import config
from src.classifier import predict_grievance
from src.recommendation import get_routing_for_category, generate_recommendation
from src.urgency import estimate_urgency
from src.pipeline import GrievancePipeline


@pytest.mark.parametrize("category", [
    "Pension / Social Welfare",
    "Ration / Food Supply",
    "Road / Infrastructure",
    "Electricity",
    "Water Supply",
    "Sanitation",
    "Healthcare",
    "Education",
    "Land / Revenue",
    "Housing",
    "Agriculture",
    "Police / Law and Order",
    "Transport",
    "Other / Unknown"
])
def test_all_categories_have_complete_routing_and_checklist(category):
    """Every supported category must have configured routing, officer role, and at least 4 checklist items."""
    routing = get_routing_for_category(category)
    assert routing is not None
    assert "department" in routing
    assert len(routing["department"]) > 5
    assert "officer_role" in routing
    assert len(routing["officer_role"]) > 5
    assert "standard_action" in routing
    assert len(routing["standard_action"]) > 10
    assert "checklist" in routing
    assert len(routing["checklist"]) >= 4
    for item in routing["checklist"]:
        assert isinstance(item, str)
        assert len(item) > 5


def test_recommendation_disclaimer_mandatory():
    """All generated recommendations must contain the mandatory review disclaimer."""
    urgency = {"priority": "Medium", "score": 5}
    rec = generate_recommendation("Electricity", urgency)
    assert "AI Suggested Action — Officer Review Required" in rec["disclaimer"]
    assert "Officer Review Required" in rec["disclaimer"]


def test_urgency_electrocution_risk():
    """Hanging live wire must trigger critical safety hazard."""
    text = "सड़क पर बिजली का नंगा तार झूल रहा है, कभी भी करंट लगने से मौत हो सकती है।"
    urgency = estimate_urgency(text)
    assert urgency["priority"] in ["Critical", "High"]
    assert urgency["score"] >= 6
    assert any("electrical" in f.lower() or "safety" in f.lower() for f in urgency["factors"])


def test_urgency_contamination_outbreak():
    """Water contamination causing disease must trigger high/critical urgency."""
    text = "दूषित जल पीने से बस्ती के 10 बच्चे उल्टी-दस्त से पीड़ित होकर अस्पताल में भर्ती हैं।"
    urgency = estimate_urgency(text)
    assert urgency["priority"] in ["Critical", "High"]
    assert urgency["score"] >= 6


def test_end_to_end_pipeline_all_domains():
    """Verify that GrievancePipeline returns valid structured response across different domain inputs."""
    pipeline = GrievancePipeline()

    domain_samples = [
        ("Sanitation", "मोहल्ले में कूड़े का बड़ा ढेर लगा हुआ है और नालियां चोक हो गई हैं।"),
        ("Healthcare", "Civil hospital doctors are absent and poor patients are denied basic medicines."),
        ("Education", "Primary school building is dilapidated with leaking ceiling during rains."),
        ("Housing", "Awas yojana ki dusri kist nahi aayi hai chhat ka kaam ruka hua hai barish me ghar gir jayega."),
        ("Agriculture", "सहकारी समिति पर यूरिया और डीएपी खाद की भारी कालाबाजारी हो रही है।"),
        ("Police / Law and Order", "Local goons threatening shopkeepers and demanding illegal extortion money every week."),
        ("Transport", "Roadways bus hamare gaon ke stop par nahi rukti direct nikal jaati hai travel me dikkat hoti hai.")
    ]

    for expected_domain, sample_text in domain_samples:
        res = pipeline.process_text(sample_text)
        assert res["success"] is True
        assert res["category"] in config.CATEGORIES
        assert "suggested_action" in res
        assert "assigned_department" in res
        assert len(res["verification_checklist"]) >= 4
        assert res["human_review_required"] is True
        assert res["review_status"] in ["AI Triage - Review Pending", "Needs Officer Review"]


def test_out_of_scope_rejection_in_pipeline():
    """Ambiguous or out-of-scope queries must be flagged for officer review."""
    pipeline = GrievancePipeline()
    unrelated_text = "What is the recipe for baking chocolate cake at home?"
    res = pipeline.process_text(unrelated_text)
    assert res["success"] is True
    assert res["category"] == "Other / Unknown"
    assert res["is_out_of_scope"] is True
    assert res["review_status"] == "Needs Officer Review"
