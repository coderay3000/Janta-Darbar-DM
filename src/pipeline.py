"""
Inference Pipeline Orchestration Module for Janta Darbar AI.
Coordinates the end-to-end flow from raw image / text to structured officer insights.
Does NOT contain training logic. Designed for modular future expansion (RAG, LLM, NER).
"""

import time
import logging
from typing import Dict, Any, Union, Optional
from pathlib import Path

from src.ocr import extract_text
from src.preprocessing import preprocess_text
from src.classifier import predict_grievance
from src.urgency import estimate_urgency
from src.ner import extract_entities
from src.rag import retrieve_relevant_documents
from src.llm import generate_llm_analysis
from src.recommendation import generate_recommendation

logger = logging.getLogger("janta_darbar.pipeline")


class GrievancePipeline:
    """
    Orchestrates the Day-1 inference workflow:
    Uploaded Image -> OCR -> Language Detection -> Hinglish Normalization ->
    Preprocessing -> Grievance Classification -> Urgency Estimation ->
    Recommendation Synthesis -> Structured Output.
    """

    def __init__(self):
        logger.info("GrievancePipeline initialized.")

    def process_image(self, file_input: Union[str, Path, bytes], filename: str = "uploaded_application.png") -> Dict[str, Any]:
        """
        Full pipeline starting from an uploaded image/PDF file.
        """
        start_time = time.time()

        # Step 1: OCR Extraction
        ocr_result = extract_text(file_input)
        if not ocr_result.get("success", False):
            return {
                "success": False,
                "error": ocr_result.get("error", "OCR extraction failed to process the image."),
                "stage": "ocr",
                "filename": filename,
                "processing_time_ms": round((time.time() - start_time) * 1000, 1)
            }

        extracted_text = ocr_result.get("extracted_text", "").strip()
        if not extracted_text:
            return {
                "success": False,
                "error": "No legible Hindi or English text could be recognized from the application. Please provide a clearer scan.",
                "stage": "ocr_empty",
                "filename": filename,
                "ocr_metadata": ocr_result,
                "processing_time_ms": round((time.time() - start_time) * 1000, 1)
            }

        # Step 2-10: Process Extracted Text
        result = self.process_text(
            raw_text=extracted_text, 
            filename=filename, 
            ocr_metadata=ocr_result,
            start_time=start_time
        )
        return result

    def process_text(
        self, 
        raw_text: str, 
        filename: str = "direct_input.txt", 
        ocr_metadata: Optional[Dict[str, Any]] = None,
        start_time: Optional[float] = None
    ) -> Dict[str, Any]:
        """
        Process grievance from text (used by direct text testing mode & post-OCR flow).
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

        # Step 2, 3, 4: Preprocessing & Language Detection & Hinglish Normalization
        prep = preprocess_text(raw_text)
        normalized_text = prep["normalized_text"]
        detected_language = prep["language"]

        # Step 5: Multilingual Classification
        classification = predict_grievance(normalized_text)
        category = classification["category"]
        confidence = classification["confidence"]
        model_type = classification["model_type"]
        all_scores = classification["all_scores"]

        # Step 6: Rule-based Urgency Estimation
        urgency_data = estimate_urgency(normalized_text)
        priority = urgency_data["priority"]
        priority_score = urgency_data["score"]
        urgency_factors = urgency_data["factors"]

        # Step 7: NER Interface (Day 1 baseline)
        entities = extract_entities(normalized_text)

        # Step 8: RAG Interface (Day 1 stub)
        rag_context = retrieve_relevant_documents(query=f"{category} grievance guidelines")

        # Step 9: LLM Interface (Day 1 stub)
        llm_analysis = generate_llm_analysis(text=normalized_text, category=category)

        # Step 10: Recommendation Synthesis
        rec = generate_recommendation(
            category=category,
            urgency_info=urgency_data,
            extracted_text=normalized_text,
            entities=entities,
            rag_context=rag_context,
            llm_analysis=llm_analysis
        )

        total_time_ms = round((time.time() - start_time) * 1000, 1)

        # Construct problem summary
        problem_summary = (
            f"Citizen grievance regarding {category}. "
            f"Detected language: {detected_language.capitalize()}. "
            f"Assessed urgency: {priority} (Score: {priority_score}/10)."
        )

        return {
            "success": True,
            "filename": filename,
            "language": detected_language,
            "extracted_text": raw_text,
            "normalized_text": normalized_text,
            "is_hinglish_normalized": prep["is_normalized"],
            "category": category,
            "confidence": confidence,
            "model_type": model_type,
            "all_category_scores": all_scores,
            "priority": priority,
            "priority_score": priority_score,
            "urgency_factors": urgency_factors,
            "problem_summary": problem_summary,
            "suggested_action": rec["suggested_action"],
            "assigned_department": rec["assigned_department"],
            "designated_officer": rec["designated_officer"],
            "recommended_sla_days": rec["recommended_sla_days"],
            "sla_label": rec["sla_label"],
            "verification_checklist": rec["verification_checklist"],
            "disclaimer": rec["disclaimer"],
            "entities": entities,
            "rag_status": rag_context.get("status", "not_implemented_day1"),
            "llm_status": llm_analysis.get("status", "not_implemented_day1"),
            "ocr_metadata": ocr_metadata or {"engine": "Direct Text Input Mode"},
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
