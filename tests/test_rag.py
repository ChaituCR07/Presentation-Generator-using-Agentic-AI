"""
Unit tests for RAG components: Document parsing, chunking, and vectorstore retrieval.
"""

from rag.chunker import TextChunker
from rag.vectorstore import VectorStoreManager

def test_text_chunking():
    chunker = TextChunker(chunk_size=100, chunk_overlap=20)
    parsed_doc = {
        "document_id": "test_doc",
        "pages": [
            {
                "page_number": 1,
                "content": "Line 1 paragraph for testing semantic chunking logic in RAG pipeline.\n\nLine 2 another paragraph with extra text content."
            }
        ]
    }
    chunks = chunker.chunk_document(parsed_doc)
    assert len(chunks) >= 1
    assert chunks[0]["document_id"] == "test_doc"

def test_vectorstore_indexing_and_retrieval():
    vs = VectorStoreManager()
    chunks = [
        {"chunk_id": "c1", "text": "Artificial Intelligence presentation generation systems use multi-agent workflows."},
        {"chunk_id": "c2", "text": "Financial quarterly earnings report showing revenue growth of 45% year over year."}
    ]
    vs.index_document("doc1", chunks)

    retrieved = vs.retrieve_relevant_chunks("doc1", "multi-agent AI workflow", top_k=1)
    assert len(retrieved) == 1
    assert retrieved[0]["chunk_id"] == "c1"
