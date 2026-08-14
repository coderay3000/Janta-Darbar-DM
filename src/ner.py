"""
Named Entity Recognition (NER) Module for Janta Darbar AI.
Day 1: Interface contract and light baseline regex extractors (phone/duration).
Future Phases: Fine-tuned IndicNER / Multilingual RoBERTa NER for government entities.
"""

import re
from typing import Dict, Any, Optional


def extract_entities(text: str) -> Dict[str, Any]:
    """
    Extract administrative entities from grievance text.
    
    Target Entities for Future Phases:
    - person: Citizen name
    - village: Village / Mohalla name
    - district: District / Tehsil name
    - location: Specific landmark / road name
    - duration: Delay timeframe
    - department: Mentioned government department
    - problem_details: Core complaint summary
    
    Day-1 returns a clean structured interface stub with demonstrable lightweight regex signals.
    """
    if not text:
        return {
            "person": None,
            "village": None,
            "district": None,
            "location": None,
            "duration": None,
            "department": None,
            "problem_details": None,
            "status": "interface_stub_day1"
        }

    # Lightweight regex signals for demonstration
    phone_match = re.search(r'\b[6-9]\d{9}\b', text)
    duration_match = re.search(r'\b\d+\s*(mahine|mahina|months|mhn|saal|years)\b', text, re.IGNORECASE)

    return {
        "person": None,
        "village": None,
        "district": None,
        "location": None,
        "duration": duration_match.group(0) if duration_match else None,
        "phone_number": phone_match.group(0) if phone_match else None,
        "department": None,
        "problem_details": None,
        "status": "interface_stub_day1",
        "description": "NER model integration planned for Phase 4 (IndicNER/Multilingual Token Classification)."
    }
