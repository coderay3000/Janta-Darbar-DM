"""
FastAPI Main Application for Janta Darbar AI.
Exposes REST endpoints for grievance image/text analysis and serves the officer UI.
"""

import time
from datetime import datetime, timezone
import logging
from typing import Dict, Any
from pathlib import Path

from fastapi import FastAPI, UploadFile, File, Form, Depends, HTTPException, status
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse, JSONResponse

import config
from backend.schemas import AnalysisResponse, TextAnalysisRequest, HealthResponse, ErrorResponse
from backend.dependencies import get_pipeline_dependency
from src.pipeline import GrievancePipeline

# Configure logging
logging.basicConfig(level=logging.INFO, format="%(asctime)s - %(name)s - %(levelname)s - %(message)s")
logger = logging.getLogger("janta_darbar.api")

app = FastAPI(
    title="Janta Darbar AI",
    description="AI-Assisted Grievance Application Analysis & Recommendation Prototype (Day 1)",
    version="1.0.0"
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
    """Health check endpoint confirming CPU configuration and subsystem readiness."""
    return HealthResponse(
        status="healthy",
        service="Janta Darbar AI",
        version="1.0.0",
        device=config.DEVICE,
        model_name=config.MODEL_NAME,
        ocr_languages=config.OCR_LANGUAGES,
        supported_categories=config.CATEGORIES,
        cpu_friendly=True,
        timestamp=datetime.now(timezone.utc).isoformat()
    )


@app.get("/api/categories", tags=["Metadata"])
def get_categories():
    """Returns available grievance categories and baseline routing information."""
    return {
        "categories": config.CATEGORIES,
        "languages_supported": ["hindi", "english", "hinglish"],
        "prototype_phase": "Day 1 Baseline"
    }


@app.post("/analyze", response_model=AnalysisResponse, tags=["Inference"])
async def analyze_application_image(
    file: UploadFile = File(...),
    pipeline: GrievancePipeline = Depends(get_pipeline_dependency)
):
    """
    Main Demonstration Endpoint:
    Accepts uploaded grievance application image (JPG, JPEG, PNG) or PDF.
    Performs OCR, preprocessing, classification, urgency scoring, and suggests action.
    """
    start_time = time.time()
    filename = file.filename or "uploaded_image.png"
    ext = Path(filename).suffix.lower()

    allowed_exts = {".jpg", ".jpeg", ".png", ".webp", ".bmp", ".pdf"}
    if ext not in allowed_exts:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Unsupported file format '{ext}'. Supported formats: JPG, JPEG, PNG, PDF."
        )

    try:
        # Read file contents into bytes
        contents = await file.read()
        if not contents or len(contents) == 0:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Uploaded file is empty."
            )

        logger.info(f"Processing uploaded file: {filename} ({len(contents)} bytes)")
        result = pipeline.process_image(file_input=contents, filename=filename)

        if not result.get("success", False):
            # Return structured error response
            return JSONResponse(
                status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
                content={
                    "success": False,
                    "error": result.get("error", "Failed to process application image."),
                    "stage": result.get("stage", "processing"),
                    "processing_time_ms": result.get("processing_time_ms", 0.0)
                }
            )

        return result

    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Unexpected error processing {filename}: {str(e)}", exc_info=True)
        return JSONResponse(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            content={
                "success": False,
                "error": f"Internal analysis error: {str(e)}",
                "stage": "pipeline_execution",
                "processing_time_ms": round((time.time() - start_time) * 1000, 1)
            }
        )


@app.post("/analyze-text", response_model=AnalysisResponse, tags=["Testing Mode"])
def analyze_grievance_text(
    payload: TextAnalysisRequest,
    pipeline: GrievancePipeline = Depends(get_pipeline_dependency)
):
    """
    Direct Text Testing Mode:
    Analyzes raw text without needing to upload an image repeatedly.
    """
    text = payload.text.strip()
    if not text:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Grievance text cannot be blank."
        )

    result = pipeline.process_text(raw_text=text, filename="direct_text_input.txt")
    if not result.get("success", False):
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail=result.get("error", "Failed to analyze grievance text.")
        )

    return result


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
