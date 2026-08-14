"""
Pydantic API Schemas for Janta Darbar AI.
Enforces typed request/response contracts for FastAPI endpoints.
"""

from typing import Dict, Any, List, Optional
from pydantic import BaseModel, Field


class TextAnalysisRequest(BaseModel):
    """Direct text analysis request body."""
    text: str = Field(..., min_length=1, description="Citizen grievance text in Hindi, English, or Hinglish")


class EntityExtractionSchema(BaseModel):
    """Named entity recognition structure."""
    person: Optional[str] = None
    village: Optional[str] = None
    district: Optional[str] = None
    location: Optional[str] = None
    duration: Optional[str] = None
    phone_number: Optional[str] = None
    department: Optional[str] = None
    problem_details: Optional[str] = None
    status: str = "interface_stub_day1"
    description: Optional[str] = None


class AnalysisResponse(BaseModel):
    """Unified response payload for grievance analysis."""
    success: bool
    filename: Optional[str] = "input"
    language: str
    extracted_text: str
    normalized_text: str
    is_hinglish_normalized: bool = False
    category: str
    confidence: float
    model_type: str
    all_category_scores: Dict[str, float] = {}
    priority: str
    priority_score: int
    urgency_factors: List[str] = []
    problem_summary: str
    suggested_action: str
    assigned_department: str
    designated_officer: str
    recommended_sla_days: int
    sla_label: str
    verification_checklist: List[str] = []
    disclaimer: str
    entities: Dict[str, Any] = {}
    rag_status: str = "not_implemented_day1"
    llm_status: str = "not_implemented_day1"
    ocr_metadata: Dict[str, Any] = {}
    processing_time_ms: float
    error: Optional[str] = None


class ErrorResponse(BaseModel):
    """Standard error response."""
    success: bool = False
    error: str
    stage: Optional[str] = None
    processing_time_ms: Optional[float] = None


class HealthResponse(BaseModel):
    """Health check response."""
    status: str
    service: str
    version: str
    device: str
    model_name: str
    ocr_languages: List[str]
    supported_categories: List[str]
    cpu_friendly: bool
    timestamp: str
