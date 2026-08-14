"""
Tests for language detection, Hinglish normalization, and text preprocessing.
"""

import pytest
from src.lang_utils import detect_language, normalize_hinglish
from src.preprocessing import clean_text, preprocess_text


def test_language_detection_hindi():
    hindi_text = "मेरी वृद्धावस्था पेंशन पिछले 6 महीने से नहीं आ रही है।"
    assert detect_language(hindi_text) == "hindi"


def test_language_detection_english():
    english_text = "My widow pension has been stopped for four months. Kindly help."
    assert detect_language(english_text) == "english"


def test_language_detection_hinglish():
    hinglish_text = "Meri pension pichle 4 mahine se nahi aayi hai please madad karein."
    assert detect_language(hinglish_text) == "hinglish"


def test_language_detection_empty_unknown():
    assert detect_language("") == "unknown"
    assert detect_language("   ") == "unknown"
    assert detect_language("12345 67890 !@#$") == "unknown"


def test_hinglish_normalization():
    raw_hinglish = "Meri pension nhi aa rhi h kripya madad kro"
    normalized = normalize_hinglish(raw_hinglish)
    assert "nahi" in normalized
    assert "rahi" in normalized
    assert "hai" in normalized
    assert "karo" in normalized


def test_clean_text_noise_removal():
    dirty_text = "आवेदन   पत्र\x00\x1f\n\n\nपेंशन\u200B नहीं मिली!!!!"
    cleaned = clean_text(dirty_text)
    assert "\x00" not in cleaned
    assert "\x1f" not in cleaned
    assert "!!!!" not in cleaned
    assert "पेंशन नहीं मिली!" in cleaned


def test_preprocess_text_pipeline():
    raw = "Meri pension nhi aa rhi h"
    res = preprocess_text(raw)
    assert res["language"] == "hinglish"
    assert res["is_normalized"] is True
    assert "nahi" in res["normalized_text"]
    assert "rahi" in res["normalized_text"]
    assert "hai" in res["normalized_text"]
