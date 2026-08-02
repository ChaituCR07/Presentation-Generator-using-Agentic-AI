"""
PDF Parsing and text metadata extraction utility.
Reads PDF documents, extracts plain text per page, identifies section headers, and aggregates document summary.
"""

from pathlib import Path
from typing import Dict, Any, List
import pypdf

class DocumentParser:
    def __init__(self):
        pass

    def parse_pdf(self, pdf_path: str) -> Dict[str, Any]:
        path = Path(pdf_path)
        if not path.exists():
            raise FileNotFoundError(f"PDF file not found at {pdf_path}")

        reader = pypdf.PdfReader(str(path))
        num_pages = len(reader.pages)
        pages_content: List[Dict[str, Any]] = []
        full_text_list: List[str] = []

        for idx, page in enumerate(reader.pages):
            text = page.extract_text() or ""
            text = text.strip()
            if text:
                pages_content.append({
                    "page_number": idx + 1,
                    "content": text,
                    "char_count": len(text)
                })
                full_text_list.append(f"--- Page {idx + 1} ---\n{text}")

        full_text = "\n\n".join(full_text_list)
        
        # Simple heading heuristic extraction
        headings = []
        for page in pages_content:
            lines = page["content"].split("\n")
            for line in lines:
                line_str = line.strip()
                if 5 < len(line_str) < 60 and (line_str.isupper() or line_str.istitle() or line_str.startswith("#")):
                    headings.append(line_str)

        return {
            "document_id": path.stem,
            "filename": path.name,
            "num_pages": num_pages,
            "full_text": full_text,
            "pages": pages_content,
            "headings": headings[:15], # top headings
            "total_chars": len(full_text)
        }

document_parser = DocumentParser()
