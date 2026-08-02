"""
Unit tests for LangGraph agent nodes.
"""

from agents.planner_agent import planner_agent
from agents.reviewer_agent import reviewer_agent
from schemas.pydantic_models import SlideContent, BulletPoint, SlideLayoutType

def test_planner_agent():
    state = {
        "task_id": "t1",
        "document_id": "d1",
        "parsed_doc": {"full_text": "Executive summary of quarterly business performance.", "headings": ["Performance"]},
        "num_slides": 5,
        "presentation_title": "Quarterly Performance",
        "logs": []
    }
    updated_state = planner_agent(state)
    assert updated_state["outline"] is not None
    assert len(updated_state["outline"].slides) == 5

def test_reviewer_agent():
    slides = [
        SlideContent(
            slide_id=1,
            title="Title Slide",
            layout_type=SlideLayoutType.TITLE,
            bullets=[]
        ),
        SlideContent(
            slide_id=2,
            title="Executive Summary Agenda",
            layout_type=SlideLayoutType.AGENDA,
            bullets=[BulletPoint(header="Pillar 1", description="Growth metrics.")]
        )
    ]
    state = {
        "slides_content": slides,
        "logs": []
    }
    updated_state = reviewer_agent(state)
    assert updated_state["review_report"] is not None
    assert updated_state["review_report"].quality_score >= 80
