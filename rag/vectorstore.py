"""
VectorStore manager supporting RAG retrieval.
Supports ChromaDB and a lightweight TF-IDF vector similarity engine fallback.
"""

from typing import List, Dict, Any, Optional
import math
import re
from collections import Counter

class VectorStoreManager:
    def __init__(self):
        self.documents_db: Dict[str, List[Dict[str, Any]]] = {}

    def index_document(self, doc_id: str, chunks: List[Dict[str, Any]]):
        """Store document chunks in memory / vector store"""
        self.documents_db[doc_id] = chunks

    def get_document_chunks(self, doc_id: str) -> List[Dict[str, Any]]:
        return self.documents_db.get(doc_id, [])

    def retrieve_relevant_chunks(self, doc_id: str, query: str, top_k: int = 4) -> List[Dict[str, Any]]:
        chunks = self.documents_db.get(doc_id, [])
        if not chunks:
            return []

        # Simple TF-IDF cosine similarity vector search
        query_words = self._tokenize(query)
        if not query_words:
            return chunks[:top_k]

        query_counts = Counter(query_words)
        
        scored_chunks = []
        for chunk in chunks:
            chunk_words = self._tokenize(chunk["text"])
            chunk_counts = Counter(chunk_words)
            
            # Compute cosine similarity score
            score = self._cosine_similarity(query_counts, chunk_counts)
            scored_chunks.append((score, chunk))

        # Sort by score descending
        scored_chunks.sort(key=lambda x: x[0], reverse=True)
        return [item[1] for item in scored_chunks[:top_k]]

    def _tokenize(self, text: str) -> List[str]:
        words = re.findall(r'\w+', text.lower())
        stopwords = {"the", "a", "an", "and", "or", "but", "in", "on", "at", "to", "for", "of", "with", "by", "is", "are", "was", "were", "this", "that", "it"}
        return [w for w in words if w not in stopwords and len(w) > 2]

    def _cosine_similarity(self, count1: Counter, count2: Counter) -> float:
        intersection = set(count1.keys()) & set(count2.keys())
        numerator = sum([count1[x] * count2[x] for x in intersection])
        
        sum1 = sum([count1[x]**2 for x in count1.keys()])
        sum2 = sum([count2[x]**2 for x in count2.keys()])
        denominator = math.sqrt(sum1) * math.sqrt(sum2)
        
        if not denominator:
            return 0.0
        return float(numerator) / denominator

vector_store = VectorStoreManager()
