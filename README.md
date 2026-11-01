# Agentic RAG with Temporal Knowledge Graph Memory for Dynamic Enterprise Environments

A production-ready, edge-deployable research architecture featuring **Entity-Level Temporal Invalidation**, **Point-in-Time Subgraph Traversal**, and **Synchronized Vector Context Pruning** for zero-contradiction reasoning in dynamic enterprise knowledge bases.

Runs 100% locally on CPU hardware using NetworkX, ChromaDB, SentenceTransformers (`all-MiniLM-L6-v2`), Ollama (`qwen2.5:3b`), and Streamlit + Pyvis interactive visualization.

---

## 🏗️ Architecture Overview

```
                          ┌────────────────────────┐
                          │ Document / Fact Stream │
                          └───────────┬────────────┘
                                      │
                         ┌────────────▼────────────┐
                         │   Agentic Orchestrator  │
                         │ (Ollama qwen2.5:3b /    │
                         │    Fallback Parser)     │
                         └──────┬────────────┬─────┘
                                │            │
         Extract Fact Triplet   │            │  Passage Text & Metadata
                                │            │
 ┌──────────────────────────────▼───┐    ┌───▼───────────────────────────┐
 │   Temporal Knowledge Graph (T-KG) │    │      Vector Store (ChromaDB)   │
 │   NetworkX MultiDiGraph (in RAM) │    │      all-MiniLM-L6-v2 (CPU)    │
 │                                  │    │                               │
 │   - [valid_from, valid_to]       │    │   - Doc Chunk Embeddings      │
 │   - is_active: True / False      │    │   - Temporal Metadata         │
 │   - Functional Conflict Resolver ├───►│   - Synchronized Pruning      │
 └──────────────────┬───────────────┘    │     (superseded: True)        │
                    │                    └───────────────┬───────────────┘
                    │                                    │
                    └───────────────┬────────────────────┘
                                    │
                         ┌──────────▼───────────┐
                         │ Temporal Query Engine│
                         │ - Current Routing    │
                         │ - Historical Routing │
                         └──────────┬───────────┘
                                    │
                         ┌──────────▼───────────┐
                         │  Streamlit Dashboard │
                         │ + Pyvis Network Viz  │
                         └──────────────────────┘
```

---

## 🌟 Primary Novelty & Core Capabilities

1. **Entity-Level Temporal Invalidation**:
   - Instead of deleting entire documents or treating vectors as static, the system tracks fine-grained relational edges: `(u, v, predicate, valid_from, valid_to, is_active)`.
   - When a new fact arrives for a single-state relation (e.g., `(Project Alpha, LEAD_BY, Bob)` in 2026), the existing active edge `(Project Alpha, LEAD_BY, Alice)` is immediately updated to `is_active = False` and `valid_to = '2026-02-01'`, and its corresponding vector chunks are pruned.

2. **Deterministic Time-Travel Retrieval**:
   - Queries targeting historical points in time (e.g. *"Who led Project Alpha in 2024?"*) reconstruct the precise graph state at $T=2024$ where $\text{valid\_from} \le 2024 < \text{valid\_to}$.
   - Current queries retrieve exclusively active facts, completely eliminating temporal hallucination.

3. **100% Local & Edge Deployable (Zero GPU / Cloud Dependency)**:
   - NetworkX graph in RAM.
   - ChromaDB embedded vector memory.
   - MiniLM-L6-v2 CPU embeddings.
   - Ollama `qwen2.5:3b` with intelligent fallback reasoning engine.

---

## 📁 Repository Structure

```
Agentic_RAG_Project/
├── document_parser.py      # Multi-format parser (PDF, DOCX, TXT, MD, CSV) & chunker
├── graph_memory.py         # NetworkX Temporal MultiDiGraph & conflict resolver
├── vector_store.py         # ChromaDB + MiniLM embeddings & context pruning
├── agent_orchestrator.py   # Ollama integration, triplet extractor & synthesis
├── app.py                  # Streamlit dashboard & Pyvis interactive network
├── benchmark_eval.py       # Automated 10-step temporal evaluation & metrics
├── test_system.py          # Unit and integration test suite
├── benchmark_results.json  # Exported benchmark metrics and query logs
├── sample_documents/       # Pre-generated sample files for upload testing
└── README.md               # Architecture documentation
```

---

## 📄 Document Upload & Parsing Features

- **Multi-Format Ingestion**: Supports `.pdf`, `.docx`, `.doc`, `.txt`, `.md`, and `.csv`.
- **Automatic Date Detection**: Extracts temporal timestamps from document body text.
- **Source Traceability**: Every passage in ChromaDB and every triplet in the Temporal Knowledge Graph retains its originating filename, section/page, and chunk index.
- **Drag-and-Drop Batch Processing**: Upload multiple enterprise documents simultaneously with live progress bars and conflict invalidation summaries.

---

## 🚀 Quick Start Guide

### 1. Environment Setup
Activate the virtual environment:
```powershell
.\venv\Scripts\Activate.ps1
```

### 2. Run the Streamlit Interactive Dashboard
```powershell
.\venv\Scripts\streamlit.exe run app.py
```
Open your browser at `http://localhost:8501`.

### 3. Run the Automated Benchmark Evaluation
```powershell
.\venv\Scripts\python.exe benchmark_eval.py
```

### 4. Run the Test Suite
```powershell
.\venv\Scripts\python.exe test_system.py
```

---

## 📊 Benchmark Evaluation Results

Evaluated on a 10-step multi-year enterprise lifecycle scenario (2024 → 2026):

| Metric | Baseline Standard Vector RAG | Proposed T-KG Agentic RAG | Delta / Improvement |
| :--- | :--- | :--- | :--- |
| **Fact Contradiction Error Rate (FCER %)** | **50.0%** (Contaminated by stale chunks) | **0.0%** (Zero contradiction) | **-50.0% Absolute Reduction** |
| **Temporal Point-in-Time Accuracy** | 50.0% | **100.0%** | **+50.0% Gain** |
| **Outdated Edge Isolation** | Not supported | **100% Isolated in RAM** | **Full Audit Trail** |

---

## 🎨 Visualization Legend (Pyvis Network)
- **Active Edge:** Solid Green (`#2E7D32`) — `[valid_from → PRESENT]`
- **Superseded Edge:** Dashed Red (`#D32F2F`) — `(OUTDATED) [valid_from → valid_to]`
- **Entity Nodes:** Deep Blue (`#1E88E5`) with interactive drag, zoom, and physics solver.
