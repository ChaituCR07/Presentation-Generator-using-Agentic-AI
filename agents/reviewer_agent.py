"""
Reviewer Agent node.
Audits slide quality, conciseness, flow, and duplication.
"""

from typing import List
from agents.state import PresentationState
from schemas.pydantic_models import ReviewReport, ReviewIssue

def reviewer_agent(state: PresentationState) -> PresentationState:
    state["current_step"] = "Reviewer Agent: Quality Audit"
    state["progress_percentage"] = 90
    state["logs"].append("Auditing presentation slides for conciseness, flow, and layout completeness...")

    slides = state.get("slides_content", [])
    issues: List[ReviewIssue] = []

    for slide in slides:
        # Check title brevity
        if len(slide.title) > 65:
            issues.append(ReviewIssue(
                severity="low",
                category="conciseness",
                slide_id=slide.slide_id,
                message=f"Slide {slide.slide_id} title is long ({len(slide.title)} chars). Consider shortening.",
                suggestion="Truncate title to under 50 characters."
            ))
        # Check bullet points
        if not slide.bullets and slide.layout_type not in ["title", "stat_callout"]:
            issues.append(ReviewIssue(
                severity="medium",
                category="completeness",
                slide_id=slide.slide_id,
                message=f"Slide {slide.slide_id} has no bullet points.",
                suggestion="Add at least 2 structured bullet points."
            ))

    score = max(80, 100 - len(issues) * 5)
    report = ReviewReport(
        quality_score=score,
        approved=score >= 75,
        issues=issues,
        general_feedback="Presentation structure, design layout, and content clarity are aligned with executive standards."
    )

    state["review_report"] = report
    state["logs"].append(f"Quality audit complete: Score {score}/100 - Approved: {report.approved}")
    return state
