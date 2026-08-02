"""
LangGraph Multi-Agent Workflow StateGraph orchestration.
"""

from typing import Dict, Any
from langgraph.graph import StateGraph, END, START

from agents.state import PresentationState
from agents.doc_parser_agent import document_processing_agent
from agents.planner_agent import planner_agent
from agents.content_agent import content_agent
from agents.research_agent import research_agent
from agents.image_agent import image_agent
from agents.design_agent import design_agent
from agents.reviewer_agent import reviewer_agent
from agents.pptx_agent import pptx_agent

def create_presentation_workflow():
    workflow = StateGraph(PresentationState)

    # 1. Add Agent Nodes
    workflow.add_node("document_processing", document_processing_agent)
    workflow.add_node("planner", planner_agent)
    workflow.add_node("content", content_agent)
    workflow.add_node("research", research_agent)
    workflow.add_node("image", image_agent)
    workflow.add_node("design", design_agent)
    workflow.add_node("reviewer", reviewer_agent)
    workflow.add_node("pptx_builder", pptx_agent)

    # 2. Add Transitions / Edges
    workflow.add_edge(START, "document_processing")
    workflow.add_edge("document_processing", "planner")
    workflow.add_edge("planner", "content")
    workflow.add_edge("content", "research")
    workflow.add_edge("research", "image")
    workflow.add_edge("image", "design")
    workflow.add_edge("design", "reviewer")
    workflow.add_edge("reviewer", "pptx_builder")
    workflow.add_edge("pptx_builder", END)

    return workflow.compile()

def create_content_workflow():
    workflow = StateGraph(PresentationState)

    # 1. Add Agent Nodes (Up to Reviewer Quality Audit)
    workflow.add_node("document_processing", document_processing_agent)
    workflow.add_node("planner", planner_agent)
    workflow.add_node("content", content_agent)
    workflow.add_node("research", research_agent)
    workflow.add_node("image", image_agent)
    workflow.add_node("design", design_agent)
    workflow.add_node("reviewer", reviewer_agent)

    # 2. Add Transitions
    workflow.add_edge(START, "document_processing")
    workflow.add_edge("document_processing", "planner")
    workflow.add_edge("planner", "content")
    workflow.add_edge("content", "research")
    workflow.add_edge("research", "image")
    workflow.add_edge("image", "design")
    workflow.add_edge("design", "reviewer")
    workflow.add_edge("reviewer", END)

    return workflow.compile()

presentation_app = create_presentation_workflow()
content_workflow_app = create_content_workflow()
