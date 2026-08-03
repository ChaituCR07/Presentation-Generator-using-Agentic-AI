"""
Planner Agent node.
Generates structured presentation outline and slide flow.
"""

from typing import List
from agents.state import PresentationState
from prompts.system_prompts import PLANNER_SYSTEM_PROMPT
from schemas.pydantic_models import PresentationOutline, OutlineItem, SlideLayoutType
from agents.llm_utils import llm_service

def planner_agent(state: PresentationState) -> PresentationState:
    state["current_step"] = "Planner Agent: Slide Outline Generation"
    state["progress_percentage"] = 30

    if state.get("outline"):
        state["logs"].append("Using provided presentation outline.")
        return state

    state["logs"].append("Analyzing document key themes and generating slide outline...")

    parsed_doc = state.get("parsed_doc", {})
    full_text = parsed_doc.get("full_text", "")
    headings = parsed_doc.get("headings", [])
    num_slides = state.get("num_slides", 7)
    title = state.get("presentation_title", "Executive Summary Presentation")

    def _fallback_outline() -> PresentationOutline:
        slides: List[OutlineItem] = [
            OutlineItem(
                slide_id=1,
                title=f"{title}",
                layout_type=SlideLayoutType.TITLE,
                objective="Introduce the key presentation domain, scope, and objectives.",
                key_topics=["Executive Overview", "Key Goals"]
            ),
            OutlineItem(
                slide_id=2,
                title="Executive Agenda & Scope",
                layout_type=SlideLayoutType.AGENDA,
                objective="Provide high-level roadmap of key presentation sections.",
                key_topics=["Context", "Analysis", "Key Insights", "Conclusion"]
            ),
            OutlineItem(
                slide_id=3,
                title="Strategic Domain Context & Challenge",
                layout_type=SlideLayoutType.SPLIT_2COL,
                objective="Compare current operational baseline against target strategic state.",
                key_topics=["Current State", "Future Target State"]
            ),
            OutlineItem(
                slide_id=4,
                title="Core Pillars & Feature Framework",
                layout_type=SlideLayoutType.GRID_3CARD,
                objective="Detail the 3 fundamental pillars identified in document research.",
                key_topics=["Pillar 1", "Pillar 2", "Pillar 3"]
            ),
            OutlineItem(
                slide_id=5,
                title="Key Metrics & Benchmark Performance",
                layout_type=SlideLayoutType.STAT_CALLOUT,
                objective="Highlight critical quantitative performance metric or stat.",
                key_topics=["Primary Growth Stat", "Market Impact"]
            ),
            OutlineItem(
                slide_id=6,
                title="Execution Roadmap & Timeline",
                layout_type=SlideLayoutType.TIMELINE,
                objective="Outline chronological implementation phases.",
                key_topics=["Phase 1 Ingestion", "Phase 2 Deployment", "Phase 3 Optimization"]
            ),
            OutlineItem(
                slide_id=7,
                title="Executive Takeaways & Next Steps",
                layout_type=SlideLayoutType.CONCLUSION,
                objective="Summarize key decision points and recommended action items.",
                key_topics=["Summary Points", "Action Items"]
            )
        ]
        return PresentationOutline(
            title=title,
            target_audience="Executive Leadership & Stakeholders",
            executive_summary="Synthesized insights from primary uploaded documentation.",
            slides=slides[:num_slides]
        )

    prompt = f"""
    Document Title: {title}
    Document Headings: {', '.join(headings)}
    Document Preview: {full_text[:1500]}
    
    Please construct a presentation outline with exactly {num_slides} slides.
    """

    try:
        outline = llm_service.call_structured(
            prompt=prompt,
            system_prompt=PLANNER_SYSTEM_PROMPT.format(num_slides=num_slides),
            response_model=PresentationOutline,
            model=state.get("llm_model"),
            fallback_factory=_fallback_outline
        )
        state["outline"] = outline
        state["logs"].append(f"Successfully generated outline with {len(outline.slides)} slides.")
    except Exception as e:
        state["logs"].append(f"Using standard outline fallback due to LLM error: {str(e)}")
        state["outline"] = _fallback_outline()

    return state
