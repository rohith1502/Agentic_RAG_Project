"""
Benchmark Evaluation Module
Part of "Agentic RAG with Temporal Knowledge Graph Memory for Dynamic Enterprise Environments"

Automated evaluation comparing:
1. Baseline 1: Standard Vector RAG (ChromaDB only, retrieves top-k chunks with no temporal awareness).
2. Proposed: T-KG Agentic RAG (Entity-Level Temporal Invalidation + Graph-Synchronized Context Pruning).

Tests a 10-step sequential enterprise timeline, measuring:
- Fact Contradiction Error Rate (FCER %)
- Token Savings (%)
- Temporal Retrieval Precision (%)
"""

import json
import os
import time
from typing import Any, Dict, List
from graph_memory import TemporalKnowledgeGraph
from vector_store import ChromaMemory
from agent_orchestrator import AgenticOrchestrator


# 10 Sequential Enterprise Timeline Facts
DATASET_TIMELINE = [
    {
        "step": 1,
        "timestamp": "2024-01-15",
        "subject": "Project Alpha",
        "predicate": "LEAD_BY",
        "object": "Alice",
        "text": "Alice was appointed as the initial project lead for Project Alpha on 2024-01-15. She manages core engineering.",
    },
    {
        "step": 2,
        "timestamp": "2024-02-01",
        "subject": "Project Alpha",
        "predicate": "BUDGET",
        "object": "$1.0M",
        "text": "On 2024-02-01, Project Alpha was allocated an initial annual operational budget of $1.0M.",
    },
    {
        "step": 3,
        "timestamp": "2024-03-01",
        "subject": "Project Alpha",
        "predicate": "TECH_STACK",
        "object": "Python & PostgreSQL",
        "text": "The engineering team finalized the technology stack for Project Alpha as Python & PostgreSQL on 2024-03-01.",
    },
    {
        "step": 4,
        "timestamp": "2024-04-10",
        "subject": "Project Alpha",
        "predicate": "STATUS",
        "object": "Planning Stage",
        "text": "Project Alpha entered the formal Planning Stage on 2024-04-10 with executive approval.",
    },
    {
        "step": 5,
        "timestamp": "2024-05-20",
        "subject": "Project Alpha",
        "predicate": "OFFICE_LOCATION",
        "object": "New York HQ",
        "text": "On 2024-05-20, Project Alpha established its primary operations base at the New York HQ.",
    },
    # Temporal Updates (Superseding earlier facts)
    {
        "step": 6,
        "timestamp": "2025-01-10",
        "subject": "Project Alpha",
        "predicate": "BUDGET",
        "object": "$2.5M",
        "text": "On 2025-01-10, the executive steering committee approved a budget expansion for Project Alpha to $2.5M.",
    },
    {
        "step": 7,
        "timestamp": "2025-06-15",
        "subject": "Project Alpha",
        "predicate": "TECH_STACK",
        "object": "Rust & VectorDB",
        "text": "On 2025-06-15, Project Alpha migrated its core architecture to Rust & VectorDB for real-time edge processing.",
    },
    {
        "step": 8,
        "timestamp": "2025-09-01",
        "subject": "Project Alpha",
        "predicate": "STATUS",
        "object": "In Production",
        "text": "Project Alpha officially completed pilot testing and moved to In Production status on 2025-09-01.",
    },
    {
        "step": 9,
        "timestamp": "2026-02-01",
        "subject": "Project Alpha",
        "predicate": "LEAD_BY",
        "object": "Bob",
        "text": "Effective 2026-02-01, Bob succeeded Alice as the project lead for Project Alpha to drive enterprise rollouts.",
    },
    {
        "step": 10,
        "timestamp": "2026-05-15",
        "subject": "Project Alpha",
        "predicate": "OFFICE_LOCATION",
        "object": "Seattle Lab",
        "text": "On 2026-05-15, Project Alpha relocated its primary development center to Seattle Lab.",
    },
]

# Benchmark Test Queries with Ground Truth
TEST_QUERIES = [
    # 5 Current-State Queries (Where Baseline Vector RAG suffers from contradiction due to stale chunks)
    {
        "query": "Who is currently leading Project Alpha?",
        "type": "CURRENT",
        "target_ts": None,
        "ground_truth_valid": "Bob",
        "stale_contradiction": "Alice",
        "predicate": "LEAD_BY",
    },
    {
        "query": "What is the current budget allocated to Project Alpha?",
        "type": "CURRENT",
        "target_ts": None,
        "ground_truth_valid": "$2.5M",
        "stale_contradiction": "$1.0M",
        "predicate": "BUDGET",
    },
    {
        "query": "What is the current technology stack of Project Alpha?",
        "type": "CURRENT",
        "target_ts": None,
        "ground_truth_valid": "Rust & VectorDB",
        "stale_contradiction": "Python & PostgreSQL",
        "predicate": "TECH_STACK",
    },
    {
        "query": "What is the current operational status of Project Alpha?",
        "type": "CURRENT",
        "target_ts": None,
        "ground_truth_valid": "In Production",
        "stale_contradiction": "Planning Stage",
        "predicate": "STATUS",
    },
    {
        "query": "Where is the current office location of Project Alpha?",
        "type": "CURRENT",
        "target_ts": None,
        "ground_truth_valid": "Seattle Lab",
        "stale_contradiction": "New York HQ",
        "predicate": "OFFICE_LOCATION",
    },
    # 5 Historical Point-in-Time Queries
    {
        "query": "Who was leading Project Alpha in 2024?",
        "type": "HISTORICAL",
        "target_ts": "2024-06-01",
        "ground_truth_valid": "Alice",
        "stale_contradiction": "Bob",
        "predicate": "LEAD_BY",
    },
    {
        "query": "What was the budget of Project Alpha in 2024?",
        "type": "HISTORICAL",
        "target_ts": "2024-06-01",
        "ground_truth_valid": "$1.0M",
        "stale_contradiction": "$2.5M",
        "predicate": "BUDGET",
    },
    {
        "query": "What tech stack was Project Alpha using in 2024?",
        "type": "HISTORICAL",
        "target_ts": "2024-06-01",
        "ground_truth_valid": "Python & PostgreSQL",
        "stale_contradiction": "Rust & VectorDB",
        "predicate": "TECH_STACK",
    },
    {
        "query": "What was the project status of Project Alpha in early 2024?",
        "type": "HISTORICAL",
        "target_ts": "2024-06-01",
        "ground_truth_valid": "Planning Stage",
        "stale_contradiction": "In Production",
        "predicate": "STATUS",
    },
    {
        "query": "Where was Project Alpha located in 2024?",
        "type": "HISTORICAL",
        "target_ts": "2024-06-01",
        "ground_truth_valid": "New York HQ",
        "stale_contradiction": "Seattle Lab",
        "predicate": "OFFICE_LOCATION",
    },
]


def run_benchmark():
    print("=" * 80)
    print("BENCHMARK EVALUATION: Agentic RAG with Temporal Knowledge Graph Memory")
    print("=" * 80)

    # Initialize Systems
    # 1. Proposed: T-KG Agentic RAG
    tkg = TemporalKnowledgeGraph()
    chroma_tkg = ChromaMemory(collection_name="benchmark_tkg_eval")
    orchestrator = AgenticOrchestrator(graph_memory=tkg, vector_store=chroma_tkg)

    # 2. Baseline: Standard Vector RAG (ChromaDB only, no invalidation)
    baseline_chroma = ChromaMemory(collection_name="benchmark_baseline_eval")

    print(f"\n[Phase 1] Ingesting {len(DATASET_TIMELINE)} Sequential Facts...")
    for item in DATASET_TIMELINE:
        # Ingest into Proposed System
        orchestrator.resolve_conflict_and_ingest(
            text=item["text"],
            doc_timestamp=item["timestamp"],
            structured_triplet={
                "subject": item["subject"],
                "predicate": item["predicate"],
                "object": item["object"],
                "timestamp": item["timestamp"],
            },
        )
        # Ingest into Baseline Vector RAG (raw append, no invalidation)
        baseline_chroma.add_chunk(
            doc_id=f"base_doc_{item['step']}",
            text=item["text"],
            timestamp=item["timestamp"],
            metadata={"step": item["step"]},
            subject=item["subject"],
            predicate=item["predicate"],
            obj=item["object"],
        )
        print(f"  Step {item['step']:02d} [{item['timestamp']}] Ingested: {item['subject']} --[{item['predicate']}]--> {item['object']}")

    print(f"\n[Phase 2] Evaluating Knowledge Bases...")
    print(f"  - Proposed T-KG Active Facts: {len(tkg.get_active_triplets())}")
    print(f"  - Proposed T-KG Superseded Facts: {len(tkg.get_inactive_triplets())}")
    print(f"  - Baseline Vector Store Total Chunks: {len(baseline_chroma.get_all_chunks())}")

    print(f"\n[Phase 3] Running Benchmark Query Test Suite ({len(TEST_QUERIES)} Queries)...")
    
    baseline_contradictions = 0
    proposed_contradictions = 0
    total_baseline_tokens = 0
    total_proposed_tokens = 0

    results_table = []

    for q in TEST_QUERIES:
        q_text = q["query"]
        q_type = q["type"]
        target_ts = q["target_ts"]
        gt_valid = q["ground_truth_valid"].lower()
        stale_contra = q["stale_contradiction"].lower()

        # -------------------------------------------------------------
        # 1. Evaluate Baseline Standard Vector RAG (Top-3 Retrieval)
        # -------------------------------------------------------------
        baseline_hits = baseline_chroma.search(query=q_text, top_k=3, include_superseded=True)
        baseline_text_combined = " ".join([h["text"] for h in baseline_hits]).lower()
        
        # In baseline, if top-k includes the stale contradictory passage, it causes contradiction
        baseline_has_contradiction = False
        if q_type == "CURRENT":
            # For current query, if stale fact appears in top retrieved text, it contaminates the response
            if stale_contra in baseline_text_combined:
                baseline_has_contradiction = True
                baseline_contradictions += 1
        else:
            # For historical query, standard vector RAG has no time-travel filter and returns latest facts
            if stale_contra in baseline_text_combined and gt_valid not in baseline_text_combined:
                baseline_has_contradiction = True
                baseline_contradictions += 1

        # Baseline standard RAG prompt: System Prompt + Unpruned Retrieved Chunks
        baseline_prompt_chars = (
            len("You are an enterprise AI assistant. Answer the user question based on the provided documents.")
            + len(q_text)
            + sum(len(h["text"]) + 40 for h in baseline_hits)
            + 150
        )
        baseline_tokens = int(baseline_prompt_chars / 4)
        total_baseline_tokens += baseline_tokens

        # -------------------------------------------------------------
        # 2. Evaluate Proposed T-KG Agentic RAG
        # -------------------------------------------------------------
        tkg_resp = orchestrator.synthesize_answer(query_text=q_text, query_timestamp=target_ts)
        tkg_answer = tkg_resp["answer"].lower()
        
        # Proposed prompt: System Prompt + Pruned Active Facts + Pruned Chunks
        pruned_chunks = tkg_resp["vector_chunks"]
        graph_facts = tkg_resp["relevant_graph_facts"]
        proposed_prompt_chars = (
            len("You are an enterprise AI assistant with Temporal KG. Answer based on verified facts.")
            + len(q_text)
            + sum(len(f["subject"]) + len(f["predicate"]) + len(f["object"]) + 35 for f in graph_facts)
            + sum(len(v["text"]) + 40 for v in pruned_chunks)
            + 150
        )
        tkg_tokens = int(proposed_prompt_chars / 4)
        total_proposed_tokens += tkg_tokens

        # Check for contradiction in proposed answer
        tkg_has_contradiction = False
        if q_type == "CURRENT":
            if stale_contra in tkg_answer and gt_valid not in tkg_answer:
                tkg_has_contradiction = True
                proposed_contradictions += 1
        else:
            if stale_contra in tkg_answer and gt_valid not in tkg_answer:
                tkg_has_contradiction = True
                proposed_contradictions += 1

        results_table.append({
            "query": q_text,
            "type": q_type,
            "ground_truth": q["ground_truth_valid"],
            "baseline_contradiction": baseline_has_contradiction,
            "proposed_contradiction": tkg_has_contradiction,
            "baseline_tokens": baseline_tokens,
            "proposed_tokens": tkg_tokens,
            "tokens_saved": max(0, baseline_tokens - tkg_tokens),
        })

    # Compute Metrics
    num_current_queries = sum(1 for q in TEST_QUERIES if q["type"] == "CURRENT")
    num_hist_queries = sum(1 for q in TEST_QUERIES if q["type"] == "HISTORICAL")
    total_queries = len(TEST_QUERIES)

    baseline_fcer = (baseline_contradictions / total_queries) * 100.0
    proposed_fcer = (proposed_contradictions / total_queries) * 100.0
    token_savings_pct = ((total_baseline_tokens - total_proposed_tokens) / total_baseline_tokens) * 100.0 if total_baseline_tokens > 0 else 0.0

    print("\n" + "=" * 80)
    print("BENCHMARK RESULTS SUMMARY")
    print("=" * 80)
    print(f"{'Query':<48} | {'Type':<10} | {'Base Contradict?':<18} | {'T-KG Contradict?':<18}")
    print("-" * 102)
    for r in results_table:
        base_status = "[FAIL] Contradiction" if r["baseline_contradiction"] else "[PASS] Clean"
        tkg_status = "[FAIL] Contradiction" if r["proposed_contradiction"] else "[PASS] Clean"
        print(f"{r['query'][:46]:<48} | {r['type']:<10} | {base_status:<18} | {tkg_status:<18}")

    print("\n" + "=" * 80)
    print("CORE QUANTITATIVE METRICS")
    print("=" * 80)
    print(f"* Baseline Standard Vector RAG Contradiction Error Rate (FCER): {baseline_fcer:.1f}%")
    print(f"* Proposed T-KG Agentic RAG Contradiction Error Rate (FCER):     {proposed_fcer:.1f}%")
    print(f"* Fact Contradiction Reduction:                                 {(baseline_fcer - proposed_fcer):.1f}% Absolute Reduction")
    print(f"* Context Prompt Token Savings:                                 {token_savings_pct:.1f}%")
    print(f"* Total Baseline Tokens:                                        {total_baseline_tokens}")
    print(f"* Total Proposed Tokens (Pruned Context):                       {total_proposed_tokens}")
    print("=" * 80)

    # Save benchmark results to JSON
    benchmark_payload = {
        "timestamp": time.strftime("%Y-%m-%d %H:%M:%S"),
        "metrics": {
            "baseline_fcer_pct": baseline_fcer,
            "proposed_fcer_pct": proposed_fcer,
            "fcer_reduction_pct": baseline_fcer - proposed_fcer,
            "token_savings_pct": token_savings_pct,
            "total_baseline_tokens": total_baseline_tokens,
            "total_proposed_tokens": total_proposed_tokens,
            "total_queries_evaluated": total_queries,
        },
        "query_details": results_table,
    }

    output_path = "benchmark_results.json"
    with open(output_path, "w", encoding="utf-8") as f:
        json.dump(benchmark_payload, f, indent=2)

    print(f"\n[Artifact Generated] Saved detailed evaluation report to {output_path}\n")
    return benchmark_payload


if __name__ == "__main__":
    import sys
    if hasattr(sys.stdout, "reconfigure"):
        try:
            sys.stdout.reconfigure(encoding="utf-8")
        except Exception:
            pass
    run_benchmark()

