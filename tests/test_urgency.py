"""
Tests for rule-based urgency and priority estimation.
"""

import pytest
from src.urgency import estimate_urgency


def test_urgency_output_structure():
    sample = "Pension delayed."
    res = estimate_urgency(sample)

    assert "priority" in res
    assert "score" in res
    assert "factors" in res
    assert "model_type" in res
    assert res["priority"] in ["Low", "Medium", "High", "Critical"]
    assert 1 <= res["score"] <= 10
    assert isinstance(res["factors"], list)


def test_urgency_critical_emergency():
    critical_sample = "पुलिया टूट जाने के कारण गांव का संपर्क कट गया है और एम्बुलेंस नहीं आ पा रही है।"
    res = estimate_urgency(critical_sample)
    assert res["priority"] in ["Critical", "High"]
    assert res["score"] >= 6


def test_urgency_vulnerable_high_duration():
    high_sample = "Widow elderly grandmother pension has not come for 8 months."
    res = estimate_urgency(high_sample)
    assert res["priority"] in ["High", "Critical"]
    assert res["score"] >= 6
    assert any("Vulnerable" in f or "delay" in f.lower() or "duration" in f.lower() for f in res["factors"])


def test_urgency_routine():
    routine_sample = "Ration card banwane ke liye online application diya tha."
    res = estimate_urgency(routine_sample)
    assert res["priority"] in ["Low", "Medium"]
    assert res["score"] <= 5


def test_urgency_negation_not_critical():
    negated_sample = "The bridge did not collapse; it was just a false rumor in the village."
    res = estimate_urgency(negated_sample)
    assert res["priority"] != "Critical"
    assert res["score"] < 6
