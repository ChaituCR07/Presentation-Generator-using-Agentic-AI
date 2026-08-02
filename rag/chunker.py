"""
Semantic text chunker for RAG indexing.
Splits extracted document text into overlapping chunks with metadata.
"""

from typing import List, Dict, Any
import re

class TextChunker:
    def __init__(self, chunk_size: int = 800, chunk_overlap: int = 150):
        self.chunk_size = chunk_size
        self.chunk_overlap = chunk_overlap

    def chunk_document(self, parsed_doc: Dict[str, Any]) -> List[Dict[str, Any]]:
        chunks: List[Dict[str, Any]] = []
        doc_id = parsed_doc["document_id"]
        pages = parsed_doc.get("pages", [])

        chunk_id_counter = 0

        for page in pages:
            page_num = page["page_number"]
            text = page["content"]
            
            # Split text by paragraphs or sentences
            paragraphs = [p.strip() for p in re.split(r'\n\s*\n', text) if p.strip()]
            
            current_chunk = ""
            for p in paragraphs:
                if len(current_chunk) + len(p) <= self.chunk_size:
                    current_chunk += ("\n" + p) if current_chunk else p
                else:
                    if current_chunk:
                        chunk_id_counter += 1
                        chunks.append({
                            "chunk_id": f"{doc_id}_c{chunk_id_counter}",
                            "document_id": doc_id,
                            "page_number": page_num,
                            "text": current_chunk.strip()
                        })
                    # Keep overlap
                    overlap_text = current_chunk[-self.chunk_overlap:] if len(current_chunk) > self.chunk_overlap else ""
                    current_chunk = overlap_text + "\n" + p

            if current_chunk.strip():
                chunk_id_counter += 1
                chunks.append({
                    "chunk_id": f"{doc_id}_c{chunk_id_counter}",
                    "document_id": doc_id,
                    "page_number": page_num,
                    "text": current_chunk.strip()
                })

        return chunks

text_chunker = TextChunker()
