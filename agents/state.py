"""
State definition for LangGraph workflow execution.
"""

from typing import TypedDict, List, Dict, Any, Optional
from schemas.pydantic_models import PresentationOutline, SlideContent, ReviewReport

class PresentationState(TypedDict):
    task_id: str
    document_id: str
    pdf_path: str
    parsed_doc: Dict[str, Any]
    chunks: List[Dict[str, Any]]
    num_slides: int
    theme: str
    llm_model: str
    enable_research: bool
    outline: Optional[PresentationOutline]
    presentation_title: str
    subtitle: str
    slides_content: List[SlideContent]
    review_report: Optional[ReviewReport]
    output_pptx_path: Optional[str]
    current_step: str
    progress_percentage: int
    logs: List[str]
    error: Optional[str]
