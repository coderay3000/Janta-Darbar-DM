"""
FastAPI Dependencies for Janta Darbar AI.
Provides managed singleton access to the GrievancePipeline instance.
"""

from functools import lru_cache
from src.pipeline import GrievancePipeline, get_pipeline


@lru_cache()
def get_pipeline_dependency() -> GrievancePipeline:
    """Provides a singleton pipeline instance for route handlers."""
    return get_pipeline()
