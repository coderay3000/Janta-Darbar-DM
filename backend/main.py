"""
FastAPI Main Application for Janta Darbar AI.
Exposes REST endpoints for grievance text analysis, category correction, and serves the officer UI.
"""

import os
import time
from datetime import datetime, timezone
import logging
from typing import Dict, Any
from pathlib import Path

from fastapi import FastAPI, Depends, HTTPException, status
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse, JSONResponse

import config
from backend.schemas import (
    AnalysisResponse, 
    TextAnalysisRequest, 
    CategoryOverrideRequest,
    CategoryRoutingResponse,
    HealthResponse, 
    ErrorResponse
)
from backend.dependencies import get_pipeline_dependency
from src.pipeline import GrievancePipeline
from src.recommendation import get_routing_for_category, SLA_MAPPING

# Configure logging
logging.basicConfig(level=logging.INFO, format="%(asctime)s - %(name)s - %(levelname)s - %(message)s")
logger = logging.getLogger("janta_darbar.api")

app = FastAPI(
    title="Janta Darbar AI",
    description="AI-Assisted Grievance Application Analysis & Recommendation Prototype (Expanded 13-Domain Text-Only MVP)",
    version="2.0.0"
)

# CORS middleware for local frontend access
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/health", response_model=HealthResponse, tags=["System"])
def health_check():
    """Health check endpoint confirming CPU configuration and text pipeline readiness."""
    has_key = bool(
        getattr(config, "GROQ_API_KEY", "").strip()
        or getattr(config, "GEMINI_API_KEY", "").strip() 
        or os.getenv("GROQ_API_KEY", "").strip()
        or os.getenv("GEMINI_API_KEY", "").strip() 
        or os.getenv("GOOGLE_API_KEY", "").strip()
    )
    provider = getattr(config, "LLM_PROVIDER", "groq")
    active_model = getattr(config, "GROQ_MODEL", "qwen/qwen3.8-27b") if provider == "groq" else getattr(config, "GEMINI_MODEL", "gemini-2.5-flash")
    return HealthResponse(
        status="healthy",
        service="Janta Darbar AI",
        version="2.0.0",
        device=config.DEVICE,
        model_name="TF-IDF + Calibrated Linear SVM Baseline",
        supported_languages=config.SUPPORTED_LANGUAGES,
        supported_categories=config.CATEGORIES,
        cpu_friendly=True,
        llm_enabled=getattr(config, "LLM_ENABLED", True),
        llm_provider=provider,
        llm_model=active_model,
        has_gemini_api_key=has_key,
        timestamp=datetime.now(timezone.utc).isoformat()
    )


@app.get("/api/categories", tags=["Metadata"])
def get_categories():
    """Returns available grievance categories and baseline routing information."""
    return {
        "categories": config.CATEGORIES,
        "primary_count": len(config.CATEGORIES) - 1,
        "languages_supported": config.SUPPORTED_LANGUAGES,
        "prototype_phase": "Phase 2 Expanded Text-Only MVP",
        "device": "CPU-Optimized"
    }


@app.get("/api/portals", tags=["Metadata"])
def get_official_portals():
    """Returns curated directory of verified official government grievance portals."""
    from src.portals import OFFICIAL_PORTALS_REGISTRY
    return {
        "portals": OFFICIAL_PORTALS_REGISTRY,
        "count": len(OFFICIAL_PORTALS_REGISTRY)
    }


@app.post("/analyze", response_model=AnalysisResponse, tags=["Inference"])
def analyze_grievance(
    payload: TextAnalysisRequest,
    pipeline: GrievancePipeline = Depends(get_pipeline_dependency)
):
    """
    Main Grievance Analysis Endpoint (Text-Only):
    Accepts citizen grievance text in Hindi, English, or Hinglish.
    Performs preprocessing, classification, urgency scoring, Gemini LLM synthesis,
    and matches verified official portals.
    Supports optional officer category override.
    """
    text = payload.text.strip()
    if not text:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Grievance text cannot be blank. Please provide citizen complaint text."
        )

    result = pipeline.process_text(
        raw_text=text, 
        filename="grievance_input.txt",
        category_override=payload.category_override,
        jurisdiction=payload.jurisdiction
    )
    if not result.get("success", False):
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail=result.get("error", "Failed to analyze grievance text.")
        )

    return result


@app.post("/analyze-text", response_model=AnalysisResponse, tags=["Inference"], include_in_schema=False)
def analyze_grievance_text_alias(
    payload: TextAnalysisRequest,
    pipeline: GrievancePipeline = Depends(get_pipeline_dependency)
):
    """Alias for /analyze to ensure backwards compatibility."""
    return analyze_grievance(payload=payload, pipeline=pipeline)


@app.post("/api/override-category", response_model=CategoryRoutingResponse, tags=["Officer Interaction"])
def override_category(payload: CategoryOverrideRequest):
    """
    Allows presiding officer to correct an incorrect category and fetch updated administrative routing,
    suggested action, and verification checklist.
    """
    cat = payload.category.strip()
    routing = get_routing_for_category(cat)
    priority = payload.priority or "Medium"
    sla = SLA_MAPPING.get(priority, SLA_MAPPING["Medium"])

    urgency_prefix = ""
    if priority == "Critical":
        urgency_prefix = "[CRITICAL INTERVENTION REQUIRED] "
    elif priority == "High":
        urgency_prefix = "[HIGH PRIORITY] "

    action_text = f"{urgency_prefix}{routing['standard_action']}"

    return CategoryRoutingResponse(
        category=cat,
        assigned_department=routing["department"],
        designated_officer=routing["officer_role"],
        suggested_action=action_text,
        verification_checklist=routing["checklist"],
        disclaimer="AI Suggested Action — Officer Review Required. Presiding officer remains the sole statutory authority. Not an official order or binding legal deadline.",
        recommended_sla_days=sla["days"],
        sla_label=sla["label"]
    )


# Mount frontend static files
frontend_dir = config.FRONTEND_DIR
if frontend_dir.exists():
    app.mount("/static", StaticFiles(directory=str(frontend_dir)), name="static")

    @app.get("/", include_in_schema=False)
    def serve_ui():
        """Serves the officer-facing web application UI."""
        index_file = frontend_dir / "index.html"
        if index_file.exists():
            return FileResponse(str(index_file))
        return JSONResponse({"status": "UI index.html not found in frontend directory."})


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(
        "backend.main:app",
        host=config.API_HOST,
        port=config.API_PORT,
        reload=config.API_RELOAD
    )
