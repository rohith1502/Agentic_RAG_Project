"""
Streamlit Web Dashboard for Temporal Knowledge Graph Agentic RAG
Part of "Agentic RAG with Temporal Knowledge Graph Memory for Dynamic Enterprise Environments"

Enhanced with:
- Multi-Format Document Upload, Parsing & Chunking Module (PDF, DOCX, TXT, MD, CSV).
- Drag-and-Drop Batch Processing with Live Progress & Source Traceability.
- Ultra-Clean Pyvis Network Visualization (Categorized Node Palettes, Curved Anti-Collision Edges, Dark Badges).
- Real-time Graph Edge Filters (Show All, Active Only, Superseded Only, Focus Entity).
- Direct User Manual Querying & Historical Point-in-Time Time Travel.
- Comprehensive Memory Inspection Tabs with Source Document Links.
"""

import os
import sys
import logging
import warnings
import tempfile
import re
from datetime import datetime
from typing import Optional, List, Dict, Any

# Suppress benign torchvision inspect logs from transformers
warnings.filterwarnings("ignore", category=UserWarning)
warnings.filterwarnings("ignore", category=FutureWarning)
logging.getLogger("transformers").setLevel(logging.ERROR)
logging.getLogger("torch").setLevel(logging.ERROR)

import streamlit as st
import streamlit.components.v1 as components
from pyvis.network import Network

from graph_memory import TemporalKnowledgeGraph
from vector_store import ChromaMemory
from agent_orchestrator import AgenticOrchestrator
from document_parser import DocumentParser, DocumentChunker

# -----------------------------------------------------------------------------
# Streamlit Page Configuration & Modern Glassmorphism Styling
# -----------------------------------------------------------------------------
st.set_page_config(
    page_title="Temporal KG Agentic RAG",
    page_icon="🕸️",
    layout="wide",
    initial_sidebar_state="expanded",
)

st.markdown(
    """
    <style>
    @import url('https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700;800&family=JetBrains+Mono:wght@400;500;600&display=swap');

    html, body, [class*="css"] {
        font-family: 'Inter', -apple-system, BlinkMacSystemFont, sans-serif;
    }

    code, pre {
        font-family: 'JetBrains Mono', monospace !important;
    }

    /* Main Container Background */
    .stApp {
        background-color: #0B0F19;
        color: #F3F4F6;
    }

    /* Hero Header */
    .hero-container {
        background: linear-gradient(135deg, rgba(30, 58, 138, 0.25) 0%, rgba(16, 185, 129, 0.15) 100%);
        border: 1px solid rgba(59, 130, 246, 0.25);
        border-radius: 14px;
        padding: 22px 28px;
        margin-bottom: 24px;
        backdrop-filter: blur(12px);
    }
    .hero-title {
        font-size: 2.2rem;
        font-weight: 800;
        letter-spacing: -0.02em;
        background: linear-gradient(90deg, #60A5FA 0%, #34D399 50%, #A78BFA 100%);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        margin: 0;
        padding-bottom: 4px;
    }
    .hero-subtitle {
        color: #9CA3AF;
        font-size: 1.0rem;
        font-weight: 400;
        margin-top: 4px;
    }

    /* Metric Cards */
    .stat-card {
        background: #111827;
        border: 1px solid #1F2937;
        border-radius: 12px;
        padding: 16px 20px;
        display: flex;
        align-items: center;
        gap: 16px;
        box-shadow: 0 4px 6px -1px rgba(0, 0, 0, 0.2);
        transition: transform 0.2s ease, border-color 0.2s ease;
    }
    .stat-card:hover {
        border-color: #374151;
        transform: translateY(-2px);
    }
    .stat-icon {
        font-size: 1.8rem;
        background: rgba(255, 255, 255, 0.05);
        border-radius: 10px;
        padding: 8px 12px;
    }
    .stat-value {
        font-size: 1.6rem;
        font-weight: 700;
        color: #F9FAFB;
        line-height: 1.1;
    }
    .stat-label {
        font-size: 0.82rem;
        color: #9CA3AF;
        text-transform: uppercase;
        letter-spacing: 0.05em;
        font-weight: 500;
    }

    /* Answer Container */
    .answer-card {
        background: #111827;
        border: 1px solid #10B981;
        border-left: 4px solid #10B981;
        border-radius: 10px;
        padding: 18px 22px;
        margin: 16px 0;
        box-shadow: 0 10px 15px -3px rgba(16, 185, 129, 0.08);
    }
    .answer-header {
        display: flex;
        justify-content: space-between;
        align-items: center;
        margin-bottom: 10px;
        font-size: 0.85rem;
        color: #34D399;
        font-weight: 600;
    }

    /* File Table Card */
    .file-item-card {
        background: #111827;
        border: 1px solid #1F2937;
        border-radius: 8px;
        padding: 10px 14px;
        margin-bottom: 8px;
        display: flex;
        justify-content: space-between;
        align-items: center;
    }

    /* Pill Badges */
    .badge-active {
        display: inline-block;
        background: rgba(16, 185, 129, 0.15);
        color: #34D399;
        border: 1px solid rgba(16, 185, 129, 0.3);
        border-radius: 9999px;
        padding: 2px 10px;
        font-size: 0.78rem;
        font-weight: 600;
    }
    .badge-outdated {
        display: inline-block;
        background: rgba(239, 68, 68, 0.15);
        color: #F87171;
        border: 1px solid rgba(239, 68, 68, 0.3);
        border-radius: 9999px;
        padding: 2px 10px;
        font-size: 0.78rem;
        font-weight: 600;
    }
    .badge-format {
        display: inline-block;
        background: rgba(59, 130, 246, 0.15);
        color: #60A5FA;
        border: 1px solid rgba(59, 130, 246, 0.3);
        border-radius: 6px;
        padding: 2px 8px;
        font-size: 0.75rem;
        font-weight: 600;
        text-transform: uppercase;
    }

    /* Tabs Styling */
    .stTabs [data-baseweb="tab-list"] {
        gap: 8px;
        background-color: transparent;
    }
    .stTabs [data-baseweb="tab"] {
        border-radius: 8px;
        padding: 8px 16px;
        background-color: #111827;
        color: #9CA3AF;
        border: 1px solid #1F2937;
    }
    .stTabs [aria-selected="true"] {
        background-color: #1F2937 !important;
        color: #60A5FA !important;
        border-color: #3B82F6 !important;
        font-weight: 600;
    }

    /* Input & Button Refinements */
    .stTextInput input, .stTextArea textarea, .stSelectbox [data-baseweb="select"] {
        background-color: #111827 !important;
        border-color: #1F2937 !important;
        border-radius: 8px !important;
        color: #F3F4F6 !important;
    }
    .stTextInput input:focus, .stTextArea textarea:focus {
        border-color: #3B82F6 !important;
        box-shadow: 0 0 0 1px #3B82F6 !important;
    }
    </style>
    """,
    unsafe_allow_html=True,
)


# -----------------------------------------------------------------------------
# System State Initialization
# -----------------------------------------------------------------------------
def init_system():
    if "graph_memory" not in st.session_state:
        st.session_state.graph_memory = TemporalKnowledgeGraph()

    if "vector_store" not in st.session_state:
        st.session_state.vector_store = ChromaMemory()

    if "orchestrator" not in st.session_state:
        st.session_state.orchestrator = AgenticOrchestrator(
            graph_memory=st.session_state.graph_memory,
            vector_store=st.session_state.vector_store,
        )

    if "processed_files" not in st.session_state:
        st.session_state.processed_files = []

    # Pre-seed initial default enterprise fact if graph is empty
    if len(st.session_state.graph_memory.get_all_triplets()) == 0:
        seed_default_data()


def seed_default_data():
    orch = st.session_state.orchestrator
    # Pre-seed: (Project Alpha) --[LEAD_BY]--> (Alice) valid from 2024-01-15
    orch.resolve_conflict_and_ingest(
        text="Alice was officially appointed as the engineering project lead for Project Alpha on 2024-01-15. She manages core technical deliverables.",
        doc_timestamp="2024-01-15",
        structured_triplet={
            "subject": "Project Alpha",
            "predicate": "LEAD_BY",
            "object": "Alice",
            "timestamp": "2024-01-15",
        },
        metadata={"source_file": "2024_Founding_Charter.pdf", "section_or_page": "Page 1"},
    )


init_system()

graph: TemporalKnowledgeGraph = st.session_state.graph_memory
vstore: ChromaMemory = st.session_state.vector_store
orchestrator: AgenticOrchestrator = st.session_state.orchestrator

is_ollama_on = orchestrator.check_ollama_health()


# -----------------------------------------------------------------------------
# Helper: Format File Sizes
# -----------------------------------------------------------------------------
def format_file_size(size_bytes: int) -> str:
    if size_bytes < 1024:
        return f"{size_bytes} B"
    elif size_bytes < 1024 * 1024:
        return f"{size_bytes / 1024:.1f} KB"
    else:
        return f"{size_bytes / (1024 * 1024):.2f} MB"


# -----------------------------------------------------------------------------
# Helper: Detect Entity Category for Distinct Node Palettes
# -----------------------------------------------------------------------------
def get_node_visual_style(entity_name: str) -> Dict[str, Any]:
    name_lower = entity_name.lower().strip()

    # Financial / Budget
    if "$" in entity_name or "budget" in name_lower or "revenue" in name_lower:
        return {
            "color": {"background": "#B45309", "border": "#F59E0B", "highlight": {"background": "#D97706", "border": "#FDE68A"}},
            "shape": "diamond",
            "size": 22,
            "category": "Financial / Budget",
        }
    # Tech Stack
    if any(k in name_lower for k in ["python", "rust", "postgresql", "vectordb", "stack", "react", "c++"]):
        return {
            "color": {"background": "#065F46", "border": "#10B981", "highlight": {"background": "#047857", "border": "#A7F3D0"}},
            "shape": "box",
            "size": 20,
            "category": "Tech Stack",
        }
    # Location / Office
    if any(k in name_lower for k in ["hq", "lab", "new york", "seattle", "office", "center"]):
        return {
            "color": {"background": "#9D174D", "border": "#F43F5E", "highlight": {"background": "#BE185D", "border": "#FECDD3"}},
            "shape": "dot",
            "size": 20,
            "category": "Location / Office",
        }
    # Status / Phase
    if any(k in name_lower for k in ["stage", "production", "planning", "testing", "status"]):
        return {
            "color": {"background": "#0E7490", "border": "#06B6D4", "highlight": {"background": "#0891B2", "border": "#CFFAFE"}},
            "shape": "box",
            "size": 19,
            "category": "Status / Lifecycle",
        }
    # People
    if any(k in name_lower for k in ["alice", "bob", "charlie", "david", "lead", "engineer"]):
        return {
            "color": {"background": "#5B21B6", "border": "#8B5CF6", "highlight": {"background": "#6D28D9", "border": "#DDD6FE"}},
            "shape": "dot",
            "size": 22,
            "category": "Person",
        }
    # Central Project Entity (Default)
    return {
        "color": {"background": "#1E40AF", "border": "#3B82F6", "highlight": {"background": "#2563EB", "border": "#BFDBFE"}},
        "shape": "hexagon",
        "size": 26,
        "category": "Project / Core Entity",
    }


# -----------------------------------------------------------------------------
# Clean Pyvis Network Graph Visualizer
# -----------------------------------------------------------------------------
def render_clean_pyvis_graph(
    tkg: TemporalKnowledgeGraph,
    edge_filter: str = "All Facts",
    focus_entity: Optional[str] = None,
) -> str:
    net = Network(
        height="640px",
        width="100%",
        bgcolor="#0E131F",
        font_color="#FFFFFF",
        directed=True,
    )

    net.set_options("""
    {
      "nodes": {
        "borderWidth": 2,
        "borderWidthSelected": 4,
        "shadow": {
          "enabled": true,
          "color": "rgba(0,0,0,0.5)",
          "size": 10,
          "x": 3,
          "y": 3
        },
        "font": {
          "color": "#FFFFFF",
          "face": "Inter, system-ui, sans-serif",
          "size": 13,
          "strokeWidth": 0
        }
      },
      "edges": {
        "smooth": {
          "enabled": true,
          "type": "curvedCW",
          "roundness": 0.28
        },
        "shadow": {
          "enabled": true,
          "color": "rgba(0,0,0,0.4)",
          "size": 6,
          "x": 2,
          "y": 2
        }
      },
      "physics": {
        "forceAtlas2Based": {
          "gravitationalConstant": -70,
          "centralGravity": 0.015,
          "springLength": 160,
          "springConstant": 0.06,
          "damping": 0.35,
          "avoidOverlap": 1.0
        },
        "solver": "forceAtlas2Based",
        "minVelocity": 0.75,
        "stabilization": {
          "enabled": true,
          "iterations": 180,
          "updateInterval": 25
        }
      },
      "interaction": {
        "hover": true,
        "tooltipDelay": 150,
        "zoomView": true,
        "navigationButtons": true,
        "keyboard": false
      }
    }
    """)

    all_triplets = tkg.get_all_triplets()
    
    filtered_triplets = []
    for t in all_triplets:
        u = t["subject"]
        v = t["object"]
        is_active = t["is_active"]

        if focus_entity and focus_entity != "All Entities":
            if u != focus_entity and v != focus_entity:
                continue

        if edge_filter == "Active Facts Only" and not is_active:
            continue
        elif edge_filter == "Superseded Facts Only" and is_active:
            continue

        filtered_triplets.append(t)

    involved_nodes = set()
    for t in filtered_triplets:
        involved_nodes.add(t["subject"])
        involved_nodes.add(t["object"])

    if not involved_nodes:
        for ent in tkg.get_all_entities():
            involved_nodes.add(ent["name"])

    for node_name in involved_nodes:
        style = get_node_visual_style(node_name)
        net.add_node(
            node_name,
            label=node_name,
            title=f"\U0001f4cd Entity: {node_name}\n\U0001f3f7 Role: {style['category']}",
            color=style["color"],
            shape=style["shape"],
            size=style["size"],
        )

    for triplet in filtered_triplets:
        u = triplet["subject"]
        v = triplet["object"]
        pred = triplet["predicate"]
        vf = triplet["valid_from"]
        vt = triplet["valid_to"]
        is_active = triplet["is_active"]

        if is_active:
            edge_label = f" {pred} \n [{vf} → PRESENT] "
            net.add_edge(
                u,
                v,
                label=edge_label,
                color={"color": "#10B981", "highlight": "#34D399", "hover": "#6EE7B7"},
                width=3.2,
                title=f"\u2705 ACTIVE FACT\n\u2192 {u} \u2014[{pred}]\u2192 {v}\n\U0001f4c5 Valid From: {vf}\n\u23f3 Valid To: PRESENT",
                dashes=False,
                arrows={"to": {"enabled": True, "scaleFactor": 0.85}},
                font={
                    "color": "#34D399",
                    "size": 10,
                    "face": "Inter, sans-serif",
                    "background": "#0B1528",
                    "strokeWidth": 0,
                    "align": "middle",
                },
            )
        else:
            edge_label = f" {pred} (OUTDATED) \n [{vf} → {vt}] "
            net.add_edge(
                u,
                v,
                label=edge_label,
                color={"color": "#EF4444", "highlight": "#F87171", "hover": "#FCA5A5"},
                width=2.0,
                title=f"\u274c SUPERSEDED FACT\n\u2192 {u} \u2014[{pred}]\u2192 {v}\n\U0001f4c5 Valid Range: {vf} \u2192 {vt}\n\u26a0 Status: Outdated / Inactive",
                dashes=[5, 5],
                arrows={"to": {"enabled": True, "scaleFactor": 0.75}},
                font={
                    "color": "#F87171",
                    "size": 9,
                    "face": "Inter, sans-serif",
                    "background": "#1F1218",
                    "strokeWidth": 0,
                    "align": "middle",
                },
            )

    with tempfile.NamedTemporaryFile(delete=False, suffix=".html", mode="w", encoding="utf-8") as f:
        net.save_graph(f.name)
        temp_path = f.name

    with open(temp_path, "r", encoding="utf-8") as f:
        html_code = f.read()

    try:
        os.remove(temp_path)
    except Exception:
        pass

    # Inject custom tooltip CSS for clean, readable, dark-themed tooltips
    tooltip_css = """
    <style>
    div.vis-tooltip {
        background: #111827 !important;
        border: 1px solid #374151 !important;
        border-radius: 8px !important;
        color: #F9FAFB !important;
        font-family: 'Inter', system-ui, sans-serif !important;
        font-size: 13px !important;
        padding: 10px 14px !important;
        box-shadow: 0 10px 25px -5px rgba(0,0,0,0.6) !important;
        white-space: pre-line !important;
        line-height: 1.7 !important;
        max-width: 280px !important;
        pointer-events: none !important;
    }
    </style>
    """
    html_code = html_code.replace("</head>", tooltip_css + "</head>", 1)

    return html_code


# -----------------------------------------------------------------------------
# Top Hero Header & Status Banner
# -----------------------------------------------------------------------------
st.markdown(
    """
    <div class="hero-container">
      <div style="display: flex; justify-content: space-between; align-items: center; flex-wrap: wrap; gap: 16px;">
        <div>
          <h1 class="hero-title">Temporal Knowledge Graph Agentic RAG</h1>
          <p class="hero-subtitle">Multi-Format Document Ingestion, Entity Invalidation & Point-in-Time Enterprise Reasoning</p>
        </div>
        <div>
    """,
    unsafe_allow_html=True,
)

if is_ollama_on:
    st.markdown('<span class="badge-active">🟢 Ollama qwen2.5:3b Online</span></div></div></div>', unsafe_allow_html=True)
else:
    st.markdown('<span class="badge-active" style="background: rgba(59, 130, 246, 0.15); color: #60A5FA; border-color: rgba(59, 130, 246, 0.3);">⚡ Local Grounded Fallback Synthesizer Active</span></div></div></div>', unsafe_allow_html=True)


# -----------------------------------------------------------------------------
# Metric Counters Cards Bar
# -----------------------------------------------------------------------------
active_triplets = graph.get_active_triplets()
inactive_triplets = graph.get_inactive_triplets()
all_chunks = vstore.get_all_chunks()
all_entities = graph.get_all_entities()

col_m1, col_m2, col_m3, col_m4 = st.columns(4)

with col_m1:
    st.markdown(
        f"""
        <div class="stat-card">
          <div class="stat-icon">🟢</div>
          <div>
            <div class="stat-value" style="color: #34D399;">{len(active_triplets)}</div>
            <div class="stat-label">Active Facts</div>
          </div>
        </div>
        """,
        unsafe_allow_html=True,
    )

with col_m2:
    st.markdown(
        f"""
        <div class="stat-card">
          <div class="stat-icon">🔴</div>
          <div>
            <div class="stat-value" style="color: #F87171;">{len(inactive_triplets)}</div>
            <div class="stat-label">Superseded Facts</div>
          </div>
        </div>
        """,
        unsafe_allow_html=True,
    )

with col_m3:
    st.markdown(
        f"""
        <div class="stat-card">
          <div class="stat-icon">📦</div>
          <div>
            <div class="stat-value" style="color: #60A5FA;">{len(all_chunks)}</div>
            <div class="stat-label">Vector Chunks</div>
          </div>
        </div>
        """,
        unsafe_allow_html=True,
    )

with col_m4:
    st.markdown(
        f"""
        <div class="stat-card">
          <div class="stat-icon">🏛️</div>
          <div>
            <div class="stat-value" style="color: #A78BFA;">{len(all_entities)}</div>
            <div class="stat-label">Tracked Entities</div>
          </div>
        </div>
        """,
        unsafe_allow_html=True,
    )

st.write("")

# -----------------------------------------------------------------------------
# Sidebar: Lifecycle Presets & Dataset Controls
# -----------------------------------------------------------------------------
with st.sidebar:
    st.markdown("### ⚡ Multi-Year Timeline Presets")
    st.caption("Trigger chronological enterprise lifecycle events to test real-time temporal edge invalidation.")

    col_btn1, col_btn2 = st.columns(2)
    with col_btn1:
        if st.button("👥 2026 Lead", help="Bob replaces Alice as lead of Project Alpha", use_container_width=True):
            res = orchestrator.resolve_conflict_and_ingest(
                text="Effective 2026-02-01, Bob replaced Alice as the project lead for Project Alpha. Bob now oversees all technical roadmaps.",
                doc_timestamp="2026-02-01",
                structured_triplet={
                    "subject": "Project Alpha",
                    "predicate": "LEAD_BY",
                    "object": "Bob",
                    "timestamp": "2026-02-01",
                },
                metadata={"source_file": "2026_Executive_Announcements.docx", "section_or_page": "Section 1"},
            )
            st.toast("Ingested 2026 Leadership Handover (Bob)! Alice superseded.", icon="🔄")
            st.rerun()

    with col_btn2:
        if st.button("💰 2025 Budget", help="Project Alpha budget expands to $2.5M", use_container_width=True):
            res = orchestrator.resolve_conflict_and_ingest(
                text="On 2025-01-10, the executive steering committee approved a budget expansion for Project Alpha to $2.5M.",
                doc_timestamp="2025-01-10",
                structured_triplet={
                    "subject": "Project Alpha",
                    "predicate": "BUDGET",
                    "object": "$2.5M",
                    "timestamp": "2025-01-10",
                },
                metadata={"source_file": "2025_Budget_Forecast.csv", "section_or_page": "Row 1"},
            )
            st.toast("Ingested $2.5M Budget Expansion!", icon="💵")
            st.rerun()

    col_btn3, col_btn4 = st.columns(2)
    with col_btn3:
        if st.button("🛠️ 2025 Tech", help="Tech stack migrated to Rust & VectorDB", use_container_width=True):
            res = orchestrator.resolve_conflict_and_ingest(
                text="On 2025-06-15, Project Alpha migrated its core tech stack to Rust & VectorDB for real-time edge processing.",
                doc_timestamp="2025-06-15",
                structured_triplet={
                    "subject": "Project Alpha",
                    "predicate": "TECH_STACK",
                    "object": "Rust & VectorDB",
                    "timestamp": "2025-06-15",
                },
                metadata={"source_file": "Tech_Architecture_2025.md", "section_or_page": "Architecture Spec"},
            )
            st.toast("Ingested Tech Stack Migration!", icon="🚀")
            st.rerun()

    with col_btn4:
        if st.button("📍 2026 Reloc", help="Office relocated to Seattle Lab", use_container_width=True):
            res = orchestrator.resolve_conflict_and_ingest(
                text="On 2026-05-15, Project Alpha relocated its primary office location to Seattle Lab.",
                doc_timestamp="2026-05-15",
                structured_triplet={
                    "subject": "Project Alpha",
                    "predicate": "OFFICE_LOCATION",
                    "object": "Seattle Lab",
                    "timestamp": "2026-05-15",
                },
                metadata={"source_file": "Facilities_Update_2026.txt", "section_or_page": "Paragraph 1"},
            )
            st.toast("Ingested Office Relocation (Seattle Lab)!", icon="🏢")
            st.rerun()

    if st.button("⚡ Load Full 10-Fact Enterprise Sequence", type="primary", use_container_width=True):
        from benchmark_eval import DATASET_TIMELINE
        for item in DATASET_TIMELINE:
            orchestrator.resolve_conflict_and_ingest(
                text=item["text"],
                doc_timestamp=item["timestamp"],
                structured_triplet={
                    "subject": item["subject"],
                    "predicate": item["predicate"],
                    "object": item["object"],
                    "timestamp": item["timestamp"],
                },
                metadata={"source_file": f"Lifecycle_Step_{item['step']:02d}.txt", "section_or_page": "Primary Fact"},
            )
        st.toast("Ingested all 10 multi-year enterprise lifecycle events!", icon="✨")
        st.rerun()

    st.markdown("---")
    if st.button("🗑️ Reset Knowledge Base", use_container_width=True):
        graph.clear()
        vstore.clear()
        st.session_state.processed_files = []
        seed_default_data()
        st.toast("Knowledge base reset to initial 2024 state.", icon="🧹")
        st.rerun()


# -----------------------------------------------------------------------------
# Main Dashboard Layout: 2 Columns
# -----------------------------------------------------------------------------
col_left, col_right = st.columns([1.10, 1.20], gap="large")

# =============================================================================
# LEFT COLUMN: Temporal Query Engine, Document Upload & Ingestion Panels
# =============================================================================
with col_left:
    tab_query, tab_doc_upload, tab_manual_ingest, tab_memory = st.tabs([
        "🔍 Reasoning Engine",
        "📄 Document Upload",
        "📥 Manual Ingestion",
        "📊 Memory Inspector",
    ])

    # -------------------------------------------------------------------------
    # TAB 1: Temporal Query Engine (Direct Manual Querying)
    # -------------------------------------------------------------------------
    with tab_query:
        st.markdown("#### 💬 Point-in-Time Enterprise Question Answering")
        st.caption("Ask questions about the current state or travel back to any historical date to inspect valid state facts.")

        # Quick Suggestion Chips
        st.markdown("<p style='font-size: 0.82rem; color: #9CA3AF; margin-bottom: 6px;'><b>Quick Test Queries:</b></p>", unsafe_allow_html=True)
        col_q1, col_q2 = st.columns(2)
        selected_preset_q = ""
        with col_q1:
            if st.button("👤 Who leads Project Alpha now?", use_container_width=True):
                selected_preset_q = "Who is currently leading Project Alpha?"
            if st.button("💰 Current project budget?", use_container_width=True):
                selected_preset_q = "What is the current budget allocated to Project Alpha?"
        with col_q2:
            if st.button("⏳ Who led in 2024?", use_container_width=True):
                selected_preset_q = "Who was leading Project Alpha in 2024?"
            if st.button("🛠️ 2024 Tech stack?", use_container_width=True):
                selected_preset_q = "What tech stack was Project Alpha using in 2024?"

        user_query = st.text_input(
            "Enter your query:",
            value=selected_preset_q if selected_preset_q else "Who is currently leading Project Alpha?",
            placeholder="e.g. Who is leading Project Alpha?",
        )

        col_t1, col_t2 = st.columns([1, 1.3])
        with col_t1:
            enable_time_filter = st.checkbox("Historical Date Filter", value=False)
        with col_t2:
            hist_ts = None
            if enable_time_filter:
                hist_ts = st.text_input("Target Date (YYYY-MM-DD):", value="2024-06-01")

        ask_btn = st.button("🚀 Synthesize Grounded Answer", type="primary", use_container_width=True)

        if ask_btn and user_query.strip():
            with st.spinner("Traversing Temporal Subgraph & Pruning Stale Chunks..."):
                response_data = orchestrator.synthesize_answer(
                    query_text=user_query,
                    query_timestamp=hist_ts if enable_time_filter else None,
                )

            # Grounded Answer Presentation
            st.markdown(
                f"""
                <div class="answer-card">
                  <div class="answer-header">
                    <span>⚡ GROUNDED REASONING OUTPUT</span>
                    <span class="badge-active">{response_data['temporal_mode']}</span>
                  </div>
                  <div style="font-size: 1.05rem; line-height: 1.6; color: #F9FAFB;">
                    {response_data['answer']}
                  </div>
                </div>
                """,
                unsafe_allow_html=True,
            )

            # Retrieval Metrics Badges
            c_res1, c_res2, c_res3 = st.columns(3)
            with c_res1:
                st.caption(f"**Verified Facts:** `{len(response_data['relevant_graph_facts'])}`")
            with c_res2:
                st.caption(f"**Active Passages:** `{len(response_data['vector_chunks'])}`")
            with c_res3:
                st.caption(f"**Contradictions Prevented:** `{len(response_data['stale_chunks_suppressed'])}`")

            # Expandable Audit Trace
            with st.expander("🔍 Verified Retrieval Evidence & Source Traceability", expanded=False):
                st.markdown("##### 🟢 Graph Triplets Retrieved")
                if response_data["relevant_graph_facts"]:
                    for f in response_data["relevant_graph_facts"]:
                        st.markdown(f"- `({f['subject']})` ──**[{f['predicate']}]**──► `({f['object']})` *(Valid: {f['valid_from']} to {f['valid_to']})*")
                else:
                    st.write("No direct graph triplets used.")

                st.markdown("##### 📄 Active Vector Passages Injected")
                if response_data["vector_chunks"]:
                    for vc in response_data["vector_chunks"]:
                        meta = vc.get("metadata", {})
                        src_badge = f" `[{meta.get('source_file')}]`" if meta.get("source_file") else ""
                        sec_badge = f" *({meta.get('section_or_page')})*" if meta.get("section_or_page") else ""
                        st.markdown(f"- **[Doc: {vc['doc_id']}{src_badge}{sec_badge} | Date: {vc['timestamp']}]** {vc['text']}")
                else:
                    st.write("No vector passages retrieved.")

                if response_data["stale_chunks_suppressed"]:
                    st.markdown("##### 🚫 Outdated Stale Chunks Pruned (Prevented Contradiction)")
                    for sc in response_data["stale_chunks_suppressed"]:
                        st.markdown(f"- <span style='color: #EF4444; text-decoration: line-through;'>[Doc: {sc['doc_id']} | Date: {sc['timestamp']}] {sc['text']}</span>", unsafe_allow_html=True)

    # -------------------------------------------------------------------------
    # TAB 2: Multi-Format Document Upload & Parsing Module
    # -------------------------------------------------------------------------
    with tab_doc_upload:
        st.markdown("#### 📄 Enterprise Multi-Document Upload & Content Extraction")
        st.caption("Upload multiple PDF, Word (.docx), Plain Text (.txt), Markdown (.md), or CSV (.csv) files. Content is extracted into semantic passages with temporal date tagging.")

        # Drag and Drop File Uploader
        uploaded_files = st.file_uploader(
            "Select or drop files:",
            type=["pdf", "docx", "doc", "txt", "md", "csv"],
            accept_multiple_files=True,
            help="Supported formats: .pdf, .docx, .doc, .txt, .md, .csv",
        )

        col_d1, col_d2 = st.columns([1.2, 1])
        with col_d1:
            doc_pub_date = st.text_input(
                "Default Publication Date (if not detected in text):",
                value=datetime.now().strftime("%Y-%m-%d"),
                placeholder="YYYY-MM-DD",
            )
        with col_d2:
            st.write("")
            st.write("")
            st.caption("ℹ️ Automatic date detection extracts dates from document body.")

        if uploaded_files:
            st.markdown("##### 📂 Selected Document Queue")
            for f in uploaded_files:
                ext = os.path.splitext(f.name)[1].lower()
                st.markdown(
                    f"""
                    <div class="file-item-card">
                      <div>
                        <span class="badge-format">{ext.lstrip('.')}</span>
                        <b style="color: #F3F4F6; margin-left: 8px;">{f.name}</b>
                      </div>
                      <div style="color: #9CA3AF; font-size: 0.82rem;">
                        {format_file_size(f.size)}
                      </div>
                    </div>
                    """,
                    unsafe_allow_html=True,
                )

            col_proc1, col_proc2 = st.columns([1.5, 1])
            with col_proc1:
                process_btn = st.button("🚀 Process & Ingest Documents", type="primary", use_container_width=True)
            with col_proc2:
                if st.button("🧹 Clear Upload Selection", use_container_width=True):
                    st.rerun()

            if process_btn:
                progress_bar = st.progress(0.0)
                status_text = st.empty()

                def update_progress(pct: float, msg: str):
                    progress_bar.progress(pct)
                    status_text.info(f"⏳ {msg}")

                with st.spinner("Extracting content, resolving temporal conflicts, and indexing..."):
                    res = orchestrator.ingest_documents(
                        files=uploaded_files,
                        default_timestamp=doc_pub_date,
                        progress_callback=update_progress,
                    )

                progress_bar.progress(1.0)
                status_text.empty()

                st.success(
                    f"✅ Ingestion Complete! Processed **{res['total_files']}** document(s) into **{res['total_chunks']}** indexed semantic passages. "
                    f"Added **{res['total_facts_added']}** facts to Temporal KG."
                )

                if res.get("total_facts_invalidated", 0) > 0:
                    st.warning(f"⚡ Temporal Conflict Resolution: Automatically invalidated **{res['total_facts_invalidated']}** conflicting historical fact(s)!")

                # Record processed files
                for item in res.get("file_summaries", []):
                    if item["filename"] not in [p["filename"] for p in st.session_state.processed_files]:
                        st.session_state.processed_files.append(item)

                with st.expander("📊 Document Ingestion Summary Breakdown", expanded=True):
                    st.dataframe(res["file_summaries"], use_container_width=True)

                st.rerun()

        elif st.session_state.processed_files:
            st.markdown("##### 📁 Ingested Document History")
            st.dataframe(st.session_state.processed_files, use_container_width=True)

    # -------------------------------------------------------------------------
    # TAB 3: Manual Fact & Passage Ingestion (Direct User Input)
    # -------------------------------------------------------------------------
    with tab_manual_ingest:
        st.markdown("#### 📥 Manual Fact & Document Ingestion")
        st.caption("Directly input structured knowledge triplets or raw text paragraphs.")

        ingest_mode = st.radio(
            "Select Input Type:",
            ["Structured Fact Triplet", "Raw Text Document"],
            horizontal=True,
        )

        if ingest_mode == "Structured Fact Triplet":
            with st.form("structured_ingest_form", clear_on_submit=False):
                col_is, col_ip = st.columns(2)
                with col_is:
                    sub_in = st.text_input("Subject Entity:", value="Project Alpha")
                with col_ip:
                    pred_in = st.text_input("Predicate (Relation):", value="LEAD_BY")

                col_io, col_it = st.columns(2)
                with col_io:
                    obj_in = st.text_input("Object Entity / Value:", value="Charlie")
                with col_it:
                    ts_in = st.text_input("Effective Date (YYYY-MM-DD):", value="2026-09-01")

                doc_summary = st.text_area(
                    "Context Passage (stored in Vector DB):",
                    value=f"On {ts_in}, {sub_in} relation {pred_in} was updated to {obj_in} following steering review.",
                    height=80,
                )

                sub_btn = st.form_submit_button("➕ Ingest & Resolve Conflicts", type="primary", use_container_width=True)

                if sub_btn:
                    if sub_in and pred_in and obj_in:
                        res = orchestrator.resolve_conflict_and_ingest(
                            text=doc_summary,
                            doc_timestamp=ts_in,
                            structured_triplet={
                                "subject": sub_in,
                                "predicate": pred_in,
                                "object": obj_in,
                                "timestamp": ts_in,
                            },
                            metadata={"source_file": "Manual_Fact_Entry", "section_or_page": "Direct Input"},
                        )
                        st.success(f"Fact ingested: `{sub_in} -[{pred_in}]-> {obj_in}`")
                        if res.get("facts_invalidated"):
                            st.warning(f"⚡ Temporal Conflict Resolved: Invalidated {len(res['facts_invalidated'])} conflicting older fact(s)!")
                        st.rerun()
                    else:
                        st.error("Please fill in Subject, Predicate, and Object.")

        else:
            with st.form("unstructured_ingest_form", clear_on_submit=False):
                doc_text = st.text_area(
                    "Raw Enterprise Text Document:",
                    placeholder="e.g. As of 2026-03-01, Project Alpha budget has been expanded to $3.5M by the steering committee.",
                    height=120,
                )
                doc_ts = st.text_input("Publication Date:", value="2026-03-01")

                doc_submit = st.form_submit_button("🤖 Extract Triplets & Ingest", type="primary", use_container_width=True)

                if doc_submit:
                    if doc_text.strip():
                        with st.spinner("Extracting relational facts & updating temporal memory..."):
                            res = orchestrator.resolve_conflict_and_ingest(
                                text=doc_text,
                                doc_timestamp=doc_ts,
                                metadata={"source_file": "Manual_Text_Entry", "section_or_page": "Direct Input"},
                            )
                        st.success(f"Extracted and ingested {len(res['triplets_added'])} fact(s)!")
                        if res.get("facts_invalidated"):
                            st.warning(f"⚡ Invalidated {len(res['facts_invalidated'])} older conflicting fact(s)!")
                        st.rerun()
                    else:
                        st.error("Please provide document text.")

    # -------------------------------------------------------------------------
    # TAB 4: Memory Inspector
    # -------------------------------------------------------------------------
    with tab_memory:
        st.markdown("#### 📊 Internal State Memory Inspector")
        mem_view = st.radio("Memory Partition:", ["Active Facts (Graph)", "Superseded Facts (Graph)", "Vector Store Chunks"], horizontal=True)

        if mem_view == "Active Facts (Graph)":
            if active_triplets:
                st.dataframe(active_triplets, use_container_width=True)
            else:
                st.info("No active facts in memory.")

        elif mem_view == "Superseded Facts (Graph)":
            if inactive_triplets:
                st.dataframe(inactive_triplets, use_container_width=True)
            else:
                st.info("No superseded facts yet. Ingest updates to observe temporal invalidation.")

        else:
            if all_chunks:
                # Format chunk table with clean source metadata
                formatted_chunks = []
                for ch in all_chunks:
                    meta = ch.get("metadata", {})
                    formatted_chunks.append({
                        "doc_id": ch["doc_id"],
                        "source_file": meta.get("source_file", "Direct Input"),
                        "section": meta.get("section_or_page", "N/A"),
                        "timestamp": ch.get("timestamp", ""),
                        "superseded": ch.get("superseded", False),
                        "text": ch["text"][:120] + "..." if len(ch["text"]) > 120 else ch["text"],
                    })
                st.dataframe(formatted_chunks, use_container_width=True)
            else:
                st.info("Vector memory is empty.")


# =============================================================================
# RIGHT COLUMN: Ultra-Clean Pyvis Network Visualizer
# =============================================================================
with col_right:
    st.markdown("#### 🕸️ Live Temporal Knowledge Graph")
    
    # Visual Controls Bar (Filter + Entity Focus)
    col_f1, col_f2 = st.columns([1.2, 1.2])
    with col_f1:
        graph_edge_filter = st.selectbox(
            "Edge Visibility Filter:",
            ["All Facts", "Active Facts Only", "Superseded Facts Only"],
            index=0,
            label_visibility="collapsed",
        )
    with col_f2:
        entity_options = ["All Entities"] + [e["name"] for e in graph.get_all_entities()]
        focus_entity_choice = st.selectbox(
            "Focus Entity:",
            entity_options,
            index=0,
            label_visibility="collapsed",
        )

    # Color Legend Pill Bar
    st.markdown(
        """
        <div style="display: flex; gap: 14px; flex-wrap: wrap; align-items: center; margin: 8px 0 12px 0; font-size: 0.83rem;">
          <div><span style="color: #10B981; font-weight: bold; font-size: 1.1rem;">━━</span> <b style="color: #34D399;">Active Edge:</b> <code>[valid_from → PRESENT]</code></div>
          <div><span style="color: #EF4444; font-weight: bold; font-size: 1.1rem;">┄┄</span> <b style="color: #F87171;">Superseded:</b> <code>(OUTDATED) [vf → vt]</code></div>
          <div><span style="color: #60A5FA;">⬡</span> <b>Project</b></div>
          <div><span style="color: #A78BFA;">●</span> <b>Person</b></div>
          <div><span style="color: #FBBF24;">◆</span> <b>Budget</b></div>
          <div><span style="color: #34D399;">■</span> <b>Tech</b></div>
          <div><span style="color: #F43F5E;">●</span> <b>Location</b></div>
        </div>
        """,
        unsafe_allow_html=True,
    )

    # Render Graph inside styled frame
    graph_html = render_clean_pyvis_graph(
        graph,
        edge_filter=graph_edge_filter,
        focus_entity=focus_entity_choice if focus_entity_choice != "All Entities" else None,
    )
    
    components.html(graph_html, height=650, scrolling=False)
