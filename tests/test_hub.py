import sys
import os
import unittest

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from backend.code_doc_parser import CodeDocParser
from backend.dev_rag_engine import DevRAGEngine
from backend.engineering_analyzer import EngineeringAnalyzer

class TestEngineeringHub(unittest.TestCase):
    def setUp(self):
        self.parser = CodeDocParser()
        self.rag = DevRAGEngine()

        self.sample_doc = (
            "# MICROSERVICES ARCHITECTURE\n\n"
            "## ARCHITECTURE OVERVIEW\n"
            "Services communicate asynchronously via NATS messaging.\n"
            "## TROUBLESHOOTING\n"
            "Database connections use PgBouncer connection pooling.\n"
        )

    def test_doc_parser(self):
        chunks = self.parser.parse_tech_doc("architecture.md", self.sample_doc, "ARCHITECTURE")
        self.assertGreater(len(chunks), 0)
        self.assertEqual(chunks[0].doc_type, "ARCHITECTURE")

    def test_dev_rag_retrieval(self):
        chunks = self.parser.parse_tech_doc("architecture.md", self.sample_doc, "ARCHITECTURE")
        self.rag.index_tech_chunks(chunks)

        results = self.rag.retrieve("database connection pooling PgBouncer", top_k=2)
        self.assertGreater(len(results), 0)

    def test_engineering_analyzer(self):
        chunks = self.parser.parse_tech_doc("architecture.md", self.sample_doc, "ARCHITECTURE")
        self.rag.index_tech_chunks(chunks)
        analyzer = EngineeringAnalyzer(self.rag)

        result = analyzer.answer_dev_query("How are database connections handled?")
        self.assertGreater(len(result.citations), 0)
        self.assertIn("PgBouncer", result.recommended_action + result.contextual_answer)

if __name__ == "__main__":
    unittest.main()
