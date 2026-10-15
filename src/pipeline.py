"""
Inference Pipeline Orchestration Module for Janta Darbar AI.
Coordinates the end-to-end flow from raw text to structured officer insights:
Grievance text
→ Language detection and preprocessing
→ Local classification (TF-IDF + Calibrated Linear SVM)
→ Urgency signals & NER
→ Gemini LLM analysis (with graceful fallback if unconfigured)
→ Recommendation synthesis
→ Verified official government portal matching
→ Structured response.
"""

import time
import logging
from typing import Dict, Any, Union, Optional, List
from pathlib import Path

from src.preprocessing import preprocess_text
from src.classifier import predict_grievance
from src.urgency import estimate_urgency
from src.ner import extract_entities
from src.rag import retrieve_relevant_documents
from src.llm import analyze_grievance_with_llm, generate_llm_analysis
from src.recommendation import generate_recommendation, get_routing_for_category
from src.portals import match_official_portals
import config

logger = logging.getLogger("janta_darbar.pipeline")


class GrievancePipeline:
    """
    Orchestrates the Text-Only grievance triage workflow:
    Text Input -> Language Detection -> Hinglish Normalization ->
    Preprocessing -> Grievance Classification -> Urgency Estimation ->
    Gemini LLM Synthesis -> Official Portal Matching -> Structured Output.
    """

    def __init__(self):
        logger.info("GrievancePipeline initialized (Text-Only Mode with Gemini LLM & Verified Portals).")

    def process_text(
        self, 
        raw_text: str, 
        filename: str = "direct_input.txt", 
        category_override: Optional[str] = None,
        jurisdiction: Optional[str] = None,
        start_time: Optional[float] = None
    ) -> Dict[str, Any]:
        """
        Process grievance from text input with optional officer category correction.
        Executes Gemini LLM when configured; falls back gracefully to deterministic local models.
        """
        if start_time is None:
            start_time = time.time()

        if not raw_text or not raw_text.strip():
            return {
                "success": False,
                "error": "Empty grievance text provided.",
                "stage": "validation",
                "filename": filename,
                "processing_time_ms": round((time.time() - start_time) * 1000, 1)
            }

        # Step 1: Preprocessing & Language Detection & Hinglish Normalization
        prep = preprocess_text(raw_text)
        normalized_text = prep["normalized_text"]
        detected_language = prep["language"]

        # Step 2: Multilingual Classification (Local Trainable Baseline)
        classification = predict_grievance(normalized_text)
        predicted_category = classification["category"]
        confidence = classification["confidence"]
        confidence_label = classification.get("confidence_label", "Estimated Class Probability")
        review_status = classification.get("review_status", "AI Triage - Review Pending")
        is_out_of_scope = classification.get("is_out_of_scope", False)
        model_type = classification["model_type"]
        all_scores = classification["all_scores"]

        # Step 3: Officer category correction handling
        final_category = predicted_category
        officer_override_applied = None
        if category_override and category_override.strip():
            target_cat = category_override.strip()
            # Resolve alias if present
            target_cat = config.CATEGORY_ALIASES.get(target_cat, target_cat)
            final_category = target_cat
            officer_override_applied = target_cat
            review_status = "Officer Overridden & Verified"
            is_out_of_scope = (final_category == config.UNKNOWN_CATEGORY)

        # Step 4: Rule-based Urgency Estimation
        urgency_data = estimate_urgency(normalized_text)
        priority = urgency_data["priority"]
        priority_score = urgency_data["score"]
        urgency_factors = urgency_data["factors"]

        # Step 5: NER Interface
        entities = extract_entities(normalized_text)

        # Step 6: RAG Interface (Interface stub)
        rag_context = retrieve_relevant_documents(query=f"{final_category} grievance guidelines")

        # Step 7: Gemini LLM Invocation
        llm_result = analyze_grievance_with_llm(
            grievance_text=raw_text,
            language=detected_language,
            jurisdiction=jurisdiction or "District Magistrate / Jansunwai Jurisdiction",
            classification={
                "category": final_category,
                "confidence": confidence
            },
            urgency_signals={
                "priority": priority,
                "score": priority_score,
                "factors": urgency_factors
            }
        )

        analysis_mode = "local_fallback"
        llm_analysis_data = None
        missing_info: List[str] = []

        if llm_result.get("status") == "success" and llm_result.get("analysis"):
            analysis_mode = llm_result.get("provider", "llm")
            llm_analysis_data = llm_result["analysis"]
            missing_info = llm_analysis_data.get("missing_information", [])

        # Step 8: Recommendation Synthesis
        rec = generate_recommendation(
            category=final_category,
            urgency_info=urgency_data,
            extracted_text=normalized_text,
            entities=entities,
            rag_context=rag_context,
            llm_analysis={"status": llm_result["status"], "raw_analysis": llm_analysis_data}
        )

        suggested_action = rec["suggested_action"]
        verification_checklist = list(rec["verification_checklist"])

        if analysis_mode in ["gemini", "groq", "llm"] and llm_analysis_data:
            llm_action = llm_analysis_data.get("suggested_action")
            if llm_action:
                suggested_action = f"{llm_action} (Local Baseline: {rec['suggested_action']})"
            llm_checklist = llm_analysis_data.get("verification_checklist", [])
            if llm_checklist:
                for item in llm_checklist:
                    if item not in verification_checklist:
                        verification_checklist.append(item)
            if llm_analysis_data.get("extracted_entities"):
                entities["llm_entities"] = llm_analysis_data["extracted_entities"]

        # Step 9: Official Government Portal Matching
        official_portals = match_official_portals(
            category=final_category,
            jurisdiction=jurisdiction,
            text=raw_text
        )

        total_time_ms = round((time.time() - start_time) * 1000, 1)

        # Construct problem summary
        if analysis_mode in ["gemini", "groq", "llm"] and llm_analysis_data and llm_analysis_data.get("problem_summary"):
            problem_summary = llm_analysis_data["problem_summary"]
        else:
            problem_summary = (
                f"Citizen grievance regarding {final_category}. "
                f"Detected language: {detected_language.capitalize()}. "
                f"Assessed urgency: {priority} (Score: {priority_score}/10)."
            )
        if officer_override_applied:
            problem_summary += f" [Category corrected by officer to '{officer_override_applied}']"

        return {
            "success": True,
            "filename": filename,
            "language": detected_language,
            "extracted_text": raw_text,
            "normalized_text": normalized_text,
            "is_hinglish_normalized": prep["is_normalized"],
            "category": final_category,
            "confidence": confidence,
            "confidence_label": confidence_label,
            "review_status": review_status,
            "is_out_of_scope": is_out_of_scope,
            "officer_override": officer_override_applied,
            "model_type": model_type,
            "all_category_scores": all_scores,
            "priority": priority,
            "priority_score": priority_score,
            "urgency_factors": urgency_factors,
            "urgency_source": "rule_based_signals",
            "human_review_required": True,
            "problem_summary": problem_summary,
            "suggested_action": suggested_action,
            "assigned_department": rec["assigned_department"],
            "designated_officer": rec["designated_officer"],
            "recommended_sla_days": rec["recommended_sla_days"],
            "sla_label": rec["sla_label"],
            "verification_checklist": verification_checklist,
            "disclaimer": rec["disclaimer"],
            "entities": entities,
            "analysis_mode": analysis_mode,
            "llm_status": llm_result.get("status", "not_implemented"),
            "llm_analysis": llm_analysis_data,
            "llm_error": llm_result.get("error"),
            "official_portals": official_portals,
            "missing_information": missing_info,
            "rag_status": rag_context.get("status", "not_implemented_day1"),
            "ocr_metadata": None,
            "processing_time_ms": total_time_ms
        }


# Pipeline Singleton Instance
_pipeline_instance: Optional[GrievancePipeline] = None

def get_pipeline() -> GrievancePipeline:
    """Singleton getter for GrievancePipeline."""
    global _pipeline_instance
    if _pipeline_instance is None:
        _pipeline_instance = GrievancePipeline()
    return _pipeline_instance
