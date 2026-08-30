"""Engineering RAG Engine: AST/Code & Technical Doc Indexer."""
import math
import re
from typing import List, Dict, Any, Tuple
from pydantic import BaseModel, Field
from backend.code_doc_parser import TechChunk

class TechCitation(BaseModel):
    chunk_id: str
    doc_name: str
    doc_type: str
    section: str
    relevance_score: float
    code_snippet: str

class EngineeringQueryResult(BaseModel):
    query: str
    contextual_answer: str
    recommended_action: str
    citations: List[TechCitation] = Field(default_factory=list)

class DevRAGEngine:
    def __init__(self):
        self.chunks: List[TechChunk] = []
        self.doc_index: Dict[str, Dict[str, float]] = {}
        self.idf: Dict[str, float] = {}

    def _tokenize(self, text: str) -> List[str]:
        return re.findall(r"\b[a-z0-9_]+\b", text.lower())

    def index_tech_chunks(self, chunks: List[TechChunk]) -> None:
        self.chunks.extend(chunks)
        doc_count = len(self.chunks)

        if doc_count == 0:
            return

        doc_frequencies: Dict[str, int] = {}
        chunk_tfs: Dict[str, Dict[str, float]] = {}

        for chunk in self.chunks:
            tokens = self._tokenize(chunk.content)
            total = max(1, len(tokens))
            freqs: Dict[str, int] = {}
            for t in tokens:
                freqs[t] = freqs.get(t, 0) + 1

            tfs = {t: count / total for t, count in freqs.items()}
            chunk_tfs[chunk.chunk_id] = tfs

            for t in freqs:
                doc_frequencies[t] = doc_frequencies.get(t, 0) + 1

        self.idf = {t: math.log((1 + doc_count) / (1 + count)) + 1 for t, count in doc_frequencies.items()}

        self.doc_index = {}
        for chunk_id, tfs in chunk_tfs.items():
            self.doc_index[chunk_id] = {t: tf * self.idf.get(t, 1.0) for t, tf in tfs.items()}

    def _cosine_similarity(self, vec1: Dict[str, float], vec2: Dict[str, float]) -> float:
        common = set(vec1.keys()) & set(vec2.keys())
        if not common:
            return 0.0

        dot = sum(vec1[k] * vec2[k] for k in common)
        norm1 = math.sqrt(sum(v * v for v in vec1.values()))
        norm2 = math.sqrt(sum(v * v for v in vec2.values()))

        if norm1 == 0 or norm2 == 0:
            return 0.0
        return dot / (norm1 * norm2)

    def retrieve(self, dev_query: str, top_k: int = 3) -> List[Tuple[TechChunk, float]]:
        query_tokens = self._tokenize(dev_query)
        if not query_tokens or not self.chunks:
            return []

        q_freqs: Dict[str, int] = {}
        for t in query_tokens:
            q_freqs[t] = q_freqs.get(t, 0) + 1
        q_total = len(query_tokens)

        query_vec = {t: (count / q_total) * self.idf.get(t, 1.0) for t, count in q_freqs.items()}

        scored = []
        chunk_map = {c.chunk_id: c for c in self.chunks}

        for chunk_id, doc_vec in self.doc_index.items():
            score = self._cosine_similarity(query_vec, doc_vec)
            if score > 0.0:
                scored.append((chunk_map[chunk_id], score))

        scored.sort(key=lambda x: x[1], reverse=True)
        return scored[:top_k]
