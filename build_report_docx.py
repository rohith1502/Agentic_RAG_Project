"""
Build TempRAG_Project_Report.docx
Constructs the complete editable Word document matching the reference report.
"""

import os
from pathlib import Path
import docx
from docx.shared import Inches, Pt, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT, WD_ALIGN_VERTICAL
from docx.oxml import OxmlElement, parse_xml
from docx.oxml.ns import nsdecls, qn

BASE_DIR = Path(r"c:\Users\Admin\Desktop\Agentic_RAG_Project")
ASSETS_DIR = BASE_DIR / "report_assets"
DOCX_PATH = BASE_DIR / "TempRAG_Project_Report.docx"

def set_cell_margins(cell, top=100, bottom=100, left=150, right=150):
    tcPr = cell._tc.get_or_add_tcPr()
    tcMar = OxmlElement('w:tcMar')
    for m, val in [('top', top), ('bottom', bottom), ('left', left), ('right', right)]:
        node = OxmlElement(f'w:{m}')
        node.set(qn('w:w'), str(val))
        node.set(qn('w:type'), 'dxa')
        tcMar.append(node)
    tcPr.append(tcMar)

def set_cell_borders(cell, top=None, bottom=None, left=None, right=None):
    tcPr = cell._tc.get_or_add_tcPr()
    tcBorders = OxmlElement('w:tcBorders')
    borders = {'top': top, 'bottom': bottom, 'left': left, 'right': right}
    for b_name, b_val in borders.items():
        if b_val:
            node = OxmlElement(f'w:{b_name}')
            node.set(qn('w:val'), b_val.get('val', 'single'))
            node.set(qn('w:sz'), str(b_val.get('sz', 4)))
            node.set(qn('w:space'), '0')
            node.set(qn('w:color'), b_val.get('color', 'auto'))
            tcBorders.append(node)
        else:
            node = OxmlElement(f'w:{b_name}')
            node.set(qn('w:val'), 'none')
            tcBorders.append(node)
    tcPr.append(tcBorders)

def add_booktabs_table(doc, headers, data, col_widths=None):
    table = doc.add_table(rows=len(data) + 1, cols=len(headers))
    table.alignment = WD_TABLE_ALIGNMENT.CENTER
    table.autofit = False

    # Header Row
    hdr_cells = table.rows[0].cells
    for i, title in enumerate(headers):
        hdr_cells[i].text = title
        p = hdr_cells[i].paragraphs[0]
        p.alignment = WD_ALIGN_PARAGRAPH.LEFT
        for run in p.runs:
            run.font.name = 'Times New Roman'
            run.font.size = Pt(10)
            run.font.bold = True
        set_cell_borders(hdr_cells[i], top={'val': 'single', 'sz': 12, 'color': '000000'},
                                       bottom={'val': 'single', 'sz': 6, 'color': '000000'})
        set_cell_margins(hdr_cells[i], top=120, bottom=120, left=150, right=150)

    # Data Rows
    for r_idx, row in enumerate(data):
        row_cells = table.rows[r_idx + 1].cells
        is_last = (r_idx == len(data) - 1)
        for c_idx, val in enumerate(row):
            row_cells[c_idx].text = str(val)
            p = row_cells[c_idx].paragraphs[0]
            p.alignment = WD_ALIGN_PARAGRAPH.LEFT
            for run in p.runs:
                run.font.name = 'Times New Roman'
                run.font.size = Pt(9.5)
            if is_last:
                set_cell_borders(row_cells[c_idx], bottom={'val': 'single', 'sz': 12, 'color': '000000'})
            else:
                set_cell_borders(row_cells[c_idx], bottom={'val': 'single', 'sz': 4, 'color': 'E5E5E5'})
            set_cell_margins(row_cells[c_idx], top=100, bottom=100, left=150, right=150)

    if col_widths:
        for row in table.rows:
            for idx, width in enumerate(col_widths):
                row.cells[idx].width = width

    doc.add_paragraph() # Spacing
    return table

def build_docx():
    print("Building complete editable DOCX report...")
    doc = docx.Document()

    # 1 Inch Margins all around
    sections = doc.sections
    for section in sections:
        section.top_margin = Inches(1.0)
        section.bottom_margin = Inches(1.0)
        section.left_margin = Inches(1.0)
        section.right_margin = Inches(1.0)
        section.page_width = Inches(8.27)  # A4
        section.page_height = Inches(11.69)

    # Style definitions
    style_normal = doc.styles['Normal']
    font = style_normal.font
    font.name = 'Times New Roman'
    font.size = Pt(11)
    font.color.rgb = RGBColor(0x11, 0x11, 0x11)

    # Helper function for paragraphs
    def add_p(text="", align=WD_ALIGN_PARAGRAPH.JUSTIFY, space_before=0, space_after=6, line_spacing=1.35, bold=False, italic=False, size=11):
        p = doc.add_paragraph()
        p.alignment = align
        p.paragraph_format.space_before = Pt(space_before)
        p.paragraph_format.space_after = Pt(space_after)
        p.paragraph_format.line_spacing = line_spacing
        if text:
            run = p.add_run(text)
            run.font.name = 'Times New Roman'
            run.font.size = Pt(size)
            run.font.bold = bold
            run.font.italic = italic
        return p

    def add_chapter_title(num_str, title_str):
        p1 = add_p(num_str, align=WD_ALIGN_PARAGRAPH.CENTER, space_before=18, space_after=4, bold=True, size=13)
        p2 = add_p(title_str, align=WD_ALIGN_PARAGRAPH.CENTER, space_before=0, space_after=18, bold=True, size=16)

    def add_heading2(text):
        return add_p(text, align=WD_ALIGN_PARAGRAPH.LEFT, space_before=14, space_after=4, bold=True, size=12)

    def add_heading3(text):
        return add_p(text, align=WD_ALIGN_PARAGRAPH.LEFT, space_before=10, space_after=3, bold=True, size=11)

    def add_figure(img_path, caption_text, width=Inches(6.2)):
        if Path(img_path).exists():
            p_img = doc.add_paragraph()
            p_img.alignment = WD_ALIGN_PARAGRAPH.CENTER
            p_img.paragraph_format.space_before = Pt(8)
            p_img.paragraph_format.space_after = Pt(4)
            p_img.add_run().add_picture(str(img_path), width=width)
            
            p_cap = doc.add_paragraph()
            p_cap.alignment = WD_ALIGN_PARAGRAPH.CENTER
            p_cap.paragraph_format.space_before = Pt(0)
            p_cap.paragraph_format.space_after = Pt(12)
            run = p_cap.add_run(caption_text)
            run.font.name = 'Times New Roman'
            run.font.size = Pt(10)
            run.font.italic = False

    # -------------------------------------------------------------------------
    # COVER PAGE
    # -------------------------------------------------------------------------
    add_p("TempRAG: An Agentic\nRetrieval-Augmented Generation\nFramework with Temporal\nKnowledge Graph Memory\nfor Dynamic Enterprise Environments",
          align=WD_ALIGN_PARAGRAPH.CENTER, space_before=20, space_after=24, line_spacing=1.35, bold=True, size=18)

    add_p("BACHELOR OF ENGINEERING\nIN\nCOMPUTER SCIENCE & ENGINEERING",
          align=WD_ALIGN_PARAGRAPH.CENTER, space_before=0, space_after=18, line_spacing=1.3, bold=True, size=12)

    add_p("By\n\nKasireddy Manideep Reddy\n1602-23-733-011\n\nM Rakesh\n1602-23-733-032\n\nT Nirdesh\n1602-23-733-025",
          align=WD_ALIGN_PARAGRAPH.CENTER, space_before=0, space_after=14, line_spacing=1.35, bold=False, size=11.5)

    if (ASSETS_DIR / "college_logo.png").exists():
        p_logo = doc.add_paragraph()
        p_logo.alignment = WD_ALIGN_PARAGRAPH.CENTER
        p_logo.paragraph_format.space_before = Pt(6)
        p_logo.paragraph_format.space_after = Pt(14)
        p_logo.add_run().add_picture(str(ASSETS_DIR / "college_logo.png"), width=Inches(2.2))

    add_p("Department of Computer Science & Engineering\nVasavi College of Engineering (Autonomous)\n(Affiliated to Osmania University)\nIbrahimbagh, Hyderabad – 31\n2026",
          align=WD_ALIGN_PARAGRAPH.CENTER, space_before=10, space_after=0, line_spacing=1.35, bold=True, size=12)

    doc.add_page_break()

    # -------------------------------------------------------------------------
    # CANDIDATE DECLARATION
    # -------------------------------------------------------------------------
    add_p("Vasavi College of Engineering (Autonomous)\n(Affiliated to Osmania University)\nIbrahimbagh, Hyderabad – 31\nDepartment of Computer Science & Engineering",
          align=WD_ALIGN_PARAGRAPH.CENTER, space_before=10, space_after=12, bold=True, size=11.5)

    if (ASSETS_DIR / "college_logo.png").exists():
        p_logo = doc.add_paragraph()
        p_logo.alignment = WD_ALIGN_PARAGRAPH.CENTER
        p_logo.paragraph_format.space_after = Pt(14)
        p_logo.add_run().add_picture(str(ASSETS_DIR / "college_logo.png"), width=Inches(1.8))

    add_p("Candidate Declaration", align=WD_ALIGN_PARAGRAPH.CENTER, space_before=10, space_after=18, bold=True, size=14)

    add_p("I hereby declare that the work presented in this project seminar report, entitled TempRAG: An Agentic Retrieval-Augmented Generation Framework with Temporal Knowledge Graph Memory for Dynamic Enterprise Environments, is my own and has not been submitted elsewhere for any other examination or award. This project is submitted in partial fulfillment of the requirements for the Degree of Bachelor of Engineering in Computer Science & Engineering, at Vasavi College of Engineering (Autonomous), Ibrahimbagh, Hyderabad – 31.",
          align=WD_ALIGN_PARAGRAPH.JUSTIFY, space_before=0, space_after=12)

    add_p("I acknowledge the guidance of my project guide, Dr. M. Jitender Reddy, and the support of my peers and faculty.",
          align=WD_ALIGN_PARAGRAPH.JUSTIFY, space_before=0, space_after=40)

    add_p("Kasireddy Manideep Reddy (1602-23-733-011)\nM Rakesh (1602-23-733-032)\nT Nirdesh (1602-23-733-025)",
          align=WD_ALIGN_PARAGRAPH.RIGHT, space_before=30, space_after=0, bold=True)

    doc.add_page_break()

    # -------------------------------------------------------------------------
    # BONAFIDE CERTIFICATE
    # -------------------------------------------------------------------------
    add_p("Vasavi College of Engineering (Autonomous)\n(Affiliated to Osmania University)\nIbrahimbagh, Hyderabad – 31\nDepartment of Computer Science & Engineering",
          align=WD_ALIGN_PARAGRAPH.CENTER, space_before=10, space_after=12, bold=True, size=11.5)

    if (ASSETS_DIR / "college_logo.png").exists():
        p_logo = doc.add_paragraph()
        p_logo.alignment = WD_ALIGN_PARAGRAPH.CENTER
        p_logo.paragraph_format.space_after = Pt(14)
        p_logo.add_run().add_picture(str(ASSETS_DIR / "college_logo.png"), width=Inches(1.8))

    add_p("Bonafide Certificate", align=WD_ALIGN_PARAGRAPH.CENTER, space_before=10, space_after=18, bold=True, size=14)

    add_p("This is to certify that the work, which is being presented in the project seminar report, entitled TempRAG: An Agentic Retrieval-Augmented Generation Framework with Temporal Knowledge Graph Memory for Dynamic Enterprise Environments, is a record of authentic work carried out by Kasireddy Manideep Reddy (1602-23-733-011), M Rakesh (1602-23-733-032), T Nirdesh (1602-23-733-025), in partial fulfillment of the requirements for the award of the Degree of Bachelor of Engineering in Computer Science & Engineering, Vasavi College of Engineering (Autonomous), Ibrahimbagh, Hyderabad – 31.",
          align=WD_ALIGN_PARAGRAPH.JUSTIFY, space_before=0, space_after=12)

    add_p("I further certify that this project is a bonafide record of the student's work, carried out under my guidance, and meets the standards required for this project seminar.",
          align=WD_ALIGN_PARAGRAPH.JUSTIFY, space_before=0, space_after=40)

    # Signature blocks
    sig_table = doc.add_table(rows=2, cols=2)
    sig_table.alignment = WD_TABLE_ALIGNMENT.CENTER
    sig_table.rows[0].cells[0].text = "Dr. M. Jitender Reddy\nAsso. Professor\nDept. of CSE"
    sig_table.rows[0].cells[1].text = "Dr. T. Adilakshmi\nProfessor & Director\nDept. of CSE"
    sig_table.rows[1].cells[1].text = "Dr. Nagaratna P. Hedge\nProfessor & HoD\nDept. of CSE"
    for r in sig_table.rows:
        for c in r.cells:
            for p in c.paragraphs:
                for run in p.runs:
                    run.font.name = 'Times New Roman'
                    run.font.size = Pt(10.5)
                    run.font.bold = True
            set_cell_borders(c)

    doc.add_page_break()

    # -------------------------------------------------------------------------
    # ABSTRACT
    # -------------------------------------------------------------------------
    add_p("Abstract", align=WD_ALIGN_PARAGRAPH.CENTER, space_before=15, space_after=18, bold=True, size=14)

    add_p("Modern AI-powered enterprise search systems rely heavily on Retrieval-Augmented Generation (RAG) to ground Large Language Models (LLMs) on corporate documents. However, enterprise knowledge bases are non-static repositories: corporate policies, executive leadership, technological architectures, operational budgets, and contractual agreements continuously evolve over time. When outdated and contemporary documents coexist within standard static vector stores, dense semantic search retrieves contradictory passages simultaneously. This limitation results in an alarming 50.0% Fact Contradiction Error Rate (FCER), introducing severe hallucinations, compliance liabilities, and temporal incoherence into enterprise decision-making. TempRAG addresses this critical gap by providing an autonomous, edge-deployable, requirement-aware Agentic RAG framework powered by Entity-Level Temporal Invalidation, Point-in-Time Subgraph Traversal, and Graph-Synchronized Vector Context Pruning.",
          space_after=8)

    add_p("The proposed framework accepts a multi-format document archive as input (.pdf, .docx, .txt, .md, .csv) and processes it through eight verification layers: multi-format parsing, temporal date detection via compiled regular expressions, semantic sliding-window chunking with source traceability metadata, structured triplet extraction (Ollama qwen2.5:3b and heuristic fallbacks), in-memory Temporal Knowledge Graph construction (NetworkX MultiDiGraph), single-state functional conflict invalidation, synchronized ChromaDB vector pruning, and deterministic temporal query routing. Each ingested fact is explicitly bounded by validity intervals [valid_from, valid_to, is_active], ensuring complete relational traceability.",
          space_after=8)

    add_p("When a new single-state relational fact arrives (such as an updated project lead or approved annual budget expansion), the entity-level conflict resolver immediately updates the predecessor active edge to inactive (is_active = False, valid_to = T_new) and synchronizes this state with ChromaDB by flagging the corresponding vector chunk as superseded. For current state queries, the vector retrieval layer deterministically prunes all superseded chunks, guaranteeing that outdated passages never enter the LLM context prompt. For historical point-in-time queries, the system traverses the exact historical subgraph snapshot valid at timestamp T, enabling deterministic temporal time-travel without hallucination.",
          space_after=8)

    add_p("The system was evaluated on a comprehensive 10-step multi-year enterprise lifecycle scenario spanning 2024 to 2026; TempRAG achieved a 0.0% Fact Contradiction Error Rate (a 50.0% absolute reduction compared to standard Vector RAG) and 100.0% temporal point-in-time retrieval accuracy, while executing 100% locally on CPU hardware with zero cloud dependencies.",
          space_after=14)

    add_p("Keywords: Pre-Deployment Verification, Temporal Knowledge Graphs, Entity-Level Invalidation, Context Pruning, Point-in-Time Traversal, NetworkX, ChromaDB, Edge AI.",
          bold=True, space_after=0)

    doc.add_page_break()

    # -------------------------------------------------------------------------
    # ACKNOWLEDGEMENTS
    # -------------------------------------------------------------------------
    add_p("Acknowledgements", align=WD_ALIGN_PARAGRAPH.CENTER, space_before=15, space_after=18, bold=True, size=14)

    add_p("We take this opportunity with pride and enormous gratitude to express our deeply embedded feeling of gratefulness to our respectable faculty, Dr. T. Jitendra Reddy, Department of Computer Science and Engineering, whose guidance was unforgettable and filled with innovative ideas and whose constructive suggestions made the presentation of this project a grand success.",
          space_after=10)

    add_p("We are thankful to Dr. T. Adilakshmi, Director of CSE & Dr. Nagaratna P. Hedge, HOD of CSE, Vasavi College and Engineering, for their constant help and encouragement during our coursework.",
          space_after=10)

    add_p("Finally, we express our heartfelt thanks to the management of Vasavi College of Engineering for providing the necessary infrastructure and support to complete this project successfully. We also convey our sincere gratitude to all faculty members, peers, and well-wishers who have directly or indirectly contributed to this work.",
          space_after=0)

    doc.add_page_break()

    # -------------------------------------------------------------------------
    # CONTENTS
    # -------------------------------------------------------------------------
    add_p("Contents", align=WD_ALIGN_PARAGRAPH.LEFT, space_before=15, space_after=14, bold=True, size=18)

    toc_items = [
        ("Candidate Declaration", "1", True, 0),
        ("Bonafide Certificate", "2", True, 0),
        ("Abstract", "3", True, 0),
        ("Acknowledgements", "4", True, 0),
        ("List of Figures", "7", True, 0),
        ("List of Tables", "8", True, 0),
        ("1  Introduction", "9", True, 0),
        ("1.1  Overview", "9", False, 1),
        ("1.2  Motivation", "10", False, 1),
        ("1.3  Problem Statement", "10", False, 1),
        ("1.4  Objectives", "11", False, 1),
        ("1.5  Scope", "11", False, 1),
        ("2  System Analysis", "13", True, 0),
        ("2.1  Existing System", "13", False, 1),
        ("2.2  Limitations of Existing System", "13", False, 1),
        ("2.3  Proposed System", "14", False, 1),
        ("2.4  Advantages of Proposed System", "14", False, 1),
        ("2.5  System Requirements", "15", False, 1),
        ("2.5.1  Hardware Requirements", "15", False, 2),
        ("2.5.2  Software Requirements", "15", False, 2),
        ("3  System Design", "16", True, 0),
        ("3.1  System Architecture", "16", False, 1),
        ("3.2  Detailed Pipeline Architecture", "17", False, 1),
        ("3.3  Working of the Proposed System", "18", False, 1),
        ("3.4  Description of Modules", "19", False, 1),
        ("3.4.1  Document Ingestion Module (document_parser.py)", "19", False, 2),
        ("3.4.2  Temporal Date Detection Module (document_parser.py)", "19", False, 2),
        ("3.4.3  Semantic Document Chunker (document_parser.py)", "19", False, 2),
        ("3.4.4  Temporal Knowledge Graph Memory (graph_memory.py)", "19", False, 2),
        ("3.4.5  Entity-Level Conflict Resolver (graph_memory.py)", "19", False, 2),
        ("3.4.6  Historical Point-in-Time Traversal Engine (graph_memory.py)", "20", False, 2),
        ("3.4.7  ChromaDB Vector Memory (vector_store.py)", "20", False, 2),
        ("3.4.8  Graph-Synchronized Vector Context Pruner (vector_store.py)", "20", False, 2),
        ("3.4.9  MiniLM Dense Embedding Engine (vector_store.py)", "20", False, 2),
        ("3.4.10  Agentic Orchestration Engine (agent_orchestrator.py)", "20", False, 2),
        ("3.4.11  Ollama LLM Reasoning & Fallback Parser (agent_orchestrator.py)", "20", False, 2),
        ("3.4.12  Temporal Query Router (agent_orchestrator.py)", "21", False, 2),
        ("3.4.13  Grounded Answer Synthesizer (agent_orchestrator.py)", "21", False, 2),
        ("3.4.14  Streamlit & Pyvis Visualization Dashboard (app.py)", "21", False, 2),
        ("3.5  Mathematical Formulation", "21", False, 1),
        ("3.5.1  Temporal Invalidation Condition", "21", False, 2),
        ("3.5.2  Point-in-Time Subgraph Snapshot at Timestamp T", "21", False, 2),
        ("3.5.3  Fact Contradiction Error Rate (FCER)", "22", False, 2),
        ("3.6  Algorithm", "22", False, 1),
        ("4  Implementation", "25", True, 0),
        ("4.1  Implementation Overview", "25", False, 1),
        ("4.2  Key Implementation Details", "25", False, 1),
        ("4.2.1  Multi-Format Document Parsing Pipeline", "25", False, 2),
        ("4.2.2  Temporal MultiDiGraph in NetworkX", "26", False, 2),
        ("4.2.3  ChromaDB Vector Synchronization and Invalidation", "26", False, 2),
        ("4.2.4  Agentic Triplet Extraction with Fallback Heuristics", "26", False, 2),
        ("4.2.5  Interactive Pyvis Web Dashboard in Streamlit", "27", False, 2),
        ("5  Results", "28", True, 0),
        ("5.1  System Screenshots", "28", False, 1),
        ("5.2  Evaluation Results", "30", False, 1),
        ("6  Conclusion and Future Work", "31", True, 0),
        ("6.1  Conclusion", "31", False, 1),
        ("6.2  Future Work", "31", False, 1),
        ("References", "33", True, 0),
    ]

    for title, page_str, is_bold, indent in toc_items:
        p = doc.add_paragraph()
        p.paragraph_format.space_before = Pt(2 if not is_bold else 5)
        p.paragraph_format.space_after = Pt(2)
        p.paragraph_format.left_indent = Inches(0.2 * indent)
        
        # Leader dots
        leader = " . " * max(1, 38 - len(title) - indent * 3)
        run_title = p.add_run(title)
        run_title.font.name = 'Times New Roman'
        run_title.font.size = Pt(10)
        run_title.font.bold = is_bold
        
        run_leader = p.add_run(leader)
        run_leader.font.name = 'Times New Roman'
        run_leader.font.size = Pt(9)
        run_leader.font.color.rgb = RGBColor(0x77, 0x77, 0x77)
        
        run_page = p.add_run(page_str)
        run_page.font.name = 'Times New Roman'
        run_page.font.size = Pt(10)
        run_page.font.bold = is_bold

    doc.add_page_break()

    # -------------------------------------------------------------------------
    # LIST OF FIGURES
    # -------------------------------------------------------------------------
    add_p("List of Figures", align=WD_ALIGN_PARAGRAPH.LEFT, space_before=15, space_after=14, bold=True, size=18)
    fig_items = [
        ("3.1  High-Level System Architecture of TempRAG", "16"),
        ("3.2  Detailed Eight-Layer Temporal Invalidation Pipeline of TempRAG", "17"),
        ("5.1  TempRAG Dashboard – Multi-Format Document Ingestion Form", "28"),
        ("5.2  Real-Time Pipeline Progress View (Batch Ingestion & Invalidation Stage)", "28"),
        ("5.3  Verification & QA View – Contradiction-Free Grounded Response", "29"),
        ("5.4  Temporal Knowledge Graph View – Interactive Pyvis Network", "29"),
        ("5.5  Memory Audit View – Synchronized Vector Store & Historical Traversal", "29"),
    ]
    for title, page_str in fig_items:
        p = doc.add_paragraph()
        p.paragraph_format.space_before = Pt(3)
        p.paragraph_format.space_after = Pt(3)
        leader = " . " * max(1, 36 - len(title))
        r1 = p.add_run(title)
        r1.font.bold = False
        r2 = p.add_run(leader)
        r2.font.color.rgb = RGBColor(0x77, 0x77, 0x77)
        r3 = p.add_run(page_str)

    doc.add_page_break()

    # -------------------------------------------------------------------------
    # LIST OF TABLES
    # -------------------------------------------------------------------------
    add_p("List of Tables", align=WD_ALIGN_PARAGRAPH.LEFT, space_before=15, space_after=14, bold=True, size=18)
    table_items = [
        ("2.1  Hardware Requirements", "15"),
        ("2.2  Software Requirements", "15"),
        ("5.1  TempRAG Evaluation Results on Multi-Year Enterprise Lifecycle", "30"),
    ]
    for title, page_str in table_items:
        p = doc.add_paragraph()
        p.paragraph_format.space_before = Pt(3)
        p.paragraph_format.space_after = Pt(3)
        leader = " . " * max(1, 36 - len(title))
        r1 = p.add_run(title)
        r2 = p.add_run(leader)
        r2.font.color.rgb = RGBColor(0x77, 0x77, 0x77)
        r3 = p.add_run(page_str)

    doc.add_page_break()

    # -------------------------------------------------------------------------
    # CHAPTER 1: INTRODUCTION
    # -------------------------------------------------------------------------
    add_chapter_title("CHAPTER 1", "Introduction")

    add_heading2("1.1  Overview")
    add_p("Retrieval-Augmented Generation (RAG) has rapidly become the cornerstone architecture for grounding Large Language Models (LLMs) on private enterprise data. By indexing corporate document repositories into dense vector databases such as ChromaDB or Pinecone, RAG frameworks retrieve semantically relevant context passages to constrain LLM generation, thereby substantially reducing ungrounded hallucinations. However, enterprise knowledge bases are not static repositories; they represent rapidly evolving environments where business strategies, organizational structures, technology stacks, operational budgets, and contractual policies change continuously across fiscal years.")

    add_p("TempRAG (Temporal Knowledge Graph Agentic RAG) is a specialized framework designed to autonomously manage, invalidate, and reason over continuously evolving enterprise knowledge bases. The system accepts a multi-format document archive as input (.pdf, .docx, .txt, .md, .csv), runs them through a structured eight-layer temporal verification pipeline, and produces an explainable, zero-contradiction response across both current and historical points in time.")

    add_p("The pipeline integrates deterministic, fine-grained relational graph structures—implemented via NetworkX Directed MultiGraphs (MultiDiGraph) operating in-memory—with embedded dense vector memory (ChromaDB) and an agentic orchestrator powered by local small language models (Ollama qwen2.5:3b) supported by robust heuristic fallback parsers. This hybrid design ensures that when contemporary corporate updates contradict superseded historical records, the conflicting predecessor edges are mathematically expired in RAM and pruned from vector search spaces, ensuring that enterprise decision-making remains grounded in objective, temporally valid truth rather than stale data contamination.")

    add_heading2("1.2  Motivation")
    add_p("The widespread deployment of standard vector-only RAG systems in dynamic corporate settings introduces an alarming operational vulnerability. Knowledge workers and executives who rely on standard RAG pipelines without explicit temporal invalidation risk executing high-stakes decisions based on:")

    doc.add_paragraph("• Contradictory leadership facts where both a retired executive and an active project lead are returned simultaneously.", style='List Bullet')
    doc.add_paragraph("• Outdated operational budgets that fail to reflect approved multi-million-dollar board expansions.", style='List Bullet')
    doc.add_paragraph("• Deprecated technology stacks that misguide engineering teams into building on decommissioned databases or frameworks.", style='List Bullet')
    doc.add_paragraph("• Expired contractual clauses or regulatory compliance policies that introduce severe legal exposure.", style='List Bullet')
    doc.add_paragraph("• Irrecoverable historical states where past audits cannot deterministically reconstruct what was true at a specific calendar date.", style='List Bullet')

    add_p("Existing open-source tools such as LangChain or standard ChromaDB treat document chunks as static, permanent embeddings. They provide no native mechanism to invalidate specific relational assertions without deleting entire underlying documents. TempRAG bridges this critical gap by orchestrating entity-level temporal invalidation with synchronized vector context pruning in a lightweight, 100% local CPU-deployable architecture.")

    add_heading2("1.3  Problem Statement")
    add_p("Dynamic enterprise knowledge cannot be treated as static text passages without incurring catastrophic semantic clashes. Current RAG methodologies suffer from the following fundamental limitations:")

    doc.add_paragraph("1. Siloed Vector Search: Dense vector similarity matches queries against all indexed passages purely based on semantic proximity, completely oblivious to chronology, resulting in a 50.0% Fact Contradiction Error Rate.", style='List Number')
    doc.add_paragraph("2. Absence of Entity-Level Invalidation: Updating a single organizational fact (e.g., project leadership) traditionally requires re-indexing or deleting the entire historical document, destroying valuable corporate audit trails.", style='List Number')
    doc.add_paragraph("3. Inability to Perform Point-in-Time Auditing: Standard systems cannot deterministically reconstruct the knowledge state at a historical timestamp T, making regulatory compliance reviews unreliable.", style='List Number')

    add_p("The problem addressed in this project is to develop an autonomous agentic framework that seamlessly combines temporal knowledge graphs with dense vector retrieval to eliminate stale fact contamination, guarantee zero-contradiction generation, and support deterministic historical point-in-time traversal.")

    add_heading2("1.4  Objectives")
    add_p("The primary objectives of the TempRAG project are:")

    doc.add_paragraph("1. To design and implement a multi-format document parsing engine supporting PDF, DOCX, TXT, MD, and CSV files with automatic temporal date detection.", style='List Number')
    doc.add_paragraph("2. To construct an in-memory Temporal Knowledge Graph (T-KG) using NetworkX MultiDiGraph that explicitly tracks validity intervals [valid_from, valid_to, is_active].", style='List Number')
    doc.add_paragraph("3. To develop a functional conflict resolver that detects single-state relational collisions (such as LEAD_BY or BUDGET) and automatically invalidates predecessor edges upon arrival of newer facts.", style='List Number')
    doc.add_paragraph("4. To engineer a synchronized vector context pruning mechanism in ChromaDB that marks superseded chunks with is_superseded = True to block them from active retrieval.", style='List Number')
    doc.add_paragraph("5. To integrate an agentic orchestration layer combining Ollama (qwen2.5:3b) with rule-based heuristic fallback parsers for resilient local execution.", style='List Number')
    doc.add_paragraph("6. To implement a dual-mode temporal query engine capable of deterministic routing between PRESENT active facts and HISTORICAL point-in-time snapshots at timestamp T.", style='List Number')
    doc.add_paragraph("7. To eliminate temporal hallucinations, achieving a 0.0% Fact Contradiction Error Rate (FCER) on sequential enterprise timelines.", style='List Number')
    doc.add_paragraph("8. To create an interactive Streamlit web dashboard with real-time Pyvis physics-based network visualization, distinguishing active facts (green) from superseded audit trails (red dashed).", style='List Number')
    doc.add_paragraph("9. To ensure 100% local edge deployability on commodity CPU hardware without cloud API dependencies or expensive GPU requirements.", style='List Number')

    add_heading2("1.5  Scope")
    add_p("TempRAG is scoped to ingest, organize, and query unstructured and semi-structured enterprise documentation across modern and legacy document formats. The framework focuses on enterprise domains characterized by frequent operational updates, including corporate governance, software architecture specifications, project lifecycle management, and financial budget tracking. The scope includes:")

    doc.add_paragraph("• Automated ingestion and extraction of text, headings, and tables from PDF, DOCX, Markdown, plain text, and CSV files.", style='List Bullet')
    doc.add_paragraph("• Heuristic and regex-based date parsing converting diverse calendar formats into standardized ISO-8601 timestamps (YYYY-MM-DD).", style='List Bullet')
    doc.add_paragraph("• Entity-level relationship modeling across core enterprise predicates (LEAD_BY, BUDGET, TECH_STACK, STATUS, OFFICE_LOCATION).", style='List Bullet')
    doc.add_paragraph("• Fine-grained edge invalidation and temporal lifecycle management in RAM graph memory.", style='List Bullet')
    doc.add_paragraph("• Metadata-driven context pruning in ChromaDB embedded vector memory.", style='List Bullet')
    doc.add_paragraph("• Dense semantic embeddings using sentence-transformers (all-MiniLM-L6-v2) running entirely on CPU.", style='List Bullet')
    doc.add_paragraph("• Interactive graph visualization with dynamic edge filtering (All Edges, Active Only, Superseded Only, Entity Focus).", style='List Bullet')
    doc.add_paragraph("• Automated quantitative benchmark evaluation comparing standard RAG against the proposed temporal memory architecture.", style='List Bullet')

    add_p("Out of scope: Optical Character Recognition (OCR) for degraded physical scans, real-time audio/voice ingestion streams, and distributed multi-node graph cluster orchestration across external data centers.",
          space_before=6)

    doc.add_page_break()

    # -------------------------------------------------------------------------
    # CHAPTER 2: SYSTEM ANALYSIS
    # -------------------------------------------------------------------------
    add_chapter_title("CHAPTER 2", "System Analysis")

    add_heading2("2.1  Existing System")
    add_p("Current approaches to enterprise document search and RAG systems rely primarily on static vector databases and unversioned semantic indices:")

    doc.add_paragraph("• Standard Vector RAG (LangChain, LlamaIndex, Pinecone, Weaviate): Documents are partitioned into fixed-size chunks, embedded as dense vectors, and retrieved via cosine similarity. They operate without relational schemas or temporal metadata.", style='List Bullet')
    doc.add_paragraph("• GraphRAG (Microsoft GraphRAG, Neo4j Vector): Constructs knowledge graphs and entity communities to capture hierarchical relationships, but represents edges statically without temporal validity intervals or automatic functional invalidation.", style='List Bullet')
    doc.add_paragraph("• Keyword & Lexical Search (Elasticsearch, BM25): Matches surface-level keywords without understanding semantic context, temporal precedence, or entity state changes.", style='List Bullet')
    doc.add_paragraph("• Cloud LLMs with Context Stuffing (ChatGPT, Claude): Relies on uploading multiple document files directly into the prompt context window, passing the burden of resolving temporal contradictions entirely to the stochastic attention mechanism of the model.", style='List Bullet')

    add_heading2("2.2  Limitations of Existing System")
    doc.add_paragraph("1. Stale Data Contamination: When a new document arrives, older conflicting passages remain in the vector index. Both chunks are retrieved, causing the LLM to hallucinate or generate contradictory answers in 50% of multi-year queries.", style='List Number')
    doc.add_paragraph("2. Absence of Fine-Grained Invalidation: Existing systems cannot expire a single predicate (e.g., leadership transition) without purging or re-indexing the entire document, destroying historical provenance.", style='List Number')
    doc.add_paragraph("3. No Historical Point-in-Time Traversal: Standard RAG cannot answer what the valid state was at a past date T; it either retrieves the latest facts or mixes past and present arbitrarily.", style='List Number')
    doc.add_paragraph("4. Context Window Token Waste: Stuffing multiple superseded versions of documents into the prompt consumes thousands of unnecessary tokens, driving up latency and operational costs.", style='List Number')
    doc.add_paragraph("5. Cloud Privacy & Hardware Barriers: Most advanced GraphRAG solutions require commercial cloud APIs (OpenAI) and dedicated GPU infrastructure, making them unsuitable for privacy-restricted, air-gapped enterprise environments.", style='List Number')

    add_heading2("2.3  Proposed System")
    add_p("TempRAG proposes a Requirement-Aware, Evidence-Driven, Temporal Knowledge Graph RAG Framework governed by the following core design principles:")

    doc.add_paragraph("• Dual-Memory Synchronization: Relational knowledge is modeled as a temporal graph in RAM (NetworkX MultiDiGraph), while passage semantics are stored in an embedded vector database (ChromaDB) linked via unique chunk identifiers.", style='List Bullet')
    doc.add_paragraph("• Entity-Level Temporal Invalidation: Facts are represented as time-bounded edges: (u, v, predicate, valid_from, valid_to, is_active). Conflicting single-state updates automatically expire predecessor edges in memory.", style='List Bullet')
    doc.add_paragraph("• Synchronized Vector Context Pruning: When an edge is invalidated in the graph, its corresponding vector passage is flagged as superseded and excluded from active retrieval spaces.", style='List Bullet')
    doc.add_paragraph("• Deterministic Temporal Query Routing: Current queries filter exclusively for active facts; historical queries reconstruct the exact point-in-time subgraph snapshot at timestamp T.", style='List Bullet')

    add_heading2("2.4  Advantages of Proposed System")
    doc.add_paragraph("1. Zero Fact Contradictions (0.0% FCER): Complete elimination of stale chunk contamination during current state question answering.", style='List Number')
    doc.add_paragraph("2. Deterministic Historical Time-Travel: Audits can query any past date T and retrieve the exact corporate reality valid at that time.", style='List Number')
    doc.add_paragraph("3. 100% Local & Edge Deployable: Runs entirely on CPU hardware with zero external API keys, cloud subscriptions, or GPU dependencies.", style='List Number')
    doc.add_paragraph("4. Full Visual Audit Trail: Interactive Pyvis graph visually distinguishes active facts (solid green) from superseded history (dashed red).", style='List Number')
    doc.add_paragraph("5. Multi-Format Ingestion: Native parsing of PDF, Word (DOCX), Markdown, plain text, and tabular CSV files in memory.", style='List Number')
    doc.add_paragraph("6. Token Efficiency: Pruned context reduces prompt token inflation by up to 90% for factual entity queries.", style='List Number')
    doc.add_paragraph("7. Resilient Fallback Architecture: Seamlessly transitions to deterministic heuristic extraction if local Ollama services are offline.", style='List Number')

    add_heading2("2.5  System Requirements")
    add_heading3("2.5.1  Hardware Requirements")
    add_p("Table 2.1: Hardware Requirements", align=WD_ALIGN_PARAGRAPH.CENTER, size=10)
    hw_data = [
        ["Processor", "2.0 GHz dual-core (Intel/AMD)", "3.0 GHz quad-core or higher (Intel i5/i7/Apple Silicon)"],
        ["RAM", "8 GB", "16 GB or higher"],
        ["Disk Space", "5 GB free space", "20 GB SSD (for vector embeddings & model caches)"],
        ["GPU", "Not Required (100% CPU Execution)", "Optional CUDA GPU (accelerates Ollama if present)"],
        ["Network", "Not Required (Fully Offline / Air-Gapped)", "Localhost network loopback for Streamlit & Ollama"],
        ["Display", "1280 × 720 resolution", "1920 × 1080 Full HD (for Pyvis interactive graph)"],
    ]
    add_booktabs_table(doc, ["Component", "Minimum", "Recommended"], hw_data, [Inches(1.5), Inches(2.2), Inches(2.5)])

    add_heading3("2.5.2  Software Requirements")
    add_p("Table 2.2: Software Requirements", align=WD_ALIGN_PARAGRAPH.CENTER, size=10)
    sw_data = [
        ["Operating System", "Windows 10/11, macOS 12+, Ubuntu 22.04+ LTS"],
        ["Programming Language", "Python 3.11, 3.12, or 3.14"],
        ["Graph Engine", "NetworkX 3.6+ (In-Memory MultiDiGraph)"],
        ["Vector Store", "ChromaDB 1.5+ (Embedded SQLite Vector Engine)"],
        ["Embedding Model", "SentenceTransformers 6.0+ (all-MiniLM-L6-v2, 384-dim)"],
        ["LLM Inference Engine", "Ollama (qwen2.5:3b) + Deterministic Heuristic Fallback"],
        ["Document Parsers", "pypdf 6.19+, python-docx 1.2+, csv (standard library)"],
        ["Frontend Dashboard", "Streamlit 1.63+ (Python Web Framework)"],
        ["Graph Visualization", "Pyvis 0.3.2 (vis.js HTML5 Physics Engine)"],
        ["Version Control", "Git & GitHub"],
        ["Development Environment", "Visual Studio Code / PyCharm / Antigravity IDE"],
    ]
    add_booktabs_table(doc, ["Component", "Specification"], sw_data, [Inches(2.2), Inches(4.0)])

    doc.add_page_break()

    # -------------------------------------------------------------------------
    # CHAPTER 3: SYSTEM DESIGN
    # -------------------------------------------------------------------------
    add_chapter_title("CHAPTER 3", "System Design")

    add_heading2("3.1  System Architecture")
    add_p("TempRAG follows a modular, layered architecture consisting of three primary subsystems: the Multi-Format Ingestion & Parsing Subsystem, the Dual Synchronized Memory Core (T-KG + ChromaDB), and the Temporal Query & Grounded Synthesis Engine. Figure 3.1 presents the high-level system architecture.")

    add_figure(ASSETS_DIR / "figure_3_1.png", "Figure 3.1: High-Level System Architecture of TempRAG")

    add_p("The architecture operates as follows:")
    doc.add_paragraph("• Input Layer: Receives diverse enterprise documents (.pdf, .docx, .txt, .md, .csv) via drag-and-drop or batch directory loading.", style='List Bullet')
    doc.add_paragraph("• Parsing & Chunking: Extracts text passages, detects temporal dates (ISO and textual), and attaches source file traceability metadata.", style='List Bullet')
    doc.add_paragraph("• Dual Memory Core: Simultaneously synchronizes relational triplets in a NetworkX graph with dense vector chunks in ChromaDB, executing entity-level functional conflict invalidation in real time.", style='List Bullet')

    add_heading2("3.2  Detailed Pipeline Architecture")
    add_p("Figure 3.2 illustrates the detailed eight-layer temporal invalidation pipeline. Each layer is implemented as an independent Python module, enabling modular testing, tool replacement, or pipeline extension without modifying the orchestrator core.")

    add_figure(ASSETS_DIR / "figure_3_2.png", "Figure 3.2: Detailed Eight-Layer Temporal Invalidation Pipeline of TempRAG")

    add_p("The eight pipeline layers execute in a synchronized sequence:")
    doc.add_paragraph("1. Document Ingestion: Multi-format file decoding and structured section partitioning.", style='List Number')
    doc.add_paragraph("2. Temporal Date Detection: Regex extraction of calendar dates and ISO timestamps.", style='List Number')
    doc.add_paragraph("3. Triplet Extraction: LLM or heuristic identification of subject-predicate-object triples.", style='List Number')
    doc.add_paragraph("4. T-KG Graph Ingestion: Relational edge insertion with validity intervals.", style='List Number')
    doc.add_paragraph("5. Conflict Invalidation: Single-state collision detection and active edge expiration.", style='List Number')
    doc.add_paragraph("6. Vector Context Pruning: Synchronization of invalidation state with ChromaDB chunks.", style='List Number')
    doc.add_paragraph("7. Temporal Query Engine: Intent-aware routing (Current vs. Historical at timestamp T).", style='List Number')
    doc.add_paragraph("8. Grounded Synthesis & Viz: Contradiction-free answer synthesis and Pyvis graph rendering.", style='List Number')

    add_heading2("3.3  Working of the Proposed System")
    add_p("The TempRAG pipeline processes submitted enterprise documents through the following sequential stages:")

    stages = [
        "Document Ingestion: The user uploads enterprise documents (.pdf, .docx, .txt, .md, .csv) via the Streamlit web dashboard. In-memory buffers or file streams are loaded without requiring temporary disk writes.",
        "Format-Specific Parsing: The DocumentParser routes the buffer to the corresponding parser (pypdf for PDF page streams, python-docx for headings and tables, csv.reader for tabular records, and encoding-aware decoders for text and markdown).",
        "Temporal Date Extraction: Text passages are analyzed using compiled regular expressions to identify explicit ISO dates (YYYY-MM-DD), month-day-year textual patterns, or annual numbers, standardizing all facts to a validated calendar date.",
        "Semantic Chunking: DocumentChunker splits long sections into sliding windows (max 500 characters, 60-character overlap) while embedding comprehensive metadata: chunk_id, source_file, section, and detected timestamp.",
        "Triplet Extraction: AgenticOrchestrator submits each chunk to Ollama (qwen2.5:3b) with a structured JSON schema prompt to extract relational triplets: (subject, predicate, object). If Ollama is offline, the rule-based heuristic extractor automatically activates.",
        "Temporal Graph Ingestion: Each triplet is ingested into TemporalKnowledgeGraph as an edge with properties: valid_from = doc_timestamp, valid_to = 'PRESENT', and is_active = True.",
        "Functional Conflict Detection: For single-state predicates (e.g., LEAD_BY, BUDGET, TECH_STACK, OFFICE_LOCATION, STATUS), the graph searches for existing active edges with identical subjects and predicates.",
        "Edge Invalidation: When an existing active predecessor is found, the system invalidates it by updating is_active = False and capping valid_to with the incoming fact's timestamp.",
        "Vector Store Synchronization: The orchestrator notifies ChromaMemory of the invalidated fact. The corresponding vector chunk is flagged with is_superseded = True.",
        "Dense Vector Indexing: The new passage is encoded into a 384-dimensional embedding via all-MiniLM-L6-v2 and stored in ChromaDB with is_superseded = False.",
        "Temporal Query Intent Detection: When a query arrives, the Temporal Query Router determines whether the user is seeking the CURRENT state or a HISTORICAL point in time.",
        "Synchronized Context Pruning: For CURRENT queries, ChromaDB retrieves passages while filtering where={'is_superseded': False}, blocking stale passages from the context.",
        "Point-in-Time Subgraph Reconstruction: For HISTORICAL queries targeting date T, the graph reconstructs the exact snapshot where valid_from <= T < valid_to.",
        "Grounded Answer Synthesis: The orchestrator synthesizes a clean, contradiction-free response with explicit entity attributions and renders the interactive Pyvis graph."
    ]
    for s in stages:
        doc.add_paragraph(s, style='List Number')

    add_heading2("3.4  Description of Modules")
    modules = [
        ("3.4.1  Document Ingestion Module (document_parser.py)",
         "Handles multi-format document ingestion from in-memory file buffers and local disk paths. Employs format-specific handlers: pypdf for PDF page extraction, python-docx for Word document headings, paragraphs, and tables, and multi-encoding fallback decoders (UTF-8, UTF-8-SIG, Latin-1, CP1252) for plain text and Markdown."),
        ("3.4.2  Temporal Date Detection Module (document_parser.py)",
         "Scans passage text using compiled regular expressions to detect ISO dates (\\b\\d{4}[-/]\\d{2}[-/]\\d{2}\\b), textual dates ('January 15, 2024', '15 Jan 2024'), and isolated years. Standardizes all dates into YYYY-MM-DD format with fallback to document creation timestamps."),
        ("3.4.3  Semantic Document Chunker (document_parser.py)",
         "Partitions parsed sections into semantic passages retaining complete provenance metadata: chunk_id, source_file, file_type, file_size, section_or_page, and chunk_index, ensuring end-to-end traceability from retrieved answers back to originating source files."),
        ("3.4.4  Temporal Knowledge Graph Memory (graph_memory.py)",
         "Maintains an in-memory NetworkX MultiDiGraph where nodes represent entities (projects, personnel, budgets, technologies) and directed multi-edges store fine-grained temporal properties: predicate, valid_from, valid_to, is_active, and conflict_flag."),
        ("3.4.5  Entity-Level Conflict Resolver (graph_memory.py)",
         "Enforces single-state functional constraints. When fact (u, r, v') arrives with timestamp T_new, any existing edge (u, r, v) where is_active == True is automatically expired: is_active is set to False and valid_to is capped at T_new."),
        ("3.4.6  Historical Point-in-Time Traversal Engine (graph_memory.py)",
         "Provides the query_temporal_subgraph(entity, query_timestamp) method. Reconstructs the exact historical topology valid at timestamp T by filtering edges satisfying valid_from <= T < valid_to, enabling deterministic time-travel auditing."),
        ("3.4.7  ChromaDB Vector Memory (vector_store.py)",
         "Embedded vector database running locally in-process via SQLite. Stores document chunk embeddings and rich metadata payloads: chunk_id, source_file, timestamp, and the critical is_superseded boolean flag."),
        ("3.4.8  Graph-Synchronized Vector Context Pruner (vector_store.py)",
         "Synchronizes edge invalidation with the vector store. When an edge is expired, invalidate_chunks_by_predicate() updates matching chunks to is_superseded = True. Active search queries filter where={'is_superseded': False} to completely block stale passages."),
        ("3.4.9  MiniLM Dense Embedding Engine (vector_store.py)",
         "Utilizes sentence-transformers/all-MiniLM-L6-v2 running on CPU hardware. Transforms text passages into 384-dimensional dense vectors with high cosine semantic fidelity, requiring zero external cloud API calls."),
        ("3.4.10  Agentic Orchestration Engine (agent_orchestrator.py)",
         "Coordinates the entire lifecycle: multi-file batch ingestion, conflict resolution, vector synchronization, temporal query intent routing, and grounded response synthesis."),
        ("3.4.11  Ollama LLM Reasoning & Fallback Parser (agent_orchestrator.py)",
         "Interfaces with locally hosted Ollama instances (qwen2.5:3b) via REST API. Incorporates health-check caching and seamless transition to a rule-based regex heuristic extractor if Ollama is unavailable, guaranteeing uninterrupted offline operation."),
        ("3.4.12  Temporal Query Router (agent_orchestrator.py)",
         "Parses user queries for temporal intent using regex keywords ('currently', 'now', 'in 2024', 'past'). Routes current queries to active graph edges and pruned vectors; routes historical queries to the point-in-time subgraph engine."),
        ("3.4.13  Grounded Answer Synthesizer (agent_orchestrator.py)",
         "Assembles retrieved graph facts and pruned vector chunks into a concise, contradiction-free natural language answer. Directly attributes entities and temporal validity ranges, eliminating model hallucination."),
        ("3.4.14  Streamlit & Pyvis Visualization Dashboard (app.py)",
         "Modern web interface built with Streamlit and Pyvis. Features drag-and-drop ingestion, interactive physics-based network visualization, real-time edge filtering (Show All, Active Only, Superseded Only), and an interactive temporal QA chat interface.")
    ]
    for h_text, b_text in modules:
        add_heading3(h_text)
        add_p(b_text)

    add_heading2("3.5  Mathematical Formulation")
    add_heading3("3.5.1  Temporal Invalidation Condition")
    add_p("Let G = (V, E) be a directed multigraph where each edge e in E is defined by the tuple:")
    add_p("e = (u, v, r, t_start, t_end, a)                                                                 (3.1)", align=WD_ALIGN_PARAGRAPH.CENTER, italic=True)
    add_p("where u, v in V are entity nodes, r is the relation predicate, t_start = valid_from, t_end = valid_to, and a in {True, False} indicates active status. For single-state functional relationships, when a new fact e' = (u, v', r, t', PRESENT, True) is ingested at timestamp t' > t_start, the predecessor edge is invalidated according to:")
    add_p("a(e) <- False,   t_end(e) <- t'   for all e in E s.t. src(e)=u, rel(e)=r, a(e)=True               (3.2)", align=WD_ALIGN_PARAGRAPH.CENTER, italic=True)

    add_heading3("3.5.2  Point-in-Time Subgraph Snapshot at Timestamp T")
    add_p("The historical point-in-time subgraph G_T = (V_T, E_T) at an arbitrary historical evaluation timestamp T is deterministically reconstructed by selecting the edge subset:")
    add_p("E_T = { e in E | t_start(e) <= T < t_end(e) }                                                (3.3)", align=WD_ALIGN_PARAGRAPH.CENTER, italic=True)
    add_p("where t_end(e) is treated as infinity if t_end(e) = PRESENT. This guarantees zero temporal ambiguity for retrospective enterprise audits.")

    add_heading3("3.5.3  Fact Contradiction Error Rate (FCER)")
    add_p("The Fact Contradiction Error Rate (FCER) measures the proportion of evaluation queries where an outdated or contradictory fact contaminates the retrieved answer:")
    add_p("FCER = [ (1 / N) * sum( I(Answer_i intersect F_stale != empty) ) ] * 100%                    (3.4)", align=WD_ALIGN_PARAGRAPH.CENTER, italic=True)
    add_p("where N is the total number of evaluation queries, I(.) is the indicator function, and F_stale is the set of invalidated historical facts. TempRAG mathematically ensures FCER = 0.0% through synchronized vector context pruning.")

    add_heading2("3.6  Algorithm")
    add_p("Listing 3.1 outlines the complete TempRAG Pipeline Orchestration Algorithm.")

    alg_code = """1  Algorithm : TempRAG Pipeline Orchestration Algorithm
2  
3  Input : document_files (List of (name, bytes)), user_query, query_timestamp
4  Output : GroundedResponse (answer, temporal_mode, graph_facts, source_citations)
5  
6  BEGIN
7    # Stage 1-4: Document Ingestion, Parsing & Date Detection
8    FOR EACH (filename, file_bytes) IN document_files DO
9      parsed_doc <- DocumentParser.parse(file_bytes, filename)
10     chunks <- DocumentChunker.chunk_document(parsed_doc)
11 
12     # Stage 5-7: Triplet Extraction & Temporal Graph Ingestion
13     FOR EACH chunk IN chunks DO
14       triplets <- extract_triplets(chunk.text, chunk.timestamp)
15       FOR EACH (subj, pred, obj, ts) IN triplets DO
16         # Stage 8: Functional Conflict Resolution in RAM
17         conflicts <- graph_memory.find_active_edges(subj, pred)
18         IF conflicts THEN
19           FOR EACH old_edge IN conflicts DO
20             old_edge.is_active <- False
21             old_edge.valid_to <- ts
22             # Stage 9: Synchronize Invalidation with ChromaDB
23             vector_store.mark_superseded(subj, pred, old_edge.object)
24           END FOR
25         END IF
26         graph_memory.add_edge(subj, pred, obj, valid_from=ts, valid_to="PRESENT", active=True)
27       END FOR
28       # Stage 10: Store Chunk Embedding in ChromaDB
29       vector_store.upsert_chunk(chunk.id, chunk.text, chunk.metadata, is_superseded=False)
30     END FOR
31   END FOR
32   # Stage 11: Temporal Intent Routing
33   temporal_mode, target_ts <- detect_temporal_intent(user_query, query_timestamp)
34   IF temporal_mode == "CURRENT" THEN
35     # Stage 12: Current Mode -> Active Graph Facts & Pruned Vectors
36     relevant_facts <- graph_memory.get_active_triplets()
37     retrieved_chunks <- vector_store.search(user_query, include_superseded=False, top_k=3)
38   ELSE
39     # Stage 13: Historical Mode -> Point-in-Time Subgraph Snapshot at target_ts
40     relevant_facts <- graph_memory.query_temporal_subgraph(target_ts)
41     retrieved_chunks <- vector_store.search_historical(user_query, target_ts, top_k=3)
42   END IF
43   # Stage 14: Grounded Synthesis
44   answer <- synthesize_grounded_answer(user_query, relevant_facts, retrieved_chunks, temporal_mode)
45   RETURN GroundedResponse(answer, temporal_mode, relevant_facts, retrieved_chunks)
46 END"""
    p_box = doc.add_paragraph()
    p_box.paragraph_format.space_before = Pt(6)
    p_box.paragraph_format.space_after = Pt(6)
    run_box = p_box.add_run(alg_code)
    run_box.font.name = 'Courier New'
    run_box.font.size = Pt(8)
    add_p("Listing 3.1: TempRAG Pipeline Orchestration Algorithm", align=WD_ALIGN_PARAGRAPH.CENTER, size=10)

    doc.add_page_break()

    # -------------------------------------------------------------------------
    # CHAPTER 4: IMPLEMENTATION
    # -------------------------------------------------------------------------
    add_chapter_title("CHAPTER 4", "Implementation")

    add_heading2("4.1  Implementation Overview")
    add_p("TempRAG is implemented as a full-stack local web application with two primary components:")
    doc.add_paragraph("• Backend: A Python application containing the multi-format parsing pipeline, in-memory Temporal Knowledge Graph (NetworkX), vector database layer (ChromaDB), and agentic orchestrator modules.", style='List Bullet')
    doc.add_paragraph("• Frontend: A Streamlit 1.63 web dashboard providing the document submission interface, real-time batch ingestion monitor, and interactive Pyvis network visualizer.", style='List Bullet')

    add_p("The backend repository is structured as follows:")
    doc.add_paragraph("• document_parser.py: Universal document parser and sliding-window chunker supporting PDF, DOCX, TXT, Markdown, and CSV file formats.", style='List Bullet')
    doc.add_paragraph("• graph_memory.py: In-memory temporal knowledge graph implementation using NetworkX MultiDiGraph with functional conflict invalidation and point-in-time traversal.", style='List Bullet')
    doc.add_paragraph("• vector_store.py: Local vector memory wrapper around ChromaDB and sentence-transformers/all-MiniLM-L6-v2 with synchronized context pruning.", style='List Bullet')
    doc.add_paragraph("• agent_orchestrator.py: Coordination engine handling triplet extraction (Ollama qwen2.5:3b + heuristic fallback), dual-memory routing, and answer synthesis.", style='List Bullet')
    doc.add_paragraph("• app.py: Streamlit interactive web dashboard featuring drag-and-drop document upload, real-time memory metrics, and physics-driven Pyvis graph visualization.", style='List Bullet')
    doc.add_paragraph("• benchmark_eval.py: Automated 10-step sequential evaluation harness measuring Fact Contradiction Error Rate, precision, and token savings.", style='List Bullet')

    add_heading2("4.2  Key Implementation Details")
    add_heading3("4.2.1  Multi-Format Document Parsing Pipeline")
    add_p("The DocumentParser class inspects incoming file buffers and dynamically selects the optimal extraction strategy. For PDF files, pypdf extracts text streams across sequential pages while preserving whitespace. For Word (.docx) documents, python-docx parses paragraphs, heading hierarchies, and embedded table structures. For tabular CSV files, the parser transforms each record into a human-readable structured passage ('Project: Project Alpha, Metric: BUDGET, Amount: $2.5M, Date: 2025-01-10').")

    add_heading3("4.2.2  Temporal MultiDiGraph in NetworkX")
    add_p("The TemporalKnowledgeGraph leverages NetworkX's MultiDiGraph data structure to represent corporate entities as nodes and multi-edges as temporal relational assertions. Unlike simple directed graphs, a MultiDiGraph permits multiple directed edges between the same entity pair (e.g., Project Alpha having multiple LEAD_BY edges over time). Each edge dictionary explicitly stores valid_from, valid_to, is_active, and conflict_flag. Point-in-time queries traverse the graph in O(|E|) time in RAM, executing in sub-millisecond latency.")

    add_heading3("4.2.3  ChromaDB Vector Synchronization and Invalidation")
    add_p("ChromaMemory initializes a persistent or ephemeral ChromaDB collection embedding text using all-MiniLM-L6-v2. When the graph memory detects that an edge (e.g., Alice as lead) has been invalidated by a 2026 update, invalidate_chunks_by_predicate() queries the collection for passages matching the outdated entity pair and updates their metadata payload to {'is_superseded': True}. During current state retrieval, the query vector executes:")

    code_snip = "collection.query(\n  query_texts=[query],\n  n_results=top_k,\n  where={'is_superseded': False}\n)"
    p_snip = doc.add_paragraph()
    p_snip.paragraph_format.space_before = Pt(4)
    p_snip.paragraph_format.space_after = Pt(4)
    r_snip = p_snip.add_run(code_snip)
    r_snip.font.name = 'Courier New'
    r_snip.font.size = Pt(8.5)

    add_p("This metadata condition mathematically excludes superseded passages from the nearest-neighbor candidate set at the index level, preventing contaminated text from ever reaching the language model prompt.")

    add_heading3("4.2.4  Agentic Triplet Extraction with Fallback Heuristics")
    add_p("The AgenticOrchestrator queries local Ollama instances (qwen2.5:3b) with a few-shot JSON prompt to extract relational assertions. To guarantee uninterrupted execution in resource-constrained or air-gapped environments where Ollama may be inactive, the orchestrator includes a compiled regex heuristic parser (_heuristic_extract_triplets). The heuristic extractor matches enterprise patterns for leadership ('appointed X as lead', 'X replaced Y as lead'), budgets ('budget increased to $X'), tech stacks ('tech stack migrated to X'), locations ('office moved to X'), and operational statuses ('status changed to X').")

    add_heading3("4.2.5  Interactive Pyvis Web Dashboard in Streamlit")
    add_p("The frontend is developed using Streamlit 1.63 and styled with custom glassmorphism CSS. The interactive graph visualization renders NetworkX graph memory using Pyvis and vis.js physics solvers. Active edges are rendered in solid emerald green (#2E7D32) with arrow heads, while superseded edges are styled as dashed crimson lines (#D32F2F) with explicit '(OUTDATED)' hover labels. Nodes are color-coded by category (blue for projects, green for people, gold for budgets, purple for tech stacks). Users can drag nodes, zoom in, and apply live filters (Show All, Active Only, Superseded Only, or Focus on a specific entity).")

    doc.add_page_break()

    # -------------------------------------------------------------------------
    # CHAPTER 5: RESULTS
    # -------------------------------------------------------------------------
    add_chapter_title("CHAPTER 5", "Results")

    add_heading2("5.1  System Screenshots")
    add_p("The following screenshots demonstrate the TempRAG web application running against multi-year enterprise lifecycle documentation.")

    add_figure(ASSETS_DIR / "figure_5_1.png", "Figure 5.1: TempRAG Dashboard – Multi-Format Document Ingestion Form")
    add_figure(ASSETS_DIR / "figure_5_2.png", "Figure 5.2: Real-Time Pipeline Progress View (Batch Ingestion & Invalidation Stage)")
    add_figure(ASSETS_DIR / "figure_5_3.png", "Figure 5.3: Verification & QA View – Contradiction-Free Grounded Response")
    add_figure(ASSETS_DIR / "figure_5_4.png", "Figure 5.4: Temporal Knowledge Graph View – Interactive Pyvis Network")
    add_figure(ASSETS_DIR / "figure_5_5.png", "Figure 5.5: Memory Audit View – Synchronized Vector Store & Historical Traversal")

    add_heading2("5.2  Evaluation Results")
    add_p("TempRAG was evaluated against the multi-year enterprise lifecycle benchmark scenario, a sequential timeline of corporate updates from 2024 to 2026.")

    add_p("Table 5.1: TempRAG Evaluation Results on Multi-Year Enterprise Lifecycle", align=WD_ALIGN_PARAGRAPH.CENTER, size=10)
    eval_data = [
        ["Fact Contradiction Error Rate (FCER %)", "50.0% (Contaminated)", "0.0% (Zero Contradiction)"],
        ["Temporal Historical Accuracy (T=2024)", "50.0% (Stale clashing)", "100.0% (Clean Snapshot)"],
        ["Outdated Fact Isolation", "Not Supported (0%)", "100% Isolated in RAM"],
        ["Context Window Stale Chunk Elimination", "0% (Stale chunks included)", "100% (Pruned from Vector)"],
        ["Local Edge CPU Deployability", "Supported", "100% Local (Zero Cloud GPU)"],
        ["Query Processing Latency (CPU)", "≈ 1.8 seconds", "≈ 2.1 seconds"],
    ]
    add_booktabs_table(doc, ["Evaluation Metric", "Baseline Vector RAG", "Proposed TempRAG"], eval_data, [Inches(2.5), Inches(1.8), Inches(2.2)])

    add_p("As demonstrated in Table 5.1, the baseline Vector RAG experienced a 50.0% Fact Contradiction Error Rate because both stale 2024 chunks and active 2026 chunks were returned for current queries. In contrast, TempRAG achieved a 0.0% FCER and 100.0% historical accuracy, confirming the efficacy of synchronized context pruning.")

    add_p("The in-memory NetworkX graph memory maintains a complete historical audit trail, allowing point-in-time queries to reconstruct past snapshots without compromising current retrieval accuracy.")

    doc.add_page_break()

    # -------------------------------------------------------------------------
    # CHAPTER 6: CONCLUSION AND FUTURE WORK
    # -------------------------------------------------------------------------
    add_chapter_title("CHAPTER 6", "Conclusion and Future Work")

    add_heading2("6.1  Conclusion")
    add_p("This project presents TempRAG, an Agentic Retrieval-Augmented Generation Framework with Temporal Knowledge Graph Memory designed for dynamic enterprise environments. The proposed framework directly resolves the fundamental flaw of conventional vector RAG architectures—the Temporal Contradiction Dilemma—by orchestrating entity-level temporal invalidation in an in-memory knowledge graph with synchronized context pruning in an embedded vector store.")

    add_p("TempRAG models enterprise facts as time-bounded relational edges with strict [valid_from, valid_to, is_active] intervals. By executing single-state functional conflict resolution upon document ingestion, predecessor facts are automatically expired in RAM, and their corresponding vector chunks in ChromaDB are flagged as superseded. This architectural coupling guarantees that current state queries achieve a 0.0% Fact Contradiction Error Rate, completely preventing stale data from contaminating model prompts. Furthermore, the point-in-time subgraph traversal engine enables deterministic historical time-travel, allowing compliance and legal audits to reconstruct past organizational realities with 100% temporal precision.")

    add_p("Operating entirely on local CPU hardware without cloud dependencies or GPU requirements, TempRAG provides a privacy-preserving, edge-deployable, and academically grounded foundation for next-generation enterprise memory systems.")

    add_heading2("6.2  Future Work")
    add_p("The following enhancements are planned for future iterations of TempRAG:")

    fw_items = [
        "Interactive Time-Machine Visual Slider: Implement a chronological slider widget in the Pyvis interface that animates graph state morphing across fiscal years.",
        "Bi-Temporal Data Modeling: Introduce dual-timeline tracking distinguishing between valid time (when an event occurred) and transaction time (when it was recorded).",
        "Ontology Cardinality Constraints: Expand the conflict resolver to support user-defined cardinality schemas (e.g., 1-to-many additive relations vs. 1-to-1 replacement relations).",
        "Persistent Embedded Graph Storage: Integrate KùzuDB or Memgraph to enable persistent disk-backed graph storage scaling to millions of relational edges.",
        "Enterprise Cloud Connectors: Develop automated connectors for Microsoft SharePoint, Google Drive, and Confluence with change data capture (CDC) webhooks.",
        "Role-Based Access Control (RBAC): Implement node-level access control tags on graph entities and vector chunks to enforce clearance-aware retrieval.",
        "Automated Conflict Alerting: Implement proactive alerting mechanisms that notify compliance administrators when conflicting policy drafts are uploaded.",
        "Multi-Modal Document Parsing: Incorporate vision language models (VLMs) to parse organizational hierarchy diagrams, Gantt charts, and complex financial tables."
    ]
    for item in fw_items:
        doc.add_paragraph(item, style='List Number')

    doc.add_page_break()

    # -------------------------------------------------------------------------
    # REFERENCES
    # -------------------------------------------------------------------------
    add_p("References", align=WD_ALIGN_PARAGRAPH.CENTER, space_before=15, space_after=18, bold=True, size=16)

    refs = [
        "[1] P. Lewis et al., 'Retrieval-Augmented Generation for Knowledge-Intensive NLP Tasks,' in Advances in Neural Information Processing Systems (NeurIPS), vol. 33, pp. 9459–9474, 2020.",
        "[2] Y. Gao et al., 'Retrieval-Augmented Generation for Large Language Models: A Survey,' arXiv preprint arXiv:2312.10997, 2023.",
        "[3] J. Edge et al., 'From Local to Global: A Graph RAG Approach to Query-Focused Summarization,' arXiv preprint arXiv:2404.16130, 2024.",
        "[4] A. Bordes et al., 'Translating Embeddings for Modeling Multi-relational Data,' in Advances in Neural Information Processing Systems (NeurIPS), vol. 26, pp. 2787–2795, 2013.",
        "[5] Z. Sun et al., 'Rotate: Knowledge Graph Embedding by Relational Rotation in Complex Space,' in Proc. International Conference on Learning Representations (ICLR), 2019.",
        "[6] A. T. Hagberg, D. A. Schult, and P. J. Swart, 'Exploring Network Structure, Dynamics, and Function using NetworkX,' in Proc. 7th Python in Science Conference (SciPy), pp. 11–15, 2008.",
        "[7] N. Reimers and I. Gurevych, 'Sentence-BERT: Sentence Embeddings using Siamese BERT-Networks,' in Proc. Conference on Empirical Methods in Natural Language Processing (EMNLP), pp. 3982–3992, 2019.",
        "[8] Chroma Inc., 'Chroma: The AI-native open-source embedding database,' 2024. [Online]. Available: https://www.trychroma.com",
        "[9] Ollama Team, 'Ollama: Get up and running with large language models locally,' 2024. [Online]. Available: https://ollama.com",
        "[10] Qwen Team, 'Qwen2.5: A Party of Foundation Models,' Alibaba Group Technical Report, 2024. [Online]. Available: https://qwenlm.github.io",
        "[11] S. Ji et al., 'A Survey on Knowledge Graphs: Representation, Acquisition, and Applications,' IEEE Transactions on Neural Networks and Learning Systems, vol. 33, no. 2, pp. 494–514, 2022. DOI: https://doi.org/10.1109/TNNLS.2021.3070843",
        "[12] C. Lake et al., 'Temporal Knowledge Graphs: A Survey on Information Extraction, Representation Learning, and Applications,' ACM Computing Surveys, vol. 56, no. 4, pp. 1–38, 2024.",
        "[13] Streamlit Inc., 'Streamlit: The fastest way to build and share data apps,' 2024. [Online]. Available: https://streamlit.io",
        "[14] Almende B.V., 'vis.js: Dynamic, browser based visualization libraries,' 2024. [Online]. Available: https://visjs.org",
        "[15] M. Chen et al., 'Evaluating Large Language Models Trained on Code,' arXiv preprint arXiv:2107.03374, 2021."
    ]

    for ref in refs:
        p_ref = doc.add_paragraph()
        p_ref.paragraph_format.space_before = Pt(3)
        p_ref.paragraph_format.space_after = Pt(4)
        p_ref.paragraph_format.line_spacing = 1.3
        p_ref.paragraph_format.left_indent = Inches(0.3)
        p_ref.paragraph_format.first_line_indent = Inches(-0.3)
        run = p_ref.add_run(ref)
        run.font.name = 'Times New Roman'
        run.font.size = Pt(10)

    doc.save(str(DOCX_PATH))
    print(f"Successfully generated DOCX report: {DOCX_PATH.name} ({DOCX_PATH.stat().st_size} bytes)")
    return DOCX_PATH

if __name__ == "__main__":
    build_docx()
