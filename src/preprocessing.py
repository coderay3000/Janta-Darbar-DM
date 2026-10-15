"""
Text preprocessing module for Janta Darbar AI.
Handles citizen text cleaning, whitespace normalization, language detection,
and conditional Hinglish normalization for text-only input.
"""

import re
from typing import Dict, Any
from src.lang_utils import detect_language, normalize_hinglish


def clean_text(raw_text: str) -> str:
    """
    Perform foundational text sanitation on raw citizen text input.
    Removes unprintable characters while preserving Hindi (Devanagari) and English text.
    """
    if not raw_text:
        return ""

    # Replace null bytes and non-printable control characters (keep standard whitespace)
    text = re.sub(r'[\x00-\x08\x0B\x0C\x0E-\x1F\x7F]', ' ', raw_text)

    # Normalize weird unicode spaces, non-breaking spaces, zero-width characters
    text = re.sub(r'[\u200B-\u200D\uFEFF\u00A0]', ' ', text)

    # Standardize repeated punctuation (e.g., '!!!!' -> '!', '....' -> '...')
    text = re.sub(r'([.?!,])\1+', r'\1', text)

    # Normalize redundant whitespace and line breaks
    text = re.sub(r'[ \t]+', ' ', text)
    text = re.sub(r'\n\s*\n+', '\n', text)

    return text.strip()


def preprocess_text(raw_text: str) -> Dict[str, Any]:
    """
    Complete end-to-end preprocessing pipeline for an input text.
    
    Flow:
    raw citizen text
      ↓
    basic cleaning
      ↓
    whitespace normalization
      ↓
    language detection
      ↓
    Hinglish normalization where appropriate
      ↓
    final normalized text
    
    Returns a structured dictionary with intermediate and final artifacts.
    """
    if not raw_text:
        return {
            "raw_text": "",
            "cleaned_text": "",
            "language": "unknown",
            "normalized_text": "",
            "is_normalized": False
        }

    # Step 1 & 2: Clean & normalize whitespace
    cleaned = clean_text(raw_text)

    # Step 3: Detect language
    detected_lang = detect_language(cleaned)

    # Step 4: Hinglish normalization (applied if Hinglish or mixed)
    normalized = cleaned
    is_normalized = False

    if detected_lang in ("hinglish", "unknown"):
        norm_candidate = normalize_hinglish(cleaned)
        if norm_candidate != cleaned:
            normalized = norm_candidate
            is_normalized = True
    elif detected_lang == "english":
        # Check if informal Hinglish tokens are present in English context
        norm_candidate = normalize_hinglish(cleaned)
        if norm_candidate != cleaned:
            normalized = norm_candidate
            is_normalized = True

    return {
        "raw_text": raw_text,
        "cleaned_text": cleaned,
        "language": detected_lang,
        "normalized_text": normalized,
        "is_normalized": is_normalized
    }
