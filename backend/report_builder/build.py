"""
Master Report Builder: Generates PROJECT_REPORT.md and Cinema_Taxi_Project_Report.docx
"""

import os
import sys
import docx
from docx.shared import Inches, Pt, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT, WD_ALIGN_VERTICAL
from docx.oxml import OxmlElement, parse_xml
from docx.oxml.ns import nsdecls, qn

from ch1_intro import CH1_MD
from ch2_litreview import CH2_MD
from ch3_methodology import CH3_MD
from ch4_results import CH4_MD
from ch5_conclusion import CH5_MD
from ch6_references import CH6_MD
from ch7_appendices import CH7_MD

MD_OUTPUT_PATH = r"e:\cinema-texi\PROJECT_REPORT.md"
DOCX_OUTPUT_PATH = r"e:\cinema-texi\Cinema_Taxi_Project_Report.docx"

TITLE_HEADER_MD = """# CINEMA TAXI: AI/ML-POWERED FULL-STACK SEMANTIC MEDIA DISCOVERY & RECOMMENDATION ENGINE
## Comprehensive Technical Project Report & Architectural Specification
### Department of Computer Science & Artificial Intelligence / Data Science

**Project Title:** Cinema Taxi  
**Domain:** Artificial Intelligence, Machine Learning, Deep Learning, Natural Language Processing, Recommender Systems  
**Evaluation Benchmark:** Precision@10, Recall@10, NDCG@10 (100% Precision Uplift over Genre Baselines)  
**Academic Year:** 2026  
**Status:** Completed & Production-Verified  

---

## Executive Summary

**Cinema Taxi** is an end-to-end, CPU-optimized media discovery and recommendation platform engineered to resolve the compounding challenges of modern digital streaming: catalog fragmentation across disparate Over-The-Top (OTT) providers, severe user decision fatigue, rigid lexical search failure, unmoderated narrative spoilers, and temporal scheduling friction.

The platform bridges **Feature Films (Movies)**, **Television & Prestige Web Series**, and **Japanese Anime** into a unified, high-density multimodal catalog of 253 curated titles, with real-time enrichment via The Movie Database (TMDB) API and direct OTT deep-links to Netflix, Amazon Prime Video, Disney+ Hotstar, JioCinema, Crunchyroll, SonyLIV, and ZEE5.

At the core of Cinema Taxi's intelligence layer is a 384-dimensional continuous vector space powered by the distilled `sentence-transformers/all-MiniLM-L6-v2` neural transformer and ChromaDB's Hierarchical Navigable Small World (HNSW) indexing. Experimental offline benchmarks against standard Information Retrieval metrics reveal that Cinema Taxi's semantic retrieval engine achieves a **+100.00% uplift in Precision@10 (0.2000 vs. 0.1000)**, a **+100.00% uplift in Recall@10 (0.3500 vs. 0.1750)**, and a **+16.10% increase in Normalized Discounted Cumulative Gain (NDCG@10: 0.3295 vs. 0.2838)** over discrete genre-matching baselines.

Beyond semantic search, the system incorporates three distinct algorithmic innovations:
1. **Dynamic 0/1 Knapsack Watchlist Optimizer ("Plan My Ride"):** Formulates viewing session curation as a bounded combinatorial optimization problem, solving the time-constrained scheduling challenge via dynamic programming in $\\mathcal{O}(N \\cdot W)$ time.
2. **Multi-User Vector Centroid Blending ("Shared Ride"):** Computes the normalized geometric centroid of multiple passenger taste vectors, eliminating group watch disagreements.
3. **Automated NLP Spoiler Shield & Aspect-Based Sentiment Analysis:** Evaluates review texts for critical plot disclosures to protect narrative surprises while decomposing user feedback across four distinct cinematic pillars: Story, Acting, Cinematography, and Pacing.

The entire backend is built on asynchronous Python (FastAPI, Motor, ChromaDB), ensuring sub-15ms vector query latency on standard multi-core CPUs without GPU dependencies, paired with an editorial, poster-first frontend built with Next.js 14 App Router, TypeScript, and Tailwind CSS.

---

## Table of Contents

- **Executive Summary**
- **Chapter 1: Introduction**
  - 1.1 Problem Statement
  - 1.2 Objectives
  - 1.3 Dataset Description
- **Chapter 2: Literature Review**
  - 2.1 Existing Research & Theoretical Foundations
  - 2.2 Research Gaps & Proposed Solutions
- **Chapter 3: Methodology**
  - 3.1 Data Preprocessing & Pipeline
  - 3.2 Model Selection & Algorithmic Formulations
  - 3.3 System Implementation Architecture & REST API
- **Chapter 4: Results and Discussion**
  - 4.1 Model Performance & Experimental Evaluation
  - 4.2 Visualizations & System Architecture Diagrams
  - 4.3 Insights & Discussion
- **Chapter 5: Conclusion**
  - 5.1 Summary of Contributions
  - 5.2 Future Work
- **Chapter 6: References**
- **Chapter 7: Appendices**
  - 7.1 Key Source Code Excerpts
  - 7.2 Comprehensive Test Suite Verification Table

---
"""

def generate_markdown():
    print("Writing PROJECT_REPORT.md...")
    full_md = (
        TITLE_HEADER_MD + "\n\n" +
        CH1_MD + "\n\n---\n\n" +
        CH2_MD + "\n\n---\n\n" +
        CH3_MD + "\n\n---\n\n" +
        CH4_MD + "\n\n---\n\n" +
        CH5_MD + "\n\n---\n\n" +
        CH6_MD + "\n\n---\n\n" +
        CH7_MD + "\n"
    )
    with open(MD_OUTPUT_PATH, "w", encoding="utf-8") as f:
        f.write(full_md)
    print(f"Successfully generated {MD_OUTPUT_PATH} ({len(full_md)} characters)")

def set_cell_shading(cell, color_hex):
    shading_xml = f'<w:shd {nsdecls("w")} w:fill="{color_hex}"/>'
    cell._tc.get_or_add_tcPr().append(parse_xml(shading_xml))

def set_cell_margins(cell, top=100, bottom=100, left=140, right=140):
    tcPr = cell._tc.get_or_add_tcPr()
    tcMar = OxmlElement('w:tcMar')
    for m, val in [('top', top), ('bottom', bottom), ('left', left), ('right', right)]:
        node = OxmlElement(f'w:{m}')
        node.set(qn('w:w'), str(val))
        node.set(qn('w:type'), 'dxa')
        tcMar.append(node)
    tcPr.append(tcMar)

def generate_docx():
    print("Building Cinema_Taxi_Project_Report.docx with python-docx...")
    doc = docx.Document()
    
    # 1 inch margins
    for sec in doc.sections:
        sec.top_margin = Inches(1)
        sec.bottom_margin = Inches(1)
        sec.left_margin = Inches(1)
        sec.right_margin = Inches(1)
        
    # Title Page
    p_title = doc.add_paragraph()
    p_title.alignment = WD_ALIGN_PARAGRAPH.CENTER
    r_title = p_title.add_run("CINEMA TAXI")
    r_title.font.name = "Georgia"
    r_title.font.size = Pt(28)
    r_title.font.bold = True
    r_title.font.color.rgb = RGBColor(15, 23, 42) # Slate 900
    
    p_sub = doc.add_paragraph()
    p_sub.alignment = WD_ALIGN_PARAGRAPH.CENTER
    r_sub = p_sub.add_run("AI/ML-Powered Full-Stack Semantic Media Discovery & Recommendation Engine")
    r_sub.font.name = "Calibri"
    r_sub.font.size = Pt(14)
    r_sub.font.bold = True
    r_sub.font.color.rgb = RGBColor(217, 119, 6) # Amber 600
    
    p_meta = doc.add_paragraph()
    p_meta.alignment = WD_ALIGN_PARAGRAPH.CENTER
    r_meta = p_meta.add_run("Comprehensive Technical Project Report & Architectural Specification\nDepartment of Computer Science & Artificial Intelligence / Data Science\nAcademic Year 2026")
    r_meta.font.name = "Calibri"
    r_meta.font.size = Pt(11)
    r_meta.font.italic = True
    r_meta.font.color.rgb = RGBColor(100, 116, 139) # Slate 500
    
    doc.add_paragraph() # spacer
    
    # Metadata Box Table
    t_box = doc.add_table(rows=5, cols=2)
    t_box.alignment = WD_TABLE_ALIGNMENT.CENTER
    meta_pairs = [
        ("Project Title", "Cinema Taxi (AI Semantic Discovery Engine)"),
        ("Core Architecture", "FastAPI (Python 3.14) + ChromaDB (HNSW) + Next.js 14 App Router"),
        ("ML / NLP Models", "sentence-transformers/all-MiniLM-L6-v2 (384-dim CPU Inference)"),
        ("Optimization Algorithms", "0/1 Knapsack Dynamic Programming & Normalized Centroid Blending"),
        ("Verification Status", "22 / 22 Pytest Passed | Precision@10: 0.2000 (+100% Uplift)")
    ]
    for idx, (label, val) in enumerate(meta_pairs):
        row = t_box.rows[idx]
        set_cell_shading(row.cells[0], "F1F5F9")
        set_cell_shading(row.cells[1], "FFFFFF")
        set_cell_margins(row.cells[0], 80, 80, 120, 120)
        set_cell_margins(row.cells[1], 80, 80, 120, 120)
        row.cells[0].paragraphs[0].add_run(label).font.bold = True
        row.cells[0].paragraphs[0].runs[0].font.size = Pt(9.5)
        row.cells[0].paragraphs[0].runs[0].font.color.rgb = RGBColor(15, 23, 42)
        row.cells[1].paragraphs[0].add_run(val).font.size = Pt(9.5)
        row.cells[1].paragraphs[0].runs[0].font.color.rgb = RGBColor(51, 65, 85)
        row.cells[0].width = Inches(2.2)
        row.cells[1].width = Inches(4.3)
        
    doc.add_page_break()
    
    # Executive Summary Heading
    h_exec = doc.add_heading("Executive Summary", level=1)
    h_exec.runs[0].font.color.rgb = RGBColor(15, 23, 42)
    
    p_exec1 = doc.add_paragraph(
        "Cinema Taxi is an end-to-end, CPU-optimized media discovery and recommendation platform engineered "
        "to resolve the compounding challenges of modern digital streaming: catalog fragmentation across disparate "
        "Over-The-Top (OTT) providers, severe user decision fatigue, rigid lexical search failure, unmoderated "
        "narrative spoilers, and temporal scheduling friction."
    )
    p_exec1.paragraph_format.line_spacing = 1.15
    p_exec1.runs[0].font.size = Pt(10.5)
    
    p_exec2 = doc.add_paragraph(
        "The platform bridges Feature Films (Movies), Television & Prestige Web Series, and Japanese Anime into a "
        "unified, high-density multimodal catalog of 253 curated titles, with real-time enrichment via The Movie Database "
        "(TMDB) API and direct OTT deep-links to Netflix, Amazon Prime Video, Disney+ Hotstar, JioCinema, Crunchyroll, "
        "SonyLIV, and ZEE5."
    )
    p_exec2.paragraph_format.line_spacing = 1.15
    p_exec2.runs[0].font.size = Pt(10.5)
    
    p_exec3 = doc.add_paragraph(
        "At the core of Cinema Taxi's intelligence layer is a 384-dimensional continuous vector space powered by the distilled "
        "sentence-transformers/all-MiniLM-L6-v2 neural transformer and ChromaDB's Hierarchical Navigable Small World (HNSW) "
        "indexing. Experimental offline benchmarks against standard Information Retrieval metrics reveal that Cinema Taxi's "
        "semantic retrieval engine achieves a +100.00% uplift in Precision@10 (0.2000 vs. 0.1000), a +100.00% uplift in "
        "Recall@10 (0.3500 vs. 0.1750), and a +16.10% increase in Normalized Discounted Cumulative Gain (NDCG@10: 0.3295 vs. 0.2838) "
        "over discrete genre-matching baselines."
    )
    p_exec3.paragraph_format.line_spacing = 1.15
    p_exec3.runs[0].font.size = Pt(10.5)
    
    doc.add_page_break()
    
    # Process and append each chapter from markdown text
    chapters = [
        ("Chapter 1: Introduction", CH1_MD),
        ("Chapter 2: Literature Review", CH2_MD),
        ("Chapter 3: Methodology", CH3_MD),
        ("Chapter 4: Results and Discussion", CH4_MD),
        ("Chapter 5: Conclusion", CH5_MD),
        ("Chapter 6: References", CH6_MD),
        ("Chapter 7: Appendices", CH7_MD),
    ]
    
    for title, content in chapters:
        lines = content.split("\n")
        in_code_block = False
        code_buffer = []
        in_table = False
        table_rows = []
        
        for line in lines:
            # Handle Code Blocks
            if line.strip().startswith("```"):
                if in_code_block:
                    # Flush code block
                    in_code_block = False
                    code_text = "\n".join(code_buffer)
                    code_buffer = []
                    p_code = doc.add_paragraph()
                    p_code.paragraph_format.left_indent = Inches(0.25)
                    p_code.paragraph_format.line_spacing = 1.0
                    r_c = p_code.add_run(code_text)
                    r_c.font.name = "Consolas"
                    r_c.font.size = Pt(8.5)
                    r_c.font.color.rgb = RGBColor(15, 23, 42)
                else:
                    in_code_block = True
                    code_buffer = []
                continue
                
            if in_code_block:
                code_buffer.append(line)
                continue
                
            # Handle Markdown Tables
            if "|" in line and not line.strip().startswith(">"):
                # Table divider row or content row
                parts = [c.strip() for c in line.split("|")[1:-1]]
                if all(set(c).issubset({"-", ":", " "}) for c in parts if c):
                    continue # Divider line like | :--- | :--- |
                table_rows.append(parts)
                in_table = True
                continue
            else:
                if in_table and table_rows:
                    # Flush Table
                    cols = len(table_rows[0])
                    t = doc.add_table(rows=len(table_rows), cols=cols)
                    t.alignment = WD_TABLE_ALIGNMENT.CENTER
                    for r_idx, r_data in enumerate(table_rows):
                        row = t.rows[r_idx]
                        is_header = (r_idx == 0)
                        for c_idx, val in enumerate(r_data):
                            if c_idx < cols:
                                cell = row.cells[c_idx]
                                cell.text = val
                                set_cell_margins(cell, 80, 80, 100, 100)
                                if is_header:
                                    set_cell_shading(cell, "1F2430")
                                    p = cell.paragraphs[0]
                                    if p.runs:
                                        p.runs[0].font.bold = True
                                        p.runs[0].font.size = Pt(9.0)
                                        p.runs[0].font.color.rgb = RGBColor(250, 204, 21)
                                else:
                                    bg = "F8FAFC" if (r_idx % 2 == 0) else "FFFFFF"
                                    set_cell_shading(cell, bg)
                                    p = cell.paragraphs[0]
                                    if p.runs:
                                        p.runs[0].font.size = Pt(8.5)
                                        p.runs[0].font.color.rgb = RGBColor(30, 41, 59)
                    doc.add_paragraph() # space after table
                    in_table = False
                    table_rows = []
                    
            # Handle Headers
            s_line = line.strip()
            if s_line.startswith("# "):
                h = doc.add_heading(s_line[2:], level=1)
                h.runs[0].font.color.rgb = RGBColor(15, 23, 42)
            elif s_line.startswith("## "):
                h = doc.add_heading(s_line[3:], level=2)
                h.runs[0].font.color.rgb = RGBColor(30, 41, 59)
            elif s_line.startswith("### "):
                h = doc.add_heading(s_line[4:], level=3)
                h.runs[0].font.color.rgb = RGBColor(217, 119, 6)
            elif s_line.startswith("#### "):
                h = doc.add_heading(s_line[5:], level=4)
                h.runs[0].font.color.rgb = RGBColor(71, 85, 105)
            elif s_line.startswith("> "):
                # Blockquote / Callout / Figure Placeholder
                p_quote = doc.add_paragraph()
                p_quote.paragraph_format.left_indent = Inches(0.3)
                r_q = p_quote.add_run(s_line[2:])
                r_q.font.italic = True
                r_q.font.size = Pt(9.5)
                r_q.font.color.rgb = RGBColor(71, 85, 105)
            elif s_line.startswith("- ") or s_line.startswith("* "):
                p_bullet = doc.add_paragraph(style="List Bullet")
                p_bullet.paragraph_format.line_spacing = 1.15
                r_b = p_bullet.add_run(s_line[2:])
                r_b.font.size = Pt(10.0)
                r_b.font.color.rgb = RGBColor(30, 41, 59)
            elif s_line.startswith("1. ") or s_line.startswith("2. ") or s_line.startswith("3. ") or s_line.startswith("4. ") or s_line.startswith("5. ") or s_line.startswith("6. "):
                p_num = doc.add_paragraph(style="List Number")
                p_num.paragraph_format.line_spacing = 1.15
                r_n = p_num.add_run(s_line[3:])
                r_n.font.size = Pt(10.0)
                r_n.font.color.rgb = RGBColor(30, 41, 59)
            elif s_line == "---":
                continue
            elif s_line:
                # Normal paragraph
                p_norm = doc.add_paragraph()
                p_norm.paragraph_format.line_spacing = 1.15
                r_p = p_norm.add_run(s_line)
                r_p.font.size = Pt(10.0)
                r_p.font.color.rgb = RGBColor(30, 41, 59)
                
        doc.add_page_break()
        
    doc.save(DOCX_OUTPUT_PATH)
    print(f"Successfully generated {DOCX_OUTPUT_PATH}")

if __name__ == "__main__":
    generate_markdown()
    generate_docx()
    print("All reports compiled successfully!")
