"""Technical Docs, Architecture Diagrams, & Code Parser for Engineering Intelligence Hub."""
import os
import re
from typing import List, Dict, Any
from pydantic import BaseModel, Field

class TechChunk(BaseModel):
    chunk_id: str
    doc_name: str
    doc_type: str  # "ARCHITECTURE", "INCIDENT_REPORT", "API_DOC", "CODE"
    section: str
    content: str
    metadata: Dict[str, Any] = Field(default_factory=dict)

class CodeDocParser:
    """Parses developer documentation, architecture guides, code snippets, and incident reports."""

    def __init__(self, chunk_size: int = 550, overlap: int = 90):
        self.chunk_size = chunk_size
        self.overlap = overlap

    def parse_tech_doc(self, doc_name: str, content: str, doc_type: str = "TECHNICAL_DOC") -> List[TechChunk]:
        lines = content.splitlines()
        chunks = []
        current_section = "Overview"
        current_lines = []
        chunk_idx = 0

        section_pattern = re.compile(
            r"^(#+|ARCHITECTURE|INCIDENT SUMMARY|ROOT CAUSE|TROUBLESHOOTING|API ENDPOINTS|DEPLOYMENT|MONITORING)",
            re.IGNORECASE
        )

        for line in lines:
            stripped = line.strip()
            if section_pattern.match(stripped):
                if current_lines:
                    text = "\n".join(current_lines).strip()
                    if text:
                        chunks.append(TechChunk(
                            chunk_id=f"{doc_name.lower().replace(' ', '_')}_{chunk_idx:03d}",
                            doc_name=doc_name,
                            doc_type=doc_type,
                            section=current_section,
                            content=text,
                            metadata={"word_count": len(text.split())}
                        ))
                        chunk_idx += 1
                    current_lines = []
                current_section = stripped.lstrip("#").strip()
            current_lines.append(line)

        if current_lines:
            text = "\n".join(current_lines).strip()
            if text:
                chunks.append(TechChunk(
                    chunk_id=f"{doc_name.lower().replace(' ', '_')}_{chunk_idx:03d}",
                    doc_name=doc_name,
                    doc_type=doc_type,
                    section=current_section,
                    content=text,
                    metadata={"word_count": len(text.split())}
                ))

        return chunks
