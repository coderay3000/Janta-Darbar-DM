"""
Language detection and Hinglish normalization utilities for Janta Darbar AI.
Supports Hindi (Devanagari), English, and Hinglish (Romanized Hindi).
"""

import re
from typing import Dict

# Common Hinglish token mapping for phonetic normalization
HINGLISH_NORMALIZATION_MAP: Dict[str, str] = {
    "nhi": "nahi",
    "nhii": "nahi",
    "nh": "nahi",
    "ni": "nahi",
    "h": "hai",
    "hh": "hai",
    "hn": "hain",
    "hain": "hain",
    "rha": "raha",
    "rhi": "rahi",
    "rhe": "rahe",
    "aarha": "aa raha",
    "aarhi": "aa rahi",
    "kr": "kar",
    "kro": "karo",
    "krr": "kar",
    "karein": "karein",
    "kripya": "kripya",
    "plz": "kripya",
    "pls": "kripya",
    "please": "kripya",
    "mhn": "mahine",
    "mahina": "mahine",
    "mhina": "mahine",
    "saal": "saal",
    "yr": "saal",
    "gya": "gaya",
    "gyi": "gayi",
    "gye": "gaye",
    "bhi": "bhi",
    "bh": "bhi",
    "tha": "tha",
    "thi": "thi",
    "the": "the",
    "mera": "mera",
    "meri": "meri",
    "mere": "mere",
    "hume": "humein",
    "humein": "humein",
    "gaon": "gaon",
    "gao": "gaon",
    "sadak": "sadak",
    "pension": "pension",
    "ration": "ration",
    "paani": "paani",
    "paise": "paise",
    "paisa": "paisa",
}

# Distinctive Hinglish indicator tokens
HINGLISH_KEYWORDS = {
    "nahi", "nhi", "nh", "hai", "hain", "raha", "rahi", "rahe", "kar", "karo",
    "karein", "mera", "meri", "mere", "hamara", "hamari", "hume", "humein",
    "gaon", "sadak", "paisa", "paise", "kripya", "mahine", "saal", "gaya",
    "gayi", "aayi", "aaya", "aaye", "bhi", "tha", "thi", "the", "band",
    "khadde", "toot", "kotedar", "vridha", "vidhwa", "adhikari", "pradhan",
    "samasya", "sahab", "sir", "namaskar", "karan", "madad", "chahiye"
}


def detect_language(text: str) -> str:
    """
    Detect the primary language of the text.
    Returns: 'hindi', 'english', 'hinglish', or 'unknown'
    """
    if not text or not text.strip():
        return "unknown"

    cleaned = text.strip()

    # 1. Check for Devanagari characters (Unicode block 0900-097F)
    devanagari_chars = len(re.findall(r'[\u0900-\u097F]', cleaned))
    total_alpha = len(re.findall(r'[a-zA-Z\u0900-\u097F]', cleaned))

    if total_alpha == 0:
        return "unknown"

    devanagari_ratio = devanagari_chars / total_alpha

    # If > 25% of alphabetic characters are Devanagari, classify as Hindi
    if devanagari_ratio > 0.25:
        return "hindi"

    # 2. Extract lowercased latin words
    latin_words = [w.lower() for w in re.findall(r'[a-zA-Z]+', cleaned)]
    if not latin_words:
        return "unknown"

    # Check for Hinglish marker words
    hinglish_matches = sum(1 for w in latin_words if w in HINGLISH_KEYWORDS or w in HINGLISH_NORMALIZATION_MAP)
    hinglish_ratio = hinglish_matches / len(latin_words)

    if hinglish_matches >= 2 or hinglish_ratio >= 0.15:
        return "hinglish"

    # Otherwise classify as English
    return "english"


def normalize_hinglish(text: str) -> str:
    """
    Normalize informal Hinglish contractions and variations to standard Roman Hindi.
    Example: 'Meri pension nhi aa rhi h' -> 'Meri pension nahi aa rahi hai'
    """
    if not text:
        return ""

    def replace_token(match):
        word = match.group(0)
        lower_word = word.lower()
        if lower_word in HINGLISH_NORMALIZATION_MAP:
            replacement = HINGLISH_NORMALIZATION_MAP[lower_word]
            # Preserve capitalization if first letter was capitalized
            if word.istitle():
                return replacement.capitalize()
            elif word.isupper() and len(word) > 1:
                return replacement.upper()
            return replacement
        return word

    # Replace words using word boundary regex
    normalized = re.sub(r'\b[a-zA-Z]+\b', replace_token, text)
    # Collapse redundant spaces
    normalized = re.sub(r'\s+', ' ', normalized).strip()
    return normalized
