"""
Official Government Portal Registry & Matching Engine for Janta Darbar AI.
Maintains verified, curated official government portals for citizen grievance routing.
Prevents hallucination of official URLs and provides jurisdictional qualification.
"""

from typing import Dict, Any, List, Optional

# Verified Official Government Portal Registry
OFFICIAL_PORTALS_REGISTRY: List[Dict[str, Any]] = [
    {
        "id": "cpgrams",
        "name": "CPGRAMS (Centralized Public Grievance Redress and Monitoring System)",
        "url": "https://pgportal.gov.in/",
        "jurisdiction": "National / Central Ministries & Public Sector Bodies",
        "purpose": "Citizen grievance intake for central ministries, public sector banks, insurance, railways, national highways, and national welfare schemes.",
        "categories": [
            "Pension / Social Welfare",
            "Agriculture",
            "Road / Infrastructure",
            "Police / Law and Order",
            "Corruption / Vigilance",
            "Employment / Skill Development",
            "Other / Unknown"
        ],
        "verified": True
    },
    {
        "id": "jansunwai_up",
        "name": "Jansunwai-Samadhan (Uttar Pradesh State Grievance Redressal System)",
        "url": "https://jansunwai.up.nic.in/",
        "jurisdiction": "Uttar Pradesh (State, District Magistrate, Tehsil, Local Bodies)",
        "purpose": "State-level integrated grievance management platform for UP district administration, tehsils, blocks, police stations, and local municipal corporations.",
        "categories": [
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
            "Other / Unknown"
        ],
        "verified": True
    },
    {
        "id": "cybercrime_portal",
        "name": "National Cyber Crime Reporting Portal",
        "url": "https://cybercrime.gov.in/",
        "jurisdiction": "National / Ministry of Home Affairs",
        "purpose": "Official portal for reporting online financial fraud, cyber abuse, online extortion, and coordination with 1930 helpline.",
        "categories": ["Police / Law and Order", "Corruption / Vigilance"],
        "verified": True
    },
    {
        "id": "pmkisan_portal",
        "name": "PM-Kisan Official Scheme Portal",
        "url": "https://pmkisan.gov.in/",
        "jurisdiction": "National / Ministry of Agriculture",
        "purpose": "Farmer beneficiary status verification, Aadhaar land seeding rectification, and installment dispute tracking.",
        "categories": ["Agriculture"],
        "verified": True
    },
    {
        "id": "consumer_helpline",
        "name": "National Consumer Helpline (NCH)",
        "url": "https://consumerhelpline.gov.in/",
        "jurisdiction": "National / Department of Consumer Affairs",
        "purpose": "Grievance redressal for consumer exploitation, misleading billing, electricity overcharging, and private/public utility service failures.",
        "categories": ["Electricity", "Transport", "Municipal Services"],
        "verified": True
    }
]


def match_official_portals(
    category: str,
    jurisdiction: Optional[str] = None,
    text: str = ""
) -> List[Dict[str, Any]]:
    """
    Match and return verified official portals based on category, jurisdiction, and keywords.
    Ensures URLs are strictly from the verified registry and explains relevance.
    """
    matched = []
    text_lower = (text or "").lower()
    cat_lower = (category or "").lower()

    # 1. Specialized portal checks first
    if "cyber" in text_lower or "fraud" in text_lower or "1930" in text_lower or "online thagi" in text_lower:
        portal = next((p for p in OFFICIAL_PORTALS_REGISTRY if p["id"] == "cybercrime_portal"), None)
        if portal:
            matched.append({
                "name": portal["name"],
                "url": portal["url"],
                "purpose": portal["purpose"],
                "jurisdiction": portal["jurisdiction"],
                "relevance": "Direct official portal for cybercrime, financial fraud, and account freezing coordination.",
                "verified": portal["verified"]
            })

    if "kisan" in text_lower or "pm-kisan" in text_lower or "samman nidhi" in text_lower:
        portal = next((p for p in OFFICIAL_PORTALS_REGISTRY if p["id"] == "pmkisan_portal"), None)
        if portal and portal not in matched:
            matched.append({
                "name": portal["name"],
                "url": portal["url"],
                "purpose": portal["purpose"],
                "jurisdiction": portal["jurisdiction"],
                "relevance": "Dedicated scheme portal for PM-Kisan Samman Nidhi e-KYC and payment tracking.",
                "verified": portal["verified"]
            })

    # 2. State portal (Jansunwai UP) - Primary state grievance portal for district administration
    jansunwai = next((p for p in OFFICIAL_PORTALS_REGISTRY if p["id"] == "jansunwai_up"), None)
    if jansunwai:
        matched.append({
            "name": jansunwai["name"],
            "url": jansunwai["url"],
            "purpose": jansunwai["purpose"],
            "jurisdiction": jansunwai["jurisdiction"],
            "relevance": f"Primary state/district escalation portal for {category} grievances in Uttar Pradesh jurisdiction.",
            "verified": jansunwai["verified"]
        })

    # 3. National portal (CPGRAMS) - Central escalation portal
    cpgrams = next((p for p in OFFICIAL_PORTALS_REGISTRY if p["id"] == "cpgrams"), None)
    if cpgrams:
        matched.append({
            "name": cpgrams["name"],
            "url": cpgrams["url"],
            "purpose": cpgrams["purpose"],
            "jurisdiction": cpgrams["jurisdiction"],
            "relevance": "Nationwide appellate and central government ministry escalation portal (CPGRAMS).",
            "verified": cpgrams["verified"]
        })

    # 4. Consumer helpline if billing or consumer dispute
    if "bill" in text_lower or "overcharg" in text_lower or "meter" in text_lower or "extra money" in text_lower:
        consumer = next((p for p in OFFICIAL_PORTALS_REGISTRY if p["id"] == "consumer_helpline"), None)
        if consumer and consumer not in matched:
            matched.append({
                "name": consumer["name"],
                "url": consumer["url"],
                "purpose": consumer["purpose"],
                "jurisdiction": consumer["jurisdiction"],
                "relevance": "Consumer affairs portal for billing overcharge disputes and utility service grievances.",
                "verified": consumer["verified"]
            })

    return matched
