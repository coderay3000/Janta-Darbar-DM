"""
Pydantic API Schemas for Janta Darbar AI.
Enforces typed request/response contracts for FastAPI endpoints.
"""

from typing import Dict, Any, List, Optional
from pydantic import BaseModel, Field


class TextAnalysisRequest(BaseModel):
    """Direct text analysis request body."""
    text: str = Field(..., min_length=1, max_length=5000, description="Citizen grievance text in Hindi, English, or Hinglish")
    category_override: Optional[str] = Field(None, description="Optional officer-provided category correction")
    jurisdiction: Optional[str] = Field(None, description="Optional administrative jurisdiction context (e.g., District / State)")


class CategoryOverrideRequest(BaseModel):
    """Request to re-route grievance to an officer-selected category."""
    category: str = Field(..., description="Target category selected by officer")
    original_text: str = Field("", description="Original citizen complaint text")
    priority: Optional[str] = Field("Medium", description="Assessed priority level")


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


class OfficialPortalItem(BaseModel):
    """Schema for verified official government grievance portals."""
    name: str
    url: str
    purpose: str
    jurisdiction: str
    relevance: str
    verified: bool = True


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
    confidence_label: str = "Estimated Model Probability"
    review_status: str = "Needs Officer Review"
    is_out_of_scope: bool = False
    officer_override: Optional[str] = None
    model_type: str
    all_category_scores: Dict[str, float] = {}
    priority: str
    priority_score: int
    urgency_factors: List[str] = []
    urgency_source: str = "rule_based_signals"
    human_review_required: bool = True
    problem_summary: str
    suggested_action: str
    assigned_department: str
    designated_officer: str
    recommended_sla_days: int
    sla_label: str
    verification_checklist: List[str] = []
    disclaimer: str
    entities: Dict[str, Any] = {}
    analysis_mode: str = "local_fallback"
    llm_status: str = "not_implemented_day1"
    llm_analysis: Optional[Dict[str, Any]] = None
    llm_error: Optional[str] = None
    official_portals: List[Dict[str, Any]] = []
    missing_information: List[str] = []
    rag_status: str = "not_implemented_day1"
    ocr_metadata: Optional[Dict[str, Any]] = None
    processing_time_ms: float
    error: Optional[str] = None


class CategoryRoutingResponse(BaseModel):
    """Routing guidance for an officer-selected category."""
    category: str
    assigned_department: str
    designated_officer: str
    suggested_action: str
    verification_checklist: List[str]
    disclaimer: str
    recommended_sla_days: int
    sla_label: str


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
    supported_languages: List[str]
    supported_categories: List[str]
    cpu_friendly: bool
    llm_enabled: bool = True
    llm_provider: str = "gemini"
    llm_model: str = "gemini-2.5-flash"
    has_gemini_api_key: bool = False
    timestamp: str
