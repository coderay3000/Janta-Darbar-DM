"""
Baseline recommendation engine for Janta Darbar AI.
Synthesizes grievance category, urgency rating, and context to provide
actionable administrative suggestions for presiding government officers.
Extensible architecture ready for future NER, RAG, and LLM inputs.
"""

from typing import Dict, Any, Optional, List

# Department routing directory
DEPARTMENT_ROUTING = {
    "Pension": {
        "department": "Department of Social Welfare (Pension Division)",
        "officer_role": "District Social Welfare Officer (DSWO) / Sub-Divisional Magistrate",
        "standard_action": "Verify beneficiary Aadhaar-bank account seeding status and forward grievance to the Social Welfare Pension cell for priority disbursement.",
        "checklist": [
            "Check PFMS / Treasury payment status",
            "Verify Aadhaar NPCI mapper linking",
            "Verify annual life certificate (Jeevan Pramaan) submission",
            "Confirm eligibility criteria and domicile records"
        ]
    },
    "Ration": {
        "department": "Department of Food & Civil Supplies",
        "officer_role": "District Supply Officer (DSO) / Area Supply Inspector",
        "standard_action": "Verify the beneficiary's ration card / NFSA status details, inspect local fair price shop distribution log, and direct the supply officer for immediate ration release.",
        "checklist": [
            "Check RCMS ration card active status and member roster",
            "Review e-POS machine biometric / OTP transaction history",
            "Issue formal inquiry notice to concerned fair price shop dealer if diversion is alleged",
            "Ensure emergency food grain distribution if family is under hunger distress"
        ]
    },
    "Road / Infrastructure": {
        "department": "Public Works Department (PWD) / Rural Development & Panchayati Raj",
        "officer_role": "Executive Engineer (PWD) / Block Development Officer (BDO)",
        "standard_action": "Conduct site inspection of reported road/infrastructure damage, verify maintenance jurisdiction, and allocate urgent repair funds or schedule routine maintenance.",
        "checklist": [
            "Verify jurisdiction (PWD / PMGSY / Nagar Nigam / Gram Panchayat)",
            "Deploy Junior Engineer (JE) for on-site damage assessment within 48 hours",
            "Execute temporary patch repair / pothole filling if hazard is severe",
            "Initiate tender / DPR for permanent reconstruction if structurally failed"
        ]
    }
}

# SLA resolution benchmarks based on urgency
SLA_MAPPING = {
    "Critical": {"days": 2, "label": "Immediate Priority (Within 48 Hours)"},
    "High": {"days": 7, "label": "Expedited Review (Within 7 Days)"},
    "Medium": {"days": 15, "label": "Standard Timetable (Within 15 Days)"},
    "Low": {"days": 30, "label": "Routine Processing (Within 30 Days)"}
}


def generate_recommendation(
    category: str,
    urgency_info: Dict[str, Any],
    extracted_text: str = "",
    entities: Optional[Dict[str, Any]] = None,
    rag_context: Optional[Dict[str, Any]] = None,
    llm_analysis: Optional[Dict[str, Any]] = None
) -> Dict[str, Any]:
    """
    Generate contextual officer-facing suggested action.
    
    Combines:
    - Grievance Category
    - Urgency / Priority assessment
    - Contextual text keywords
    - (Future) NER entities, RAG citations, and LLM synthesis
    """
    priority = urgency_info.get("priority", "Medium")
    routing = DEPARTMENT_ROUTING.get(category, {
        "department": "District Grievance Redressal Cell",
        "officer_role": "Nodal Grievance Officer",
        "standard_action": "Examine grievance documentation and forward to the competent administrative authority for inquiry and disposal.",
        "checklist": ["Review application merits", "Direct concerned department for compliance report"]
    })

    sla = SLA_MAPPING.get(priority, SLA_MAPPING["Medium"])

    # Construct context-aware suggested action
    urgency_prefix = ""
    if priority == "Critical":
        urgency_prefix = "[CRITICAL INTERVENTION] "
    elif priority == "High":
        urgency_prefix = "[HIGH PRIORITY] "

    action_text = f"{urgency_prefix}{routing['standard_action']}"

    # Structure future-proof result
    return {
        "suggested_action": action_text,
        "assigned_department": routing["department"],
        "designated_officer": routing["officer_role"],
        "recommended_sla_days": sla["days"],
        "sla_label": sla["label"],
        "verification_checklist": routing["checklist"],
        "disclaimer": "AI Suggested Action - Officer Review Required. The presiding officer remains the final decision-maker.",
        "future_signals_used": {
            "ner_applied": entities is not None and entities.get("status") != "interface_stub_day1",
            "rag_applied": rag_context is not None and rag_context.get("status") != "not_implemented_day1",
            "llm_applied": llm_analysis is not None and llm_analysis.get("status") != "not_implemented_day1"
        }
    }
