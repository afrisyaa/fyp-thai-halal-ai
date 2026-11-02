"""Shared LangGraph state. Every node returns a *partial* dict; LangGraph merges it into this."""
from typing import Any, Dict, List, TypedDict


class WorkflowState(TypedDict, total=False):
    # submission
    product_id: int
    distributor_id: int
    product_name: str
    image_path: str
    # text stages
    raw_ocr_text: str          # original OCR output, kept for traceability
    translated_text: str
    ingredients: List[str]
    # halal assessment
    ingredient_results: List[Dict[str, Any]]
    assessed_status: str       # ORIGINAL assessment: Halal / Non-Halal / Doubtful (never overwritten)
    # human review
    verification: Dict[str, Any]   # {decision: Approved|Rejected, staff_id, remarks}
    # downstream results
    category: str
    market: Dict[str, Any]
    recommendation: Dict[str, Any]
    # outcome / errors
    outcome: str
    error: str
    failed_stage: str
