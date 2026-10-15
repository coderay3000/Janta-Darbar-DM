"""
Tests for grievance classification logic, expanded taxonomy (13 domains),
calibrated probabilities, and thresholded out-of-scope detection.
"""

import pytest
from src.classifier import predict_grievance, GrievanceClassifier
import config


def test_classifier_output_schema():
    sample = "मेरी वृद्धावस्था पेंशन पिछले 6 महीने से बैंक खाते में नहीं आ रही है।"
    res = predict_grievance(sample)

    assert "category" in res
    assert "confidence" in res
    assert "confidence_label" in res
    assert "review_status" in res
    assert "is_out_of_scope" in res
    assert "model_type" in res
    assert "all_scores" in res
    assert res["category"] in config.CATEGORIES
    assert isinstance(res["confidence"], float)
    assert 0.0 <= res["confidence"] <= 1.0


def test_classifier_pension_recognition():
    sample = "My old age pension payment has been stopped for four months."
    res = predict_grievance(sample)
    assert res["category"] in ["Pension", "Pension / Social Welfare"]
    assert res["confidence"] > 0.20


def test_classifier_ration_recognition():
    sample = "कोटेदार राशन नहीं दे रहा है और खाद्यान्न वितरण में गड़बड़ी कर रहा है।"
    res = predict_grievance(sample)
    assert res["category"] in ["Ration", "Ration / Food Supply"]
    assert res["confidence"] > 0.20


def test_classifier_road_recognition():
    sample = "Village connecting road is completely broken with large potholes and waterlogging."
    res = predict_grievance(sample)
    assert res["category"] == "Road / Infrastructure"
    assert res["confidence"] > 0.20


def test_classifier_electricity_recognition():
    sample = "Gaon ka transformer phuk gaya hai pichle ek hafte se bijli nahi aa rahi hai."
    res = predict_grievance(sample)
    assert res["category"] == "Electricity"
    assert res["confidence"] > 0.20


def test_classifier_water_recognition():
    sample = "Drinking water pipeline ruptured on main street causing contamination and no water supply."
    res = predict_grievance(sample)
    assert res["category"] == "Water Supply"
    assert res["confidence"] > 0.20


def test_classifier_empty_input():
    res = predict_grievance("")
    assert res["category"] == config.UNKNOWN_CATEGORY
    assert res["is_out_of_scope"] is True
    assert res["review_status"] == "Needs Officer Review"


def test_classifier_out_of_domain():
    sample = "I want to apply for a tourist visa to Canada and need travel itinerary assistance."
    res = predict_grievance(sample)
    assert res["category"] in ["Unknown / Out of Scope", "Other / Unknown"]
    assert res["is_out_of_scope"] is True
    assert res["review_status"] == "Needs Officer Review"
