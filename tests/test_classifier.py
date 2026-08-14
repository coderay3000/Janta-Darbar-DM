"""
Tests for grievance classification logic and output schema.
"""

import pytest
from src.classifier import predict_grievance, GrievanceClassifier
import config


def test_classifier_output_schema():
    sample = "मेरी वृद्धावस्था पेंशन पिछले 6 महीने से बैंक खाते में नहीं आ रही है।"
    res = predict_grievance(sample)

    assert "category" in res
    assert "confidence" in res
    assert "model_type" in res
    assert "all_scores" in res
    assert res["category"] in config.CATEGORIES
    assert isinstance(res["confidence"], float)
    assert 0.0 <= res["confidence"] <= 1.0


def test_classifier_pension_recognition():
    sample = "My old age pension payment has been stopped for four months."
    res = predict_grievance(sample)
    assert res["category"] == "Pension"
    assert res["confidence"] > 0.33


def test_classifier_ration_recognition():
    sample = "कोटेदार राशन नहीं दे रहा है और खाद्यान्न वितरण में गड़बड़ी कर रहा है।"
    res = predict_grievance(sample)
    assert res["category"] == "Ration"
    assert res["confidence"] > 0.33


def test_classifier_road_recognition():
    sample = "Village connecting road is completely broken with large potholes and waterlogging."
    res = predict_grievance(sample)
    assert res["category"] == "Road / Infrastructure"
    assert res["confidence"] > 0.33


def test_classifier_empty_input():
    res = predict_grievance("")
    assert res["category"] in config.CATEGORIES
    assert "model_type" in res
