"""
Baseline recommendation engine for Janta Darbar AI.
Synthesizes grievance category, urgency rating, and context to provide
actionable administrative suggestions for presiding government officers across
13 functional domains and an Out-of-Scope fallback.

ETHICAL SAFEGUARD:
AI recommendations are decision-support suggestions only.
Presiding officers remain the sole statutory authority.
Never asserts verified government rules, statutory deadlines, or guaranteed outcomes.
"""

from typing import Dict, Any, Optional, List
import config

# Comprehensive Department Routing Directory with verified jurisdiction caveats
DEPARTMENT_ROUTING: Dict[str, Dict[str, Any]] = {
    "Pension / Social Welfare": {
        "department": "Department of Social Welfare (Requires scheme & jurisdiction verification)",
        "officer_role": "District Social Welfare Officer (DSWO) / Sub-Divisional Officer",
        "standard_action": "Verify the exact pension scheme and beneficiary/application record through the authorized process. Check recorded payment status for the reported period and any recorded reason for interruption. Review prior complaint references and confirm the responsible office.",
        "checklist": [
            "Identify exact scheme (Old Age, Widow, Divyang) and jurisdiction",
            "Verify beneficiary status through authorized DBT / social welfare portal",
            "Check payment credit status and failure/rejection reasons for reported period",
            "Check whether KYC/Aadhaar re-authentication or annual life certificate (Jeevan Pramaan) is pending",
            "Review prior complaint references and recorded departmental action",
            "Confirm the responsible office and applicable redetermination process"
        ]
    },
    "Ration / Food Supply": {
        "department": "Department of Food & Civil Supplies (Requires local jurisdiction confirmation)",
        "officer_role": "District Supply Officer (DSO) / Area Supply Inspector",
        "standard_action": "Verify the applicable scheme/card record and the reported distribution period through an authorized process. Review available transaction or distribution records. Clarify whether the complaint concerns non-delivery, quantity, record correction, or technical issue, then confirm the current official grievance route.",
        "checklist": [
            "Identify scheme/card category (Antyodaya / Priority Household / BPL) and relevant period",
            "Verify records through authorized RCMS portal or dealer register",
            "Check available e-POS biometric transaction logs and server error records",
            "Clarify whether issue is non-delivery, quantity discrepancy, dealer refusal, or biometric failure",
            "Review previous complaint references and dealer inspection history",
            "Confirm the competent authority and current official complaint route"
        ]
    },
    "Road / Infrastructure": {
        "department": "Jurisdiction Unclear (Confirm maintaining agency: PWD / NHAI / PMGSY / Nagar Nigam / Gram Panchayat)",
        "officer_role": "Executive Engineer / Assistant Engineer of maintaining agency",
        "standard_action": "Verify the location and identify the authority responsible for the specific road/asset. If the complaint alleges a possible immediate safety hazard, flag it for prompt human assessment. Otherwise, consider inspection and review of existing maintenance records.",
        "checklist": [
            "Verify exact location and asset identity (village link road, highway, urban road)",
            "Confirm maintaining agency (PWD / NHAI / Rural Development / Municipal / Panchayat)",
            "Assess potential immediate safety hazard based on citizen report",
            "Review prior complaint, work order, or contractor defect liability records",
            "Consider on-site inspection by the competent engineering authority",
            "Record outcome and work schedule through verified official channels"
        ]
    },
    "Electricity": {
        "department": "Electricity Distribution Corporation (DISCOM) / State Power Corporation",
        "officer_role": "Executive Engineer (Electricity) / Sub-Divisional Officer (SDO)",
        "standard_action": "Verify whether complaint involves power outage, burnt transformer, billing anomaly, or safety hazard (live wire/tilted pole). If safety hazard exists, alert field line staff for immediate inspection. For billing issues, request meter testing and verification of recorded consumption.",
        "checklist": [
            "Identify feeder, substation, and transformer location or consumer account number",
            "Assess immediate safety risk (live fallen conductor, sparking, hanging wires)",
            "Verify recorded outage logs and transformer load status at local substation",
            "For billing disputes, check historical consumption pattern and meter reading audit",
            "Review lineman/meter reader logs and pending connection sanction records",
            "Dispatch prompt instruction to competent SDO/Junior Engineer for ground report"
        ]
    },
    "Water Supply": {
        "department": "Jal Sansthan / Jal Nigam / Rural Drinking Water Mission (Panchayati Raj)",
        "officer_role": "Executive Engineer / Assistant Engineer (Water Supply) / BDO",
        "standard_action": "Determine source and jurisdiction (urban piped supply vs rural tubewell/handpump). For water contamination or total supply cutoff, recommend emergency water tanker deployment and water quality testing. For pipeline breakage, instruct repair crew dispatch.",
        "checklist": [
            "Identify exact location and type of water asset (piped tap water, handpump, tubewell, overhead tank)",
            "Confirm maintaining authority (Jal Nigam, Nagar Palika, Gram Panchayat Water Committee)",
            "Evaluate contamination / public health risk (diarrhea, cholera, foul odor, sewage mix)",
            "Check tubewell motor/pump functionality and repair history",
            "Arrange temporary relief (potable water tanker) if supply disrupted for multiple days",
            "Inspect pipeline leakage or unauthorized tapping through competent engineering staff"
        ]
    },
    "Sanitation": {
        "department": "Urban Local Body (Nagar Nigam / Nagar Palika) / District Panchayat Raj Officer (DPRO)",
        "officer_role": "Municipal Sanitary Inspector / Assistant Municipal Commissioner / DPRO",
        "standard_action": "Determine administrative jurisdiction (urban municipal ward vs rural Gram Panchayat). For choked drains, sewage overflow, or uncollected garbage heaps, suggest localized sanitation drive, disinfectant spraying, and worker roster review.",
        "checklist": [
            "Identify location (ward, street, rural settlement) and responsible sanitation agency",
            "Evaluate vector-borne disease outbreak risk (dengue, malaria, mosquito breeding)",
            "Inspect open drain blockage, sewer overflow, or community toilet hygiene status",
            "Verify sanitation worker attendance and door-to-door garbage collection vehicle logs",
            "Review past sanitation complaints in the locality and contractor compliance",
            "Coordinate with sanitary inspector for prompt cleaning and insecticide fogging"
        ]
    },
    "Healthcare": {
        "department": "Department of Medical, Health & Family Welfare",
        "officer_role": "Chief Medical Officer (CMO) / Medical Superintendent (CHC/District Hospital)",
        "standard_action": "Verify reported facility (PHC, CHC, District Hospital). Check doctor availability, emergency medicine stock, and ambulance log. If allegation concerns medical negligence, life-threatening delay, or illegal charges, initiate inquiry under competent medical authority.",
        "checklist": [
            "Identify specific health facility (PHC, CHC, Sub-center, District Civil Hospital)",
            "Check duty doctor and nursing staff attendance register for reported date and shift",
            "Review stock register for essential medicines (anti-venom, anti-rabies, emergency drugs)",
            "For ambulance delay complaints, inspect 108/102 dispatch time and GPS tracking logs",
            "Verify Ayushman Bharat / Janani Suraksha Yojana beneficiary entitlement records",
            "Require formal fact-finding report from CMO / Medical Superintendent"
        ]
    },
    "Education": {
        "department": "Department of Basic Education / Secondary Education",
        "officer_role": "Basic Shiksha Adhikari (BSA) / District Inspector of Schools (DIOS)",
        "standard_action": "Verify school name, location, and nature of complaint (teacher absenteeism, mid-day meal quality, dilapidated building, basic amenities). If building collapse or structural risk is alleged, recommend immediate technical inspection.",
        "checklist": [
            "Identify school name, U-DISE code, and administrative block",
            "Check teacher biometric or manual attendance records for the reported period",
            "Review Mid-Day Meal (MDM) kitchen inspection logs and food quality records",
            "Assess physical infrastructure safety (building roof leakage, boundary wall, toilet facilities)",
            "Check free textbook, uniform, and student scholarship disbursement records",
            "Direct Block Education Officer (BEO) to conduct surprise physical inspection"
        ]
    },
    "Land / Revenue": {
        "department": "Revenue Department / District Collectorate",
        "officer_role": "Sub-Divisional Magistrate (SDM) / Tehsildar / Competent Revenue Authority",
        "standard_action": "Verify land parcel details (khata, khasra number, village). Distinguish purely administrative matters (mutation, demarcation, copy issuance) from civil/subjudice court disputes. For public land encroachment, suggest joint revenue-police verification.",
        "checklist": [
            "Identify land parcel details (Village, Khasra/Gata number, Khatauni record)",
            "Verify whether matter is pending in judicial/revenue court (SDM/Commissioner/High Court)",
            "Check status of mutation (dakhil-kharij) or demarcation (napi) on revenue portal",
            "If encroachment on Gram Sabha / pond / pasture land is alleged, review revenue map",
            "Review Lekhpal and Kanungo field reports and any prior demarcation orders",
            "Instruct Tehsildar/Revenue Inspector for on-spot physical inspection with revenue records"
        ]
    },
    "Housing": {
        "department": "Rural Development Agency (DRDA) / State Urban Development Agency (DUDA)",
        "officer_role": "Project Director (DRDA) / District Urban Development Officer / BDO",
        "standard_action": "Verify housing scheme (PMAY-Gramin, PMAY-Urban). Check applicant registration, survey list eligibility, and installment sanction status. For pending installment, verify geo-tagging and construction stage inspection reports.",
        "checklist": [
            "Identify scheme (PMAY-G / PMAY-U) and beneficiary registration ID",
            "Verify applicant inclusion in SECC / Awas Plus eligibility list",
            "Check geo-tagging photo uploads and construction milestone approval status",
            "Review bank account IFSC details and DBT payment processing transaction log",
            "Inquire into allegations of exclusion of eligible poor or bribery by local intermediaries",
            "Issue notice to Panchayat Secretary / Block Coordinator for physical status report"
        ]
    },
    "Agriculture": {
        "department": "Department of Agriculture & Farmers Welfare / Cooperative Department",
        "officer_role": "Deputy Director of Agriculture (DDA) / District Agriculture Officer",
        "standard_action": "Identify relevant agriculture scheme (PM-Kisan, PMFBY crop insurance, fertilizer supply, irrigation). Check farmer registration, land seeding, and Aadhaar linkage status. For fertilizer black marketing, recommend immediate inspection of cooperative/retail dealer stock.",
        "checklist": [
            "Verify farmer registration details, land seeding status, and Aadhaar authentication",
            "Check PM-Kisan portal installment status and reason for stop-payment if applicable",
            "For crop loss complaints, verify notification under PMFBY and joint survey assessment",
            "For fertilizer/seed complaints, inspect cooperative society point-of-sale register and buffer stock",
            "For canal irrigation issues, coordinate with Irrigation Department (Sinchaai Vibhag) for tail-end supply",
            "Submit factual report to District Agriculture Officer for necessary intervention"
        ]
    },
    "Police / Law and Order": {
        "department": "District Police Administration",
        "officer_role": "Sub-Divisional Police Officer (SDPO) / Circle Officer / Station House Officer",
        "standard_action": "Ascertain whether complaint reports non-registration of FIR, extortion, illegal liquor, harassment, or imminent threat to life. If imminent threat or violence is alleged, flag for urgent police supervision. Remind that statutory policing remains under competent police authority.",
        "checklist": [
            "Identify police station (Thana) jurisdiction and reported incident date/time",
            "Ascertain whether formal written complaint / GD entry / FIR was lodged",
            "Assess threat level to citizen safety or public tranquility",
            "For non-registration of FIR, forward to Circle Officer (CO) / SP for supervision under CrPC/BNSS",
            "Review status of cybercrime complaints on National Cyber Crime Reporting Portal (1930)",
            "Require Station House Officer (SHO) to submit factual report to competent supervisory officer"
        ]
    },
    "Transport": {
        "department": "Transport Department / State Road Transport Corporation (UPSRTC/equivalent)",
        "officer_role": "Regional Transport Officer (RTO) / Regional Manager (State Roadways)",
        "standard_action": "Determine whether issue relates to state public bus service (route skipping, bus condition, timing) or private commercial transport (overcharging, overloading, permit violation, rash driving). Route to RTO or roadways depot manager accordingly.",
        "checklist": [
            "Identify route, bus stop, bus registration number, or state transport depot",
            "Confirm whether complaint concerns state roadways or private transport operators",
            "Check bus operating schedules, rural connectivity coverage, and stoppage orders",
            "For overcharging or permit violations, direct RTO enforcement squad for vehicle checking",
            "For RTO office delays (driving license, fitness), review SARATHI/VAHAN portal application status",
            "Forward grievance to Regional Manager (Roadways) / RTO for operational review"
        ]
    },
    "Municipal Services": {
        "department": "Urban Local Body / Nagar Nigam / Nagar Palika Parishad",
        "officer_role": "Municipal Commissioner / Executive Officer (EO)",
        "standard_action": "Verify municipal ward and nature of civic service deficiency (street lighting, stray animals, park maintenance, commercial encroachment). Coordinate with the competent municipal engineering/health section for ground action.",
        "checklist": [
            "Verify municipal ward number, property, and exact locality boundary",
            "Identify responsible municipal section (Streetlight / Engineering / Health / Encroachment)",
            "Review past maintenance logs and contractor repair timelines for the reported area",
            "Direct Ward Inspector / Executive Officer to submit inspection report"
        ]
    },
    "Corruption / Vigilance": {
        "department": "District Anti-Corruption & Vigilance Cell / District Collectorate",
        "officer_role": "Chief Development Officer (CDO) / Additional District Magistrate (Finance & Revenue)",
        "standard_action": "Examine whether specific allegations, named officials, bribe demands, or financial embezzlement are reported. Maintain strict confidentiality to avoid compromising inquiry. Refer to competent statutory vigilance mechanism.",
        "checklist": [
            "Ascertain specific government office, scheme, and personnel named in complaint",
            "Check for prima facie corroborative material or transaction reference without compromising inquiry",
            "Ensure whistleblower/citizen identity protection against administrative reprisal",
            "Submit confidential preliminary fact-finding report to District Magistrate"
        ]
    },
    "Employment / Skill Development": {
        "department": "District Employment Assistance Office / National Career Service / Skill Mission",
        "officer_role": "District Employment Officer / Project Manager (Skill Development)",
        "standard_action": "Verify citizen qualification and registration on official employment portal. Provide guidance regarding certified skill training, state job fairs (Rozgar Mela), and self-employment subsidy schemes (PMEGP / ODOP).",
        "checklist": [
            "Verify registration on National Career Service (NCS) / State Rojgar Portal",
            "Assess eligibility for certified PMKVY / State Skill Development training programs",
            "Review entitlement for youth self-employment loan/subsidy schemes",
            "Connect applicant with District Employment Counseling Officer"
        ]
    },
    "Other / Unknown": {
        "department": "District Public Grievance Redressal Cell / Presiding Grievance Officer",
        "officer_role": "Presiding Grievance Officer / Competent Administrative Reviewer",
        "standard_action": "Grievance does not clearly match standard functional domains or may be outside direct Janta Darbar administrative jurisdiction. Presiding officer manual review recommended to determine subject matter, jurisdiction, and appropriate escalation.",
        "checklist": [
            "Review complaint content and citizen request manually",
            "Identify responsible government department, statutory body, or local authority",
            "Check if matter is outside administrative scope (e.g., judicial dispute, private civil matter, central subject)",
            "Route to appropriate administrative cell or provide citizen guidance if non-actionable"
        ]
    }
}

# Alias resolution mapping for backward compatibility
ALIAS_LOOKUP = {
    "Pension": "Pension / Social Welfare",
    "Ration": "Ration / Food Supply",
    "Road": "Road / Infrastructure",
    "Roads": "Road / Infrastructure",
    "Road / Infrastructure": "Road / Infrastructure",
    "Police": "Police / Law and Order",
    "Municipal": "Municipal Services",
    "Corruption": "Corruption / Vigilance",
    "Employment": "Employment / Skill Development",
    "Unknown / Out of Scope": "Other / Unknown",
    "Other/Unknown": "Other / Unknown",
    "Needs Officer Review": "Other / Unknown",
}

# Indicative internal triage targets (NOT statutory deadlines)
SLA_MAPPING = {
    "Critical": {"days": 2, "label": "Immediate Priority (Indicative Target: 48h — Not a Statutory Deadline)"},
    "High": {"days": 7, "label": "Expedited Review (Indicative Target: 7 Days — Not a Statutory Deadline)"},
    "Medium": {"days": 15, "label": "Standard Review (Indicative Target: 15 Days — Not a Statutory Deadline)"},
    "Low": {"days": 30, "label": "Routine Review (Indicative Target: 30 Days — Not a Statutory Deadline)"}
}


def get_routing_for_category(category: str) -> Dict[str, Any]:
    """Retrieve verified routing record for any category, resolving aliases."""
    canonical = ALIAS_LOOKUP.get(category, category)
    return DEPARTMENT_ROUTING.get(canonical, DEPARTMENT_ROUTING["Other / Unknown"])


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
    routing = get_routing_for_category(category)
    sla = SLA_MAPPING.get(priority, SLA_MAPPING["Medium"])

    # Construct context-aware suggested action
    urgency_prefix = ""
    if priority == "Critical":
        urgency_prefix = "[CRITICAL INTERVENTION REQUIRED] "
    elif priority == "High":
        urgency_prefix = "[HIGH PRIORITY] "

    action_text = f"{urgency_prefix}{routing['standard_action']}"

    return {
        "suggested_action": action_text,
        "assigned_department": routing["department"],
        "designated_officer": routing["officer_role"],
        "recommended_sla_days": sla["days"],
        "sla_label": sla["label"],
        "verification_checklist": routing["checklist"],
        "disclaimer": "AI Suggested Action — Officer Review Required. Presiding officer remains the sole statutory authority. Not an official order or binding legal deadline.",
        "future_signals_used": {
            "ner_applied": entities is not None and entities.get("status") != "interface_stub_day1",
            "rag_applied": rag_context is not None and rag_context.get("status") != "not_implemented_day1",
            "llm_applied": llm_analysis is not None and llm_analysis.get("status") != "not_implemented_day1"
        }
    }
