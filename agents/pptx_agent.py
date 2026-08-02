"""
PowerPoint Assembly Agent node.
Renders final presentation contents into .pptx file using pptx_renderer visual engine.
"""

from pathlib import Path
from agents.state import PresentationState
from config.settings import OUTPUT_DIR
from tools.pptx_tools import pptx_renderer
from schemas.pydantic_models import PresentationContent

def pptx_agent(state: PresentationState) -> PresentationState:
    state["current_step"] = "PowerPoint Agent: PPTX File Rendering"
    state["progress_percentage"] = 98
    state["logs"].append("Compiling PowerPoint presentation visual slides...")

    task_id = state.get("task_id", "presentation")
    theme = state.get("theme", "modern_dark")
    title = state.get("presentation_title", "Presentation")
    subtitle = state.get("subtitle", "Executive Document Brief")
    slides = state.get("slides_content", [])

    content_model = PresentationContent(
        presentation_title=title,
        subtitle=subtitle,
        slides=slides
    )

    output_filename = f"{task_id}.pptx"
    output_filepath = str(OUTPUT_DIR / output_filename)

    try:
        saved_path = pptx_renderer.build_presentation(content_model, theme, output_filepath)
        state["output_pptx_path"] = saved_path
        state["progress_percentage"] = 100
        state["current_step"] = "Completed"
        state["logs"].append(f"Successfully generated PowerPoint presentation at: {saved_path}")
    except Exception as e:
        state["error"] = f"PowerPoint rendering failed: {str(e)}"
        state["logs"].append(f"ERROR rendering PPTX: {str(e)}")

    return state
