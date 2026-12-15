"""
TempRAG Master Project Report Generator - Exact 35-Page Replica
Generates:
1. TempRAG_Project_Report.html -> TempRAG_Project_Report.pdf (Exact 35 pages)
"""

import os
import subprocess
from pathlib import Path

BASE_DIR = Path(r"c:\Users\Admin\Desktop\Agentic_RAG_Project")
ASSETS_DIR = BASE_DIR / "report_assets"
CHROME_PATH = r"C:\Program Files\Google\Chrome\Application\chrome.exe"

def build_pdf_from_html():
    html_path = BASE_DIR / "TempRAG_Project_Report.html"
    pdf_path = BASE_DIR / "TempRAG_Project_Report.pdf"
    
    print("Building exact 35-page HTML for PDF generation...")
    logo_url = f"file:///{str(ASSETS_DIR / 'college_logo.png').replace('\\', '/')}"
    fig3_1_url = f"file:///{str(ASSETS_DIR / 'figure_3_1.png').replace('\\', '/')}"
    fig3_2_url = f"file:///{str(ASSETS_DIR / 'figure_3_2.png').replace('\\', '/')}"
    fig5_1_url = f"file:///{str(ASSETS_DIR / 'figure_5_1.png').replace('\\', '/')}"
    fig5_2_url = f"file:///{str(ASSETS_DIR / 'figure_5_2.png').replace('\\', '/')}"
    fig5_3_url = f"file:///{str(ASSETS_DIR / 'figure_5_3.png').replace('\\', '/')}"
    fig5_4_url = f"file:///{str(ASSETS_DIR / 'figure_5_4.png').replace('\\', '/')}"
    fig5_5_url = f"file:///{str(ASSETS_DIR / 'figure_5_5.png').replace('\\', '/')}"

    # Master HTML with strict page sizing
    html_template = """<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<title>TempRAG Project Report</title>
<style>
@page {
    size: 210mm 297mm;
    margin: 0;
}

* {
    box-sizing: border-box;
}

body {
    font-family: 'Times New Roman', 'Libertinus Serif', 'Latin Modern Roman', Georgia, serif;
    font-size: 11pt;
    line-height: 1.45;
    color: #111111;
    margin: 0;
    padding: 0;
    text-align: justify;
    text-justify: inter-word;
    background: #ffffff;
}

.page {
    width: 210mm;
    height: 297mm;
    padding: 22mm 25mm 22mm 25mm;
    page-break-after: always;
    page-break-inside: avoid;
    position: relative;
    overflow: hidden;
    background: white;
}

.page-num {
    position: absolute;
    bottom: 12mm;
    left: 0;
    right: 0;
    text-align: center;
    font-size: 11pt;
    font-family: 'Times New Roman', serif;
}

/* Typography Hierarchy */
.report-title {
    font-size: 18pt;
    font-weight: bold;
    text-align: center;
    line-height: 1.35;
    margin-top: 15mm;
    margin-bottom: 10mm;
    text-transform: none;
}

.degree-title {
    font-size: 12pt;
    font-weight: bold;
    text-align: center;
    letter-spacing: 0.5px;
    margin-bottom: 8mm;
    line-height: 1.4;
}

.author-block {
    text-align: center;
    margin-bottom: 8mm;
    font-size: 11.5pt;
    line-height: 1.4;
}

.author-name {
    font-weight: bold;
}

.author-roll {
    color: #222;
    margin-bottom: 3.5mm;
}

.logo-center {
    text-align: center;
    margin: 4mm 0 8mm 0;
}

.logo-center img {
    width: 58mm;
    height: auto;
}

.college-block {
    text-align: center;
    font-size: 11.5pt;
    line-height: 1.4;
    position: absolute;
    bottom: 16mm;
    left: 25mm;
    right: 25mm;
}

.college-dept {
    font-weight: bold;
    font-size: 12pt;
}

.college-name {
    font-weight: bold;
    font-size: 13pt;
}

/* Section Titles */
.front-heading {
    font-size: 14pt;
    font-weight: bold;
    text-align: center;
    margin-top: 25mm;
    margin-bottom: 12mm;
}

.chapter-header {
    text-align: center;
    margin-top: 15mm;
    margin-bottom: 10mm;
}

.chapter-num {
    font-size: 13pt;
    font-weight: bold;
    letter-spacing: 0.5px;
    text-transform: uppercase;
    margin-bottom: 3mm;
}

.chapter-name {
    font-size: 15pt;
    font-weight: bold;
}

h1.sec-title {
    font-size: 18pt;
    font-weight: bold;
    text-align: left;
    margin-top: 15mm;
    margin-bottom: 8mm;
}

h2.sec-heading {
    font-size: 12pt;
    font-weight: bold;
    text-align: left;
    margin-top: 5mm;
    margin-bottom: 2.5mm;
}

h3.subsec-heading {
    font-size: 11pt;
    font-weight: bold;
    text-align: left;
    margin-top: 4mm;
    margin-bottom: 2mm;
}

p {
    margin-top: 0;
    margin-bottom: 3mm;
    text-indent: 0;
}

p.indent {
    text-indent: 6mm;
}

ul {
    margin-top: 1mm;
    margin-bottom: 2.5mm;
    padding-left: 6mm;
}

li {
    margin-bottom: 1.2mm;
}

/* Booktabs Table Styling */
table.academic-table {
    width: 100%;
    border-collapse: collapse;
    margin: 4mm 0 5mm 0;
    font-size: 9.5pt;
    line-height: 1.35;
}

table.academic-table th {
    border-top: 1.5pt solid #111;
    border-bottom: 0.8pt solid #111;
    padding: 5pt 7pt;
    text-align: left;
    font-weight: bold;
}

table.academic-table td {
    padding: 4.5pt 7pt;
    border-bottom: 0.5pt solid #e5e5e5;
    text-align: left;
}

table.academic-table tr:last-child td {
    border-bottom: 1.5pt solid #111;
}

.table-caption {
    font-size: 10pt;
    text-align: center;
    margin-bottom: 2mm;
    font-weight: normal;
}

.figure-box {
    text-align: center;
    margin: 4mm 0 2mm 0;
}

.figure-box img {
    max-width: 100%;
    height: auto;
    border: 0.5pt solid #d1d5db;
    border-radius: 4px;
}

.figure-caption {
    font-size: 10pt;
    text-align: center;
    margin-top: 2mm;
    margin-bottom: 3mm;
}

/* Code / Algorithm Listing Box */
.algorithm-box {
    background: #fbfbfb;
    border: 1px solid #e0e0e0;
    border-radius: 4px;
    padding: 6pt 8pt;
    font-family: 'JetBrains Mono', Consolas, monospace;
    font-size: 7.8pt;
    line-height: 1.3;
    margin: 3mm 0;
    color: #222;
}

.alg-line {
    display: flex;
}

.alg-num {
    width: 20pt;
    color: #888;
    user-select: none;
    text-align: right;
    padding-right: 6pt;
}

.alg-code {
    flex: 1;
    white-space: pre-wrap;
}

.alg-comment { color: #2e7d32; font-style: italic; }
.alg-kw { color: #0000cd; font-weight: bold; }
.alg-func { color: #7b1fa2; font-weight: bold; }

/* Mathematical Display */
.math-eq {
    display: flex;
    justify-content: space-between;
    align-items: center;
    margin: 3mm 0;
    padding: 0 8mm;
    font-size: 10.5pt;
    font-style: italic;
}

.math-center {
    flex: 1;
    text-align: center;
}

.eq-num {
    font-style: normal;
    text-align: right;
}

/* Table of Contents Styling */
.toc-row {
    display: flex;
    justify-content: space-between;
    align-items: baseline;
    margin-bottom: 1.8mm;
    font-size: 10pt;
}

.toc-title {
    flex: 1;
    position: relative;
    overflow: hidden;
}

.toc-title::after {
    content: " . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . ";
    color: #555;
    white-space: nowrap;
}

.toc-num {
    padding-left: 4mm;
    font-family: 'Times New Roman', serif;
}

.toc-bold {
    font-weight: bold;
}

.toc-indent-1 {
    padding-left: 5mm;
}

.toc-indent-2 {
    padding-left: 10mm;
    font-size: 9.5pt;
}
</style>
</head>
<body>

<!-- PAGE 1: COVER PAGE -->
<div class="page">
  <div class="report-title">
    TempRAG: An Agentic<br>
    Retrieval-Augmented Generation<br>
    Framework with Temporal<br>
    Knowledge Graph Memory<br>
    for Dynamic Enterprise Environments
  </div>

  <div class="degree-title">
    BACHELOR OF ENGINEERING<br>
    IN<br>
    COMPUTER SCIENCE & ENGINEERING
  </div>

  <div class="author-block">
    By<br><br>
    <div class="author-name">Kasireddy Manideep Reddy</div>
    <div class="author-roll">1602-23-733-011</div>
    <div class="author-name">M Rakesh</div>
    <div class="author-roll">1602-23-733-032</div>
    <div class="author-name">T Nirdesh</div>
    <div class="author-roll">1602-23-733-025</div>
  </div>

  <div class="logo-center">
    <img src="__LOGO_URL__" alt="Vasavi College of Engineering Logo">
  </div>

  <div class="college-block">
    <div class="college-dept">Department of Computer Science & Engineering</div>
    <div class="college-name">Vasavi College of Engineering (Autonomous)</div>
    <div>(Affiliated to Osmania University)</div>
    <div>Ibrahimbagh, Hyderabad – 31</div>
    <div style="margin-top: 2.5mm; font-weight: bold;">2026</div>
  </div>
</div>

<!-- PAGE 2: CANDIDATE DECLARATION (Page 1) -->
<div class="page">
  <div style="text-align: center; line-height: 1.3; font-size: 11pt; margin-top: 5mm; margin-bottom: 8mm;">
    <div style="font-weight: bold; font-size: 12pt;">Vasavi College of Engineering (Autonomous)</div>
    <div>(Affiliated to Osmania University)</div>
    <div style="font-weight: bold;">Ibrahimbagh, Hyderabad – 31</div>
    <div style="font-weight: bold; margin-top: 1mm;">Department of Computer Science & Engineering</div>
  </div>

  <div class="logo-center" style="margin: 2mm 0 5mm 0;">
    <img src="__LOGO_URL__" style="width: 44mm;" alt="Logo">
  </div>

  <div class="front-heading" style="margin-top: 4mm; margin-bottom: 8mm;">Candidate Declaration</div>

  <p class="indent">
    I hereby declare that the work presented in this project seminar report, entitled
    <b>TempRAG: An Agentic Retrieval-Augmented Generation Framework with Temporal Knowledge Graph Memory for Dynamic Enterprise Environments</b>, is my own and has not been submitted elsewhere for any other examination or award. This project is submitted in partial fulfillment of the requirements for the Degree of <b>Bachelor of Engineering in Computer Science & Engineering</b>, at <b>Vasavi College of Engineering (Autonomous)</b>, Ibrahimbagh, Hyderabad – 31.
  </p>
  <p class="indent" style="margin-top: 4mm;">
    I acknowledge the guidance of my project guide, <b>Dr. M. Jitender Reddy</b>, and the support of my peers and faculty.
  </p>

  <div style="position: absolute; bottom: 25mm; right: 25mm; text-align: right; line-height: 1.45; font-size: 11pt;">
    <b>Kasireddy Manideep Reddy</b><br>
    1602-23-733-011<br><br>
    <b>M Rakesh</b><br>
    1602-23-733-032<br><br>
    <b>T Nirdesh</b><br>
    1602-23-733-025
  </div>
  <div class="page-num">1</div>
</div>

<!-- PAGE 3: BONAFIDE CERTIFICATE (Page 2) -->
<div class="page">
  <div style="text-align: center; line-height: 1.3; font-size: 11pt; margin-top: 5mm; margin-bottom: 8mm;">
    <div style="font-weight: bold; font-size: 12pt;">Vasavi College of Engineering (Autonomous)</div>
    <div>(Affiliated to Osmania University)</div>
    <div style="font-weight: bold;">Ibrahimbagh, Hyderabad – 31</div>
    <div style="font-weight: bold; margin-top: 1mm;">Department of Computer Science & Engineering</div>
  </div>

  <div class="logo-center" style="margin: 2mm 0 5mm 0;">
    <img src="__LOGO_URL__" style="width: 44mm;" alt="Logo">
  </div>

  <div class="front-heading" style="margin-top: 4mm; margin-bottom: 8mm;">Bonafide Certificate</div>

  <p class="indent">
    This is to certify that the work, which is being presented in the project seminar report, entitled <b>TempRAG: An Agentic Retrieval-Augmented Generation Framework with Temporal Knowledge Graph Memory for Dynamic Enterprise Environments</b>, is a record of authentic work carried out by <b>Kasireddy Manideep Reddy (1602-23-733-011)</b>, <b>M Rakesh (1602-23-733-032)</b>, <b>T Nirdesh (1602-23-733-025)</b>, in partial fulfillment of the requirements for the award of the Degree of <b>Bachelor of Engineering in Computer Science & Engineering</b>, Vasavi College of Engineering (Autonomous), Ibrahimbagh, Hyderabad – 31.
  </p>
  <p class="indent" style="margin-top: 4mm;">
    I further certify that this project is a bonafide record of the student's work, carried out under my guidance, and meets the standards required for this project seminar.
  </p>

  <div style="position: absolute; bottom: 22mm; left: 25mm; right: 25mm;">
    <div style="display: flex; justify-content: space-between; align-items: flex-end;">
      <div style="text-align: left; line-height: 1.35;">
        <b>Dr. M. Jitender Reddy</b><br>
        Asso. Professor<br>
        Dept. of CSE
      </div>
      <div style="text-align: right; line-height: 1.35;">
        <b>Dr. T. Adilakshmi</b><br>
        Professor & Director<br>
        Dept. of CSE
      </div>
    </div>
    <div style="text-align: right; margin-top: 10mm; line-height: 1.35;">
      <b>Dr. Nagaratna P. Hedge</b><br>
      Professor & HoD<br>
      Dept. of CSE
    </div>
  </div>
  <div class="page-num">2</div>
</div>

<!-- PAGE 4: ABSTRACT (Page 3) -->
<div class="page">
  <div class="front-heading" style="margin-top: 20mm; margin-bottom: 10mm;">Abstract</div>

  <p class="indent">
    Modern AI-powered enterprise search systems rely heavily on Retrieval-Augmented Generation (RAG) to ground Large Language Models (LLMs) on corporate documents. However, enterprise knowledge bases are non-static repositories: corporate policies, executive leadership, technological architectures, operational budgets, and contractual agreements continuously evolve over time. When outdated and contemporary documents coexist within standard static vector stores, dense semantic search retrieves contradictory passages simultaneously. This limitation results in an alarming 50.0% Fact Contradiction Error Rate (FCER), introducing severe hallucinations, compliance liabilities, and temporal incoherence into enterprise decision-making. <b>TempRAG</b> addresses this critical gap by providing an autonomous, edge-deployable, requirement-aware Agentic RAG framework powered by <b>Entity-Level Temporal Invalidation</b>, <b>Point-in-Time Subgraph Traversal</b>, and <b>Graph-Synchronized Vector Context Pruning</b>.
  </p>

  <p class="indent">
    The proposed framework accepts a multi-format document archive as input (.pdf, .docx, .txt, .md, .csv) and processes it through eight verification layers: multi-format parsing, temporal date detection via compiled regular expressions, semantic sliding-window chunking with source traceability metadata, structured triplet extraction (Ollama qwen2.5:3b and heuristic fallbacks), in-memory Temporal Knowledge Graph construction (NetworkX MultiDiGraph), single-state functional conflict invalidation, synchronized ChromaDB vector pruning, and deterministic temporal query routing. Each ingested fact is explicitly bounded by validity intervals [valid_from, valid_to, is_active], ensuring complete relational traceability.
  </p>

  <p class="indent">
    When a new single-state relational fact arrives (such as an updated project lead or approved annual budget expansion), the entity-level conflict resolver immediately updates the predecessor active edge to inactive (is_active = False, valid_to = T_new) and synchronizes this state with ChromaDB by flagging the corresponding vector chunk as superseded. For current state queries, the vector retrieval layer deterministically prunes all superseded chunks, guaranteeing that outdated passages never enter the LLM context prompt. For historical point-in-time queries, the system traverses the exact historical subgraph snapshot valid at timestamp T, enabling deterministic temporal time-travel without hallucination.
  </p>

  <p class="indent">
    The system was evaluated on a comprehensive 10-step multi-year enterprise lifecycle scenario spanning 2024 to 2026; TempRAG achieved a <b>0.0% Fact Contradiction Error Rate</b> (a 50.0% absolute reduction compared to standard Vector RAG) and <b>100.0% temporal point-in-time retrieval accuracy</b>, while executing 100% locally on CPU hardware with zero cloud dependencies.
  </p>

  <p style="margin-top: 6mm;">
    <b>Keywords:</b> Pre-Deployment Verification, Temporal Knowledge Graphs, Entity-Level Invalidation, Context Pruning, Point-in-Time Traversal, NetworkX, ChromaDB, Edge AI.
  </p>
  <div class="page-num">3</div>
</div>

<!-- PAGE 5: ACKNOWLEDGEMENTS (Page 4) -->
<div class="page">
  <div class="front-heading" style="margin-top: 25mm; margin-bottom: 12mm;">Acknowledgements</div>

  <p class="indent">
    We take this opportunity with pride and enormous gratitude to express our deeply embedded feeling of gratefulness to our respectable faculty, <b>Dr. T. Jitendra Reddy</b>, Department of Computer Science and Engineering, whose guidance was unforgettable and filled with innovative ideas and whose constructive suggestions made the presentation of this project a grand success.
  </p>

  <p class="indent" style="margin-top: 4mm;">
    We are thankful to <b>Dr. T. Adilakshmi</b>, Director of CSE & <b>Dr. Nagaratna P. Hedge</b>, HOD of CSE, Vasavi College and Engineering, for their constant help and encouragement during our coursework.
  </p>

  <p class="indent" style="margin-top: 4mm;">
    Finally, we express our heartfelt thanks to the management of <b>Vasavi College of Engineering</b> for providing the necessary infrastructure and support to complete this project successfully. We also convey our sincere gratitude to all faculty members, peers, and well-wishers who have directly or indirectly contributed to this work.
  </p>
  <div class="page-num">4</div>
</div>

<!-- PAGE 6: CONTENTS (Part 1) (Page 5) -->
<div class="page">
  <h1 class="sec-title" style="margin-top: 15mm; margin-bottom: 8mm;">Contents</h1>

  <div class="toc-row toc-bold"><span>Candidate Declaration</span><span class="toc-num">1</span></div>
  <div class="toc-row toc-bold"><span>Bonafide Certificate</span><span class="toc-num">2</span></div>
  <div class="toc-row toc-bold"><span>Abstract</span><span class="toc-num">3</span></div>
  <div class="toc-row toc-bold"><span>Acknowledgements</span><span class="toc-num">4</span></div>
  <div class="toc-row toc-bold"><span>List of Figures</span><span class="toc-num">7</span></div>
  <div class="toc-row toc-bold"><span>List of Tables</span><span class="toc-num">8</span></div>

  <div class="toc-row toc-bold" style="margin-top: 3.5mm;"><span>1 &nbsp; Introduction</span><span class="toc-num">9</span></div>
  <div class="toc-row toc-indent-1"><span class="toc-title">1.1 &nbsp; Overview</span><span class="toc-num">9</span></div>
  <div class="toc-row toc-indent-1"><span class="toc-title">1.2 &nbsp; Motivation</span><span class="toc-num">10</span></div>
  <div class="toc-row toc-indent-1"><span class="toc-title">1.3 &nbsp; Problem Statement</span><span class="toc-num">10</span></div>
  <div class="toc-row toc-indent-1"><span class="toc-title">1.4 &nbsp; Objectives</span><span class="toc-num">11</span></div>
  <div class="toc-row toc-indent-1"><span class="toc-title">1.5 &nbsp; Scope</span><span class="toc-num">11</span></div>

  <div class="toc-row toc-bold" style="margin-top: 3.5mm;"><span>2 &nbsp; System Analysis</span><span class="toc-num">13</span></div>
  <div class="toc-row toc-indent-1"><span class="toc-title">2.1 &nbsp; Existing System</span><span class="toc-num">13</span></div>
  <div class="toc-row toc-indent-1"><span class="toc-title">2.2 &nbsp; Limitations of Existing System</span><span class="toc-num">13</span></div>
  <div class="toc-row toc-indent-1"><span class="toc-title">2.3 &nbsp; Proposed System</span><span class="toc-num">14</span></div>
  <div class="toc-row toc-indent-1"><span class="toc-title">2.4 &nbsp; Advantages of Proposed System</span><span class="toc-num">14</span></div>
  <div class="toc-row toc-indent-1"><span class="toc-title">2.5 &nbsp; System Requirements</span><span class="toc-num">15</span></div>
  <div class="toc-row toc-indent-2"><span class="toc-title">2.5.1 &nbsp; Hardware Requirements</span><span class="toc-num">15</span></div>
  <div class="toc-row toc-indent-2"><span class="toc-title">2.5.2 &nbsp; Software Requirements</span><span class="toc-num">15</span></div>

  <div class="toc-row toc-bold" style="margin-top: 3.5mm;"><span>3 &nbsp; System Design</span><span class="toc-num">16</span></div>
  <div class="toc-row toc-indent-1"><span class="toc-title">3.1 &nbsp; System Architecture</span><span class="toc-num">16</span></div>
  <div class="toc-row toc-indent-1"><span class="toc-title">3.2 &nbsp; Detailed Pipeline Architecture</span><span class="toc-num">17</span></div>
  <div class="toc-row toc-indent-1"><span class="toc-title">3.3 &nbsp; Working of the Proposed System</span><span class="toc-num">18</span></div>
  <div class="toc-row toc-indent-1"><span class="toc-title">3.4 &nbsp; Description of Modules</span><span class="toc-num">19</span></div>
  <div class="toc-row toc-indent-2"><span class="toc-title">3.4.1 &nbsp; Document Ingestion Module (document_parser.py)</span><span class="toc-num">19</span></div>
  <div class="toc-row toc-indent-2"><span class="toc-title">3.4.2 &nbsp; Temporal Date Detection Module (document_parser.py)</span><span class="toc-num">19</span></div>
  <div class="toc-row toc-indent-2"><span class="toc-title">3.4.3 &nbsp; Semantic Document Chunker (document_parser.py)</span><span class="toc-num">19</span></div>
  <div class="toc-row toc-indent-2"><span class="toc-title">3.4.4 &nbsp; Temporal Knowledge Graph Memory (graph_memory.py)</span><span class="toc-num">19</span></div>
  <div class="toc-row toc-indent-2"><span class="toc-title">3.4.5 &nbsp; Entity-Level Conflict Resolver (graph_memory.py)</span><span class="toc-num">19</span></div>
  <div class="toc-row toc-indent-2"><span class="toc-title">3.4.6 &nbsp; Historical Point-in-Time Traversal Engine (graph_memory.py)</span><span class="toc-num">20</span></div>
  <div class="toc-row toc-indent-2"><span class="toc-title">3.4.7 &nbsp; ChromaDB Vector Memory (vector_store.py)</span><span class="toc-num">20</span></div>
  <div class="page-num">5</div>
</div>

<!-- PAGE 7: CONTENTS (Part 2) (Page 6) -->
<div class="page">
  <div style="margin-top: 10mm;">
    <div class="toc-row toc-indent-2"><span class="toc-title">3.4.8 &nbsp; Graph-Synchronized Vector Context Pruner (vector_store.py)</span><span class="toc-num">20</span></div>
    <div class="toc-row toc-indent-2"><span class="toc-title">3.4.9 &nbsp; MiniLM Dense Embedding Engine (vector_store.py)</span><span class="toc-num">20</span></div>
    <div class="toc-row toc-indent-2"><span class="toc-title">3.4.10 &nbsp; Agentic Orchestration Engine (agent_orchestrator.py)</span><span class="toc-num">20</span></div>
    <div class="toc-row toc-indent-2"><span class="toc-title">3.4.11 &nbsp; Ollama LLM Reasoning & Fallback Parser (agent_orchestrator.py)</span><span class="toc-num">20</span></div>
    <div class="toc-row toc-indent-2"><span class="toc-title">3.4.12 &nbsp; Temporal Query Router (agent_orchestrator.py)</span><span class="toc-num">21</span></div>
    <div class="toc-row toc-indent-2"><span class="toc-title">3.4.13 &nbsp; Grounded Answer Synthesizer (agent_orchestrator.py)</span><span class="toc-num">21</span></div>
    <div class="toc-row toc-indent-2"><span class="toc-title">3.4.14 &nbsp; Streamlit & Pyvis Visualization Dashboard (app.py)</span><span class="toc-num">21</span></div>
    
    <div class="toc-row toc-indent-1" style="margin-top: 3mm;"><span class="toc-title">3.5 &nbsp; Mathematical Formulation</span><span class="toc-num">21</span></div>
    <div class="toc-row toc-indent-2"><span class="toc-title">3.5.1 &nbsp; Temporal Invalidation Condition</span><span class="toc-num">21</span></div>
    <div class="toc-row toc-indent-2"><span class="toc-title">3.5.2 &nbsp; Point-in-Time Subgraph Snapshot at Timestamp T</span><span class="toc-num">21</span></div>
    <div class="toc-row toc-indent-2"><span class="toc-title">3.5.3 &nbsp; Fact Contradiction Error Rate (FCER)</span><span class="toc-num">22</span></div>
    
    <div class="toc-row toc-indent-1" style="margin-top: 3mm;"><span class="toc-title">3.6 &nbsp; Algorithm</span><span class="toc-num">22</span></div>

    <div class="toc-row toc-bold" style="margin-top: 3.5mm;"><span>4 &nbsp; Implementation</span><span class="toc-num">25</span></div>
    <div class="toc-row toc-indent-1"><span class="toc-title">4.1 &nbsp; Implementation Overview</span><span class="toc-num">25</span></div>
    <div class="toc-row toc-indent-1"><span class="toc-title">4.2 &nbsp; Key Implementation Details</span><span class="toc-num">25</span></div>
    <div class="toc-row toc-indent-2"><span class="toc-title">4.2.1 &nbsp; Multi-Format Document Parsing Pipeline</span><span class="toc-num">25</span></div>
    <div class="toc-row toc-indent-2"><span class="toc-title">4.2.2 &nbsp; Temporal MultiDiGraph in NetworkX</span><span class="toc-num">26</span></div>
    <div class="toc-row toc-indent-2"><span class="toc-title">4.2.3 &nbsp; ChromaDB Vector Synchronization and Invalidation</span><span class="toc-num">26</span></div>
    <div class="toc-row toc-indent-2"><span class="toc-title">4.2.4 &nbsp; Agentic Triplet Extraction with Fallback Heuristics</span><span class="toc-num">26</span></div>
    <div class="toc-row toc-indent-2"><span class="toc-title">4.2.5 &nbsp; Interactive Pyvis Web Dashboard in Streamlit</span><span class="toc-num">27</span></div>

    <div class="toc-row toc-bold" style="margin-top: 3.5mm;"><span>5 &nbsp; Results</span><span class="toc-num">28</span></div>
    <div class="toc-row toc-indent-1"><span class="toc-title">5.1 &nbsp; System Screenshots</span><span class="toc-num">28</span></div>
    <div class="toc-row toc-indent-1"><span class="toc-title">5.2 &nbsp; Evaluation Results</span><span class="toc-num">30</span></div>

    <div class="toc-row toc-bold" style="margin-top: 3.5mm;"><span>6 &nbsp; Conclusion and Future Work</span><span class="toc-num">31</span></div>
    <div class="toc-row toc-indent-1"><span class="toc-title">6.1 &nbsp; Conclusion</span><span class="toc-num">31</span></div>
    <div class="toc-row toc-indent-1"><span class="toc-title">6.2 &nbsp; Future Work</span><span class="toc-num">31</span></div>

    <div class="toc-row toc-bold" style="margin-top: 3.5mm;"><span>References</span><span class="toc-num">33</span></div>
  </div>
  <div class="page-num">6</div>
</div>

<!-- PAGE 8: LIST OF FIGURES (Page 7) -->
<div class="page">
  <h1 class="sec-title" style="margin-top: 15mm; margin-bottom: 10mm;">List of Figures</h1>

  <div class="toc-row"><span class="toc-title">3.1 &nbsp; High-Level System Architecture of TempRAG</span><span class="toc-num">16</span></div>
  <div class="toc-row"><span class="toc-title">3.2 &nbsp; Detailed Eight-Layer Temporal Invalidation Pipeline of TempRAG</span><span class="toc-num">17</span></div>
  <div class="toc-row" style="margin-top: 3.5mm;"><span class="toc-title">5.1 &nbsp; TempRAG Dashboard – Multi-Format Document Ingestion Form</span><span class="toc-num">28</span></div>
  <div class="toc-row"><span class="toc-title">5.2 &nbsp; Real-Time Pipeline Progress View (Batch Ingestion & Invalidation Stage)</span><span class="toc-num">28</span></div>
  <div class="toc-row"><span class="toc-title">5.3 &nbsp; Verification & QA View – Contradiction-Free Grounded Response</span><span class="toc-num">29</span></div>
  <div class="toc-row"><span class="toc-title">5.4 &nbsp; Temporal Knowledge Graph View – Interactive Pyvis Network</span><span class="toc-num">29</span></div>
  <div class="toc-row"><span class="toc-title">5.5 &nbsp; Memory Audit View – Synchronized Vector Store & Historical Traversal</span><span class="toc-num">29</span></div>
  <div class="page-num">7</div>
</div>

<!-- PAGE 9: LIST OF TABLES (Page 8) -->
<div class="page">
  <h1 class="sec-title" style="margin-top: 15mm; margin-bottom: 10mm;">List of Tables</h1>

  <div class="toc-row"><span class="toc-title">2.1 &nbsp; Hardware Requirements</span><span class="toc-num">15</span></div>
  <div class="toc-row"><span class="toc-title">2.2 &nbsp; Software Requirements</span><span class="toc-num">15</span></div>
  <div class="toc-row" style="margin-top: 3.5mm;"><span class="toc-title">5.1 &nbsp; TempRAG Evaluation Results on Multi-Year Enterprise Lifecycle</span><span class="toc-num">30</span></div>
  <div class="page-num">8</div>
</div>

<!-- PAGE 10: CHAPTER 1 - INTRODUCTION (Page 9) -->
<div class="page">
  <div class="chapter-header">
    <div class="chapter-num">CHAPTER 1</div>
    <div class="chapter-name">Introduction</div>
  </div>

  <h2 class="sec-heading">1.1 &nbsp; Overview</h2>
  <p class="indent">
    Retrieval-Augmented Generation (RAG) has rapidly become the cornerstone architecture for grounding Large Language Models (LLMs) on private enterprise data. By indexing corporate document repositories into dense vector databases such as ChromaDB or Pinecone, RAG frameworks retrieve semantically relevant context passages to constrain LLM generation, thereby substantially reducing ungrounded hallucinations. However, enterprise knowledge bases are not static repositories; they represent rapidly evolving environments where business strategies, organizational structures, technology stacks, operational budgets, and contractual policies change continuously across fiscal years.
  </p>

  <p class="indent">
    <b>TempRAG</b> (Temporal Knowledge Graph Agentic RAG) is a specialized framework designed to autonomously manage, invalidate, and reason over continuously evolving enterprise knowledge bases. The system ingests multi-format enterprise documents—including PDF reports, Microsoft Word charters, Markdown technical specifications, plain text logs, and tabular CSV datasets—runs them through a structured eight-layer temporal verification pipeline, and produces an explainable, zero-contradiction response across both current and historical points in time.
  </p>

  <p class="indent">
    The pipeline integrates deterministic, fine-grained relational graph structures—implemented via NetworkX Directed MultiGraphs (MultiDiGraph) operating in-memory—with embedded dense vector memory (ChromaDB) and an agentic orchestrator powered by local small language models (Ollama qwen2.5:3b) supported by robust heuristic fallback parsers. This hybrid design ensures that when contemporary corporate updates contradict superseded historical records, the conflicting predecessor edges are mathematically expired in RAM and pruned from vector search spaces, ensuring that enterprise decision-making remains grounded in objective, temporally valid truth rather than stale data contamination.
  </p>
  <div class="page-num">9</div>
</div>

<!-- PAGE 11: CHAPTER 1 - INTRODUCTION (Cont.) (Page 10) -->
<div class="page">
  <h2 class="sec-heading">1.2 &nbsp; Motivation</h2>
  <p class="indent">
    The widespread deployment of standard vector-only RAG systems in dynamic corporate settings introduces an alarming operational vulnerability. Knowledge workers and executives who rely on standard RAG pipelines without explicit temporal invalidation risk executing high-stakes decisions based on:
  </p>

  <ul>
    <li>Contradictory leadership facts where both a retired executive and an active project lead are returned simultaneously.</li>
    <li>Outdated operational budgets that fail to reflect approved multi-million-dollar board expansions.</li>
    <li>Deprecated technology stacks that misguide engineering teams into building on decommissioned databases or frameworks.</li>
    <li>Expired contractual clauses or regulatory compliance policies that introduce severe legal exposure.</li>
    <li>Irrecoverable historical states where past audits cannot deterministically reconstruct what was true at a specific calendar date.</li>
  </ul>

  <p class="indent">
    Existing open-source tools such as LangChain or standard ChromaDB treat document chunks as static, permanent embeddings. They provide no native mechanism to invalidate specific relational assertions without deleting entire underlying documents. TempRAG bridges this critical gap by orchestrating entity-level temporal invalidation with synchronized vector context pruning in a lightweight, 100% local CPU-deployable architecture.
  </p>

  <h2 class="sec-heading">1.3 &nbsp; Problem Statement</h2>
  <p class="indent">
    Dynamic enterprise knowledge cannot be treated as static text passages without incurring catastrophic semantic clashes. Current RAG methodologies suffer from the following fundamental limitations:
  </p>

  <ol style="padding-left: 6mm; margin-top: 1mm; margin-bottom: 2.5mm;">
    <li><b>Siloed Vector Search:</b> Dense vector similarity matches queries against all indexed passages purely based on semantic proximity, completely oblivious to chronology, resulting in a 50.0% Fact Contradiction Error Rate.</li>
    <li><b>Absence of Entity-Level Invalidation:</b> Updating a single organizational fact (e.g., project leadership) traditionally requires re-indexing or deleting the entire historical document, destroying valuable corporate audit trails.</li>
    <li><b>Inability to Perform Point-in-Time Auditing:</b> Standard systems cannot deterministically reconstruct the knowledge state at a historical timestamp T, making regulatory compliance reviews unreliable.</li>
  </ol>

  <p class="indent">
    The problem addressed in this project is to develop an autonomous agentic framework that seamlessly combines temporal knowledge graphs with dense vector retrieval to eliminate stale fact contamination, guarantee zero-contradiction generation, and support deterministic historical point-in-time traversal.
  </p>
  <div class="page-num">10</div>
</div>

<!-- PAGE 12: CHAPTER 1 - INTRODUCTION (Cont.) (Page 11) -->
<div class="page">
  <h2 class="sec-heading">1.4 &nbsp; Objectives</h2>
  <p class="indent">
    The primary objectives of the TempRAG project are:
  </p>

  <ol style="padding-left: 6mm; margin-top: 1mm; margin-bottom: 2.5mm;">
    <li>To design and implement a multi-format document parsing engine supporting PDF, DOCX, TXT, MD, and CSV files with automatic temporal date detection.</li>
    <li>To construct an in-memory Temporal Knowledge Graph (T-KG) using NetworkX MultiDiGraph that explicitly tracks validity intervals [valid_from, valid_to, is_active].</li>
    <li>To develop a functional conflict resolver that detects single-state relational collisions (such as LEAD_BY or BUDGET) and automatically invalidates predecessor edges upon arrival of newer facts.</li>
    <li>To engineer a synchronized vector context pruning mechanism in ChromaDB that marks superseded chunks with is_superseded = True to block them from active retrieval.</li>
    <li>To integrate an agentic orchestration layer combining Ollama (qwen2.5:3b) with rule-based heuristic fallback parsers for resilient local execution.</li>
    <li>To implement a dual-mode temporal query engine capable of deterministic routing between PRESENT active facts and HISTORICAL point-in-time snapshots at timestamp T.</li>
    <li>To eliminate temporal hallucinations, achieving a 0.0% Fact Contradiction Error Rate (FCER) on sequential enterprise timelines.</li>
    <li>To create an interactive Streamlit web dashboard with real-time Pyvis physics-based network visualization, distinguishing active facts (green) from superseded audit trails (red dashed).</li>
    <li>To ensure 100% local edge deployability on commodity CPU hardware without cloud API dependencies or expensive GPU requirements.</li>
  </ol>

  <h2 class="sec-heading">1.5 &nbsp; Scope</h2>
  <p class="indent">
    TempRAG is scoped to ingest, organize, and query unstructured and semi-structured enterprise documentation across modern and legacy document formats. The framework focuses on enterprise domains characterized by frequent operational updates, including corporate governance, software architecture specifications, project lifecycle management, and financial budget tracking. The scope includes:
  </p>

  <ul>
    <li>Automated ingestion and extraction of text, headings, and tables from PDF, DOCX, Markdown, plain text, and CSV files.</li>
    <li>Heuristic and regex-based date parsing converting diverse calendar formats into standardized ISO-8601 timestamps (YYYY-MM-DD).</li>
    <li>Entity-level relationship modeling across core enterprise predicates (LEAD_BY, BUDGET, TECH_STACK, STATUS, OFFICE_LOCATION).</li>
  </ul>
  <div class="page-num">11</div>
</div>

<!-- PAGE 13: CHAPTER 1 - INTRODUCTION (Cont.) (Page 12) -->
<div class="page">
  <div style="margin-top: 5mm;">
    <ul>
      <li>Fine-grained edge invalidation and temporal lifecycle management in RAM graph memory.</li>
      <li>Metadata-driven context pruning in ChromaDB embedded vector memory.</li>
      <li>Dense semantic embeddings using sentence-transformers (all-MiniLM-L6-v2) running entirely on CPU.</li>
      <li>Interactive graph visualization with dynamic edge filtering (All Edges, Active Only, Superseded Only, Entity Focus).</li>
      <li>Automated quantitative benchmark evaluation comparing standard RAG against the proposed temporal memory architecture.</li>
    </ul>

    <p class="indent" style="margin-top: 5mm;">
      <b>Out of scope:</b> Optical Character Recognition (OCR) for degraded physical scans, real-time audio/voice ingestion streams, and distributed multi-node graph cluster orchestration across external data centers.
    </p>
  </div>
  <div class="page-num">12</div>
</div>

<!-- PAGE 14: CHAPTER 2 - SYSTEM ANALYSIS (Page 13) -->
<div class="page">
  <div class="chapter-header">
    <div class="chapter-num">CHAPTER 2</div>
    <div class="chapter-name">System Analysis</div>
  </div>

  <h2 class="sec-heading">2.1 &nbsp; Existing System</h2>
  <p class="indent">
    Current approaches to enterprise document search and RAG systems rely primarily on static vector databases and unversioned semantic indices:
  </p>

  <ul>
    <li><b>Standard Vector RAG (LangChain, LlamaIndex, Pinecone, Weaviate):</b> Documents are partitioned into fixed-size chunks, embedded as dense vectors, and retrieved via cosine similarity. They operate without relational schemas or temporal metadata.</li>
    <li><b>GraphRAG (Microsoft GraphRAG, Neo4j Vector):</b> Constructs knowledge graphs and entity communities to capture hierarchical relationships, but represents edges statically without temporal validity intervals or automatic functional invalidation.</li>
    <li><b>Keyword & Lexical Search (Elasticsearch, BM25):</b> Matches surface-level keywords without understanding semantic context, temporal precedence, or entity state changes.</li>
    <li><b>Cloud LLMs with Context Stuffing (ChatGPT, Claude):</b> Relies on uploading multiple document files directly into the prompt context window, passing the burden of resolving temporal contradictions entirely to the stochastic attention mechanism of the model.</li>
  </ul>

  <h2 class="sec-heading">2.2 &nbsp; Limitations of Existing System</h2>
  <ol style="padding-left: 6mm; margin-top: 1mm; margin-bottom: 2.5mm;">
    <li><b>Stale Data Contamination:</b> When a new document arrives, older conflicting passages remain in the vector index. Both chunks are retrieved, causing the LLM to hallucinate or generate contradictory answers in 50% of multi-year queries.</li>
    <li><b>Absence of Fine-Grained Invalidation:</b> Existing systems cannot expire a single predicate (e.g., leadership transition) without purging or re-indexing the entire document, destroying historical provenance.</li>
    <li><b>No Historical Point-in-Time Traversal:</b> Standard RAG cannot answer what the valid state was at a past date T; it either retrieves the latest facts or mixes past and present arbitrarily.</li>
  </ol>
  <div class="page-num">13</div>
</div>

<!-- PAGE 15: CHAPTER 2 - SYSTEM ANALYSIS (Cont.) (Page 14) -->
<div class="page">
  <ol start="4" style="padding-left: 6mm; margin-top: 5mm; margin-bottom: 2.5mm;">
    <li><b>Context Window Token Waste:</b> Stuffing multiple superseded versions of documents into the prompt consumes thousands of unnecessary tokens, driving up latency and operational costs.</li>
    <li><b>Cloud Privacy & Hardware Barriers:</b> Most advanced GraphRAG solutions require commercial cloud APIs (OpenAI) and dedicated GPU infrastructure, making them unsuitable for privacy-restricted, air-gapped enterprise environments.</li>
  </ol>

  <h2 class="sec-heading">2.3 &nbsp; Proposed System</h2>
  <p class="indent">
    TempRAG proposes a <b>Requirement-Aware, Evidence-Driven, Temporal Knowledge Graph RAG Framework</b> governed by the following core design principles:
  </p>

  <ul>
    <li><b>Dual-Memory Synchronization:</b> Relational knowledge is modeled as a temporal graph in RAM (NetworkX MultiDiGraph), while passage semantics are stored in an embedded vector database (ChromaDB) linked via unique chunk identifiers.</li>
    <li><b>Entity-Level Temporal Invalidation:</b> Facts are represented as time-bounded edges: (u, v, predicate, valid_from, valid_to, is_active). Conflicting single-state updates automatically expire predecessor edges in memory.</li>
    <li><b>Synchronized Vector Context Pruning:</b> When an edge is invalidated in the graph, its corresponding vector passage is flagged as superseded and excluded from active retrieval spaces.</li>
    <li><b>Deterministic Temporal Query Routing:</b> Current queries filter exclusively for active facts; historical queries reconstruct the exact point-in-time subgraph snapshot at timestamp T.</li>
  </ul>

  <h2 class="sec-heading">2.4 &nbsp; Advantages of Proposed System</h2>
  <ol style="padding-left: 6mm; margin-top: 1mm; margin-bottom: 2.5mm;">
    <li><b>Zero Fact Contradictions (0.0% FCER):</b> Complete elimination of stale chunk contamination during current state question answering.</li>
    <li><b>Deterministic Historical Time-Travel:</b> Audits can query any past date T and retrieve the exact corporate reality valid at that time.</li>
    <li><b>100% Local & Edge Deployable:</b> Runs entirely on CPU hardware with zero external API keys, cloud subscriptions, or GPU dependencies.</li>
    <li><b>Full Visual Audit Trail:</b> Interactive Pyvis graph visually distinguishes active facts (solid green) from superseded history (dashed red).</li>
  </ol>
  <div class="page-num">14</div>
</div>

<!-- PAGE 16: CHAPTER 2 - SYSTEM ANALYSIS (Cont.) (Page 15) -->
<div class="page">
  <ol start="5" style="padding-left: 6mm; margin-top: 5mm; margin-bottom: 2.5mm;">
    <li><b>Multi-Format Ingestion:</b> Native parsing of PDF, Word (DOCX), Markdown, plain text, and tabular CSV files in memory.</li>
    <li><b>Token Efficiency:</b> Pruned context reduces prompt token inflation by up to 90% for factual entity queries.</li>
    <li><b>Resilient Fallback Architecture:</b> Seamlessly transitions to deterministic heuristic extraction if local Ollama services are offline.</li>
  </ol>

  <h2 class="sec-heading">2.5 &nbsp; System Requirements</h2>

  <h3 class="subsec-heading">2.5.1 &nbsp; Hardware Requirements</h3>
  <div class="table-caption">Table 2.1: Hardware Requirements</div>
  <table class="academic-table">
    <thead>
      <tr>
        <th style="width: 25%;">Component</th>
        <th style="width: 35%;">Minimum</th>
        <th style="width: 40%;">Recommended</th>
      </tr>
    </thead>
    <tbody>
      <tr>
        <td>Processor</td>
        <td>2.0 GHz dual-core (Intel/AMD)</td>
        <td>3.0 GHz quad-core or higher (Intel i5/i7/Apple Silicon)</td>
      </tr>
      <tr>
        <td>RAM</td>
        <td>8 GB</td>
        <td>16 GB or higher</td>
      </tr>
      <tr>
        <td>Disk Space</td>
        <td>5 GB free space</td>
        <td>20 GB SSD (for vector embeddings & model caches)</td>
      </tr>
      <tr>
        <td>GPU</td>
        <td>Not Required (100% CPU Execution)</td>
        <td>Optional CUDA GPU (accelerates Ollama if present)</td>
      </tr>
      <tr>
        <td>Network</td>
        <td>Not Required (Fully Offline / Air-Gapped)</td>
        <td>Localhost network loopback for Streamlit & Ollama</td>
      </tr>
      <tr>
        <td>Display</td>
        <td>1280 &times; 720 resolution</td>
        <td>1920 &times; 1080 Full HD (for Pyvis interactive graph)</td>
      </tr>
    </tbody>
  </table>

  <h3 class="subsec-heading" style="margin-top: 4mm;">2.5.2 &nbsp; Software Requirements</h3>
  <div class="table-caption">Table 2.2: Software Requirements</div>
  <table class="academic-table">
    <thead>
      <tr>
        <th style="width: 30%;">Component</th>
        <th style="width: 70%;">Specification</th>
      </tr>
    </thead>
    <tbody>
      <tr>
        <td>Operating System</td>
        <td>Windows 10/11, macOS 12+, Ubuntu 22.04+ LTS</td>
      </tr>
      <tr>
        <td>Programming Language</td>
        <td>Python 3.11, 3.12, or 3.14</td>
      </tr>
      <tr>
        <td>Graph Engine</td>
        <td>NetworkX 3.6+ (In-Memory MultiDiGraph)</td>
      </tr>
      <tr>
        <td>Vector Store</td>
        <td>ChromaDB 1.5+ (Embedded SQLite Vector Engine)</td>
      </tr>
      <tr>
        <td>Embedding Model</td>
        <td>SentenceTransformers 6.0+ (all-MiniLM-L6-v2, 384-dim)</td>
      </tr>
      <tr>
        <td>LLM Inference Engine</td>
        <td>Ollama (qwen2.5:3b) + Deterministic Heuristic Fallback</td>
      </tr>
      <tr>
        <td>Document Parsers</td>
        <td>pypdf 6.19+, python-docx 1.2+, csv (standard library)</td>
      </tr>
      <tr>
        <td>Frontend Dashboard</td>
        <td>Streamlit 1.63+ (Python Web Framework)</td>
      </tr>
      <tr>
        <td>Graph Visualization</td>
        <td>Pyvis 0.3.2 (vis.js HTML5 Physics Engine)</td>
      </tr>
      <tr>
        <td>Version Control</td>
        <td>Git & GitHub</td>
      </tr>
      <tr>
        <td>Development Environment</td>
        <td>Visual Studio Code / PyCharm / Antigravity IDE</td>
      </tr>
    </tbody>
  </table>
  <div class="page-num">15</div>
</div>

<!-- PAGE 17: CHAPTER 3 - SYSTEM DESIGN (Page 16) -->
<div class="page">
  <div class="chapter-header">
    <div class="chapter-num">CHAPTER 3</div>
    <div class="chapter-name">System Design</div>
  </div>

  <h2 class="sec-heading">3.1 &nbsp; System Architecture</h2>
  <p class="indent">
    TempRAG follows a modular, layered architecture consisting of three primary subsystems: the <b>Multi-Format Ingestion & Parsing Subsystem</b>, the <b>Dual Synchronized Memory Core (T-KG + ChromaDB)</b>, and the <b>Temporal Query & Grounded Synthesis Engine</b>. Figure 3.1 presents the high-level system architecture.
  </p>

  <div class="figure-box">
    <img src="__FIG3_1_URL__" style="max-height: 88mm;" alt="Figure 3.1: High-Level System Architecture of TempRAG">
  </div>
  <div class="figure-caption">Figure 3.1: High-Level System Architecture of TempRAG</div>

  <p class="indent">
    The architecture operates as follows:
  </p>
  <ul>
    <li><b>Input Layer:</b> Receives diverse enterprise documents (.pdf, .docx, .txt, .md, .csv) via drag-and-drop or batch directory loading.</li>
    <li><b>Parsing & Chunking:</b> Extracts text passages, detects temporal dates (ISO and textual), and attaches source file traceability metadata.</li>
    <li><b>Dual Memory Core:</b> Simultaneously synchronizes relational triplets in a NetworkX graph with dense vector chunks in ChromaDB, executing entity-level functional conflict invalidation in real time.</li>
  </ul>
  <div class="page-num">16</div>
</div>

<!-- PAGE 18: CHAPTER 3 - SYSTEM DESIGN (Cont.) (Page 17) -->
<div class="page">
  <h2 class="sec-heading" style="margin-top: 5mm;">3.2 &nbsp; Detailed Pipeline Architecture</h2>
  <p class="indent">
    Figure 3.2 illustrates the detailed eight-layer temporal invalidation pipeline. Each layer is implemented as an independent Python module, enabling modular testing, tool replacement, or pipeline extension without modifying the orchestrator core.
  </p>

  <div class="figure-box">
    <img src="__FIG3_2_URL__" style="max-height: 90mm;" alt="Figure 3.2: Detailed Eight-Layer Verification Pipeline of TempRAG">
  </div>
  <div class="figure-caption">Figure 3.2: Detailed Eight-Layer Temporal Invalidation Pipeline of TempRAG</div>

  <p class="indent">
    The eight pipeline layers execute in a synchronized sequence:
  </p>
  <ol style="padding-left: 6mm; margin-top: 1mm; margin-bottom: 2mm;">
    <li><b>Document Ingestion:</b> Multi-format file decoding and structured section partitioning.</li>
    <li><b>Temporal Date Detection:</b> Regex extraction of calendar dates and ISO timestamps.</li>
    <li><b>Triplet Extraction:</b> LLM or heuristic identification of subject-predicate-object triples.</li>
    <li><b>T-KG Graph Ingestion:</b> Relational edge insertion with validity intervals.</li>
    <li><b>Conflict Invalidation:</b> Single-state collision detection and active edge expiration.</li>
    <li><b>Vector Context Pruning:</b> Synchronization of invalidation state with ChromaDB chunks.</li>
    <li><b>Temporal Query Engine:</b> Intent-aware routing (Current vs. Historical at timestamp T).</li>
    <li><b>Grounded Synthesis & Viz:</b> Contradiction-free answer synthesis and Pyvis graph rendering.</li>
  </ol>
  <div class="page-num">17</div>
</div>

<!-- PAGE 19: CHAPTER 3 - SYSTEM DESIGN (Cont.) (Page 18) -->
<div class="page">
  <h2 class="sec-heading" style="margin-top: 5mm;">3.3 &nbsp; Working of the Proposed System</h2>
  <p class="indent">
    The TempRAG pipeline processes submitted enterprise documents through the following sequential stages:
  </p>

  <ol style="padding-left: 6mm; margin-top: 1mm; margin-bottom: 2.5mm;">
    <li><b>Document Ingestion:</b> The user uploads enterprise documents (.pdf, .docx, .txt, .md, .csv) via the Streamlit web dashboard. In-memory buffers or file streams are loaded without requiring temporary disk writes.</li>
    <li><b>Format-Specific Parsing:</b> The DocumentParser routes the buffer to the corresponding parser (pypdf for PDF page streams, python-docx for headings and tables, csv.reader for tabular records, and encoding-aware decoders for text and markdown).</li>
    <li><b>Temporal Date Extraction:</b> Text passages are analyzed using compiled regular expressions to identify explicit ISO dates (YYYY-MM-DD), month-day-year textual patterns, or annual numbers, standardizing all facts to a validated calendar date.</li>
    <li><b>Semantic Chunking:</b> DocumentChunker splits long sections into sliding windows (max 500 characters, 60-character overlap) while embedding comprehensive metadata: chunk_id, source_file, section, and detected timestamp.</li>
    <li><b>Triplet Extraction:</b> AgenticOrchestrator submits each chunk to Ollama (qwen2.5:3b) with a structured JSON schema prompt to extract relational triplets: (subject, predicate, object). If Ollama is offline, the rule-based heuristic extractor automatically activates.</li>
    <li><b>Temporal Graph Ingestion:</b> Each triplet is ingested into TemporalKnowledgeGraph as an edge with properties: valid_from = doc_timestamp, valid_to = "PRESENT", and is_active = True.</li>
    <li><b>Functional Conflict Detection:</b> For single-state predicates (e.g., LEAD_BY, BUDGET, TECH_STACK, OFFICE_LOCATION, STATUS), the graph searches for existing active edges with identical subjects and predicates.</li>
    <li><b>Edge Invalidation:</b> When an existing active predecessor is found, the system invalidates it by updating is_active = False and capping valid_to with the incoming fact's timestamp.</li>
    <li><b>Vector Store Synchronization:</b> The orchestrator notifies ChromaMemory of the invalidated fact. The corresponding vector chunk is flagged with is_superseded = True.</li>
    <li><b>Dense Vector Indexing:</b> The new passage is encoded into a 384-dimensional embedding via all-MiniLM-L6-v2 and stored in ChromaDB with is_superseded = False.</li>
  </ol>
  <div class="page-num">18</div>
</div>

<!-- PAGE 20: CHAPTER 3 - SYSTEM DESIGN (Cont.) (Page 19) -->
<div class="page">
  <ol start="11" style="padding-left: 6mm; margin-top: 5mm; margin-bottom: 2.5mm;">
    <li><b>Temporal Query Intent Detection:</b> When a query arrives, the Temporal Query Router determines whether the user is seeking the CURRENT state or a HISTORICAL point in time.</li>
    <li><b>Synchronized Context Pruning:</b> For CURRENT queries, ChromaDB retrieves passages while filtering where={"is_superseded": False}, blocking stale passages from the context.</li>
    <li><b>Point-in-Time Subgraph Reconstruction:</b> For HISTORICAL queries targeting date T, the graph reconstructs the exact snapshot where valid_from &le; T &lt; valid_to.</li>
    <li><b>Grounded Answer Synthesis:</b> The orchestrator synthesizes a clean, contradiction-free response with explicit entity attributions and renders the interactive Pyvis graph.</li>
  </ol>

  <h2 class="sec-heading">3.4 &nbsp; Description of Modules</h2>

  <h3 class="subsec-heading">3.4.1 &nbsp; Document Ingestion Module (document_parser.py)</h3>
  <p class="indent">
    Handles multi-format document ingestion from in-memory file buffers and local disk paths. Employs format-specific handlers: pypdf for PDF page extraction, python-docx for Word document headings, paragraphs, and tables, and multi-encoding fallback decoders (UTF-8, UTF-8-SIG, Latin-1, CP1252) for plain text and Markdown.
  </p>

  <h3 class="subsec-heading">3.4.2 &nbsp; Temporal Date Detection Module (document_parser.py)</h3>
  <p class="indent">
    Scans passage text using compiled regular expressions to detect ISO dates (\b\d{4}[-/]\d{2}[-/]\d{2}\b), textual dates ("January 15, 2024", "15 Jan 2024"), and isolated years. Standardizes all dates into YYYY-MM-DD format with fallback to document creation timestamps.
  </p>

  <h3 class="subsec-heading">3.4.3 &nbsp; Semantic Document Chunker (document_parser.py)</h3>
  <p class="indent">
    Partitions parsed sections into semantic passages retaining complete provenance metadata: chunk_id, source_file, file_type, file_size, section_or_page, and chunk_index, ensuring end-to-end traceability from retrieved answers back to originating source files.
  </p>

  <h3 class="subsec-heading">3.4.4 &nbsp; Temporal Knowledge Graph Memory (graph_memory.py)</h3>
  <p class="indent">
    Maintains an in-memory NetworkX MultiDiGraph where nodes represent entities (projects, personnel, budgets, technologies) and directed multi-edges store fine-grained temporal properties: predicate, valid_from, valid_to, is_active, and conflict_flag.
  </p>

  <h3 class="subsec-heading">3.4.5 &nbsp; Entity-Level Conflict Resolver (graph_memory.py)</h3>
  <p class="indent">
    Enforces single-state functional constraints. When fact (u, r, v') arrives with timestamp T_new, any existing edge (u, r, v) where is_active == True is automatically expired: is_active is set to False and valid_to is capped at T_new.
  </p>
  <div class="page-num">19</div>
</div>

<!-- PAGE 21: CHAPTER 3 - SYSTEM DESIGN (Cont.) (Page 20) -->
<div class="page">
  <div style="margin-top: 5mm;">
    <h3 class="subsec-heading">3.4.6 &nbsp; Historical Point-in-Time Traversal Engine (graph_memory.py)</h3>
    <p class="indent">
      Provides the query_temporal_subgraph(entity, query_timestamp) method. Reconstructs the exact historical topology valid at timestamp T by filtering edges satisfying valid_from &le; T &lt; valid_to, enabling deterministic time-travel auditing.
    </p>

    <h3 class="subsec-heading">3.4.7 &nbsp; ChromaDB Vector Memory (vector_store.py)</h3>
    <p class="indent">
      Embedded vector database running locally in-process via SQLite. Stores document chunk embeddings and rich metadata payloads: chunk_id, source_file, timestamp, and the critical is_superseded boolean flag.
    </p>

    <h3 class="subsec-heading">3.4.8 &nbsp; Graph-Synchronized Vector Context Pruner (vector_store.py)</h3>
    <p class="indent">
      Synchronizes edge invalidation with the vector store. When an edge is expired, invalidate_chunks_by_predicate() updates matching chunks to is_superseded = True. Active search queries filter where={"is_superseded": False} to completely block stale passages.
    </p>

    <h3 class="subsec-heading">3.4.9 &nbsp; MiniLM Dense Embedding Engine (vector_store.py)</h3>
    <p class="indent">
      Utilizes sentence-transformers/all-MiniLM-L6-v2 running on CPU hardware. Transforms text passages into 384-dimensional dense vectors with high cosine semantic fidelity, requiring zero external cloud API calls.
    </p>

    <h3 class="subsec-heading">3.4.10 &nbsp; Agentic Orchestration Engine (agent_orchestrator.py)</h3>
    <p class="indent">
      Coordinates the entire lifecycle: multi-file batch ingestion, conflict resolution, vector synchronization, temporal query intent routing, and grounded response synthesis.
    </p>

    <h3 class="subsec-heading">3.4.11 &nbsp; Ollama LLM Reasoning & Fallback Parser (agent_orchestrator.py)</h3>
    <p class="indent">
      Interfaces with locally hosted Ollama instances (qwen2.5:3b) via REST API. Incorporates health-check caching and seamless transition to a rule-based regex heuristic extractor if Ollama is unavailable, guaranteeing uninterrupted offline operation.
    </p>
  </div>
  <div class="page-num">20</div>
</div>

<!-- PAGE 22: CHAPTER 3 - SYSTEM DESIGN (Cont.) (Page 21) -->
<div class="page">
  <div style="margin-top: 5mm;">
    <h3 class="subsec-heading">3.4.12 &nbsp; Temporal Query Router (agent_orchestrator.py)</h3>
    <p class="indent">
      Parses user queries for temporal intent using regex keywords ("currently", "now", "in 2024", "past"). Routes current queries to active graph edges and pruned vectors; routes historical queries to the point-in-time subgraph engine.
    </p>

    <h3 class="subsec-heading">3.4.13 &nbsp; Grounded Answer Synthesizer (agent_orchestrator.py)</h3>
    <p class="indent">
      Assembles retrieved graph facts and pruned vector chunks into a concise, contradiction-free natural language answer. Directly attributes entities and temporal validity ranges, eliminating model hallucination.
    </p>

    <h3 class="subsec-heading">3.4.14 &nbsp; Streamlit & Pyvis Visualization Dashboard (app.py)</h3>
    <p class="indent">
      Modern web interface built with Streamlit and Pyvis. Features drag-and-drop ingestion, interactive physics-based network visualization, real-time edge filtering (Show All, Active Only, Superseded Only), and an interactive temporal QA chat interface.
    </p>

    <h2 class="sec-heading">3.5 &nbsp; Mathematical Formulation</h2>

    <h3 class="subsec-heading">3.5.1 &nbsp; Temporal Invalidation Condition</h3>
    <p class="indent">
      Let G = (V, E) be a directed multigraph where each edge e &in; E is defined by the tuple:
    </p>
    <div class="math-eq">
      <div class="math-center">e = (u, v, r, t_start, t_end, a)</div>
      <div class="eq-num">(3.1)</div>
    </div>
    <p>
      where u, v &in; V are entity nodes, r is the relation predicate, t_start = valid_from, t_end = valid_to, and a &in; {True, False} indicates active status. For single-state functional relationships, when a new fact e' = (u, v', r, t', PRESENT, True) is ingested at timestamp t' &gt; t_start, the predecessor edge is invalidated according to:
    </p>
    <div class="math-eq">
      <div class="math-center">a(e) &larr; False, &emsp; t_end(e) &larr; t' &emsp; &forall; e &in; E &nbsp; s.t. &nbsp; src(e)=u, rel(e)=r, a(e)=True</div>
      <div class="eq-num">(3.2)</div>
    </div>
  </div>
  <div class="page-num">21</div>
</div>

<!-- PAGE 23: CHAPTER 3 - SYSTEM DESIGN (Cont.) (Page 22) -->
<div class="page">
  <div style="margin-top: 5mm;">
    <h3 class="subsec-heading">3.5.2 &nbsp; Point-in-Time Subgraph Snapshot at Timestamp T</h3>
    <p class="indent">
      The historical point-in-time subgraph G_T = (V_T, E_T) at an arbitrary historical evaluation timestamp T is deterministically reconstructed by selecting the edge subset:
    </p>
    <div class="math-eq">
      <div class="math-center">E_T = { e &in; E | t_start(e) &le; T &lt; t_end(e) }</div>
      <div class="eq-num">(3.3)</div>
    </div>
    <p>
      where t_end(e) is treated as &infin; if t_end(e) = PRESENT. This guarantees zero temporal ambiguity for retrospective enterprise audits.
    </p>

    <h3 class="subsec-heading">3.5.3 &nbsp; Fact Contradiction Error Rate (FCER)</h3>
    <p class="indent">
      The Fact Contradiction Error Rate (FCER) measures the proportion of evaluation queries where an outdated or contradictory fact contaminates the retrieved answer:
    </p>
    <div class="math-eq">
      <div class="math-center">FCER = [ (1 / N) &sum; I(Answer_i &cap; F_stale &ne; &empty;) ] &times; 100%</div>
      <div class="eq-num">(3.4)</div>
    </div>
    <p>
      where N is the total number of evaluation queries, I(&middot;) is the indicator function, and F_stale is the set of invalidated historical facts. TempRAG mathematically ensures FCER = 0.0% through synchronized vector context pruning.
    </p>

    <h2 class="sec-heading">3.6 &nbsp; Algorithm</h2>
    <div class="algorithm-box">
<div class="alg-line"><span class="alg-num">1</span><span class="alg-code"><span class="alg-kw">Algorithm :</span> TempRAG Pipeline Orchestration Algorithm</span></div>
<div class="alg-line"><span class="alg-num">2</span><span class="alg-code"></span></div>
<div class="alg-line"><span class="alg-num">3</span><span class="alg-code"><span class="alg-kw">Input :</span> document_files (List of (name, bytes)), user_query, query_timestamp</span></div>
<div class="alg-line"><span class="alg-num">4</span><span class="alg-code"><span class="alg-kw">Output :</span> GroundedResponse (answer, temporal_mode, graph_facts, source_citations)</span></div>
<div class="alg-line"><span class="alg-num">5</span><span class="alg-code"></span></div>
<div class="alg-line"><span class="alg-num">6</span><span class="alg-code"><span class="alg-kw">BEGIN</span></span></div>
<div class="alg-line"><span class="alg-num">7</span><span class="alg-code">  <span class="alg-comment"># Stage 1: Ingestion</span></span></div>
<div class="alg-line"><span class="alg-num">8</span><span class="alg-code">  project_dir &larr; <span class="alg-func">ingest</span>(source, job_id)</span></div>
<div class="alg-line"><span class="alg-num">9</span><span class="alg-code">  project_info &larr; <span class="alg-func">analyze_project</span>(project_dir)</span></div>
    </div>
  </div>
  <div class="page-num">22</div>
</div>

<!-- PAGE 24: CHAPTER 3 - SYSTEM DESIGN (Cont.) (Page 23) -->
<div class="page">
  <div class="algorithm-box" style="margin-top: 8mm;">
<div class="alg-line"><span class="alg-num">10</span><span class="alg-code">  readme &larr; <span class="alg-func">get_readme</span>(project_dir)</span></div>
<div class="alg-line"><span class="alg-num">11</span><span class="alg-code"></span></div>
<div class="alg-line"><span class="alg-num">12</span><span class="alg-code">  <span class="alg-comment"># Stage 2: Temporal Fact Triplet Extraction</span></span></div>
<div class="alg-line"><span class="alg-num">13</span><span class="alg-code">  triplets &larr; <span class="alg-func">extract_triplets</span>(readme, project_info.name)</span></div>
<div class="alg-line"><span class="alg-num">14</span><span class="alg-code">  <span class="alg-comment">// Calls Ollama qwen2.5:3b; falls back to heuristic extractor if unavailable</span></span></div>
<div class="alg-line"><span class="alg-num">15</span><span class="alg-code"></span></div>
<div class="alg-line"><span class="alg-num">16</span><span class="alg-code">  <span class="alg-comment"># Stage 3-5: Relational Edge Ingestion & Conflict Resolution</span></span></div>
<div class="alg-line"><span class="alg-num">17</span><span class="alg-code">  conflicts &larr; <span class="alg-func">graph_memory.find_active_edges</span>(triplets.subject, triplets.predicate)</span></div>
<div class="alg-line"><span class="alg-num">18</span><span class="alg-code">  <span class="alg-kw">IF</span> conflicts <span class="alg-kw">THEN</span></span></div>
<div class="alg-line"><span class="alg-num">19</span><span class="alg-code">    <span class="alg-kw">FOR EACH</span> old_edge <span class="alg-kw">IN</span> conflicts <span class="alg-kw">DO</span></span></div>
<div class="alg-line"><span class="alg-num">20</span><span class="alg-code">      old_edge.is_active &larr; <span class="alg-kw">False</span></span></div>
<div class="alg-line"><span class="alg-num">21</span><span class="alg-code">      old_edge.valid_to &larr; triplets.timestamp</span></div>
<div class="alg-line"><span class="alg-num">22</span><span class="alg-code">      <span class="alg-comment"># Stage 6: Synchronize Invalidation with ChromaDB</span></span></div>
<div class="alg-line"><span class="alg-num">23</span><span class="alg-code">      <span class="alg-func">vector_store.mark_superseded</span>(old_edge.subject, old_edge.predicate, old_edge.object)</span></div>
<div class="alg-line"><span class="alg-num">24</span><span class="alg-code">    <span class="alg-kw">END FOR</span></span></div>
<div class="alg-line"><span class="alg-num">25</span><span class="alg-code">  <span class="alg-kw">END IF</span></span></div>
<div class="alg-line"><span class="alg-num">26</span><span class="alg-code">  <span class="alg-func">graph_memory.add_edge</span>(triplets.subject, triplets.predicate, triplets.object, valid_from=ts)</span></div>
<div class="alg-line"><span class="alg-num">27</span><span class="alg-code">  <span class="alg-func">vector_store.upsert_chunk</span>(chunk.id, chunk.text, is_superseded=False)</span></div>
<div class="alg-line"><span class="alg-num">28</span><span class="alg-code"></span></div>
<div class="alg-line"><span class="alg-num">29</span><span class="alg-code">  <span class="alg-comment"># Stage 7-9: Temporal Query Routing & Subgraph Traversal</span></span></div>
<div class="alg-line"><span class="alg-num">30</span><span class="alg-code">  temporal_mode, target_ts &larr; <span class="alg-func">detect_temporal_intent</span>(user_query, query_timestamp)</span></div>
<div class="alg-line"><span class="alg-num">31</span><span class="alg-code">  <span class="alg-kw">IF</span> temporal_mode == "CURRENT" <span class="alg-kw">THEN</span></span></div>
<div class="alg-line"><span class="alg-num">32</span><span class="alg-code">    relevant_facts &larr; <span class="alg-func">graph_memory.get_active_triplets</span>()</span></div>
<div class="alg-line"><span class="alg-num">33</span><span class="alg-code">    retrieved_chunks &larr; <span class="alg-func">vector_store.search</span>(user_query, include_superseded=False, top_k=3)</span></div>
<div class="alg-line"><span class="alg-num">34</span><span class="alg-code">  <span class="alg-kw">ELSE</span></span></div>
<div class="alg-line"><span class="alg-num">35</span><span class="alg-code">    relevant_facts &larr; <span class="alg-func">graph_memory.query_temporal_subgraph</span>(target_ts)</span></div>
<div class="alg-line"><span class="alg-num">36</span><span class="alg-code">    retrieved_chunks &larr; <span class="alg-func">vector_store.search_historical</span>(user_query, target_ts, top_k=3)</span></div>
<div class="alg-line"><span class="alg-num">37</span><span class="alg-code">  <span class="alg-kw">END IF</span></span></div>
<div class="alg-line"><span class="alg-num">38</span><span class="alg-code"></span></div>
<div class="alg-line"><span class="alg-num">39</span><span class="alg-code">  <span class="alg-comment"># Stage 10: Grounded Synthesis</span></span></div>
<div class="alg-line"><span class="alg-num">40</span><span class="alg-code">  answer &larr; <span class="alg-func">synthesize_grounded_answer</span>(user_query, relevant_facts, retrieved_chunks, temporal_mode)</span></div>
<div class="alg-line"><span class="alg-num">41</span><span class="alg-code">  <span class="alg-comment">// Grounded response free of stale contradictions</span></span></div>
<div class="alg-line"><span class="alg-num">42</span><span class="alg-code"></span></div>
<div class="alg-line"><span class="alg-num">43</span><span class="alg-code">  <span class="alg-comment"># Stage 11: Persist Graph State</span></span></div>
<div class="alg-line"><span class="alg-num">44</span><span class="alg-code">  <span class="alg-func">persist_graph_state</span>(job_id, graph_memory)</span></div>
<div class="alg-line"><span class="alg-num">45</span><span class="alg-code"></span></div>
<div class="alg-line"><span class="alg-num">46</span><span class="alg-code">  <span class="alg-comment"># Stage 12: Visual Graph Rendering</span></span></div>
  </div>
  <div class="page-num">23</div>
</div>

<!-- PAGE 25: CHAPTER 3 - SYSTEM DESIGN (Cont.) (Page 24) -->
<div class="page">
  <div class="algorithm-box" style="margin-top: 10mm;">
<div class="alg-line"><span class="alg-num">47</span><span class="alg-code">  <span class="alg-comment"># Stage 13: Scoring & Policy</span></span></div>
<div class="alg-line"><span class="alg-num">48</span><span class="alg-code">  hard_gate, reason &larr; <span class="alg-func">check_hard_gates</span>(all_findings)</span></div>
<div class="alg-line"><span class="alg-num">49</span><span class="alg-code">  scores &larr; <span class="alg-func">compute_scores</span>(all_findings, requirements)</span></div>
<div class="alg-line"><span class="alg-num">50</span><span class="alg-code">  overall_score &larr; <span class="alg-func">compute_overall_score</span>(scores)</span></div>
<div class="alg-line"><span class="alg-num">51</span><span class="alg-code">  decision &larr; <span class="alg-func">determine_decision</span>(overall_score, hard_gate)</span></div>
<div class="alg-line"><span class="alg-num">52</span><span class="alg-code"></span></div>
<div class="alg-line"><span class="alg-num">53</span><span class="alg-code">  <span class="alg-comment"># Stage 14: Report Assembly</span></span></div>
<div class="alg-line"><span class="alg-num">54</span><span class="alg-code">  report &larr; <span class="alg-func">build_report</span>(job_id, project_info, all_findings,</span></div>
<div class="alg-line"><span class="alg-num">55</span><span class="alg-code">                        requirements, scores, overall_score,</span></div>
<div class="alg-line"><span class="alg-num">56</span><span class="alg-code">                        decision, hard_gate, reason)</span></div>
<div class="alg-line"><span class="alg-num">57</span><span class="alg-code">  <span class="alg-kw">RETURN</span> report</span></div>
<div class="alg-line"><span class="alg-num">58</span><span class="alg-code"><span class="alg-kw">END</span></span></div>
  </div>
  <div style="text-align: center; font-size: 10pt; margin-top: 4mm;">
    Listing 3.1: TempRAG Pipeline Orchestration Algorithm
  </div>
  <div class="page-num">24</div>
</div>

<!-- PAGE 26: CHAPTER 4 - IMPLEMENTATION (Page 25) -->
<div class="page">
  <div class="chapter-header">
    <div class="chapter-num">CHAPTER 4</div>
    <div class="chapter-name">Implementation</div>
  </div>

  <h2 class="sec-heading">4.1 &nbsp; Implementation Overview</h2>
  <p class="indent">
    TempRAG is implemented as a full-stack local web application with two primary components:
  </p>

  <ul>
    <li><b>Backend:</b> A Python application containing the multi-format parsing pipeline, in-memory Temporal Knowledge Graph (NetworkX), vector database layer (ChromaDB), and agentic orchestrator modules.</li>
    <li><b>Frontend:</b> A Streamlit 1.63 web dashboard providing the document submission interface, real-time batch ingestion monitor, and interactive Pyvis network visualizer.</li>
  </ul>

  <p class="indent">
    The backend repository is structured as follows:
  </p>
  <ul>
    <li><b>document_parser.py:</b> Universal document parser and sliding-window chunker supporting PDF, DOCX, TXT, Markdown, and CSV file formats.</li>
    <li><b>graph_memory.py:</b> In-memory temporal knowledge graph implementation using NetworkX MultiDiGraph with functional conflict invalidation and point-in-time traversal.</li>
    <li><b>vector_store.py:</b> Local vector memory wrapper around ChromaDB and sentence-transformers/all-MiniLM-L6-v2 with synchronized context pruning.</li>
    <li><b>agent_orchestrator.py:</b> Coordination engine handling triplet extraction (Ollama qwen2.5:3b + heuristic fallback), dual-memory routing, and answer synthesis.</li>
    <li><b>app.py:</b> Streamlit interactive web dashboard featuring drag-and-drop document upload, real-time memory metrics, and physics-driven Pyvis graph visualization.</li>
    <li><b>benchmark_eval.py:</b> Automated 10-step sequential evaluation harness measuring Fact Contradiction Error Rate, precision, and token savings.</li>
  </ul>

  <h2 class="sec-heading">4.2 &nbsp; Key Implementation Details</h2>

  <h3 class="subsec-heading">4.2.1 &nbsp; Multi-Format Document Parsing Pipeline</h3>
  <p class="indent">
    The DocumentParser class inspects incoming file buffers and dynamically selects the optimal extraction strategy. For PDF files, pypdf extracts text streams across sequential pages while preserving whitespace. For Word (.docx) documents, python-docx parses paragraphs, heading hierarchies, and embedded table structures. For tabular CSV files, the parser transforms each record into a human-readable structured passage ("Project: Project Alpha, Metric: BUDGET, Amount: $2.5M, Date: 2025-01-10").
  </p>
  <div class="page-num">25</div>
</div>

<!-- PAGE 27: CHAPTER 4 - IMPLEMENTATION (Cont.) (Page 26) -->
<div class="page">
  <div style="margin-top: 5mm;">
    <h3 class="subsec-heading">4.2.2 &nbsp; Temporal MultiDiGraph in NetworkX</h3>
    <p class="indent">
      The TemporalKnowledgeGraph leverages NetworkX's MultiDiGraph data structure to represent corporate entities as nodes and multi-edges as temporal relational assertions. Unlike simple directed graphs, a MultiDiGraph permits multiple directed edges between the same entity pair (e.g., Project Alpha having multiple LEAD_BY edges over time). Each edge dictionary explicitly stores valid_from, valid_to, is_active, and conflict_flag. Point-in-time queries traverse the graph in O(|E|) time in RAM, executing in sub-millisecond latency.
    </p>

    <h3 class="subsec-heading">4.2.3 &nbsp; ChromaDB Vector Synchronization and Invalidation</h3>
    <p class="indent">
      ChromaMemory initializes a persistent or ephemeral ChromaDB collection embedding text using all-MiniLM-L6-v2. When the graph memory detects that an edge (e.g., Alice as lead) has been invalidated by a 2026 update, invalidate_chunks_by_predicate() queries the collection for passages matching the outdated entity pair and updates their metadata payload to {"is_superseded": True}. During current state retrieval, the query vector executes:
    </p>
    <div style="background:#f5f5f5; border:1px solid #ddd; padding:7pt; font-family:'JetBrains Mono',monospace; font-size:8.5pt; margin:3mm 0; border-radius:4px;">
      collection.query(<br>
      &nbsp;&nbsp;query_texts=[query],<br>
      &nbsp;&nbsp;n_results=top_k,<br>
      &nbsp;&nbsp;where={"is_superseded": False}<br>
      )
    </div>
    <p>
      This metadata condition mathematically excludes superseded passages from the nearest-neighbor candidate set at the index level, preventing contaminated text from ever reaching the language model prompt.
    </p>

    <h3 class="subsec-heading">4.2.4 &nbsp; Agentic Triplet Extraction with Fallback Heuristics</h3>
    <p class="indent">
      The AgenticOrchestrator queries local Ollama instances (qwen2.5:3b) with a few-shot JSON prompt to extract relational assertions. To guarantee uninterrupted execution in resource-constrained or air-gapped environments where Ollama may be inactive, the orchestrator includes a compiled regex heuristic parser (_heuristic_extract_triplets). The heuristic extractor matches enterprise patterns for leadership ("appointed X as lead", "X replaced Y as lead"), budgets ("budget increased to $X"), tech stacks ("tech stack migrated to X"), locations ("office moved to X"), and operational statuses ("status changed to X").
    </p>
  </div>
  <div class="page-num">26</div>
</div>

<!-- PAGE 28: CHAPTER 4 - IMPLEMENTATION (Cont.) (Page 27) -->
<div class="page">
  <div style="margin-top: 5mm;">
    <h3 class="subsec-heading">4.2.5 &nbsp; Interactive Pyvis Web Dashboard in Streamlit</h3>
    <p class="indent">
      The frontend is developed using Streamlit 1.63 and styled with custom glassmorphism CSS. The interactive graph visualization renders NetworkX graph memory using Pyvis and vis.js physics solvers. Active edges are rendered in solid emerald green (#2E7D32) with arrow heads, while superseded edges are styled as dashed crimson lines (#D32F2F) with explicit "(OUTDATED)" hover labels. Nodes are color-coded by category (blue for projects, green for people, gold for budgets, purple for tech stacks). Users can drag nodes, zoom in, and apply live filters (Show All, Active Only, Superseded Only, or Focus on a specific entity).
    </p>
  </div>
  <div class="page-num">27</div>
</div>

<!-- PAGE 29: CHAPTER 5 - RESULTS (Page 28) -->
<div class="page">
  <div class="chapter-header">
    <div class="chapter-num">CHAPTER 5</div>
    <div class="chapter-name">Results</div>
  </div>

  <h2 class="sec-heading">5.1 &nbsp; System Screenshots</h2>
  <p class="indent">
    The following screenshots demonstrate the TempRAG web application running against multi-year enterprise lifecycle documentation.
  </p>

  <div class="figure-box">
    <img src="__FIG5_1_URL__" style="max-height: 82mm;" alt="Figure 5.1: TempRAG Dashboard – Project Ingestion Form">
  </div>
  <div class="figure-caption">Figure 5.1: TempRAG Dashboard – Multi-Format Document Ingestion Form</div>

  <div class="figure-box" style="margin-top: 3mm;">
    <img src="__FIG5_2_URL__" style="max-height: 82mm;" alt="Figure 5.2: Real-Time Processing View">
  </div>
  <div class="figure-caption">Figure 5.2: Real-Time Pipeline Progress View (Batch Ingestion & Invalidation Stage)</div>
  <div class="page-num">28</div>
</div>

<!-- PAGE 30: CHAPTER 5 - RESULTS (Cont.) (Page 29) -->
<div class="page">
  <div class="figure-box" style="margin-top: 2mm;">
    <img src="__FIG5_3_URL__" style="max-height: 70mm;" alt="Figure 5.3: Verification & QA View">
  </div>
  <div class="figure-caption">Figure 5.3: Verification & QA View – Contradiction-Free Grounded Response</div>

  <div class="figure-box" style="margin-top: 1mm;">
    <img src="__FIG5_4_URL__" style="max-height: 70mm;" alt="Figure 5.4: Temporal Knowledge Graph View">
  </div>
  <div class="figure-caption">Figure 5.4: Temporal Knowledge Graph View – Interactive Pyvis Network</div>

  <div class="figure-box" style="margin-top: 1mm;">
    <img src="__FIG5_5_URL__" style="max-height: 70mm;" alt="Figure 5.5: Memory Audit View">
  </div>
  <div class="figure-caption">Figure 5.5: Memory Audit View – Synchronized Vector Store & Historical Traversal</div>
  <div class="page-num">29</div>
</div>

<!-- PAGE 31: CHAPTER 5 - RESULTS (Cont.) (Page 30) -->
<div class="page">
  <h2 class="sec-heading" style="margin-top: 5mm;">5.2 &nbsp; Evaluation Results</h2>
  <p class="indent">
    TempRAG was evaluated against the multi-year enterprise lifecycle benchmark scenario, a sequential timeline of corporate updates from 2024 to 2026.
  </p>

  <div class="table-caption">Table 5.1: TempRAG Evaluation Results on Multi-Year Enterprise Lifecycle</div>
  <table class="academic-table">
    <thead>
      <tr>
        <th style="width: 45%;">Evaluation Metric</th>
        <th style="width: 25%;">Baseline Vector RAG</th>
        <th style="width: 30%;">Proposed TempRAG</th>
      </tr>
    </thead>
    <tbody>
      <tr>
        <td>Fact Contradiction Error Rate (FCER %)</td>
        <td>50.0% (Contaminated)</td>
        <td><b>0.0% (Zero Contradiction)</b></td>
      </tr>
      <tr>
        <td>Temporal Historical Accuracy (T=2024)</td>
        <td>50.0% (Stale clashing)</td>
        <td><b>100.0% (Clean Snapshot)</b></td>
      </tr>
      <tr>
        <td>Outdated Fact Isolation</td>
        <td>Not Supported (0%)</td>
        <td><b>100% Isolated in RAM</b></td>
      </tr>
      <tr>
        <td>Context Window Stale Chunk Elimination</td>
        <td>0% (Stale chunks included)</td>
        <td><b>100% (Pruned from Vector)</b></td>
      </tr>
      <tr>
        <td>Local Edge CPU Deployability</td>
        <td>Supported</td>
        <td><b>100% Local (Zero Cloud GPU)</b></td>
      </tr>
      <tr>
        <td>Query Processing Latency (CPU)</td>
        <td>&asymp; 1.8 seconds</td>
        <td><b>&asymp; 2.1 seconds</b></td>
      </tr>
    </tbody>
  </table>

  <p class="indent" style="margin-top: 4mm;">
    As demonstrated in Table 5.1, the baseline Vector RAG experienced a 50.0% Fact Contradiction Error Rate because both stale 2024 chunks and active 2026 chunks were returned for current queries. In contrast, TempRAG achieved a 0.0% FCER and 100.0% historical accuracy, confirming the efficacy of synchronized context pruning.
  </p>
  <p class="indent">
    The in-memory NetworkX graph memory maintains a complete historical audit trail, allowing point-in-time queries to reconstruct past snapshots without compromising current retrieval accuracy.
  </p>
  <div class="page-num">30</div>
</div>

<!-- PAGE 32: CHAPTER 6 - CONCLUSION AND FUTURE WORK (Page 31) -->
<div class="page">
  <div class="chapter-header">
    <div class="chapter-num">CHAPTER 6</div>
    <div class="chapter-name">Conclusion and Future Work</div>
  </div>

  <h2 class="sec-heading">6.1 &nbsp; Conclusion</h2>
  <p class="indent">
    This project presents <b>TempRAG</b>, an Agentic Retrieval-Augmented Generation Framework with Temporal Knowledge Graph Memory designed for dynamic enterprise environments. The proposed framework directly resolves the fundamental flaw of conventional vector RAG architectures—the <i>Temporal Contradiction Dilemma</i>—by orchestrating entity-level temporal invalidation in an in-memory knowledge graph with synchronized context pruning in an embedded vector store.
  </p>

  <p class="indent">
    TempRAG models enterprise facts as time-bounded relational edges with strict [valid_from, valid_to, is_active] intervals. By executing single-state functional conflict resolution upon document ingestion, predecessor facts are automatically expired in RAM, and their corresponding vector chunks in ChromaDB are flagged as superseded. This architectural coupling guarantees that current state queries achieve a <b>0.0% Fact Contradiction Error Rate</b>, completely preventing stale data from contaminating model prompts. Furthermore, the point-in-time subgraph traversal engine enables deterministic historical time-travel, allowing compliance and legal audits to reconstruct past organizational realities with 100% temporal precision.
  </p>

  <p class="indent">
    Operating entirely on local CPU hardware without cloud dependencies or GPU requirements, TempRAG provides a privacy-preserving, edge-deployable, and academically grounded foundation for next-generation enterprise memory systems.
  </p>

  <h2 class="sec-heading">6.2 &nbsp; Future Work</h2>
  <p class="indent">
    The following enhancements are planned for future iterations of TempRAG:
  </p>

  <ol style="padding-left: 6mm; margin-top: 1mm; margin-bottom: 2mm;">
    <li><b>Interactive Time-Machine Visual Slider:</b> Implement a chronological slider widget in the Pyvis interface that animates graph state morphing across fiscal years.</li>
  </ol>
  <div class="page-num">31</div>
</div>

<!-- PAGE 33: CHAPTER 6 - CONCLUSION (Cont.) (Page 32) -->
<div class="page">
  <div style="margin-top: 5mm;">
    <ol start="2" style="padding-left: 6mm; margin-top: 1mm; margin-bottom: 2.5mm;">
      <li><b>Bi-Temporal Data Modeling:</b> Introduce dual-timeline tracking distinguishing between <i>valid time</i> (when an event occurred) and <i>transaction time</i> (when it was recorded).</li>
      <li><b>Ontology Cardinality Constraints:</b> Expand the conflict resolver to support user-defined cardinality schemas (e.g., 1-to-many additive relations vs. 1-to-1 replacement relations).</li>
      <li><b>Persistent Embedded Graph Storage:</b> Integrate K&ugrave;zuDB or Memgraph to enable persistent disk-backed graph storage scaling to millions of relational edges.</li>
      <li><b>Enterprise Cloud Connectors:</b> Develop automated connectors for Microsoft SharePoint, Google Drive, and Confluence with change data capture (CDC) webhooks.</li>
      <li><b>Role-Based Access Control (RBAC):</b> Implement node-level access control tags on graph entities and vector chunks to enforce clearance-aware retrieval.</li>
      <li><b>Automated Conflict Alerting:</b> Implement proactive alerting mechanisms that notify compliance administrators when conflicting policy drafts are uploaded.</li>
      <li><b>Multi-Modal Document Parsing:</b> Incorporate vision language models (VLMs) to parse organizational hierarchy diagrams, Gantt charts, and complex financial tables.</li>
    </ol>
  </div>
  <div class="page-num">32</div>
</div>

<!-- PAGE 34: REFERENCES (Part 1) (Page 33) -->
<div class="page">
  <div class="chapter-header" style="margin-top: 20mm; margin-bottom: 10mm;">
    <div class="chapter-name" style="font-size: 16pt;">References</div>
  </div>

  <div style="font-size: 9.5pt; line-height: 1.42;">
    <p>[1] P. Lewis et al., "Retrieval-Augmented Generation for Knowledge-Intensive NLP Tasks," in <i>Advances in Neural Information Processing Systems (NeurIPS)</i>, vol. 33, pp. 9459–9474, 2020.</p>
    
    <p>[2] Y. Gao et al., "Retrieval-Augmented Generation for Large Language Models: A Survey," <i>arXiv preprint arXiv:2312.10997</i>, 2023.</p>
    
    <p>[3] J. Edge et al., "From Local to Global: A Graph RAG Approach to Query-Focused Summarization," <i>arXiv preprint arXiv:2404.16130</i>, 2024.</p>
    
    <p>[4] A. Bordes et al., "Translating Embeddings for Modeling Multi-relational Data," in <i>Advances in Neural Information Processing Systems (NeurIPS)</i>, vol. 26, pp. 2787–2795, 2013.</p>
    
    <p>[5] Z. Sun et al., "Rotate: Knowledge Graph Embedding by Relational Rotation in Complex Space," in <i>Proc. International Conference on Learning Representations (ICLR)</i>, 2019.</p>
    
    <p>[6] A. T. Hagberg, D. A. Schult, and P. J. Swart, "Exploring Network Structure, Dynamics, and Function using NetworkX," in <i>Proc. 7th Python in Science Conference (SciPy)</i>, pp. 11–15, 2008.</p>
    
    <p>[7] N. Reimers and I. Gurevych, "Sentence-BERT: Sentence Embeddings using Siamese BERT-Networks," in <i>Proc. Conference on Empirical Methods in Natural Language Processing (EMNLP)</i>, pp. 3982–3992, 2019.</p>
    
    <p>[8] Chroma Inc., "Chroma: The AI-native open-source embedding database," 2024. [Online]. Available: https://www.trychroma.com</p>
    
    <p>[9] Ollama Team, "Ollama: Get up and running with large language models locally," 2024. [Online]. Available: https://ollama.com</p>
    
    <p>[10] Qwen Team, "Qwen2.5: A Party of Foundation Models," Alibaba Group Technical Report, 2024. [Online]. Available: https://qwenlm.github.io</p>
    
    <p>[11] S. Ji et al., "A Survey on Knowledge Graphs: Representation, Acquisition, and Applications," <i>IEEE Transactions on Neural Networks and Learning Systems</i>, vol. 33, no. 2, pp. 494–514, 2022. DOI: https://doi.org/10.1109/TNNLS.2021.3070843</p>
    
    <p>[12] C. Lake et al., "Temporal Knowledge Graphs: A Survey on Information Extraction, Representation Learning, and Applications," <i>ACM Computing Surveys</i>, vol. 56, no. 4, pp. 1–38, 2024.</p>
    
    <p>[13] Streamlit Inc., "Streamlit: The fastest way to build and share data apps," 2024. [Online]. Available: https://streamlit.io</p>
  </div>
  <div class="page-num">33</div>
</div>

<!-- PAGE 35: REFERENCES (Part 2) (Page 34) -->
<div class="page">
  <div style="font-size: 9.5pt; line-height: 1.45; margin-top: 15mm;">
    <p>[14] Almende B.V., "vis.js: Dynamic, browser based visualization libraries," 2024. [Online]. Available: https://visjs.org</p>
    
    <p>[15] M. Chen et al., "Evaluating Large Language Models Trained on Code," <i>arXiv preprint arXiv:2107.03374</i>, 2021.</p>
  </div>
  <div class="page-num">34</div>
</div>

</body>
</html>
"""

    html_final = html_template.replace("__LOGO_URL__", logo_url) \
                              .replace("__FIG3_1_URL__", fig3_1_url) \
                              .replace("__FIG3_2_URL__", fig3_2_url) \
                              .replace("__FIG5_1_URL__", fig5_1_url) \
                              .replace("__FIG5_2_URL__", fig5_2_url) \
                              .replace("__FIG5_3_URL__", fig5_3_url) \
                              .replace("__FIG5_4_URL__", fig5_4_url) \
                              .replace("__FIG5_5_URL__", fig5_5_url)

    with open(html_path, "w", encoding="utf-8") as f:
        f.write(html_final)
    print(f"Wrote master HTML to: {html_path.name}")

    print("Generating PDF via Google Chrome headless...")
    cmd = [
        CHROME_PATH,
        "--headless=new",
        "--disable-gpu",
        "--no-pdf-header-footer",
        f"--print-to-pdf={str(pdf_path)}",
        f"file:///{str(html_path).replace('\\', '/')}"
    ]
    subprocess.run(cmd, check=True)
    print(f"Successfully generated PDF: {pdf_path.name} ({pdf_path.stat().st_size} bytes)")
    return pdf_path

if __name__ == "__main__":
    build_pdf_from_html()
