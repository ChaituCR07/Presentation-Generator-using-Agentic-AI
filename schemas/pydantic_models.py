"""
Pydantic schemas for data validation, agent responses, state payloads, and API requests/responses.
"""

from enum import Enum
from typing import List, Optional, Dict, Any
from pydantic import BaseModel, Field

class SlideLayoutType(str, Enum):
    TITLE = "title"
    AGENDA = "agenda"
    SPLIT_2COL = "split_2col"
    GRID_3CARD = "grid_3card"
    STAT_CALLOUT = "stat_callout"
    TIMELINE = "timeline"
    CONCLUSION = "conclusion"

class BulletPoint(BaseModel):
    header: str = Field(description="Bold short header or lead-in phrase")
    description: str = Field(description="Concise sentence explaining the point")

class OutlineItem(BaseModel):
    slide_id: int
    title: str
    layout_type: SlideLayoutType
    objective: str
    key_topics: List[str] = Field(default_factory=list)

class PresentationOutline(BaseModel):
    title: str
    target_audience: str
    executive_summary: str
    slides: List[OutlineItem]

class SlideContent(BaseModel):
    slide_id: int
    title: str
    subtitle: Optional[str] = None
    layout_type: SlideLayoutType
    bullets: List[BulletPoint] = Field(default_factory=list)
    stat_number: Optional[str] = None
    stat_label: Optional[str] = None
    left_column_title: Optional[str] = None
    right_column_title: Optional[str] = None
    left_bullets: List[BulletPoint] = Field(default_factory=list)
    right_bullets: List[BulletPoint] = Field(default_factory=list)
    speaker_notes: str = ""
    image_prompt: Optional[str] = None
    image_url: Optional[str] = None
    citation_source: Optional[str] = None

class PresentationContent(BaseModel):
    presentation_title: str
    subtitle: str
    slides: List[SlideContent]

class ReviewIssue(BaseModel):
    severity: str = Field(description="high, medium, or low")
    category: str = Field(description="conciseness, grammar, duplication, layout, factuality")
    slide_id: Optional[int] = None
    message: str
    suggestion: str

class ReviewReport(BaseModel):
    quality_score: int = Field(description="Overall quality score from 0 to 100")
    approved: bool
    issues: List[ReviewIssue] = Field(default_factory=list)
    general_feedback: str

# API Schemas
class GenerateOutlineRequest(BaseModel):
    document_id: str
    num_slides: int = 7
    topic_focus: Optional[str] = None
    llm_model: Optional[str] = None

class GeneratePresentationRequest(BaseModel):
    document_id: str
    outline: Optional[PresentationOutline] = None
    theme: str = "modern_dark"
    num_slides: int = 7
    llm_model: Optional[str] = None
    enable_research: bool = True

class SlideRegenerateRequest(BaseModel):
    presentation_id: str
    slide_id: int
    feedback: str
    llm_model: Optional[str] = None

class CompilePptxRequest(BaseModel):
    task_id: str
    slides_content: Optional[List[SlideContent]] = None
    theme: Optional[str] = None

class TaskStatusResponse(BaseModel):
    task_id: str
    status: str # "queued", "processing", "content_ready", "completed", "failed"
    current_step: str
    progress_percentage: int
    message: str
    outline: Optional[PresentationOutline] = None
    slides_content: Optional[List[SlideContent]] = None
    review_report: Optional[ReviewReport] = None
    presentation_id: Optional[str] = None
    pptx_url: Optional[str] = None
    file_path: Optional[str] = None
    error: Optional[str] = None

