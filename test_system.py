"""
Unit & Integration Tests for Agentic RAG with Temporal Knowledge Graph Memory
"""

import unittest
from graph_memory import TemporalKnowledgeGraph
from vector_store import ChromaMemory
from agent_orchestrator import AgenticOrchestrator


class TestTemporalRAG(unittest.TestCase):
    def setUp(self):
        self.graph = TemporalKnowledgeGraph()
        self.vstore = ChromaMemory(collection_name="test_temp_collection")
        self.orchestrator = AgenticOrchestrator(
            graph_memory=self.graph,
            vector_store=self.vstore,
        )

    def tearDown(self):
        self.graph.clear()
        self.vstore.clear()

    def test_01_add_fact_and_invalidation(self):
        # Add initial fact
        r1 = self.graph.add_fact(
            subject="Project Alpha",
            predicate="LEAD_BY",
            obj="Alice",
            timestamp="2024-01-15",
        )
        self.assertEqual(r1["status"], "success")
        self.assertEqual(len(self.graph.get_active_triplets()), 1)
        self.assertEqual(len(self.graph.get_inactive_triplets()), 0)

        # Ingest superseding fact in 2026
        r2 = self.graph.add_fact(
            subject="Project Alpha",
            predicate="LEAD_BY",
            obj="Bob",
            timestamp="2026-02-01",
        )
        self.assertEqual(r2["status"], "success")
        self.assertEqual(len(r2["invalidated_facts"]), 1)
        self.assertEqual(r2["invalidated_facts"][0]["object"], "Alice")
        self.assertEqual(r2["invalidated_facts"][0]["valid_to"], "2026-02-01")

        # Verify active and inactive counts
        active = self.graph.get_active_triplets()
        inactive = self.graph.get_inactive_triplets()
        self.assertEqual(len(active), 1)
        self.assertEqual(len(inactive), 1)
        self.assertEqual(active[0]["object"], "Bob")
        self.assertEqual(inactive[0]["object"], "Alice")

    def test_02_temporal_subgraph_querying(self):
        # Build multi-year facts
        self.graph.add_fact("Project Alpha", "BUDGET", "$1.0M", "2024-02-01")
        self.graph.add_fact("Project Alpha", "BUDGET", "$2.5M", "2025-01-10")

        # Current state query
        current_res = self.graph.query_temporal_subgraph(entity="Project Alpha")
        self.assertEqual(len(current_res), 1)
        self.assertEqual(current_res[0]["object"], "$2.5M")

        # Historical query in 2024
        hist_res_2024 = self.graph.query_temporal_subgraph(entity="Project Alpha", query_timestamp="2024-06-01")
        self.assertEqual(len(hist_res_2024), 1)
        self.assertEqual(hist_res_2024[0]["object"], "$1.0M")

    def test_03_vector_store_pruning(self):
        # Ingest two documents through orchestrator
        self.orchestrator.resolve_conflict_and_ingest(
            text="Alice is the lead of Project Alpha starting 2024-01-15.",
            doc_timestamp="2024-01-15",
            structured_triplet={"subject": "Project Alpha", "predicate": "LEAD_BY", "object": "Alice", "timestamp": "2024-01-15"},
        )
        self.orchestrator.resolve_conflict_and_ingest(
            text="Bob became the lead of Project Alpha on 2026-02-01.",
            doc_timestamp="2026-02-01",
            structured_triplet={"subject": "Project Alpha", "predicate": "LEAD_BY", "object": "Bob", "timestamp": "2026-02-01"},
        )

        # Search with context pruning (default for Current state)
        pruned_results = self.vstore.search("Who is leading Project Alpha?", top_k=3, include_superseded=False)
        self.assertTrue(len(pruned_results) > 0)
        self.assertTrue(all(not r.get("is_superseded") for r in pruned_results))
        self.assertIn("Bob", pruned_results[0]["text"])

        # Search unpruned (baseline comparison)
        all_results = self.vstore.search_all_for_comparison("Who is leading Project Alpha?", top_k=3)
        self.assertEqual(len(all_results), 2)

    def test_04_orchestrator_synthesis_flow(self):
        self.orchestrator.resolve_conflict_and_ingest(
            text="Alice was appointed lead of Project Alpha on 2024-01-15.",
            doc_timestamp="2024-01-15",
            structured_triplet={"subject": "Project Alpha", "predicate": "LEAD_BY", "object": "Alice", "timestamp": "2024-01-15"},
        )
        self.orchestrator.resolve_conflict_and_ingest(
            text="Bob replaced Alice as lead of Project Alpha on 2026-02-01.",
            doc_timestamp="2026-02-01",
            structured_triplet={"subject": "Project Alpha", "predicate": "LEAD_BY", "object": "Bob", "timestamp": "2026-02-01"},
        )

        # Query current state
        curr_resp = self.orchestrator.synthesize_answer("Who is currently leading Project Alpha?")
        self.assertIn("Bob", curr_resp["answer"])
        self.assertEqual(curr_resp["temporal_mode"], "CURRENT")

        # Query historical state in 2024
        hist_resp = self.orchestrator.synthesize_answer("Who led Project Alpha in 2024?", query_timestamp="2024-06-01")
        self.assertIn("Alice", hist_resp["answer"])
        self.assertIn("HISTORICAL", hist_resp["temporal_mode"])

    def test_05_document_parsing_and_batch_ingestion(self):
        import io
        import docx
        from document_parser import DocumentParser, DocumentChunker

        # 1. Test Plain Text & Markdown parsing
        txt_bytes = b"On 2025-01-10, Project Alpha budget increased to $2.5M to support scaling."
        parsed_txt = DocumentParser.parse(txt_bytes, filename="budget_update.txt")
        self.assertEqual(parsed_txt["extension"], ".txt")
        self.assertIn("budget", parsed_txt["text"])

        md_bytes = b"# Tech Spec\nOn 2025-06-15, Project Alpha tech stack migrated to Rust & VectorDB."
        parsed_md = DocumentParser.parse(md_bytes, filename="tech_spec.md")
        self.assertEqual(parsed_md["extension"], ".md")
        self.assertEqual(len(parsed_md["pages_or_sections"]), 1)

        # 2. Test DOCX in-memory generation & parsing
        doc = docx.Document()
        doc.add_heading("Leadership Change", level=1)
        doc.add_paragraph("Effective 2026-02-01, Bob replaced Alice as project lead of Project Alpha.")
        docx_stream = io.BytesIO()
        doc.save(docx_stream)
        docx_bytes = docx_stream.getvalue()

        parsed_docx = DocumentParser.parse(docx_bytes, filename="leadership_memo.docx")
        self.assertEqual(parsed_docx["extension"], ".docx")
        self.assertIn("Bob", parsed_docx["text"])

        # 3. Test Batch Ingestion via Orchestrator
        batch_files = [
            ("budget_update.txt", txt_bytes),
            ("tech_spec.md", md_bytes),
            ("leadership_memo.docx", docx_bytes),
        ]

        res = self.orchestrator.ingest_documents(files=batch_files)
        self.assertEqual(res["total_files"], 3)
        self.assertTrue(res["total_chunks"] >= 3)
        self.assertTrue(res["total_facts_added"] >= 3)

        # Verify facts exist in graph memory
        active_facts = self.graph.get_active_triplets()
        active_predicates = [f["predicate"] for f in active_facts]
        self.assertIn("BUDGET", active_predicates)
        self.assertIn("TECH_STACK", active_predicates)
        self.assertIn("LEAD_BY", active_predicates)

        # Verify vector store retains source tracking metadata
        chunks = self.vstore.get_all_chunks()
        source_files = [c["metadata"].get("source_file") for c in chunks if c.get("metadata")]
        self.assertIn("budget_update.txt", source_files)
        self.assertIn("tech_spec.md", source_files)
        self.assertIn("leadership_memo.docx", source_files)


if __name__ == "__main__":
    unittest.main()
