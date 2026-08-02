"""
Main entry point for starting the AI Presentation Generation Agent.
Supports web API server mode and command-line presentation generation.
"""

import sys
import argparse
import uvicorn
from pathlib import Path

from config.settings import settings, UPLOAD_DIR
from rag.document_parser import document_parser
from rag.chunker import text_chunker
from rag.vectorstore import vector_store
from workflows.presentation_graph import presentation_app

def run_server(host: str = "0.0.0.0", port: int = 8000):
    print(f"🚀 Starting {settings.app_name} v{settings.version} on http://{host}:{port}")
    uvicorn.run("api.app:app", host=host, port=port, reload=True)

def run_cli_generation(pdf_path: str, num_slides: int = 7, theme: str = "modern_dark"):
    path = Path(pdf_path)
    if not path.exists():
        print(f"Error: File '{pdf_path}' does not exist.")
        sys.exit(1)

    print(f"📄 Processing PDF document: {path.name}")
    parsed_doc = document_parser.parse_pdf(str(path))
    chunks = text_chunker.chunk_document(parsed_doc)
    doc_id = parsed_doc["document_id"]
    vector_store.index_document(doc_id, chunks)

    print(f"⚡ Running LangGraph Multi-Agent Presentation Graph ({num_slides} slides, Theme: {theme})...")
    
    initial_state = {
        "task_id": f"cli_{doc_id}",
        "document_id": doc_id,
        "pdf_path": str(path),
        "parsed_doc": parsed_doc,
        "chunks": chunks,
        "num_slides": num_slides,
        "theme": theme,
        "llm_model": settings.default_model,
        "enable_research": True,
        "outline": None,
        "presentation_title": parsed_doc["filename"].replace(".pdf", "").title(),
        "subtitle": "CLI Multi-Agent Presentation Brief",
        "slides_content": [],
        "review_report": None,
        "output_pptx_path": None,
        "current_step": "Initializing",
        "progress_percentage": 0,
        "logs": ["CLI Presentation Generation Triggered"],
        "error": None
    }

    final_state = presentation_app.invoke(initial_state)

    if final_state.get("output_pptx_path"):
        print(f"🎉 Presentation generated successfully!")
        print(f"📦 Output PowerPoint File: {final_state['output_pptx_path']}")
    else:
        print(f"❌ Presentation generation failed: {final_state.get('error')}")

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="AI Presentation Generation Agent")
    parser.add_argument("--server", action="store_true", help="Start the FastAPI Web Server")
    parser.add_argument("--pdf", type=str, help="Path to PDF document for CLI generation")
    parser.add_argument("--slides", type=int, default=7, help="Number of slides to generate")
    parser.add_argument("--theme", type=str, default="modern_dark", help="Presentation theme")
    parser.add_argument("--port", type=int, default=8000, help="Port to run server on")

    args = parser.parse_args()

    if args.pdf:
        run_cli_generation(args.pdf, num_slides=args.slides, theme=args.theme)
    else:
        run_server(port=args.port)
