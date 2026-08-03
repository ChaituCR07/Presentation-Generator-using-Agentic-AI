"""
FastAPI REST API routes for presentation generation workflow.
"""

import uuid
import threading
from pathlib import Path
from typing import Dict, Any
from fastapi import APIRouter, UploadFile, File, Form, HTTPException, BackgroundTasks
from fastapi.responses import FileResponse

from config.settings import UPLOAD_DIR, OUTPUT_DIR
from config.themes import THEMES
from rag.document_parser import document_parser
from rag.chunker import text_chunker
from rag.vectorstore import vector_store
from workflows.presentation_graph import presentation_app, content_workflow_app
from schemas.pydantic_models import (
    GenerateOutlineRequest,
    GeneratePresentationRequest,
    SlideRegenerateRequest,
    CompilePptxRequest,
    TaskStatusResponse,
    PresentationOutline,
    SlideContent,
    BulletPoint
)
from agents.planner_agent import planner_agent
from agents.llm_utils import llm_service
from prompts.system_prompts import CONTENT_SYSTEM_PROMPT

router = APIRouter(prefix="/api")

# In-memory Task store for background execution updates
TASKS_STORE: Dict[str, Dict[str, Any]] = {}

def run_full_presentation_task(task_id: str, state_payload: Dict[str, Any]):
    TASKS_STORE[task_id]["status"] = "processing"
    
    try:
        final_state = dict(state_payload)
        for output in presentation_app.stream(state_payload):
            for node_name, node_state in output.items():
                final_state.update(node_state)
                TASKS_STORE[task_id]["current_step"] = node_state.get("current_step", node_name)
                TASKS_STORE[task_id]["progress_percentage"] = node_state.get("progress_percentage", 50)
                TASKS_STORE[task_id]["logs"] = node_state.get("logs", [])
                TASKS_STORE[task_id]["outline"] = node_state.get("outline")
                TASKS_STORE[task_id]["slides_content"] = node_state.get("slides_content")
                TASKS_STORE[task_id]["review_report"] = node_state.get("review_report")
                TASKS_STORE[task_id]["presentation_id"] = task_id
                if node_state.get("output_pptx_path"):
                    TASKS_STORE[task_id]["file_path"] = node_state.get("output_pptx_path")
                    TASKS_STORE[task_id]["pptx_url"] = f"/api/presentations/{task_id}/download"

        if final_state.get("error"):
            TASKS_STORE[task_id]["status"] = "failed"
            TASKS_STORE[task_id]["error"] = final_state.get("error")
        else:
            TASKS_STORE[task_id]["status"] = "completed"
            TASKS_STORE[task_id]["current_step"] = "Completed"
            TASKS_STORE[task_id]["progress_percentage"] = 100
            TASKS_STORE[task_id]["presentation_id"] = task_id
            if not TASKS_STORE[task_id].get("pptx_url"):
                TASKS_STORE[task_id]["pptx_url"] = f"/api/presentations/{task_id}/download"
    except Exception as e:
        TASKS_STORE[task_id]["status"] = "failed"
        TASKS_STORE[task_id]["error"] = str(e)
        TASKS_STORE[task_id].setdefault("logs", []).append(f"CRITICAL ERROR: {str(e)}")

@router.post("/upload")
async def upload_pdf(file: UploadFile = File(...)):
    if not file.filename.endswith(".pdf"):
        raise HTTPException(status_code=400, detail="Only PDF files are supported.")

    doc_id = f"doc_{uuid.uuid4().hex[:8]}"
    save_path = UPLOAD_DIR / f"{doc_id}_{file.filename}"
    
    with open(save_path, "wb") as f:
        content = await file.read()
        f.write(content)

    # Ingest document immediately
    parsed_doc = document_parser.parse_pdf(str(save_path))
    chunks = text_chunker.chunk_document(parsed_doc)
    vector_store.index_document(doc_id, chunks)

    return {
        "document_id": doc_id,
        "filename": file.filename,
        "num_pages": parsed_doc["num_pages"],
        "num_chunks": len(chunks),
        "headings": parsed_doc["headings"]
    }

@router.post("/generate-outline")
async def generate_outline(req: GenerateOutlineRequest):
    chunks = vector_store.get_document_chunks(req.document_id)
    if not chunks:
        raise HTTPException(status_code=404, detail=f"Document ID '{req.document_id}' not found or not indexed.")

    temp_state = {
        "task_id": "outline_gen",
        "document_id": req.document_id,
        "pdf_path": "",
        "parsed_doc": {
            "full_text": "\n".join([c["text"] for c in chunks[:5]]),
            "headings": [],
            "filename": req.document_id
        },
        "chunks": chunks,
        "num_slides": req.num_slides,
        "theme": "modern_dark",
        "llm_model": req.llm_model or "gpt-4o-mini",
        "enable_research": True,
        "outline": None,
        "presentation_title": req.topic_focus or "Executive Presentation",
        "subtitle": "Generated Document Brief",
        "slides_content": [],
        "review_report": None,
        "output_pptx_path": None,
        "current_step": "Planning",
        "progress_percentage": 0,
        "logs": [],
        "error": None
    }

    result_state = planner_agent(temp_state)
    return {"outline": result_state["outline"]}

@router.post("/generate-presentation")
async def generate_presentation(req: GeneratePresentationRequest, background_tasks: BackgroundTasks):
    chunks = vector_store.get_document_chunks(req.document_id)
    if not chunks:
        raise HTTPException(status_code=404, detail=f"Document ID '{req.document_id}' not indexed.")

    task_id = f"pres_{uuid.uuid4().hex[:8]}"

    pdf_path = ""
    for path in UPLOAD_DIR.glob(f"{req.document_id}_*"):
        pdf_path = str(path)
        break

    if not pdf_path:
        # Fallback dummy file creation if only in-memory chunks exist
        pdf_path = str(UPLOAD_DIR / f"{req.document_id}.pdf")

    initial_state = {
        "task_id": task_id,
        "document_id": req.document_id,
        "pdf_path": pdf_path,
        "parsed_doc": {
            "filename": req.document_id,
            "full_text": "\n".join([c["text"] for c in chunks[:8]]),
            "num_pages": len(chunks),
            "headings": []
        },
        "chunks": chunks,
        "num_slides": req.num_slides,
        "theme": req.theme,
        "llm_model": req.llm_model or "gpt-4o-mini",
        "enable_research": req.enable_research,
        "outline": req.outline,
        "presentation_title": req.outline.title if req.outline else "Executive Presentation",
        "subtitle": "Automated Multi-Agent Document Presentation",
        "slides_content": [],
        "review_report": None,
        "output_pptx_path": None,
        "current_step": "Initializing",
        "progress_percentage": 5,
        "logs": [f"Queued presentation generation task: {task_id}"],
        "error": None
    }

    TASKS_STORE[task_id] = {
        "task_id": task_id,
        "status": "queued",
        "current_step": "Initializing Agents",
        "progress_percentage": 5,
        "message": "Task queued successfully.",
        "outline": req.outline,
        "logs": [f"Queued presentation generation task: {task_id}"]
    }

    background_tasks.add_task(run_full_presentation_task, task_id, initial_state)

    return {"task_id": task_id, "status": "queued"}

@router.get("/status/{task_id}")
async def get_task_status(task_id: str):
    if task_id not in TASKS_STORE:
        raise HTTPException(status_code=404, detail="Task ID not found.")
    
    task_data = TASKS_STORE[task_id]
    return TaskStatusResponse(
        task_id=task_id,
        status=task_data.get("status", "processing"),
        current_step=task_data.get("current_step", "Processing"),
        progress_percentage=task_data.get("progress_percentage", 0),
        message="\n".join(task_data.get("logs", [])[-3:]),
        outline=task_data.get("outline"),
        slides_content=task_data.get("slides_content"),
        review_report=task_data.get("review_report"),
        presentation_id=task_data.get("presentation_id"),
        pptx_url=task_data.get("pptx_url"),
        file_path=task_data.get("file_path"),
        error=task_data.get("error")
    )

@router.post("/slides/regenerate")
async def regenerate_slide(req: SlideRegenerateRequest):
    if req.presentation_id not in TASKS_STORE:
        raise HTTPException(status_code=404, detail="Presentation task not found.")

    task_data = TASKS_STORE[req.presentation_id]
    slides: List[SlideContent] = task_data.get("slides_content", [])
    
    target_slide = None
    for s in slides:
        if s.slide_id == req.slide_id:
            target_slide = s
            break

    if not target_slide:
        raise HTTPException(status_code=404, detail=f"Slide ID {req.slide_id} not found.")

    # Regenerate single slide using instruction prompt
    def _fallback_regeneration():
        target_slide.bullets.append(BulletPoint(
            header="Updated Insight",
            description=f"Refined based on user feedback: '{req.feedback[:60]}'"
        ))
        target_slide.speaker_notes += f"\nNote: Slide updated per instruction '{req.feedback}'."
        return target_slide

    prompt = f"""
    Current Slide Title: {target_slide.title}
    Feedback Instruction: {req.feedback}
    Existing Bullets: {[b.header for b in target_slide.bullets]}
    
    Please regenerate updated SlideContent JSON applying the feedback instruction.
    """

    try:
        updated_slide = llm_service.call_structured(
            prompt=prompt,
            system_prompt=CONTENT_SYSTEM_PROMPT,
            response_model=SlideContent,
            model=req.llm_model,
            fallback_factory=_fallback_regeneration
        )
    except Exception:
        updated_slide = _fallback_regeneration()

    # Update in store & re-render PPTX
    for idx, s in enumerate(slides):
        if s.slide_id == req.slide_id:
            slides[idx] = updated_slide
            break

    task_data["slides_content"] = slides

    return {"status": "success", "slide": updated_slide}

@router.post("/compile-pptx")
async def compile_pptx(req: CompilePptxRequest):
    if req.task_id not in TASKS_STORE:
        raise HTTPException(status_code=404, detail="Task ID not found.")

    task_data = TASKS_STORE[req.task_id]
    slides = req.slides_content or task_data.get("slides_content", [])
    theme = req.theme or task_data.get("theme", "modern_dark")
    title = task_data.get("outline").title if task_data.get("outline") else "Presentation"

    from tools.pptx_tools import pptx_renderer
    from schemas.pydantic_models import PresentationContent

    content_model = PresentationContent(
        presentation_title=title,
        subtitle="Executive Document Brief",
        slides=slides
    )

    output_filename = f"{req.task_id}.pptx"
    output_filepath = str(OUTPUT_DIR / output_filename)

    try:
        saved_path = pptx_renderer.build_presentation(content_model, theme, output_filepath)
        task_data["slides_content"] = slides
        task_data["status"] = "completed"
        task_data["progress_percentage"] = 100
        task_data["current_step"] = "Completed"
        task_data["presentation_id"] = req.task_id
        task_data["pptx_url"] = f"/api/presentations/{req.task_id}/download"
        task_data["file_path"] = saved_path
        return {
            "status": "completed",
            "presentation_id": req.task_id,
            "pptx_url": task_data["pptx_url"],
            "file_path": saved_path
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"PPTX compilation failed: {str(e)}")

@router.get("/presentations/{presentation_id}/download")
async def download_presentation(presentation_id: str):
    file_path = OUTPUT_DIR / f"{presentation_id}.pptx"
    if not file_path.exists():
        raise HTTPException(status_code=404, detail="Requested PowerPoint file does not exist.")

    filename = f"{presentation_id}.pptx"
    return FileResponse(
        path=str(file_path),
        filename=filename,
        media_type="application/vnd.openxmlformats-officedocument.presentationml.presentation",
        headers={"Content-Disposition": f'attachment; filename="{filename}"'}
    )

@router.get("/themes")
async def list_themes():
    return {
        key: {
            "name": t.name,
            "display_name": t.display_name,
            "description": t.description,
            "is_dark": t.is_dark
        } for key, t in THEMES.items()
    }
