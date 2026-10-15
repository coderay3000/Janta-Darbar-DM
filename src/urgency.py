"""
Rule-based urgency estimation module for Janta Darbar AI.
Evaluates severity signals, vulnerability markers, duration delays,
and emergency keywords to assign an indicative priority level.

ETHICAL SAFEGUARD:
Urgency assessment is based strictly on transparent keyword rules.
Does not claim to be a predictive or clinically verified emergency assessment.
"""

import re
from typing import Dict, Any, List

# Keyword patterns for urgency signals across Hindi, English, and Hinglish
CRITICAL_PATTERNS = [
    (r"(accident|durghatna|durghatnayein|marne|maut|death|life threatening|ambulance|hospital|दुर्घटना|मौत|मृत्यु|अस्पताल|एम्बुलेंस)", "Severe safety hazard or medical emergency risk"),
    (r"(current lagne|live wire|nanga taar|electric shock|करंट लगने|नंगा तार|बिजली का करंट|हाई टेंशन)", "Severe electrical hazard / electrocution risk"),
    (r"(starvation|hunger|bhookh|bhookhmari|khane ka sankat|eating crisis|भूख|भूखमरी|खाने का संकट|अन्न संकट)", "Extreme food distress / hunger risk"),
    (r"(poisonous water|dooshit jal|toxic water|cholera|dengue outbreak|महामारी|दूषित जल|हैजा|उल्टी-दस्त)", "Severe water contamination / disease outbreak risk"),
    (r"(jaan se maarne|murder|firing|jaanleva|जान से मारने|हत्या|जानलेवा हमला|रंगदारी|फिरौती)", "Imminent threat to life or violent crime risk"),
    (r"(collapse|pul toot|bridge collapse|dhas gayi|dhas gaya|severely flooded|cut off|पुलिया टूट|पुल टूट|संपर्क कट|धंस गई|धंस गया|जलमग्न)", "Critical infrastructure collapse / village cut off"),
    (r"(emergency|aapatkalin|urgent|atishighra|turant|tatkal|आपातकालीन|अतिशीघ्र|तुरंत|तत्काल)", "Explicit emergency / urgent intervention requested"),
]

HIGH_PATTERNS = [
    (r"(widow|vidhwa|vidva|vridh|vridha|elderly|old age|senior citizen|buzurg|विधवा|वृद्ध|वृद्धा|वृद्धावस्था|बुजुर्ग|वरिष्ठ नागरिक)", "Vulnerable citizen indicator (Elderly / Widow)"),
    (r"(disabled|divyang|viklang|handicapped|blind|drishtihin|दिव्यांग|विकलांग|दृष्टिहीन|नेत्रहीन|अशक्त)", "Vulnerable citizen indicator (Disability / Divyang)"),
    (r"(dilapidated|jarrar|roof leaking|chhat gir|छत गिर|जर्जर भवन|दीवार गिरी|मकान गिर)", "Structural safety risk (building / school / housing)"),
    (r"(fasal barbaad|crop loss|olavrishti|सूखा|ओलावृष्टि|फसल बर्बाद|मुआवजा)", "Severe agricultural distress / crop damage"),
    (r"([4-9]|1[0-2])\s*(mahine|mahina|months|mhn|महीने|माह)", "Prolonged pending duration (4 to 12 months)"),
    (r"([1-9]|10)\s*(saal|years|yr|bars|वर्ष|साल)", "Prolonged pending duration (> 1 year)"),
    (r"(pichle\s+\d+\s+mahine|last\s+\d+\s+months|पिछले\s+\d+\s+महीने|पिछले\s+\d+\s+साल)", "Extended systemic delay indicated"),
    (r"(illegal|bribe|ghoosh|dhamki|threat|abuse|abhadra|rishwat|रिश्वत|घूस|धमकी|अभद्र|शोषण)", "Serious administrative misconduct / exploitation reported"),
    (r"(pothole|khadde|khadda|drainage overflow|waterlogged|jal jamaav|jalbhorav|गड्ढे|गड्ढा|जलभराव|नाली जाम|खस्ताहाल)", "Hazardous infrastructure condition"),
]

MEDIUM_PATTERNS = [
    (r"([2-3])\s*(mahine|mahina|months|mhn|महीने|माह)", "Moderate delay (2-3 months)"),
    (r"(application pending|aavedan\s*lambit|block office|tehsil|आवेदन लंबित|ब्लॉक|तहसील|कार्यालय)", "Standard pending administrative processing"),
    (r"(ration card|fingerprint|kyc|portal|server down|बायोमेट्रिक|फिंगरप्रिंट|केवाईसी|सर्वर)", "Technical / verification impediment"),
]

# Negation and hypothetical indicators
NEGATION_MARKERS = [
    r"\bnot\b", r"\bdid\s*not\b", r"\bno\b", r"\bwas\s*not\b", r"\bnever\b",
    r"\bnahi\b", r"\bnahin\b", r"\bnhi\b", r"\bनहीं\b", r"\bना\b",
    r"\brumor\b", r"\bafwah\b", r"\bअफवाह\b", r"\bfalse\b", r"\bjhooth\b"
]


def _is_negated_match(text: str, start_idx: int, end_idx: int) -> bool:
    """Check if a matched urgency keyword is negated in its immediate clause context."""
    # Look back up to 35 characters before the match
    window_before = text[max(0, start_idx - 35):start_idx].lower()
    # Look ahead up to 25 characters after the match
    window_after = text[end_idx:min(len(text), end_idx + 25)].lower()

    for neg in NEGATION_MARKERS:
        if re.search(neg, window_before) or re.search(neg, window_after):
            return True
    return False


def estimate_urgency(text: str) -> Dict[str, Any]:
    """
    Estimate grievance urgency using transparent rule-based heuristics.
    Includes clause-level negation handling to avoid false emergency alarms.
    
    Returns structured priority, numerical score (1-10), triggering factors,
    and system attribution.
    """
    if not text or not text.strip():
        return {
            "priority": "Low",
            "score": 1,
            "factors": ["No grievance content provided"],
            "model_type": "rule_based_baseline_v1",
            "urgency_source": "rule_based_signals",
            "immediate_safety_risk": False
        }

    lower_text = text.lower()
    matched_factors: List[str] = []
    score = 2  # Base baseline score for any filed grievance

    # Check Critical Signals with negation detection
    is_critical = False
    for pattern, description in CRITICAL_PATTERNS:
        for match in re.finditer(pattern, lower_text, re.IGNORECASE):
            if _is_negated_match(lower_text, match.start(), match.end()):
                # Keyword is negated; do not treat as an active emergency
                continue
            score += 4
            if description not in matched_factors:
                matched_factors.append(description)
            is_critical = True
            break

    # Check High Signals (vulnerability and systemic duration markers)
    for pattern, description in HIGH_PATTERNS:
        if re.search(pattern, lower_text, re.IGNORECASE):
            score += 2
            if description not in matched_factors:
                matched_factors.append(description)

    # Check Medium Signals
    for pattern, description in MEDIUM_PATTERNS:
        for match in re.finditer(pattern, lower_text, re.IGNORECASE):
            score += 1
            if description not in matched_factors:
                matched_factors.append(description)
            break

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

    # Prominent safety review factor if critical danger is alleged
    if priority == "Critical" or is_critical:
        matched_factors.insert(0, "POTENTIAL IMMEDIATE SAFETY RISK: Requires prompt officer evaluation (allegation unverified)")

    return {
        "priority": priority,
        "score": score,
        "factors": matched_factors,
        "model_type": "rule_based_baseline_v1",
        "urgency_source": "rule_based_signals",
        "immediate_safety_risk": is_critical
    }
