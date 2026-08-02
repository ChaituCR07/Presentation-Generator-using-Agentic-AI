"""
Document Processing Agent node.
Extracts PDF text, chunks content, and populates RAG vector store.
"""

from agents.state import PresentationState
from rag.document_parser import document_parser
from rag.chunker import text_chunker
from rag.vectorstore import vector_store

def document_processing_agent(state: PresentationState) -> PresentationState:
    state["current_step"] = "Document Parsing & RAG Indexing"
    state["progress_percentage"] = 15
    state["logs"].append(f"Parsing PDF document from path: {state['pdf_path']}")

    try:
        parsed_doc = document_parser.parse_pdf(state["pdf_path"])
        chunks = text_chunker.chunk_document(parsed_doc)
        
        # Index in vector store
        vector_store.index_document(state["document_id"], chunks)

        state["parsed_doc"] = parsed_doc
        state["chunks"] = chunks
        state["presentation_title"] = parsed_doc["filename"].replace(".pdf", "").replace("_", " ").title()
        state["subtitle"] = f"Executive Presentation based on {parsed_doc['num_pages']}-page Analysis"
        state["logs"].append(f"Indexed {len(chunks)} document chunks into vector database.")
    except Exception as e:
        state["error"] = f"Document processing failed: {str(e)}"
        state["logs"].append(f"ERROR: {str(e)}")

    return state
