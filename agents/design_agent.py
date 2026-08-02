"""
Design Agent node.
Validates design themes, color palettes, and slide layout distributions.
"""

from agents.state import PresentationState
from config.themes import THEMES

def design_agent(state: PresentationState) -> PresentationState:
    state["current_step"] = "Design Agent: Theme & Layout Styling"
    state["progress_percentage"] = 82
    
    theme = state.get("theme", "modern_dark")
    if theme not in THEMES:
        theme = "modern_dark"
        state["theme"] = theme

    theme_style = THEMES[theme]
    state["logs"].append(f"Applied design theme: '{theme_style.display_name}' ({theme_style.description})")

    # Ensure title slide is slide 1
    slides = state.get("slides_content", [])
    if slides and slides[0].layout_type != "title":
        slides[0].layout_type = "title"

    state["slides_content"] = slides
    return state
