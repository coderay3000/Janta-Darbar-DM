"""
Large Language Model (LLM) Interface Module for Janta Darbar AI.
Implements multi-provider LLM integration supporting Groq (high-speed inference via Qwen/Llama)
and Google Gen AI SDK (Gemini), with structured Pydantic schema validation and local fallback.
"""

import os
import json
import logging
from typing import Dict, Any, List, Optional
from pydantic import BaseModel, Field, ValidationError

import config

logger = logging.getLogger("janta_darbar.llm")


class LLMGrievanceAnalysis(BaseModel):
    """Structured Pydantic schema for LLM grievance analysis output."""
    category: str = Field(
        description="Primary administrative category of the grievance (e.g., Pension / Social Welfare, Ration / Food Supply, Road / Infrastructure, Electricity, Water Supply, Sanitation, Healthcare, Education, Land / Revenue, Housing, Agriculture, Police / Law and Order, Transport, Municipal Services, Corruption / Vigilance, Employment / Skill Development, Other / Unknown)"
    )
    problem_summary: str = Field(
        description="Clear, concise 1-2 sentence executive summary of the citizen's core complaint."
    )
    root_cause: str = Field(
        description="Identified root cause or administrative bottleneck causing the issue."
    )
    extracted_entities: List[str] = Field(
        default_factory=list,
        description="List of specific named entities, dates, locations, ward/village names, token numbers, or officer references."
    )
    missing_information: List[str] = Field(
        default_factory=list,
        description="Specific missing documents, application numbers, or proofs the citizen needs to provide for effective redressal."
    )
    urgency_level: str = Field(
        description="Assessed urgency level: 'HIGH', 'MEDIUM', or 'LOW'."
    )
    urgency_reasons: List[str] = Field(
        default_factory=list,
        description="Factual reasons justifying the urgency level (e.g., medical emergency, public safety hazard, starvation threat)."
    )
    suggested_action: str = Field(
        description="Actionable next step for the reviewing officer labeled 'AI Suggested Action — Officer Review Required'."
    )
    verification_checklist: List[str] = Field(
        default_factory=list,
        description="Specific procedural checklist items the administrative officer must verify on the ground."
    )
    uncertainty_notes: Optional[str] = Field(
        default=None,
        description="Notes on ambiguity, conflicting claims, or low-confidence aspects of the complaint."
    )


def analyze_grievance_with_llm(
    grievance_text: str,
    language: str = "en",
    jurisdiction: Optional[str] = None,
    classification: Optional[Dict[str, Any]] = None,
    urgency_signals: Optional[Dict[str, Any]] = None
) -> Dict[str, Any]:
    """
    Perform deep LLM analysis on citizen grievance using the configured provider (Groq or Gemini).
    
    Returns structured analysis matching LLMGrievanceAnalysis schema.
    Falls back gracefully to deterministic pipeline when API keys are missing or calls fail.
    Never exposes API keys or fabricates live LLM results.
    """
    llm_enabled = getattr(config, "LLM_ENABLED", True)
    if not llm_enabled:
        logger.info("LLM analysis skipped: LLM_ENABLED is false in configuration.")
        return {
            "status": "disabled",
            "provider": getattr(config, "LLM_PROVIDER", "none"),
            "model": "none",
            "analysis": None,
            "error": "LLM analysis is disabled via LLM_ENABLED configuration."
        }

    provider = getattr(config, "LLM_PROVIDER", "groq").lower()
    groq_key = getattr(config, "GROQ_API_KEY", "").strip() or os.getenv("GROQ_API_KEY", "").strip()
    gemini_key = getattr(config, "GEMINI_API_KEY", "").strip() or os.getenv("GEMINI_API_KEY", "").strip() or os.getenv("GOOGLE_API_KEY", "").strip()

    # Determine provider priority based on available keys
    if provider == "groq" and groq_key:
        return _analyze_with_groq(grievance_text, language, jurisdiction, classification, urgency_signals, groq_key)
    elif provider == "gemini" and gemini_key:
        return _analyze_with_gemini(grievance_text, language, jurisdiction, classification, urgency_signals, gemini_key)
    elif groq_key:
        return _analyze_with_groq(grievance_text, language, jurisdiction, classification, urgency_signals, groq_key)
    elif gemini_key:
        return _analyze_with_gemini(grievance_text, language, jurisdiction, classification, urgency_signals, gemini_key)
    else:
        logger.info("No LLM API keys configured. Falling back to local deterministic pipeline.")
        return {
            "status": "fallback_no_api_key",
            "provider": provider,
            "model": getattr(config, "GROQ_MODEL", "qwen/qwen3.8-27b") if provider == "groq" else getattr(config, "GEMINI_MODEL", "gemini-2.5-flash"),
            "analysis": None,
            "error": "Neither GROQ_API_KEY nor GEMINI_API_KEY is configured. API keys are not configured. Running in local fallback mode."
        }


def _analyze_with_groq(
    grievance_text: str,
    language: str,
    jurisdiction: Optional[str],
    classification: Optional[Dict[str, Any]],
    urgency_signals: Optional[Dict[str, Any]],
    api_key: str
) -> Dict[str, Any]:
    """Execute analysis via Groq high-speed inference."""
    model_name = getattr(config, "GROQ_MODEL", "qwen/qwen3.8-27b")
    try:
        from groq import Groq

        client = Groq(api_key=api_key, max_retries=1, timeout=8.0)
        schema_json = json.dumps(LLMGrievanceAnalysis.model_json_schema())

        system_instruction = (
            "You are an expert public grievance analysis AI assisting Indian District Administration officers (Janta Darbar).\n"
            "Analyze citizen grievances submitted in Hindi, English, or Hinglish.\n"
            "Produce valid JSON adhering strictly to this schema:\n"
            f"{schema_json}\n"
            "Important guidelines:\n"
            "- Supported categories: Pension / Social Welfare, Ration / Food Supply, Road / Infrastructure, "
            "Electricity, Water Supply, Sanitation, Healthcare, Education, Land / Revenue, Housing, Agriculture, "
            "Police / Law and Order, Transport, Municipal Services, Corruption / Vigilance, Employment / Skill Development, Other / Unknown.\n"
            "- Accurately summarize the core grievance.\n"
            "- Extract key named entities (reference numbers, dates, locations, officials).\n"
            "- Identify missing documents or information the citizen needs to submit.\n"
            "- Assess urgency based on vulnerable citizens, safety risks, imminent loss of livelihood, or emergency conditions.\n"
            "- Frame officer actions as 'AI Suggested Action — Officer Review Required'."
        )

        user_content = (
            f"Citizen Grievance Text:\n\"\"\"{grievance_text}\"\"\"\n\n"
            f"Detected Language: {language}\n"
            f"Administrative Jurisdiction: {jurisdiction or 'District Magistrate / General'}\n"
        )
        if classification:
            user_content += f"Local Classifier Triage: {classification.get('category')} (Probability: {classification.get('confidence')})\n"
        if urgency_signals:
            user_content += f"Rule-based Urgency Signals: Priority {urgency_signals.get('priority')}, Score {urgency_signals.get('score')}/10, Factors: {urgency_signals.get('factors')}\n"

        chat_completion = client.chat.completions.create(
            model=model_name,
            messages=[
                {"role": "system", "content": system_instruction},
                {"role": "user", "content": user_content}
            ],
            response_format={"type": "json_object"},
            temperature=0.1
        )

        content = chat_completion.choices[0].message.content
        if not content:
            return {
                "status": "error",
                "provider": "groq",
                "model": model_name,
                "analysis": None,
                "error": "Groq returned an empty response."
            }

        parsed_data = json.loads(content)
        validated = LLMGrievanceAnalysis.model_validate(parsed_data)

        return {
            "status": "success",
            "provider": "groq",
            "model": model_name,
            "analysis": validated.model_dump(),
            "error": None
        }

    except Exception as e:
        logger.warning(f"Groq API call failed: {type(e).__name__}: {str(e)}")
        return {
            "status": "error",
            "provider": "groq",
            "model": model_name,
            "analysis": None,
            "error": f"Groq API error ({type(e).__name__}): {str(e)}"
        }


def _analyze_with_gemini(
    grievance_text: str,
    language: str,
    jurisdiction: Optional[str],
    classification: Optional[Dict[str, Any]],
    urgency_signals: Optional[Dict[str, Any]],
    api_key: str
) -> Dict[str, Any]:
    """Execute analysis via Google Gen AI SDK."""
    model_name = getattr(config, "GEMINI_MODEL", "gemini-2.5-flash")
    try:
        from google import genai
        from google.genai import types

        client = genai.Client(api_key=api_key)

        system_instruction = (
            "You are an expert public grievance analysis AI assisting Indian District Administration officers (Janta Darbar).\n"
            "Analyze citizen grievances submitted in Hindi, English, or Hinglish.\n"
            "Produce structured JSON adhering strictly to the requested schema.\n"
            "- Supported categories: Pension / Social Welfare, Ration / Food Supply, Road / Infrastructure, "
            "Electricity, Water Supply, Sanitation, Healthcare, Education, Land / Revenue, Housing, Agriculture, "
            "Police / Law and Order, Transport, Municipal Services, Corruption / Vigilance, Employment / Skill Development, Other / Unknown.\n"
            "- Never invent government rules, statutory deadlines, or claim guaranteed resolutions.\n"
            "- Frame officer actions as 'AI Suggested Action — Officer Review Required'."
        )

        user_content = (
            f"Citizen Grievance Text:\n\"\"\"{grievance_text}\"\"\"\n\n"
            f"Detected Language: {language}\n"
            f"Administrative Jurisdiction: {jurisdiction or 'District Magistrate / General'}\n"
        )
        if classification:
            user_content += f"Local Classifier Triage: {classification.get('category')} (Probability: {classification.get('confidence')})\n"
        if urgency_signals:
            user_content += f"Rule-based Urgency Signals: Priority {urgency_signals.get('priority')}, Score {urgency_signals.get('score')}/10, Factors: {urgency_signals.get('factors')}\n"

        gen_config = types.GenerateContentConfig(
            system_instruction=system_instruction,
            response_mime_type="application/json",
            response_schema=LLMGrievanceAnalysis,
            temperature=0.2,
        )

        response = client.models.generate_content(
            model=model_name,
            contents=user_content,
            config=gen_config,
        )

        if not response or not response.text:
            return {
                "status": "error",
                "provider": "gemini",
                "model": model_name,
                "analysis": None,
                "error": "Gemini API returned an empty response."
            }

        parsed_data = json.loads(response.text)
        validated = LLMGrievanceAnalysis.model_validate(parsed_data)

        return {
            "status": "success",
            "provider": "gemini",
            "model": model_name,
            "analysis": validated.model_dump(),
            "error": None
        }

    except Exception as e:
        logger.warning(f"Gemini API call failed: {type(e).__name__}: {str(e)}")
        return {
            "status": "error",
            "provider": "gemini",
            "model": model_name,
            "analysis": None,
            "error": f"Gemini API error ({type(e).__name__}): {str(e)}"
        }


def generate_llm_analysis(
    text: str,
    context_docs: Optional[list] = None,
    category: Optional[str] = None
) -> Dict[str, Any]:
    """Backward-compatible wrapper for legacy callers."""
    res = analyze_grievance_with_llm(
        grievance_text=text,
        classification={"category": category} if category else None
    )
    if res["status"] == "success" and res["analysis"]:
        a = res["analysis"]
        return {
            "summary": a.get("problem_summary"),
            "problem": a.get("root_cause"),
            "requested_action": a.get("suggested_action"),
            "statutory_provisions": None,
            "suggested_response": None,
            "status": "success",
            "message": f"Analysis generated by {res.get('provider', 'LLM').upper()}",
            "raw_analysis": a
        }
    return {
        "summary": None,
        "problem": None,
        "requested_action": None,
        "statutory_provisions": None,
        "suggested_response": None,
        "status": res["status"],
        "message": res.get("error") or "LLM fallback active"
    }
