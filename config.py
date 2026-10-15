"""
Configuration module for Janta Darbar AI.
Manages file paths, model parameters, grievance categories, server configurations,
and Gemini LLM environment settings.
"""

import os
from pathlib import Path
from typing import List
from dotenv import load_dotenv

# Base Project Paths
BASE_DIR = Path(__file__).resolve().parent

# Explicitly load .env from the project root
ENV_FILE = BASE_DIR / ".env"
if ENV_FILE.exists():
    load_dotenv(dotenv_path=ENV_FILE)
else:
    load_dotenv()

DATA_DIR = BASE_DIR / "data"
DATA_RAW_DIR = DATA_DIR / "raw"
DATA_PROCESSED_DIR = DATA_DIR / "processed"
MODELS_DIR = BASE_DIR / "models"
CLASSIFIER_DIR = MODELS_DIR / "classifier"
FRONTEND_DIR = BASE_DIR / "frontend"

# Ensure directories exist
for directory in [DATA_RAW_DIR, DATA_PROCESSED_DIR, CLASSIFIER_DIR, FRONTEND_DIR]:
    directory.mkdir(parents=True, exist_ok=True)

# LLM & Multi-Provider Integration Settings (Groq & Gemini)
GEMINI_API_KEY = (os.getenv("GEMINI_API_KEY", "").strip() or os.getenv("GOOGLE_API_KEY", "").strip())
GEMINI_MODEL = (os.getenv("GEMINI_MODEL", "gemini-2.5-flash").strip()) or "gemini-2.5-flash"
GROQ_API_KEY = os.getenv("GROQ_API_KEY", "").strip()
GROQ_MODEL = os.getenv("GROQ_MODEL", "qwen/qwen3.8-27b").strip()

# Auto-detect active provider if not explicitly forced
explicit_provider = os.getenv("LLM_PROVIDER", "").strip().lower()
if explicit_provider in ["groq", "gemini"]:
    LLM_PROVIDER = explicit_provider
elif GROQ_API_KEY:
    LLM_PROVIDER = "groq"
elif GEMINI_API_KEY:
    LLM_PROVIDER = "gemini"
else:
    LLM_PROVIDER = "gemini"

LLM_ENABLED = os.getenv("LLM_ENABLED", "true").lower() == "true"
APP_ENV = os.getenv("APP_ENV", "development").strip()
LOG_LEVEL = os.getenv("LOG_LEVEL", "INFO").strip()

# NLP & Classifier Settings (Lightweight CPU-Compatible Baseline)
MODEL_NAME = os.getenv(
    "MODEL_NAME", 
    "sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2"
)
DEVICE = os.getenv("DEVICE", "cpu")
CONFIDENCE_THRESHOLD = float(os.getenv("CONFIDENCE_THRESHOLD", "0.28"))
MODEL_ARTIFACT_PATH = CLASSIFIER_DIR / "grievance_classifier.joblib"

# Primary Grievance Categories (Broad District Administration Domains + Fallback)
CATEGORIES: List[str] = [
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
    "Municipal Services",
    "Corruption / Vigilance",
    "Employment / Skill Development",
    "Other / Unknown",
]

# Legacy/Short Name Mapping for Backwards Compatibility
CATEGORY_ALIASES = {
    "Pension": "Pension / Social Welfare",
    "Ration": "Ration / Food Supply",
    "Road": "Road / Infrastructure",
    "Road / Infrastructure": "Road / Infrastructure",
    "Roads": "Road / Infrastructure",
    "Police": "Police / Law and Order",
    "Municipal": "Municipal Services",
    "Corruption": "Corruption / Vigilance",
    "Employment": "Employment / Skill Development",
    "Unknown / Out of Scope": "Other / Unknown",
    "Other/Unknown": "Other / Unknown",
}

UNKNOWN_CATEGORY = "Other / Unknown"

# Supported Text Languages (Text-Only Mode)
SUPPORTED_LANGUAGES: List[str] = [
    lang.strip() for lang in os.getenv("SUPPORTED_LANGUAGES", "hindi,english,hinglish").split(",")
]

# Server Settings
API_HOST = os.getenv("API_HOST", "127.0.0.1")
API_PORT = int(os.getenv("API_PORT", "8001"))
API_RELOAD = os.getenv("API_RELOAD", "false").lower() == "true"
