"""
Image & Visual Diagram Agent node.
Identifies visual opportunities and generates image/diagram prompts.
"""

from agents.state import PresentationState

def image_agent(state: PresentationState) -> PresentationState:
    state["current_step"] = "Image Agent: Visual Prompt & Icon Suggestion"
    state["progress_percentage"] = 75
    state["logs"].append("Generating image prompts and visual diagram suggestions...")

    slides = state.get("slides_content", [])
    for slide in slides:
        slide.image_prompt = f"Professional minimal modern flat vector illustration for slide: '{slide.title}'. Clean technology theme."

    state["slides_content"] = slides
    state["logs"].append("Visual prompts attached to all slides.")
    return state
