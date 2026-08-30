"""Engineering Intelligence Synthesizer & Incident Helper."""
from typing import List
from backend.dev_rag_engine import DevRAGEngine, TechCitation, EngineeringQueryResult

class EngineeringAnalyzer:
    """Provides contextual onboarding answers and incident troubleshooting for developers."""

    def __init__(self, rag_engine: DevRAGEngine):
        self.rag_engine = rag_engine

    def answer_dev_query(self, query: str) -> EngineeringQueryResult:
        results = self.rag_engine.retrieve(query, top_k=3)

        if not results:
            return EngineeringQueryResult(
                query=query,
                contextual_answer="No relevant engineering documentation, architecture diagrams, or incident reports found.",
                recommended_action="Inspect repository README or post a query to the engineering Slack channel.",
                citations=[]
            )

        citations = []
        passages = []

        for chunk, score in results:
            citations.append(TechCitation(
                chunk_id=chunk.chunk_id,
                doc_name=chunk.doc_name,
                doc_type=chunk.doc_type,
                section=chunk.section,
                relevance_score=round(score, 3),
                code_snippet=chunk.content[:240] + "..."
            ))

            passages.append(
                f"• [{chunk.doc_name} -> {chunk.section}]: {chunk.content[:300]}"
            )

        is_incident = any(c.doc_type == "INCIDENT_REPORT" for c, _ in results) or "outage" in query.lower() or "error" in query.lower()

        if is_incident:
            rec_action = "Check active Prometheus alerts, verify database connection pool limits, and follow the incident post-mortem playbook."
        else:
            rec_action = "Review architectural boundary guidelines and run local unit integration tests before opening a PR."

        ans_text = (
            f"Engineering Intelligence context retrieved ({len(results)} source documents matched):\n\n" +
            "\n\n".join(passages)
        )

        return EngineeringQueryResult(
            query=query,
            contextual_answer=ans_text,
            recommended_action=rec_action,
            citations=citations
        )
