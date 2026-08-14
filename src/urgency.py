"""
Rule-based urgency estimation module for Janta Darbar AI.
Evaluates severity signals, vulnerability markers, duration delays,
and emergency keywords to assign an indicative priority level.
"""

import re
from typing import Dict, Any, List

# Keyword patterns for urgency signals across Hindi, English, and Hinglish
CRITICAL_PATTERNS = [
    (r"(accident|durghatna|durghatnayein|marne|maut|death|life threatening|ambulance|hospital|दुर्घटना|मौत|मृत्यु|अस्पताल|एम्बुलेंस)", "Severe safety hazard or medical emergency risk"),
    (r"(starvation|hunger|bhookh|bhookhmari|khane ka sankat|eating crisis|भूख|भूखमरी|खाने का संकट|अन्न संकट)", "Extreme food distress / hunger risk"),
    (r"(collapse|pul toot|bridge collapse|dhas gayi|dhas gaya|severely flooded|cut off|पुलिया टूट|पुल टूट|संपर्क कट|धंस गई|धंस गया|जलमग्न)", "Critical infrastructure collapse / village cut off"),
    (r"(emergency|aapatkalin|urgent|atishighra|turant|आपातकालीन|अतिशीघ्र|तुरंत|तत्काल)", "Explicit emergency / urgent intervention requested"),
]

HIGH_PATTERNS = [
    (r"(widow|vidhwa|vidva|vridh|vridha|elderly|old age|senior citizen|buzurg|विधवा|वृद्ध|वृद्धा|वृद्धावस्था|बुजुर्ग|वरिष्ठ नागरिक)", "Vulnerable citizen indicator (Elderly / Widow)"),
    (r"(disabled|divyang|viklang|handicapped|blind|drishtihin|दिव्यांग|विकलांग|दृष्टिहीन|नेत्रहीन|अशक्त)", "Vulnerable citizen indicator (Disability / Divyang)"),
    (r"([4-9]|1[0-2])\s*(mahine|mahina|months|mhn|महीने|माह)", "Prolonged pending duration (4 to 12 months)"),
    (r"([1-9]|10)\s*(saal|years|yr|bars|वर्ष|साल)", "Prolonged pending duration (> 1 year)"),
    (r"(pichle\s+\d+\s+mahine|last\s+\d+\s+months|पिछले\s+\d+\s+महीने|पिछले\s+\d+\s+साल)", "Extended systemic delay indicated"),
    (r"(illegal|bribe|ghoosh|dhamki|threat|abuse|abhadra|रिश्वत|घूस|धमकी|अभद्र|शोषण)", "Serious administrative misconduct / exploitation reported"),
    (r"(pothole|khadde|khadda|drainage overflow|waterlogged|jal jamaav|jalbhorav|गड्ढे|गड्ढा|जलभराव|नाली जाम|खस्ताहाल)", "Hazardous infrastructure condition"),
]

MEDIUM_PATTERNS = [
    (r"([2-3])\s*(mahine|mahina|months|mhn|महीने|माह)", "Moderate delay (2-3 months)"),
    (r"(application pending|aavedan\s*lambit|block office|tehsil|आवेदन लंबित|ब्लॉक|तहसील|कार्यालय)", "Standard pending administrative processing"),
    (r"(ration card|fingerprint|kyc|portal|server down|बायोमेट्रिक|फिंगरप्रिंट|केवाईसी|सर्वर)", "Technical / verification impediment"),
]


def estimate_urgency(text: str) -> Dict[str, Any]:
    """
    Estimate grievance urgency using transparent rule-based heuristics.
    
    Returns structured priority, numerical score (1-10), triggering factors,
    and system attribution.
    """
    if not text or not text.strip():
        return {
            "priority": "Low",
            "score": 1,
            "factors": ["No grievance content provided"],
            "model_type": "rule_based_baseline_v1"
        }

    lower_text = text.lower()
    matched_factors: List[str] = []
    score = 2  # Base baseline score for any filed grievance

    # Check Critical Signals
    is_critical = False
    for pattern, description in CRITICAL_PATTERNS:
        if re.search(pattern, lower_text, re.IGNORECASE):
            score += 4
            if description not in matched_factors:
                matched_factors.append(description)
            is_critical = True

    # Check High Signals
    for pattern, description in HIGH_PATTERNS:
        if re.search(pattern, lower_text, re.IGNORECASE):
            score += 2
            if description not in matched_factors:
                matched_factors.append(description)

    # Check Medium Signals
    for pattern, description in MEDIUM_PATTERNS:
        if re.search(pattern, lower_text, re.IGNORECASE):
            score += 1
            if description not in matched_factors:
                matched_factors.append(description)

    # Cap score between 1 and 10
    score = max(1, min(10, score))

    # Priority tier determination
    if is_critical and score >= 8:
        priority = "Critical"
    elif is_critical or score >= 6:
        priority = "High" if not is_critical or score < 8 else "Critical"
    elif score >= 4:
        priority = "Medium"
    else:
        priority = "Low"

    # Default factor if none explicitly triggered
    if not matched_factors:
        matched_factors.append("Standard grievance intake (no explicit critical/high keywords detected)")

    return {
        "priority": priority,
        "score": score,
        "factors": matched_factors,
        "model_type": "rule_based_baseline_v1"
    }

