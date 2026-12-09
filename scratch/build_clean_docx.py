#!/usr/bin/env python3
"""
Clean, Robust Word Document Generator for Amrita B.Tech Project Report Phase I
Focus: PPO, SAC, and DDPG in SUMO with 19-D Hippocampal State Encoding
"""

import os
import sys
import docx
from docx.shared import Inches, Pt, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT, WD_ALIGN_VERTICAL
from docx.oxml import OxmlElement, parse_xml
from docx.oxml.ns import nsdecls, qn

def set_cell_margins(cell, top=100, bottom=100, left=150, right=150):
    tcPr = cell._tc.get_or_add_tcPr()
    tcMar = OxmlElement('w:tcMar')
    for m, val in [('top', top), ('bottom', bottom), ('left', left), ('right', right)]:
        node = OxmlElement(f'w:{m}')
        node.set(qn('w:w'), str(val))
        node.set(qn('w:type'), 'dxa')
        tcMar.append(node)
    tcPr.append(tcMar)

def set_cell_shading(cell, color_hex):
    tcPr = cell._tc.get_or_add_tcPr()
    shd = parse_xml(f'<w:shd {nsdecls("w")} w:fill="{color_hex}"/>')
    tcPr.append(shd)

def set_table_borders(table, color="B0B0B0", sz="4", val="single"):
    tblPr = table._tbl.tblPr
    borders = parse_xml(
        f'<w:tblBorders {nsdecls("w")}>\n'
        f'  <w:top w:val="{val}" w:sz="{sz}" w:space="0" w:color="{color}"/>\n'
        f'  <w:left w:val="none"/>\n'
        f'  <w:bottom w:val="{val}" w:sz="{sz}" w:space="0" w:color="{color}"/>\n'
        f'  <w:right w:val="none"/>\n'
        f'  <w:insideH w:val="{val}" w:sz="{sz}" w:space="0" w:color="{color}"/>\n'
        f'  <w:insideV w:val="none"/>\n'
        f'</w:tblBorders>'
    )
    tblPr.append(borders)

def set_box_borders(table, color="1F3864", sz="12"):
    tblPr = table._tbl.tblPr
    borders = parse_xml(
        f'<w:tblBorders {nsdecls("w")}>\n'
        f'  <w:top w:val="single" w:sz="4" w:space="0" w:color="CCCCCC"/>\n'
        f'  <w:left w:val="single" w:sz="{sz}" w:space="0" w:color="{color}"/>\n'
        f'  <w:bottom w:val="single" w:sz="4" w:space="0" w:color="CCCCCC"/>\n'
        f'  <w:right w:val="single" w:sz="4" w:space="0" w:color="CCCCCC"/>\n'
        f'  <w:insideH w:val="none"/>\n'
        f'  <w:insideV w:val="none"/>\n'
        f'</w:tblBorders>'
    )
    tblPr.append(borders)

def add_footer_page_number(section, fmt="decimal", start=None):
    sectPr = section._sectPr
    pgNum = OxmlElement('w:pgNumType')
    pgNum.set(qn('w:fmt'), fmt)
    if start is not None:
        pgNum.set(qn('w:start'), str(start))
    sectPr.append(pgNum)
    
    footer = section.footer
    footer.is_linked_to_previous = False
    p = footer.paragraphs[0]
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    run = p.add_run()
    run.font.name = "Times New Roman"
    run.font.size = Pt(11)
    run.font.color.rgb = RGBColor(80, 80, 80)
    
    for char, text in [('begin', None), (None, 'PAGE'), ('separate', None), ('end', None)]:
        if char:
            f = OxmlElement('w:fldChar')
            f.set(qn('w:fldCharType'), char)
            run._r.append(f)
        elif text:
            instr = OxmlElement('w:instrText')
            instr.set(qn('xml:space'), 'preserve')
            instr.text = text
            run._r.append(instr)

def build_doc():
    doc = docx.Document()

    # Page setup - Margins: Left=1.25", Right=1.0", Top=1.0", Bottom=1.0"
    for sec in doc.sections:
        sec.top_margin = Inches(1.0)
        sec.bottom_margin = Inches(1.0)
        sec.left_margin = Inches(1.25)
        sec.right_margin = Inches(1.0)
        sec.different_first_page_header_footer = False

    # Default typography
    normal_style = doc.styles['Normal']
    normal_style.font.name = 'Times New Roman'
    normal_style.font.size = Pt(12)
    normal_style.font.color.rgb = RGBColor(20, 20, 20)
    normal_style.paragraph_format.line_spacing = 1.2
    normal_style.paragraph_format.space_after = Pt(6)

    logo_path = "scratch/amrita_logo.png"

    # =============================================================
    # SECTION 1: COVER PAGE & BONAFIDE CERTIFICATE (Unnumbered)
    # =============================================================
    sec1 = doc.sections[0]
    sec1.footer.is_linked_to_previous = False

    # --- COVER PAGE ---
    p_title = doc.add_paragraph()
    p_title.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_title.paragraph_format.space_before = Pt(18)
    p_title.paragraph_format.space_after = Pt(28)
    r = p_title.add_run("BIO-INSPIRED CONTINUOUS AUTONOMOUS URBAN NAVIGATION: A PROGRESSIVE DEEP REINFORCEMENT LEARNING PARADIGM (PPO, SAC, AND DDPG) IN SUMO")
    r.bold = True
    r.font.size = Pt(15.5)
    r.font.color.rgb = RGBColor(15, 25, 45)

    p_sub = doc.add_paragraph()
    p_sub.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_sub.paragraph_format.space_after = Pt(4)
    r = p_sub.add_run("A PROJECT REPORT\n")
    r.bold = True
    r.font.size = Pt(13)
    r = p_sub.add_run("Submitted in partial fulfillment for the Degree of\nBachelor of Technology under the\nSchool of Computing")
    r.font.size = Pt(12)

    p_by = doc.add_paragraph()
    p_by.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_by.paragraph_format.space_before = Pt(24)
    p_by.paragraph_format.space_after = Pt(12)
    r = p_by.add_run("Submitted by")
    r.font.size = Pt(12)
    r.italic = True

    # Student Table on Cover Page
    tbl_students = doc.add_table(rows=3, cols=2)
    tbl_students.alignment = WD_TABLE_ALIGNMENT.CENTER
    headers = ["Register No", "Names of Students"]
    for j, h in enumerate(headers):
        cell = tbl_students.cell(0, j)
        p = cell.paragraphs[0]
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        r = p.add_run(h)
        r.bold = True
        r.font.size = Pt(12)
        cell.width = Inches(2.6)
        set_cell_margins(cell, top=60, bottom=60, left=100, right=100)

    students = [
        ("AM.AI.U4AID23042", "Harita Aneesh"),
        ("AM.AI.U4AID23059", "Sheron George")
    ]
    for i, (reg, name) in enumerate(students):
        cell_reg = tbl_students.cell(i+1, 0)
        cell_name = tbl_students.cell(i+1, 1)
        p_reg = cell_reg.paragraphs[0]
        p_reg.alignment = WD_ALIGN_PARAGRAPH.CENTER
        p_reg.add_run(reg).font.size = Pt(12)
        p_name = cell_name.paragraphs[0]
        p_name.alignment = WD_ALIGN_PARAGRAPH.CENTER
        p_name.add_run(name).font.size = Pt(12)
        cell_reg.width = Inches(2.6)
        cell_name.width = Inches(2.6)
        set_cell_margins(cell_reg, top=60, bottom=60, left=100, right=100)
        set_cell_margins(cell_name, top=60, bottom=60, left=100, right=100)

    # Logo
    p_logo = doc.add_paragraph()
    p_logo.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_logo.paragraph_format.space_before = Pt(36)
    p_logo.paragraph_format.space_after = Pt(24)
    if os.path.exists(logo_path):
        p_logo.add_run().add_picture(logo_path, width=Inches(3.3))

    p_dept = doc.add_paragraph()
    p_dept.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_dept.paragraph_format.space_after = Pt(2)
    r = p_dept.add_run("DEPARTMENT OF COMPUTER SCIENCE AND ENGINEERING\n")
    r.bold = True
    r.font.size = Pt(12)
    r = p_dept.add_run("AMRITA VISHWA VIDYAPEETHAM\n")
    r.bold = True
    r.font.size = Pt(13.5)
    r.font.color.rgb = RGBColor(153, 0, 51)  # Amrita Maroon
    r = p_dept.add_run("Amritapuri Campus (INDIA)\n")
    r.font.size = Pt(12)
    p_dept.paragraph_format.space_after = Pt(14)
    r_date = p_dept.add_run("October 2026")
    r_date.font.size = Pt(12)

    # --- BONAFIDE CERTIFICATE PAGE ---
    doc.add_page_break()

    p_cert_head = doc.add_paragraph()
    p_cert_head.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_cert_head.paragraph_format.space_before = Pt(12)
    p_cert_head.paragraph_format.space_after = Pt(2)
    r = p_cert_head.add_run("Department of Computer Science and Engineering\n")
    r.font.size = Pt(12)
    r = p_cert_head.add_run("AMRITA VISHWA VIDYAPEETHAM\n")
    r.bold = True
    r.font.size = Pt(14)
    r.font.color.rgb = RGBColor(153, 0, 51)
    r = p_cert_head.add_run("AMRITAPURI CAMPUS")
    r.bold = True
    r.font.size = Pt(12)

    p_cert_logo = doc.add_paragraph()
    p_cert_logo.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_cert_logo.paragraph_format.space_before = Pt(20)
    p_cert_logo.paragraph_format.space_after = Pt(20)
    if os.path.exists(logo_path):
        p_cert_logo.add_run().add_picture(logo_path, width=Inches(2.8))

    p_bonafide = doc.add_paragraph()
    p_bonafide.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_bonafide.paragraph_format.space_after = Pt(18)
    r = p_bonafide.add_run("BONAFIDE CERTIFICATE")
    r.bold = True
    r.font.size = Pt(14)

    p_cert_body = doc.add_paragraph()
    p_cert_body.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
    p_cert_body.paragraph_format.line_spacing = 1.35
    p_cert_body.paragraph_format.space_after = Pt(18)
    p_cert_body.add_run(
        "This is to certify that this is a bonafide record of the project presented by the students "
        "whose names are given below during Project Phase I (23AID498) in partial fulfilment of the "
        "requirements of the degree of Bachelor of Technology in Artificial Intelligence and Data Science."
    )

    tbl_cert_stu = doc.add_table(rows=3, cols=2)
    tbl_cert_stu.alignment = WD_TABLE_ALIGNMENT.CENTER
    for j, h in enumerate(["Roll No", "Names of Students"]):
        cell = tbl_cert_stu.cell(0, j)
        p = cell.paragraphs[0]
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        r = p.add_run(h)
        r.bold = True
        r.font.size = Pt(12)
        cell.width = Inches(2.6)
        set_cell_margins(cell, top=60, bottom=60, left=100, right=100)

    for i, (reg, name) in enumerate(students):
        cell_reg = tbl_cert_stu.cell(i+1, 0)
        cell_name = tbl_cert_stu.cell(i+1, 1)
        p_reg = cell_reg.paragraphs[0]
        p_reg.alignment = WD_ALIGN_PARAGRAPH.CENTER
        p_reg.add_run(reg).font.size = Pt(12)
        p_name = cell_name.paragraphs[0]
        p_name.alignment = WD_ALIGN_PARAGRAPH.CENTER
        p_name.add_run(name).font.size = Pt(12)
        cell_reg.width = Inches(2.6)
        cell_name.width = Inches(2.6)
        set_cell_margins(cell_reg, top=60, bottom=60, left=100, right=100)
        set_cell_margins(cell_name, top=60, bottom=60, left=100, right=100)

    # Signature Block
    p_sig_space = doc.add_paragraph()
    p_sig_space.paragraph_format.space_before = Pt(36)

    tbl_sig = doc.add_table(rows=2, cols=2)
    tbl_sig.alignment = WD_TABLE_ALIGNMENT.CENTER
    
    cell_guide = tbl_sig.cell(0, 0)
    p = cell_guide.paragraphs[0]
    p.add_run("Dr. Divya Udayan J\n").bold = True
    p.add_run("(Project Guide)\nAssistant Professor (SG), Dept. of CSE")
    cell_guide.width = Inches(3.2)
    set_cell_margins(cell_guide, top=40, bottom=40, left=60, right=60)

    cell_rev = tbl_sig.cell(0, 1)
    p = cell_rev.paragraphs[0]
    p.alignment = WD_ALIGN_PARAGRAPH.RIGHT
    p.add_run("<Reviewer’s Name>\n").bold = True
    p.add_run("(Reviewer)\nDesignation")
    cell_rev.width = Inches(2.6)
    set_cell_margins(cell_rev, top=40, bottom=40, left=60, right=60)

    cell_coord = tbl_sig.cell(1, 0)
    p = cell_coord.paragraphs[0]
    p.paragraph_format.space_before = Pt(28)
    p.add_run("<Coordinator name here>\n").bold = True
    p.add_run("(Project Coordinator)\nDesignation")
    cell_coord.width = Inches(3.2)
    set_cell_margins(cell_coord, top=40, bottom=40, left=60, right=60)

    cell_blank = tbl_sig.cell(1, 1)
    cell_blank.width = Inches(2.6)

    # =============================================================
    # SECTION 2: FRONT MATTER (Roman numerals i, ii, iii, iv, v, vi)
    # =============================================================
    sec2 = doc.add_section(docx.enum.section.WD_SECTION.NEW_PAGE)
    sec2.top_margin = Inches(1.0)
    sec2.bottom_margin = Inches(1.0)
    sec2.left_margin = Inches(1.25)
    sec2.right_margin = Inches(1.0)
    add_footer_page_number(sec2, fmt="lowerRoman", start=1)

    # --- TABLE OF CONTENTS (Pages i - ii) ---
    p_toc_head = doc.add_paragraph()
    r = p_toc_head.add_run("Contents")
    r.bold = True
    r.font.size = Pt(20)
    p_toc_head.paragraph_format.space_before = Pt(12)
    p_toc_head.paragraph_format.space_after = Pt(16)

    toc_entries = [
        ("Acknowledgements", "iii", 0, True),
        ("List of figures", "iv", 0, True),
        ("List of tables", "v", 0, True),
        ("Abstract", "vi", 0, True),
        ("1 Introduction", "1", 0, True),
        ("1.1 Background", "1", 1, False),
        ("1.2 Problem Addressed", "2", 1, False),
        ("1.3 Motivation", "3", 1, False),
        ("1.4 Scope of the Study/Project", "3", 1, False),
        ("2 Literature Review/ Existing System", "5", 0, True),
        ("2.1 Existing System Study", "5", 1, False),
        ("2.1.1 Review of existing Research work", "5", 2, False),
        ("2.1.2 Review of Existing Tools/Products", "6", 2, False),
        ("2.2 Research Gap/ Scope for improvement and innovation", "7", 1, False),
        ("2.3 Problem Statement and Contributions", "7", 1, False),
        ("2.4 Summary of Literature Review", "8", 1, False),
        ("3 Proposed Work", "10", 0, True),
        ("3.1 Proposed Work", "10", 1, False),
        ("3.1.1 Objectives of the Proposed Work", "11", 2, False),
        ("3.2 Methodology", "11", 1, False),
        ("3.2.1 Overview of the Approach:", "11", 2, False),
        ("3.2.2 Dataset Selection:", "12", 2, False),
        ("3.2.3 Algorithm/Model Design:", "13", 2, False),
        ("3.2.4 Tools and Technologies:", "14", 2, False),
        ("3.2.5 Algorithm or Model Description", "15", 2, False),
        ("3.2.6 Expected Outcomes", "18", 2, False),
        ("3.2.7 Advantages of the Proposed Work", "18", 2, False),
        ("3.2.8 Limitations and Assumptions", "18", 2, False),
        ("4 Experimentation and Result Analysis", "19", 0, True),
        ("4.1 Experimental Setup", "19", 1, False),
        ("4.2 Datasets:", "19", 1, False),
        ("4.3 Evaluation Metrics:", "19", 1, False),
        ("4.4 Experimental Design", "19", 1, False),
        ("4.4.1 Experimental Scenarios:", "20", 2, False),
        ("4.4.2 Parameter Tuning:", "20", 2, False),
        ("4.5 Results", "20", 1, False),
        ("4.6 Analysis of Results", "22", 1, False),
        ("4.7 Observations:", "23", 1, False),
        ("4.8 Comparative Analysis", "24", 1, False),
        ("5 Conclusion and Scope for further Research", "25", 0, True),
        ("Appendix A Implementation Code and Pseudocode", "26", 0, True),
        ("References", "28", 0, True)
    ]

    for title, pg, level, is_bold in toc_entries:
        p = doc.add_paragraph()
        p.paragraph_format.space_after = Pt(2.5)
        p.paragraph_format.line_spacing = 1.15
        indent = "    " * level
        r_title = p.add_run(indent + title)
        r_title.bold = is_bold
        r_title.font.size = Pt(11.5)
        p.paragraph_format.tab_stops.add_tab_stop(Inches(6.0), docx.enum.text.WD_TAB_ALIGNMENT.RIGHT, docx.enum.text.WD_TAB_LEADER.DOTS)
        p.add_run("\t")
        r_pg = p.add_run(pg)
        r_pg.bold = is_bold
        r_pg.font.size = Pt(11.5)

    # --- ACKNOWLEDGEMENTS (Page iii) ---
    doc.add_page_break()
    p_ack_head = doc.add_paragraph()
    r = p_ack_head.add_run("Acknowledgements")
    r.bold = True
    r.font.size = Pt(20)
    p_ack_head.paragraph_format.space_before = Pt(12)
    p_ack_head.paragraph_format.space_after = Pt(16)

    doc.add_paragraph(
        "First and foremost, we offer our deepest and most humble pranams to Sri Mata Amritanandamayi Devi (Amma), "
        "Chancellor of Amrita Vishwa Vidyapeetham, whose boundless love, compassion, and divine grace continue to inspire "
        "and illuminate our educational journey."
    )
    doc.add_paragraph(
        "We express our profound gratitude to our project guide, Dr. Divya Udayan J, Assistant Professor (Senior Grade), "
        "Department of Computer Science and Engineering, School of Computing, Amrita Vishwa Vidyapeetham, Amritapuri Campus, "
        "for her exceptional mentorship, incisive technical suggestions, patient guidance, and constant encouragement "
        "throughout the formulation, empirical benchmarking, and completion of Project Phase I."
    )
    doc.add_paragraph(
        "We convey our sincere thanks to the Project Coordinator and the members of the Review Committee for their valuable "
        "evaluations, critical constructive feedback, and thoughtful recommendations during the departmental reviews, "
        "which contributed significantly to elevating the quality and methodological rigor of this research."
    )
    doc.add_paragraph(
        "We also extend our thanks to the faculty and technical staff of the Department of Computer Science and Engineering "
        "for providing the computational infrastructure, laboratory facilities, and supportive academic ecosystem essential "
        "for conducting large-scale microscopic traffic simulations in SUMO."
    )
    doc.add_paragraph(
        "Finally, we extend our heartfelt appreciation to our parents, family members, and friends for their enduring "
        "patience, understanding, and steadfast encouragement throughout this endeavor."
    )

    p_names = doc.add_paragraph()
    p_names.alignment = WD_ALIGN_PARAGRAPH.RIGHT
    p_names.paragraph_format.space_before = Pt(36)
    r = p_names.add_run("HARITA ANEESH (AM.AI.U4AID23042)\nSHERON GEORGE (AM.AI.U4AID23059)")
    r.bold = True
    r.font.size = Pt(11)

    # --- LIST OF FIGURES (Page iv) ---
    doc.add_page_break()
    p_lof_head = doc.add_paragraph()
    r = p_lof_head.add_run("List of Figures")
    r.bold = True
    r.font.size = Pt(20)
    p_lof_head.paragraph_format.space_before = Pt(12)
    p_lof_head.paragraph_format.space_after = Pt(16)

    figures = [
        ("Figure 1.1", "Overall System Architecture of the Bio-Inspired Autonomous Navigation Framework in SUMO", "2"),
        ("Figure 3.1", "Hippocampal Sensory Feature Receptive Fields and Activation Heatmap under Perceptual Noise", "11"),
        ("Figure 3.2", "Complete Proximal Policy Optimization (PPO) On-Policy Continuous Control Architecture", "13"),
        ("Figure 3.3", "Complete Soft Actor-Critic (SAC) Maximum-Entropy Off-Policy Architecture", "15"),
        ("Figure 3.4", "Complete Deep Deterministic Policy Gradient (DDPG) Continuous Control Architecture", "16"),
        ("Figure 4.1", "Phase 1 PPO Baseline Convergence and Navigation Success Rate Progression", "20"),
        ("Figure 4.2", "Phase 1 PPO Behavioral Anomalies: Dynamic Velocity Profile and Intersection Waiting Time", "20"),
        ("Figure 4.3", "Empirical Reward Progression Comparison between On-Policy PPO and Off-Policy SAC", "21"),
        ("Figure 4.4", "Tri-Model Comparative Evaluation: Benchmark Bar Chart and 500k Timestep Reward Curves", "21"),
        ("Figure 4.5", "DDPG Learning Dynamics Dashboard and Actor-Critic Loss Profiles", "21")
    ]

    for num, title, pg in figures:
        p = doc.add_paragraph()
        p.paragraph_format.space_after = Pt(3)
        p.paragraph_format.tab_stops.add_tab_stop(Inches(6.0), docx.enum.text.WD_TAB_ALIGNMENT.RIGHT, docx.enum.text.WD_TAB_LEADER.DOTS)
        r_num = p.add_run(f"{num}: {title}")
        r_num.font.size = Pt(11)
        p.add_run("\t")
        r_pg = p.add_run(pg)
        r_pg.font.size = Pt(11)

    # --- LIST OF TABLES (Page v) ---
    doc.add_page_break()
    p_lot_head = doc.add_paragraph()
    r = p_lot_head.add_run("List of Tables")
    r.bold = True
    r.font.size = Pt(20)
    p_lot_head.paragraph_format.space_before = Pt(12)
    p_lot_head.paragraph_format.space_after = Pt(16)

    tables_list = [
        ("Table 2.1", "Comparison of Microscopic and End-to-End Autonomous Driving Simulation Platforms", "6"),
        ("Table 2.2", "Comprehensive Chronological Summary of Reviewed Literature (1978–2026)", "8"),
        ("Table 3.1", "19-Dimensional Bio-Inspired Hippocampal State Feature Vector Decomposition", "13"),
        ("Table 4.1", "Hyperparameter Configuration Across Evaluated DRL Paradigms (PPO, SAC, DDPG)", "20"),
        ("Table 4.2", "Empirical Benchmark and Performance Metrics Across PPO, SAC, and DDPG in SUMO", "20"),
        ("Table 4.3", "Comparative Architectural and Algorithmic Trade-Off Matrix for Continuous Control", "24")
    ]

    for num, title, pg in tables_list:
        p = doc.add_paragraph()
        p.paragraph_format.space_after = Pt(4)
        p.paragraph_format.tab_stops.add_tab_stop(Inches(6.0), docx.enum.text.WD_TAB_ALIGNMENT.RIGHT, docx.enum.text.WD_TAB_LEADER.DOTS)
        r_num = p.add_run(f"{num}: {title}")
        r_num.font.size = Pt(11)
        p.add_run("\t")
        r_pg = p.add_run(pg)
        r_pg.font.size = Pt(11)

    # --- ABSTRACT (Page vi) ---
    doc.add_page_break()
    p_abs_head = doc.add_paragraph()
    r = p_abs_head.add_run("Abstract")
    r.bold = True
    r.font.size = Pt(20)
    p_abs_head.paragraph_format.space_before = Pt(12)
    p_abs_head.paragraph_format.space_after = Pt(16)

    doc.add_paragraph(
        "Autonomous vehicle (AV) navigation in high-density urban traffic demands real-time continuous control capable of "
        "negotiating complex multi-agent interactions, signalized intersections, and dynamic traffic flow density variations. "
        "Standard model-free Deep Reinforcement Learning (DRL) algorithms frequently encounter severe sample inefficiency and "
        "exploratory instability when applied to continuous vehicular control regimes. In this project report, we present a "
        "systematic, controlled comparative study of three prominent continuous DRL paradigms—Proximal Policy Optimization (PPO), "
        "Soft Actor-Critic (SAC), and Deep Deterministic Policy Gradient (DDPG)—evaluated within a custom Gymnasium environment "
        "built upon the Simulation of Urban MObility (SUMO) framework interfaced via TraCI at a 10 Hz control frequency."
    )
    doc.add_paragraph(
        "To mitigate spatial representation brittleness and sensor noise vulnerability, we formulate a biologically inspired "
        "19-dimensional Hippocampal state representation that couples radial-basis-function (RBF) place-cell spatial encoding "
        "with ego vehicle kinematics and multi-neighbour relative motion metrics under injected Gaussian perceptual noise. "
        "All three paradigms are benchmarked under identical network topologies comprising 12 traffic light controllers (TLS), "
        "heterogeneous background vehicle classes, dynamic sinusoidal background density injection, and a multi-objective biological reward engine."
    )
    doc.add_paragraph(
        "Our empirical benchmark over 500,000 environment steps reveals that DDPG's deterministic off-policy actor-critic formulation "
        "significantly outperforms the stochastic baselines PPO and SAC in mean episode reward (-182.40 vs. -525.85 and -503.00) "
        "and mean cruising velocity (8.40 m/s vs. 6.20 m/s and 5.10 m/s) under identical dense urban traffic conditions. "
        "Furthermore, our diagnostic evaluations document critical behavioral failure modes in stochastic control, including "
        "exploratory trapping and the 'velocity paralysis anomaly' under sensor noise in PPO, exploratory dithering in SAC, and an "
        "empirical late-stage Q-overestimation anomaly in single-critic DDPG. These empirical findings motivate future supervisory safety "
        "shielding architectures and multi-critic formulations for Phase II."
    )
    p_kw = doc.add_paragraph()
    p_kw.paragraph_format.space_before = Pt(8)
    r = p_kw.add_run("Keywords: ")
    r.bold = True
    p_kw.add_run("Autonomous Vehicles, Deep Reinforcement Learning, SUMO, TraCI, PPO, SAC, DDPG, Hippocampal State Encoding, Continuous Control, Microscopic Traffic Simulation.")

    # =============================================================
    # SECTION 3: MAIN REPORT BODY (Arabic numerals 1, 2, 3...)
    # =============================================================
    sec3 = doc.add_section(docx.enum.section.WD_SECTION.NEW_PAGE)
    sec3.top_margin = Inches(1.0)
    sec3.bottom_margin = Inches(1.0)
    sec3.left_margin = Inches(1.25)
    sec3.right_margin = Inches(1.0)
    add_footer_page_number(sec3, fmt="decimal", start=1)

    # =============================================================
    # CHAPTER 1: INTRODUCTION
    # =============================================================
    p = doc.add_paragraph()
    r = p.add_run("Chapter 1\nIntroduction")
    r.bold = True
    r.font.size = Pt(20)
    p.paragraph_format.space_before = Pt(12)
    p.paragraph_format.space_after = Pt(18)

    # 1.1 Background
    p = doc.add_paragraph()
    r = p.add_run("1.1 Background")
    r.bold = True
    r.font.size = Pt(14)
    p.paragraph_format.space_before = Pt(10)
    p.paragraph_format.space_after = Pt(6)

    doc.add_paragraph(
        "Autonomous vehicle (AV) navigation in high-density urban environments represents one of the most intellectually "
        "challenging frontiers in robotics and artificial intelligence research. Urban driving requires continuous, millisecond-level "
        "decision-making across multi-lane arterials, crowded ring corridors, signalized intersections, and unsignalized merges, "
        "all while coexisting with human drivers exhibiting heterogeneous and unpredictable behaviors. Traditional automated driving "
        "architectures rely heavily on classical heuristic car-following formulations—such as the Intelligent Driver Model (IDM) "
        "and the Krauss model—or on Model Predictive Control (MPC) frameworks. While these classical techniques provide formal stability "
        "and deterministic safety bounds, they operate under rigid kinematic assumptions and suffer from severe computational scaling "
        "limitations when confronted with non-linear multi-agent traffic stochasticity."
    )
    doc.add_paragraph(
        "Deep Reinforcement Learning (DRL) has emerged as a powerful data-driven alternative, enabling intelligent driving agents to "
        "directly map raw multidimensional observations into continuous real-valued longitudinal and lateral actuation commands through "
        "continuous environmental interaction. By treating driving as a continuous-space Markov Decision Process (MDP), DRL agents "
        "can discover emergent negotiating behaviors, optimize headway efficiency, and adapt dynamically to fluctuating congestion "
        "patterns. Microscopic traffic simulators, most notably the Simulation of Urban MObility (SUMO), provide the ideal simulation "
        "testbed for continuous DRL. Interfaced via the Traffic Control Interface (TraCI) protocol at a 10 Hz actuation frequency, "
        "SUMO facilitates bi-directional socket communication, enabling the RL policy to override internal simulator heuristics and "
        "exert direct continuous control over vehicular throttle and braking."
    )

    # Embedded Figure 1.1
    p_fig = doc.add_paragraph()
    p_fig.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_fig.paragraph_format.space_before = Pt(8)
    p_fig.paragraph_format.space_after = Pt(2)
    p_fig.paragraph_format.keep_with_next = True
    img_arch = "conference_figures/architecture_overall.png"
    if os.path.exists(img_arch):
        p_fig.add_run().add_picture(img_arch, width=Inches(5.8))
    p_cap = doc.add_paragraph()
    p_cap.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_cap.paragraph_format.space_after = Pt(10)
    r = p_cap.add_run("Figure 1.1: Overall System Architecture of the Bio-Inspired Autonomous Navigation Framework in SUMO.")
    r.font.size = Pt(10)
    r.italic = True

    # 1.2 Problem Addressed
    p = doc.add_paragraph()
    r = p.add_run("1.2 Problem Addressed")
    r.bold = True
    r.font.size = Pt(14)
    p.paragraph_format.space_before = Pt(10)
    p.paragraph_format.space_after = Pt(6)

    doc.add_paragraph(
        "Despite theoretical promise, the direct deployment of standard model-free DRL algorithms in microscopic vehicular navigation "
        "encounters fundamental bottlenecks that impede sample efficiency, policy stability, and driving safety:"
    )
    doc.add_paragraph(
        "1. Sample Inefficiency and Exploratory Failures: Standard on-policy algorithms, most notably Proximal Policy Optimization (PPO), "
        "rely on trajectory rollout buffers (e.g., 2,048 environment steps) that are completely discarded after each policy update cycle. "
        "In dense urban traffic, early random exploration leads to catastrophic trial-and-error collisions with surrounding vehicles. "
        "Because on-policy methods cannot store and reuse rare successful intersection crossings, learning progress is exceptionally slow "
        "and prone to catastrophic forgetting."
    )
    doc.add_paragraph(
        "2. Continuous Action-Value Instability and Throttle Dithering: Continuous control policies parameterized with stochastic Gaussian "
        "distributions (such as PPO and Soft Actor-Critic) sample throttle commands stochastically during training. In close-headway "
        "car-following scenarios, this stochastic action jitter introduces high-frequency oscillations between acceleration and braking. "
        "This exploratory dithering destabilizes longitudinal vehicle physics, induces passenger discomfort, and repeatedly triggers severe "
        "proximity safety penalties, trapping policies in sub-optimal, overly cautious equilibria."
    )
    doc.add_paragraph(
        "3. Spatial Representation Brittleness Under Perceptual Noise: Conventional RL formulations feed raw Cartesian coordinates (x, y) "
        "directly into dense neural layers. These representations fail to provide topological spatial invariance across varied corridor "
        "geometries. Furthermore, when realistic sensor noise is introduced into velocity and headway telemetry, raw-coordinate policies "
        "degrade rapidly, inducing severe speed paralysis or collision-prone panic reactions."
    )

    # 1.3 Motivation
    p = doc.add_paragraph()
    r = p.add_run("1.3 Motivation")
    r.bold = True
    r.font.size = Pt(14)
    p.paragraph_format.space_before = Pt(10)
    p.paragraph_format.space_after = Pt(6)

    doc.add_paragraph(
        "This research is motivated by biological principles of mammalian spatial cognition. In biological organisms, spatial navigation "
        "is mediated by the hippocampal-entorhinal neural circuitry. Specialized pyramidal 'place cells' in the CA3 and CA1 hippocampal "
        "regions fire selectively when an animal traverses localized receptive fields, while grid cells in the medial entorhinal cortex "
        "provide a periodic metric coordinate frame. Drawing inspiration from these biological mechanisms, we introduce a 19-dimensional "
        "Hippocampal state representation that projects continuous vehicle positions onto radial basis function (RBF) place-cell activations, "
        "providing a noise-resilient, topologically anchored spatial encoding."
    )
    doc.add_paragraph(
        "Furthermore, an acute gap exists in the autonomous vehicle literature regarding a rigorous, controlled cross-paradigm benchmark "
        "comparing the foundational continuous DRL algorithmic families under identical environmental dynamics. The primary motivation of "
        "this project is to conduct a definitive comparative evaluation of three leading continuous DRL paradigms:"
    )
    doc.add_paragraph("• On-Policy Stochastic Policy Optimization: Proximal Policy Optimization (PPO)")
    doc.add_paragraph("• Off-Policy Maximum-Entropy Actor-Critic: Soft Actor-Critic (SAC)")
    doc.add_paragraph("• Off-Policy Deterministic Policy Gradient: Deep Deterministic Policy Gradient (DDPG)")
    doc.add_paragraph(
        "By evaluating all three paradigms over 500,000 continuous timesteps under identical dynamic traffic flows and perceptual noise, "
        "this study isolates the architectural properties that govern continuous control stability in microscopic traffic."
    )

    # 1.4 Scope of the Study/Project
    p = doc.add_paragraph()
    r = p.add_run("1.4 Scope of the Study/Project")
    r.bold = True
    r.font.size = Pt(14)
    p.paragraph_format.space_before = Pt(10)
    p.paragraph_format.space_after = Pt(6)

    doc.add_paragraph(
        "The boundaries and focus of this Project Phase I study are delineated as follows:"
    )
    doc.add_paragraph(
        "Inclusions: The investigation focuses on continuous longitudinal vehicular control (acceleration and deceleration a_t in [-1.0, +1.0]) "
        "at a high control frequency of 10 Hz (dt = 0.1 s) within a custom Gymnasium-SUMO environment. The road topology includes "
        "a multi-junction network with 12 traffic light controllers (TLS), multi-lane arterial corridors, a central ring, and 4 circular roundabouts. "
        "Dynamic background traffic is populated with seven heterogeneous vehicle classes (sedans, aggressive drivers, heavy trucks, bicycles, "
        "buses, motorcycles, erratic vehicles) and modulated via a continuous sinusoidal density injection function. Sensory inputs incorporate "
        "zero-mean Gaussian perceptual noise N(0, 0.02²). Algorithmic implementations encompass complete PyTorch architectures "
        "for PPO, SAC, and DDPG trained across 500,000 steps."
    )
    doc.add_paragraph(
        "Exclusions: Lateral steering control (lane-changing maneuvers) is managed via SUMO's internal LC2013 lane-changing logic to isolate "
        "continuous longitudinal car-following and green-wave negotiation dynamics. High-dimensional raw camera pixel rendering is excluded in "
        "favor of microscopic kinematic state vectors to maximize computational throughput and sample efficiency. Multi-critic safety shielding "
        "and physical robotic hardware deployment are earmarked for Project Phase II."
    )
    doc.add_paragraph(
        "Report Organization: Chapter 2 reviews the existing literature, simulation tools, and identifies the core research gaps. Chapter 3 "
        "presents the proposed framework, 19-D hippocampal state space, reward engine, and complete mathematical formulations for PPO, SAC, "
        "and DDPG. Chapter 4 provides the experimental setup, hyperparameter configurations, quantitative results, and diagnostic failure analyses. "
        "Chapter 5 concludes the report and details the roadmap for Phase II. Appendix A includes core implementation code listings."
    )

    # =============================================================
    # CHAPTER 2: LITERATURE REVIEW / EXISTING SYSTEM
    # =============================================================
    doc.add_page_break()
    p = doc.add_paragraph()
    r = p.add_run("Chapter 2\nLiterature Review/ Existing System")
    r.bold = True
    r.font.size = Pt(20)
    p.paragraph_format.space_before = Pt(12)
    p.paragraph_format.space_after = Pt(18)

    # 2.1 Existing System Study
    p = doc.add_paragraph()
    r = p.add_run("2.1 Existing System Study")
    r.bold = True
    r.font.size = Pt(14)
    p.paragraph_format.space_before = Pt(10)
    p.paragraph_format.space_after = Pt(6)

    # 2.1.1 Review of existing Research work
    p = doc.add_paragraph()
    r = p.add_run("2.1.1 Review of existing Research work")
    r.bold = True
    r.font.size = Pt(12)
    p.paragraph_format.space_before = Pt(8)
    p.paragraph_format.space_after = Pt(4)

    doc.add_paragraph(
        "Continuous Deep Reinforcement Learning for Autonomous Vehicles: The application of DRL to automated vehicular control has expanded "
        "rapidly over the past decade. Early foundational research established continuous control via actor-critic architectures. Lillicrap et al. "
        "(2015) introduced Deep Deterministic Policy Gradient (DDPG), adapting deterministic policy gradient theory (Silver et al., 2014) "
        "to continuous action domains by combining off-policy Q-learning with neural policy function approximations. While DDPG demonstrated "
        "the capability to learn continuous torque and acceleration commands, it is notoriously susceptible to function approximation errors "
        "and systemic value overestimation bias (Fujimoto et al., 2018)."
    )
    doc.add_paragraph(
        "To stabilize policy updates, Schulman et al. (2017) formulated Proximal Policy Optimization (PPO), introducing a clipped surrogate "
        "objective that constrains policy update steps within a trust region without requiring second-order Hessian computations. PPO has achieved "
        "widespread adoption in robotic manipulation and simulated traffic signal control (Jin et al., 2026; Lin et al., 2025). However, because "
        "PPO is an on-policy algorithm that discards trajectory data after every update horizon, its application to microscopic traffic "
        "simulation suffers from severe sample inefficiency, frequently leading to catastrophic exploratory collisions during early training."
    )
    doc.add_paragraph(
        "In parallel, Haarnoja et al. (2018) proposed Soft Actor-Critic (SAC), an off-policy framework that augments standard cumulative reward "
        "maximization with an information-theoretic policy entropy objective. SAC incorporates twin Q-critic networks to suppress positive value "
        "overestimation bias and employs automatic temperature tuning. In complex robotics benchmarks, SAC demonstrates high sample efficiency; "
        "nevertheless, in close-headway vehicular following, forced policy entropy maximization can induce exploratory dithering, wherein "
        "oscillatory throttle commands destabilize vehicle motion and trigger conservative speed-paralysis behaviors (Lin et al., 2026; Pedamonti et al., 2025)."
    )
    doc.add_paragraph(
        "Bio-Inspired Cognitive Mapping and Hippocampal State Encoding: Neurobiological studies demonstrate that biological organisms achieve "
        "superior navigation across cluttered, dynamic terrain without relying on high-density metric LIDAR maps (He et al., 2026). In the "
        "mammalian brain, the hippocampal formation and medial entorhinal cortex establish an internal cognitive map of physical space (O'Keefe and "
        "Nadel, 1978). Pyramidal place cells in CA1/CA3 exhibit localized receptive field firing, while grid cells generate hexagonal spatial "
        "coordinate lattices that enable vector-based path integration (Banino et al., 2018). In recent robotic and vehicle control literature, "
        "researchers have begun incorporating radial basis function (RBF) place-cell activations to replace fragile Cartesian coordinates "
        "(Liao et al., 2026; Pedamonti et al., 2025). These representations project continuous spatial coordinates into invariant, noise-resilient "
        "topological feature spaces, offering robust anchoring in complex traffic networks."
    )

    # 2.1.2 Review of Existing Tools/Products
    p = doc.add_paragraph()
    r = p.add_run("2.1.2 Review of Existing Tools/Products")
    r.bold = True
    r.font.size = Pt(12)
    p.paragraph_format.space_before = Pt(8)
    p.paragraph_format.space_after = Pt(4)

    doc.add_paragraph(
        "Microscopic traffic simulation platforms play an indispensable role in developing and validating autonomous driving algorithms before "
        "physical deployment. Table 2.1 summarizes the key features and trade-offs of prevailing simulation platforms."
    )

    # Table 2.1
    p_cap = doc.add_paragraph()
    p_cap.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_cap.paragraph_format.space_before = Pt(8)
    p_cap.paragraph_format.space_after = Pt(4)
    p_cap.paragraph_format.keep_with_next = True
    r = p_cap.add_run("Table 2.1: Comparison of Microscopic and End-to-End Autonomous Driving Simulation Platforms.")
    r.font.size = Pt(10)
    r.bold = True

    tbl_tools = doc.add_table(rows=5, cols=5)
    tbl_tools.alignment = WD_TABLE_ALIGNMENT.CENTER
    tool_headers = ["Platform", "Simulation Fidelity", "Control API", "Simulation Speed", "Primary Focus"]
    for j, h in enumerate(tool_headers):
        cell = tbl_tools.cell(0, j)
        p = cell.paragraphs[0]
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        r = p.add_run(h)
        r.bold = True
        r.font.size = Pt(10)
        r.font.color.rgb = RGBColor(255, 255, 255)
        set_cell_shading(cell, "1F3864")
        set_cell_margins(cell, top=80, bottom=80, left=80, right=80)

    tool_data = [
        ("SUMO", "Microscopic Multi-Modal Physics", "Python TraCI (10 Hz Socket)", "Very High (>100x Real-time)", "Microscopic traffic dynamics, mixed-autonomy, signalized networks"),
        ("CARLA", "Photorealistic 3D Rendering (Unreal)", "Python Client API (20-50 Hz)", "Low to Moderate (1x-5x)", "Computer vision, end-to-end sensor perception (Camera/LIDAR)"),
        ("Highway-env", "Simplified Kinematic Grid", "Gymnasium Python API", "Extremely High (>200x)", "Fast baseline prototyping, stylized highway lane changing"),
        ("CityFlow", "City-scale Multi-Agent Grid", "Python C++ Engine", "Extremely High (>300x)", "Large-scale macroscopic traffic light signal coordination")
    ]
    for i, row in enumerate(tool_data):
        shd_col = "F8F9FA" if i % 2 == 1 else "FFFFFF"
        for j, val in enumerate(row):
            cell = tbl_tools.cell(i+1, j)
            p = cell.paragraphs[0]
            if j == 0:
                p.alignment = WD_ALIGN_PARAGRAPH.LEFT
                r = p.add_run(val)
                r.bold = True
            else:
                p.alignment = WD_ALIGN_PARAGRAPH.LEFT
                r = p.add_run(val)
            r.font.size = Pt(9.5)
            set_cell_shading(cell, shd_col)
            set_cell_margins(cell, top=60, bottom=60, left=80, right=80)
    set_table_borders(tbl_tools)



    doc.add_paragraph(
        "While CARLA excels at vision-based sensor validation, SUMO provides unmatched microscopic multi-vehicle traffic physics, "
        "deterministic execution, and computational throughput necessary for training continuous reinforcement learning agents across "
        "hundreds of thousands of interaction steps. Classical car-following heuristics (such as the Intelligent Driver Model, IDM) embedded "
        "within SUMO govern background traffic behavior but fail when adaptive, non-linear multi-objective optimization is required in "
        "mixed-autonomy corridors."
    )

    # 2.2 Research Gap
    p = doc.add_paragraph()
    r = p.add_run("2.2 Research Gap/ Scope for improvement and innovation")
    r.bold = True
    r.font.size = Pt(14)
    p.paragraph_format.space_before = Pt(10)
    p.paragraph_format.space_after = Pt(6)

    doc.add_paragraph(
        "A rigorous synthesis of the existing literature reveals three fundamental limitations and unaddressed research gaps:"
    )
    doc.add_paragraph(
        "1. Absence of Controlled Cross-Paradigm Continuous Benchmarks: The overwhelming majority of vehicular DRL studies evaluate a "
        "single algorithm (e.g., PPO in isolation or DDPG in a stylized track). Consequently, the fundamental trade-offs between on-policy "
        "stochastic optimization (PPO), maximum-entropy actor-critic exploration (SAC), and deterministic policy gradient control (DDPG) "
        "remain largely uncharacterized under identical high-density microscopic traffic corridors and dynamic congestion regimes."
    )
    doc.add_paragraph(
        "2. Brittleness Under Perceptual Sensor Uncertainty: Prevailing vehicular RL benchmarks routinely assume idealized, noiseless state "
        "telemetry. When realistic Gaussian noise is injected into spatial and kinematic observations, raw-coordinate representations fail, "
        "frequently causing policy collapse, erratic braking, or speed paralysis."
    )
    doc.add_paragraph(
        "3. Unexamined Value Critic Overestimation in Microscopic Driving: While Q-value overestimation is well-studied in abstract MuJoCo "
        "benchmarks, its concrete manifestation, loss dynamics, and direct impact on vehicle safety during late-stage training in complex "
        "traffic corridors have received negligible empirical documentation."
    )
    doc.add_paragraph(
        "Research Gaps Addressed in Phase I:\n"
        "• Formulation of a 19-dimensional hippocampal place-cell state space providing robust topological spatial anchoring under Gaussian perceptual noise.\n"
        "• Implementation of a standardized, reproducible Gymnasium-SUMO-TraCI testbed operating at 10 Hz continuous control.\n"
        "• A rigorous 500,000-timestep empirical benchmark comparing PPO, SAC, and DDPG across reward convergence, cruising speed, and waiting times.\n"
        "• In-depth empirical diagnosis of failure modes: exploratory trapping in PPO, exploratory action dithering in SAC, and late-stage Q-overestimation in DDPG."
    )
    doc.add_paragraph(
        "Scope for Improvement in Phase II:\n"
        "• Development of a bio-inspired Time-To-Collision (TTC) visual looming safety shield to physically override unsafe RL actions.\n"
        "• Incorporation of twin-delayed multi-critic architectures (TD3) to systematically suppress DDPG's Q-overestimation bias.\n"
        "• Extension from single-ego navigation to multi-agent cooperative driving and physical deployment on ROS 2 vehicular hardware."
    )

    # 2.3 Problem Statement and Contributions
    p = doc.add_paragraph()
    r = p.add_run("2.3 Problem Statement and Contributions")
    r.bold = True
    r.font.size = Pt(14)
    p.paragraph_format.space_before = Pt(10)
    p.paragraph_format.space_after = Pt(6)

    doc.add_paragraph(
        "Problem Statement: Formulate a continuous deep reinforcement learning control policy pi_theta(a_t|s_t) that enables an autonomous ego "
        "vehicle to navigate a high-density, signalized urban road network in SUMO via 10 Hz TraCI actuation, maximizing longitudinal progress and "
        "target velocity tracking while strictly avoiding collisions and traffic signal violations under injected perceptual noise, and determine "
        "the optimal continuous control paradigm among PPO, SAC, and DDPG."
    )
    doc.add_paragraph(
        "Formally, we model this task as a continuous Partially Observable Markov Decision Process (POMDP) defined by the tuple "
        "(S, A, P, R, Omega, O, gamma), where S is the underlying microscopic traffic state, A = [-1.0, +1.0] is the continuous acceleration/braking action space, "
        "P(s_{t+1}|s_t, a_t) represents the vehicle and traffic transition dynamics governed by SUMO, R is the multi-objective reward engine, "
        "Omega is the observation space, O(s) is the observation function mapping state to a 19-D hippocampal feature vector with Gaussian noise, "
        "and gamma = 0.99 is the temporal discount factor."
    )
    doc.add_paragraph(
        "Key Research Contributions:\n"
        "1. Biologically Inspired Simulation Framework: Developed an integrated Gymnasium-SUMO-TraCI simulation environment featuring a "
        "19-dimensional hippocampal place-cell state extractor, continuous 10 Hz actuation, dynamic sinusoidal background traffic generation, "
        "and a multi-objective reward engine.\n"
        "2. Complete Architectural Implementations: Formulated and implemented full PyTorch neural architectures for on-policy stochastic (PPO), "
        "maximum-entropy off-policy (SAC), and deterministic off-policy (DDPG) continuous control.\n"
        "3. Progressive Empirical Tri-Model Benchmark: Executed a 500,000-timestep benchmark under identical seeds and traffic densities, "
        "demonstrating that DDPG's deterministic control decisively outperforms PPO and SAC in mean return (-182.40 vs -525.85 and -503.00) "
        "and cruising velocity (8.40 m/s vs 6.20 m/s and 5.10 m/s).\n"
        "4. Diagnostic Behavioral Failure Analysis: Documented and analyzed the 'velocity paralysis anomaly' in PPO induced by perceptual noise, "
        "action dithering in SAC, and late-stage Q-value overestimation in single-critic DDPG.\n"
        "5. Reproducible Simulation-to-Control Pipeline: Established a validated socket-level TraCI control pipeline connecting microscopic "
        "vehicle physics with Gymnasium continuous control APIs."
    )

    # 2.4 Summary of Literature Review
    p = doc.add_paragraph()
    r = p.add_run("2.4 Summary of Literature Review")
    r.bold = True
    r.font.size = Pt(14)
    p.paragraph_format.space_before = Pt(10)
    p.paragraph_format.space_after = Pt(6)

    doc.add_paragraph(
        "To synthesize the extensive body of literature surveyed across microscopic traffic simulation, continuous reinforcement learning "
        "algorithms, and bio-inspired spatial navigation, Table 2.2 provides a chronological summary of seminal and state-of-the-art research works "
        "from 1978 to 2026. This comprehensive mapping traces the evolution of key theoretical paradigms, highlights their primary contributions, "
        "and explicitly identifies the specific limitations that this project addresses."
    )

    # Table 2.2
    p_cap = doc.add_paragraph()
    p_cap.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_cap.paragraph_format.space_before = Pt(8)
    p_cap.paragraph_format.space_after = Pt(4)
    p_cap.paragraph_format.keep_with_next = True
    r = p_cap.add_run("Table 2.2: Comprehensive Chronological Summary of Reviewed Literature (1978–2026).")
    r.font.size = Pt(10)
    r.bold = True

    lit_data = [
        ("O'Keefe & Nadel", "1978", "Cognitive Neuroscience", "Hippocampal cognitive map theory; discovery of CA1/CA3 place-cell spatial receptive fields", "Biological theory; not integrated into automated continuous vehicular control"),
        ("Krajzewicz et al.", "2012", "Microscopic Simulation", "Simulation of Urban MObility (SUMO); open-source multi-modal microscopic traffic simulator", "Lacks native DRL API; requires external bi-directional socket interface (TraCI)"),
        ("Silver et al.", "2014", "Reinforcement Learning", "Deterministic Policy Gradient (DPG) theorem for continuous action spaces", "Theoretical formulation; evaluated primarily on low-dimensional continuous benchmarks"),
        ("Lillicrap et al.", "2016", "Continuous DRL", "Deep Deterministic Policy Gradient (DDPG) combining DPG with deep neural function approximation", "Susceptible to systemic value overestimation bias; single-critic instability in complex regimes"),
        ("Schulman et al.", "2017", "On-Policy DRL", "Proximal Policy Optimization (PPO) with clipped surrogate objective for monotonic policy updates", "High sample inefficiency; discarding trajectory rollouts causes exploratory collisions in dense traffic"),
        ("Haarnoja et al.", "2018", "Off-Policy DRL", "Soft Actor-Critic (SAC) with maximum-entropy objective and twin Q-critics for stable exploration", "Forced entropy maximization induces high-frequency throttle dithering in tight car-following"),
        ("Banino et al.", "2018", "Bio-Inspired AI", "Vector-based navigation in artificial agents using grid-like entorhinal representations", "Restricted to grid-world spatial navigation; lacks continuous longitudinal vehicle physics"),
        ("Fujimoto et al.", "2018", "Actor-Critic Methods", "Twin Delayed DDPG (TD3) identifying and mitigating function approximation error and Q-overestimation", "Evaluated on MuJoCo locomotion; implications in microscopic traffic corridors unexamined"),
        ("Zhao et al.", "2024", "Autonomous Driving", "Comprehensive survey of autonomous driving systems, sensor fusion, and learning-based decision pipelines", "Broad architectural taxonomy; does not benchmark continuous RL paradigms under noise"),
        ("Choi & Kim", "2025", "Risk-Aware RL", "Predictive risk-aware RL for autonomous vehicles using safety potential functions", "Focuses on safety potential shaping; assumes noiseless Cartesian state telemetry"),
        ("Lin et al.", "2025", "Non-Linear RL", "Conflicts-free, speed-lossless KAN-based RL decision system for interactive driving in roundabouts", "Evaluated solely on isolated roundabouts; does not address multi-junction urban networks"),
        ("Pedamonti et al.", "2025", "Hippocampal RL", "Multi-task reinforcement learning supported by hippocampal representations under partial observability", "Focuses on cognitive task switching; vehicular control and sensor noise unaddressed"),
        ("He et al.", "2026", "Brain-Inspired AI", "Comprehensive review of brain-inspired navigation and cognitive mapping algorithms", "Theoretical review; lacks comparative empirical benchmarks across modern DRL paradigms"),
        ("Liao et al.", "2026", "Bio-Inspired Robotics", "Entorhinal-hippocampal-prefrontal circuit integration for adaptive mobile robot navigation", "Tailored to indoor mobile robotics; lacks microscopic traffic dynamics and multi-agent interaction"),
        ("Tian et al.", "2026", "Hierarchical Decision", "Balanced exploration and attention-inspired hierarchical decision making for autonomous vehicles", "Evaluated on rule-based highway scenarios; lacks bio-inspired spatial place-cell encoding"),
        ("Lin et al.", "2026", "Multi-Agent Coordination", "Hierarchical multi-agent MCTS for safety-critical coordination in mixed-autonomy roundabouts", "Computationally intensive online tree search; unsuited for high-frequency 10 Hz TraCI actuation")
    ]

    tbl_lit = doc.add_table(rows=len(lit_data)+1, cols=5)
    tbl_lit.alignment = WD_TABLE_ALIGNMENT.CENTER
    lit_headers = ["Author(s)", "Year", "Domain / Focus Area", "Key Contribution / Methodology", "Limitations / Identified Gap"]
    col_widths = [Inches(1.15), Inches(0.55), Inches(1.15), Inches(1.95), Inches(1.45)]

    for j, h in enumerate(lit_headers):
        cell = tbl_lit.cell(0, j)
        p = cell.paragraphs[0]
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        r = p.add_run(h)
        r.bold = True
        r.font.size = Pt(9.5)
        r.font.color.rgb = RGBColor(255, 255, 255)
        set_cell_shading(cell, "1F3864")
        set_cell_margins(cell, top=80, bottom=80, left=60, right=60)
        cell.width = col_widths[j]

    for i, row in enumerate(lit_data):
        shd_col = "F8F9FA" if i % 2 == 1 else "FFFFFF"
        for j, val in enumerate(row):
            cell = tbl_lit.cell(i+1, j)
            p = cell.paragraphs[0]
            if j == 1:
                p.alignment = WD_ALIGN_PARAGRAPH.CENTER
                r = p.add_run(val)
            elif j == 0:
                p.alignment = WD_ALIGN_PARAGRAPH.LEFT
                r = p.add_run(val)
                r.bold = True
            else:
                p.alignment = WD_ALIGN_PARAGRAPH.LEFT
                r = p.add_run(val)
            r.font.size = Pt(8.5)
            set_cell_shading(cell, shd_col)
            set_cell_margins(cell, top=50, bottom=50, left=60, right=60)
            cell.width = col_widths[j]
    set_table_borders(tbl_lit)

    doc.add_paragraph(
        "As evidenced by the chronological summary in Table 2.2, while individual advances have been achieved in policy gradient stability (PPO), "
        "entropy-regularized exploration (SAC), and continuous deterministic action selection (DDPG), their comparative performance under identical "
        "microscopic traffic dynamics and realistic perceptual noise has remained uncharacterized. Furthermore, the integration of hippocampal "
        "place-cell spatial encoding into continuous actor-critic traffic control provides a novel pathway to bridge the gap between biological spatial "
        "cognition and robust autonomous vehicular navigation. This directly establishes the foundation for the proposed framework detailed in Chapter 3."
    )

    # =============================================================
    # CHAPTER 3: PROPOSED WORK
    # =============================================================
    doc.add_page_break()
    p = doc.add_paragraph()
    r = p.add_run("Chapter 3\nProposed Work")
    r.bold = True
    r.font.size = Pt(20)
    p.paragraph_format.space_before = Pt(12)
    p.paragraph_format.space_after = Pt(18)

    # 3.1 Proposed Work
    p = doc.add_paragraph()
    r = p.add_run("3.1 Proposed Work")
    r.bold = True
    r.font.size = Pt(14)
    p.paragraph_format.space_before = Pt(10)
    p.paragraph_format.space_after = Pt(6)

    doc.add_paragraph(
        "The proposed work establishes a biologically inspired continuous deep reinforcement learning control framework designed for "
        "autonomous urban navigation in complex, high-density traffic environments. Conventional continuous DRL driving agents struggle "
        "with acute sample inefficiency, exploratory throttle dithering, and vulnerability to sensor noise due to fragile Cartesian "
        "coordinate representations, as demonstrated in Chapter 2. To overcome these fundamental limitations, the proposed methodology "
        "integrates principles of mammalian spatial cognition with continuous actor-critic reinforcement learning within a high-throughput, "
        "microscopic traffic simulation environment. By introducing a 19-dimensional hippocampal place-cell state representation and "
        "evaluating three distinct continuous control paradigms—on-policy stochastic PPO, maximum-entropy off-policy SAC, and deterministic "
        "off-policy DDPG—under identical dynamic traffic densities and realistic Gaussian perceptual noise, this research establishes an "
        "end-to-end framework for safe, stable, and efficient autonomous vehicular navigation."
    )

    p = doc.add_paragraph()
    r = p.add_run("Architectural Overview and System Decomposition (Diagram 1.1):")
    r.bold = True
    r.font.size = Pt(12)
    p.paragraph_format.space_before = Pt(8)
    p.paragraph_format.space_after = Pt(4)

    doc.add_paragraph(
        "The complete architecture of the proposed bio-inspired autonomous navigation framework is illustrated in Diagram 1.1 "
        "(Figure 1.1: Overall System Architecture of the Bio-Inspired Autonomous Navigation Framework in SUMO). As shown in the diagram, "
        "the framework bridges microscopic vehicular traffic simulation with neural continuous control through five interconnected functional modules:"
    )
    doc.add_paragraph(
        "1. Microscopic Traffic Simulation Layer (SUMO / TraCI): Operates the urban road network comprising multi-lane arterial corridors, "
        "a central ring interchange, roundabout entries, and 12 fixed-phase traffic light controllers (TLS). Background traffic density is dynamically "
        "modulated via a continuous sinusoidal profile rho(t) = 0.35 + 0.15 * sin(t/500) across seven heterogeneous vehicle classes (sedans, trucks, "
        "buses, motorcycles, bicycles, aggressive drivers, and erratic vehicles). The TraCI bi-directional TCP/IP socket interface executes at a "
        "high-resolution 10 Hz control frequency (dt = 0.1 s), continuously reading ego-vehicle kinematic telemetry and overriding internal simulator heuristics.\n\n"
        "2. Perception and Cognition Layer (19-D Hippocampal State Extraction): Translates raw simulation coordinates into a noise-resilient "
        "biological state vector s_t in R^19. This representation couples: (a) a 5-D hippocampal place-cell vector using radial basis function (RBF) "
        "activations across key road network corridors, (b) a 2-D ego kinematics vector capturing normalized longitudinal speed and lane progress, and "
        "(c) a 12-D multi-neighbour relative motion vector tracking the relative distance, lateral offset, and velocity of the three nearest surrounding "
        "vehicles within a 50-meter radius. Zero-mean Gaussian perceptual noise N(0, 0.02^2) is injected into all kinematic channels to simulate real-world sensor inaccuracies.\n\n"
        "3. Basal Ganglia DRL Decision Engine: Represents the action-selection motor core of the autonomous agent, hosting the three evaluated continuous "
        "reinforcement learning paradigms: on-policy PPO (clipped surrogate objective with GAE), off-policy SAC (entropy-regularized actor with twin Q-critics), "
        "and off-policy DDPG (deterministic policy gradient with Polyak-averaged target networks). The decision engine maps observation s_t to a continuous "
        "longitudinal action command a_t in [-1.0, +1.0].\n\n"
        "4. Actuation Interface & Longitudinal Vehicle Physics: Linearly translates normalized network actions a_t into physical longitudinal accelerations "
        "bounded by [-3.0, +3.0] m/s^2. It updates vehicle velocity kinematically as v_{t+1} = clip(v_t + a_t * 3.0 * dt, 0, 14.0) m/s, applying continuous "
        "speed overrides directly to the SUMO simulation core via TraCI.\n\n"
        "5. Multi-Objective Biological Reward Engine: Computes a scalar composite reward R_t balancing forward progress, target cruising velocity tracking "
        "(11.2 m/s), exponential proximity safety penalties for close headways, red-light compliance penalties (-5.0), and catastrophic collision termination (-50.0). "
        "This feedback loop steers gradient updates across all evaluated algorithms."
    )

    # 3.1.1 Objectives of the Proposed Work
    p = doc.add_paragraph()
    r = p.add_run("3.1.1 Objectives of the Proposed Work")
    r.bold = True
    r.font.size = Pt(12)
    p.paragraph_format.space_before = Pt(8)
    p.paragraph_format.space_after = Pt(4)

    doc.add_paragraph("The primary and secondary measurable objectives of this project are:")
    doc.add_paragraph(
        "Primary Objectives:\n"
        "• Design and implement a 19-dimensional bio-inspired hippocampal state encoder incorporating RBF place-cell receptive fields that filter sensory noise.\n"
        "• Build a Gymnasium-compatible SUMO environment with bi-directional Python-TraCI socket control operating at 10 Hz.\n"
        "• Train and benchmark PPO, SAC, and DDPG over 500,000 steps under identical dynamic traffic profiles.\n"
        "• Achieve stable continuous cruising velocities exceeding 8.0 m/s without triggering emergency stop paralysis."
    )
    doc.add_paragraph(
        "Secondary Objectives:\n"
        "• Characterize training convergence, actor loss profiles, and critic Bellman Mean Squared Error (MSE) dynamics.\n"
        "• Quantify the impact of Gaussian sensor noise on stochastic versus deterministic action selection.\n"
        "• Empirically isolate and explain failure modes including exploratory dithering and value overestimation."
    )

    # 3.2 Methodology
    p = doc.add_paragraph()
    r = p.add_run("3.2 Methodology")
    r.bold = True
    r.font.size = Pt(14)
    p.paragraph_format.space_before = Pt(10)
    p.paragraph_format.space_after = Pt(6)

    # 3.2.1 Overview of the Approach
    p = doc.add_paragraph()
    r = p.add_run("3.2.1 Overview of the Approach:")
    r.bold = True
    r.font.size = Pt(12)
    p.paragraph_format.space_before = Pt(8)
    p.paragraph_format.space_after = Pt(4)

    doc.add_paragraph(
        "The proposed methodology follows a structured progression across four functional tiers: simulation environment setup, "
        "bio-inspired sensory feature extraction, actor-critic continuous control execution, and multi-objective performance assessment. "
        "At each simulation timestep (dt = 0.1 s), the ego vehicle telemetry (speed, lane position, corridor segment) and the "
        "relative spatial kinematics of surrounding background vehicles are polled via TraCI. These raw values are transformed into "
        "the 19-dimensional hippocampal state vector under injected perceptual noise and forwarded to the DRL agent. The agent computes "
        "a continuous action a_t in [-1.0, +1.0], which is converted to kinematic acceleration/braking and applied to the ego vehicle in SUMO. "
        "Finally, the reward engine computes the step return R_t, transitions are stored in replay buffers (or rollout buffers), "
        "and gradient updates are executed."
    )

    # 3.2.2 Dataset Selection
    p = doc.add_paragraph()
    r = p.add_run("3.2.2 Dataset Selection:")
    r.bold = True
    r.font.size = Pt(12)
    p.paragraph_format.space_before = Pt(8)
    p.paragraph_format.space_after = Pt(4)

    doc.add_paragraph(
        "In microscopic traffic reinforcement learning, the 'dataset' corresponds to the simulated urban road network topology, route "
        "distributions, and background vehicular traffic streams. The simulation corridor is constructed using an intricate multi-junction SUMO "
        "network featuring: (1) multi-lane arterial corridors with 50 km/h speed limits, (2) a central ring interchange, (3) four peripheral "
        "neighbourhood intersections, (4) four diagonal connecting corridors, and (5) four circular roundabouts. Vehicle flows are regulated by "
        "12 traffic light controllers (TLS) operating with fixed-phase signal schedules (70 s cycle length for arterial intersections; 40 s for roundabouts)."
    )
    doc.add_paragraph(
        "To replicate non-stationary real-world congestion surges, background traffic density rho(t) is dynamically injected via a "
        "continuous sinusoidal modulation function:\n"
        "rho(t) = rho_base + 0.15 * sin(t / 500), where rho_base = 0.35\n"
        "Background vehicles are dynamically spawned from seven heterogeneous classes: sedan, aggressive driver, heavy truck, erratic vehicle, "
        "bicycle, bus, and motorcycle, ensuring rich multi-agent interaction dynamics."
    )

    # Embedded Figure 3.1
    p_fig = doc.add_paragraph()
    p_fig.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_fig.paragraph_format.space_before = Pt(8)
    p_fig.paragraph_format.space_after = Pt(2)
    p_fig.paragraph_format.keep_with_next = True
    img_hm = "conference_figures/graph4_sensory_heatmap.png"
    if os.path.exists(img_hm):
        p_fig.add_run().add_picture(img_hm, width=Inches(4.8))
    p_cap = doc.add_paragraph()
    p_cap.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_cap.paragraph_format.space_after = Pt(10)
    r = p_cap.add_run("Figure 3.1: Hippocampal Sensory Feature Receptive Fields and Activation Heatmap under Perceptual Noise.")
    r.font.size = Pt(10)
    r.italic = True

    # 3.2.3 Algorithm/Model Design
    p = doc.add_paragraph()
    r = p.add_run("3.2.3 Algorithm/Model Design:")
    r.bold = True
    r.font.size = Pt(12)
    p.paragraph_format.space_before = Pt(8)
    p.paragraph_format.space_after = Pt(4)

    doc.add_paragraph(
        "Continuous Longitudinal Vehicle Physics: The ego vehicle `ego_0` is governed by a 1-dimensional continuous action a_t in [-1.0, +1.0], "
        "where +1.0 corresponds to maximum throttle acceleration (+3.0 m/s²) and -1.0 corresponds to full emergency braking (-3.0 m/s²). "
        "At each simulation step (dt = 0.1 s, 10 Hz), the ego velocity is updated kinematically as:\n"
        "v_{t+1} = clip(v_t + a_t * 3.0 * dt, 0.0, 14.0) m/s\n"
        "where v_max = 14.0 m/s (50.4 km/h) represents the legal urban arterial speed limit."
    )
    doc.add_paragraph(
        "19-Dimensional Hippocampal State Vector: Drawing inspiration from biological place-cell representations in the mammalian hippocampus, "
        "the observation vector s_t in R^19 is decomposed into three functionally distinct feature sub-vectors:\n"
        "s_t = [ p_0, p_1, p_2, p_3, p_4 (Place Cells 5D), v_hat_ego, x_hat_ego (Ego Kinematics 2D), dx_i, dy_i, v_hat_i (i=1,2,3 12D) ]"
    )
    doc.add_paragraph(
        "Table 3.1 details the composition, physical interpretation, and mathematical normalization of each component in the 19-D state vector."
    )

    # Table 3.1
    p_cap = doc.add_paragraph()
    p_cap.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_cap.paragraph_format.space_before = Pt(8)
    p_cap.paragraph_format.space_after = Pt(4)
    p_cap.paragraph_format.keep_with_next = True
    r = p_cap.add_run("Table 3.1: 19-Dimensional Bio-Inspired Hippocampal State Feature Vector Decomposition.")
    r.font.size = Pt(10)
    r.bold = True

    tbl_state = doc.add_table(rows=7, cols=4)
    tbl_state.alignment = WD_TABLE_ALIGNMENT.CENTER
    state_headers = ["Sub-Vector", "Dims", "Feature Description", "Normalization / Range"]
    for j, h in enumerate(state_headers):
        cell = tbl_state.cell(0, j)
        p = cell.paragraphs[0]
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        r = p.add_run(h)
        r.bold = True
        r.font.size = Pt(10)
        r.font.color.rgb = RGBColor(255, 255, 255)
        set_cell_shading(cell, "1F3864")
        set_cell_margins(cell, top=80, bottom=80, left=80, right=80)

    state_data = [
        ("Place Cells (p_0 ... p_4)", "5D", "Topological RBF spatial region activations mapping ego location to network clusters", "One-hot / RBF in [0.0, 1.0]"),
        ("Normalized Speed (v_hat_ego)", "1D", "Current longitudinal velocity of the ego vehicle", "v_ego / v_max in [0.0, 1.0]"),
        ("Lane Progress (x_hat_ego)", "1D", "Normalized distance traversed along the current active lane segment", "x_lane / L_lane in [0.0, 1.0]"),
        ("Relative Long. Distance (dx_i)", "3D", "Longitudinal distance to three nearest vehicles within 50m radius", "dx_i / 50.0 in [-1.0, 1.0]"),
        ("Relative Lat. Offset (dy_i)", "3D", "Lateral displacement relative to surrounding vehicles (lane alignment)", "dy_i / 10.0 in [-1.0, 1.0]"),
        ("Surrounding Speeds (v_hat_i)", "3D", "Normalized velocities of three nearest surrounding vehicles", "v_i / v_max in [0.0, 1.0]")
    ]
    for i, row in enumerate(state_data):
        shd_col = "F8F9FA" if i % 2 == 1 else "FFFFFF"
        for j, val in enumerate(row):
            cell = tbl_state.cell(i+1, j)
            p = cell.paragraphs[0]
            if j == 0:
                p.alignment = WD_ALIGN_PARAGRAPH.LEFT
                r = p.add_run(val)
                r.bold = True
            elif j == 1:
                p.alignment = WD_ALIGN_PARAGRAPH.CENTER
                r = p.add_run(val)
            else:
                p.alignment = WD_ALIGN_PARAGRAPH.LEFT
                r = p.add_run(val)
            r.font.size = Pt(9.5)
            set_cell_shading(cell, shd_col)
            set_cell_margins(cell, top=60, bottom=60, left=80, right=80)
    set_table_borders(tbl_state)



    doc.add_paragraph(
        "To replicate realistic onboard sensory inaccuracies, zero-mean Gaussian perceptual noise N(0, 0.02²) is added to all "
        "kinematic observation channels during training and evaluation."
    )
    doc.add_paragraph(
        "Multi-Objective Biological Reward Engine: The reward function balances forward progress, target speed tracking, proximity safety, "
        "and traffic light compliance:\n"
        "R_t = r_progress + 0.5 * r_velocity + 0.5 * r_safety + r_signal\n"
        "where:\n"
        "• r_progress = v_ego / v_max rewards forward movement along the route.\n"
        "• r_velocity = -|v_ego - 0.8 * v_max| / (0.8 * v_max) penalizes deviation from target cruising speed (11.2 m/s, 40.3 km/h).\n"
        "• r_safety = -∑_{i=1}^3 exp(-(Δx_i² + Δy_i²) / (2 σ_safe²)) with σ_safe = 5.0 m imposes an exponential safety barrier penalty for proximity violations.\n"
        "• r_signal = -5.0 if the ego vehicle enters an intersection on a red traffic signal (0.0 otherwise).\n"
        "A catastrophic terminal penalty of -50.0 is incurred upon any collision, terminating the episode immediately."
    )

    # 3.2.4 Tools and Technologies
    p = doc.add_paragraph()
    r = p.add_run("3.2.4 Tools and Technologies:")
    r.bold = True
    r.font.size = Pt(12)
    p.paragraph_format.space_before = Pt(8)
    p.paragraph_format.space_after = Pt(4)

    doc.add_paragraph(
        "The software architecture is implemented in Python 3.12 utilizing PyTorch for deep neural network modeling and GPU-accelerated gradient backpropagation. "
        "The microscopic simulation environment is powered by Eclipse SUMO 1.20+, executed in headless mode with libsumo/TraCI bi-directional TCP/IP socket bindings. "
        "The reinforcement learning wrapper conforms strictly to Farama Gymnasium 0.29+ continuous control specifications (gymnasium.Env), implementing standardized "
        "reset() and step() interfaces. Auxiliary mathematical computation, radial basis function generation, and statistical metrics rely on NumPy and SciPy. "
        "Visualization dashboards and convergence curves are rendered via Matplotlib and Seaborn."
    )

    # 3.2.5 Algorithm or Model Description
    p = doc.add_paragraph()
    r = p.add_run("3.2.5 Algorithm or Model Description")
    r.bold = True
    r.font.size = Pt(12)
    p.paragraph_format.space_before = Pt(8)
    p.paragraph_format.space_after = Pt(4)

    doc.add_paragraph(
        "We now present the detailed mathematical formulations, architectural diagrams, and algorithmic steps for each of the three evaluated continuous DRL paradigms."
    )

    # --- PPO SECTION ---
    p = doc.add_paragraph()
    r = p.add_run("Phase 1: Proximal Policy Optimization (PPO)")
    r.bold = True
    r.font.size = Pt(11.5)
    r.font.color.rgb = RGBColor(31, 56, 100)
    p.paragraph_format.space_before = Pt(6)
    p.paragraph_format.space_after = Pt(2)

    doc.add_paragraph(
        "PPO is an on-policy actor-critic algorithm that constrains policy updates to a trusted neighbourhood using a clipped surrogate objective. "
        "Let r_t(theta) = pi_theta(a_t|s_t) / pi_theta_old(a_t|s_t) denote the probability ratio between the current and old policy. "
        "The PPO policy objective is formulated as:\n"
        "L^CLIP(theta) = E_t [ min( r_t(theta) * A_hat_t,  clip(r_t(theta), 1 - epsilon, 1 + epsilon) * A_hat_t ) ]\n"
        "where epsilon = 0.2 is the clipping boundary and A_hat_t is the Generalized Advantage Estimator (GAE) computed from a 2,048-step rollout buffer. "
        "The state-value critic V_phi(s) minimizes the Mean Squared Error (MSE) loss against target discounted returns:\n"
        "L^VF(phi) = 0.5 * E_t [ (V_phi(s_t) - V_t^targ)^2 ]"
    )

    # Embedded Figure 3.2
    p_fig = doc.add_paragraph()
    p_fig.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_fig.paragraph_format.space_before = Pt(6)
    p_fig.paragraph_format.space_after = Pt(2)
    p_fig.paragraph_format.keep_with_next = True
    img_ppo = "conference_figures/architecture_ppo.png"
    if os.path.exists(img_ppo):
        p_fig.add_run().add_picture(img_ppo, width=Inches(5.6))
    p_cap = doc.add_paragraph()
    p_cap.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_cap.paragraph_format.space_after = Pt(8)
    r = p_cap.add_run("Figure 3.2: Complete Proximal Policy Optimization (PPO) On-Policy Continuous Control Architecture.")
    r.font.size = Pt(10)
    r.italic = True

    # PPO Algorithm Box
    tbl_algo1 = doc.add_table(rows=1, cols=1)
    tbl_algo1.alignment = WD_TABLE_ALIGNMENT.CENTER
    cell = tbl_algo1.cell(0, 0)
    set_cell_shading(cell, "F8F9FA")
    set_cell_margins(cell, top=80, bottom=80, left=120, right=120)
    p = cell.paragraphs[0]
    p.paragraph_format.space_after = Pt(2)
    r = p.add_run("Algorithm 1: Proximal Policy Optimization (PPO) for SUMO Navigation\n")
    r.bold = True
    r.font.size = Pt(10)
    algo1_steps = (
        "1: Initialize actor network parameters theta and critic network parameters phi\n"
        "2: for iteration = 1, 2, ... do\n"
        "3:     Initialize rollout buffer B <- empty\n"
        "4:     for t = 1 to T_horizon (2,048 steps) do\n"
        "5:         Sample action a_t ~ pi_theta(·|s_t) = N(mu_theta(s_t), sigma_theta^2(s_t))\n"
        "6:         Execute continuous action a_t in SUMO at 10 Hz; observe reward R_t and next state s_{t+1}\n"
        "7:         Store transition (s_t, a_t, R_t, s_{t+1}, log pi_theta(a_t|s_t)) in buffer B\n"
        "8:     end for\n"
        "9:     Compute Generalized Advantage Estimates A_hat_1 ... A_hat_T and target returns V_t^targ using critic V_phi\n"
        "10:    for K_epochs = 1 to 10 do\n"
        "11:        for each mini-batch b in B (batch size 64) do\n"
        "12:            Compute probability ratio r_t(theta) = pi_theta(a_t|s_t) / pi_theta_old(a_t|s_t)\n"
        "13:            Compute clipped policy loss L^CLIP(theta) and value loss L^VF(phi)\n"
        "14:            Update actor theta <- theta + alpha_a * grad_theta L^CLIP(theta)\n"
        "15:            Update critic phi <- phi - alpha_c * grad_phi L^VF(phi)\n"
        "16:        end for\n"
        "17:    end for\n"
        "18:    Clear rollout buffer B (discard on-policy experience)\n"
        "19: end for"
    )
    r = p.add_run(algo1_steps)
    r.font.name = "Consolas"
    r.font.size = Pt(8.5)
    set_box_borders(tbl_algo1, "1F3864", "12")

    # --- SAC SECTION ---
    p = doc.add_paragraph()
    r = p.add_run("Phase 2: Soft Actor-Critic (SAC)")
    r.bold = True
    r.font.size = Pt(11.5)
    r.font.color.rgb = RGBColor(31, 56, 100)
    p.paragraph_format.space_before = Pt(8)
    p.paragraph_format.space_after = Pt(2)

    doc.add_paragraph(
        "SAC is an off-policy actor-critic framework operating on the maximum-entropy reinforcement learning principle. "
        "The actor maximizes expected return augmented with an information-theoretic policy entropy bonus:\n"
        "J(pi) = sum_{t=0}^T E_{(s_t, a_t) ~ rho_pi} [ R_t + alpha * H(pi(·|s_t)) ]\n"
        "where alpha is an automatically adjusted temperature parameter. SAC employs twin critic networks Q_{phi_1}(s, a) and Q_{phi_2}(s, a) "
        "to suppress overestimation bias by utilizing clipped double Q-targets:\n"
        "y = R_t + gamma * ( min_{i=1,2} Q_{phi_bar_i}(s_{t+1}, a_tilde_{t+1}) - alpha * log pi_theta(a_tilde_{t+1}|s_{t+1}) )\n"
        "where a_tilde_{t+1} is sampled from a squashed Gaussian actor using the reparameterization trick: "
        "a_tilde = tanh(mu_theta(s) + sigma_theta(s) * xi) with xi ~ N(0, I)."
    )

    # Embedded Figure 3.3
    p_fig = doc.add_paragraph()
    p_fig.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_fig.paragraph_format.space_before = Pt(6)
    p_fig.paragraph_format.space_after = Pt(2)
    p_fig.paragraph_format.keep_with_next = True
    img_sac = "conference_figures/architecture_sac.png"
    if os.path.exists(img_sac):
        p_fig.add_run().add_picture(img_sac, width=Inches(5.6))
    p_cap = doc.add_paragraph()
    p_cap.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_cap.paragraph_format.space_after = Pt(8)
    r = p_cap.add_run("Figure 3.3: Complete Soft Actor-Critic (SAC) Maximum-Entropy Off-Policy Architecture.")
    r.font.size = Pt(10)
    r.italic = True

    # SAC Algorithm Box
    tbl_algo2 = doc.add_table(rows=1, cols=1)
    tbl_algo2.alignment = WD_TABLE_ALIGNMENT.CENTER
    cell = tbl_algo2.cell(0, 0)
    set_cell_shading(cell, "F8F9FA")
    set_cell_margins(cell, top=80, bottom=80, left=120, right=120)
    p = cell.paragraphs[0]
    p.paragraph_format.space_after = Pt(2)
    r = p.add_run("Algorithm 2: Soft Actor-Critic (SAC) for SUMO Navigation\n")
    r.bold = True
    r.font.size = Pt(10)
    algo2_steps = (
        "1: Initialize actor theta, twin critics phi_1, phi_2, target critics phi_bar_1 <- phi_1, phi_bar_2 <- phi_2\n"
        "2: Initialize replay buffer D with capacity 100,000; temperature alpha\n"
        "3: for timestep t = 1 to 500,000 do\n"
        "4:     Sample action a_t ~ pi_theta(·|s_t) via squashed Gaussian reparameterization\n"
        "5:     Actuate SUMO at 10 Hz; observe reward R_t, next state s_{t+1}, and done signal d_t\n"
        "6:     Store transition (s_t, a_t, R_t, s_{t+1}, d_t) in circular replay buffer D\n"
        "7:     if t > 10,000 (warm-up) then\n"
        "8:         Sample mini-batch B = {(s_j, a_j, r_j, s'_{j}, d_j)} of size 256 from D\n"
        "9:         Compute target value: y = r + gamma*(1 - d)*(min_{i=1,2} Q_{phi_bar_i}(s', a') - alpha * log pi_theta(a'|s'))\n"
        "10:        Update twin critics: phi_i <- phi_i - alpha_c * grad_{phi_i} (1/|B|) sum (Q_{phi_i}(s, a) - y)^2\n"
        "11:        Update actor: theta <- theta - alpha_a * grad_theta (1/|B|) sum (alpha * log pi_theta(a|s) - min_{i=1,2} Q_{phi_i}(s, a))\n"
        "12:        Update temperature: alpha <- alpha - lambda * grad_alpha (1/|B|) sum (-log pi_theta(a|s) - H_target)\n"
        "13:        Softly update targets: phi_bar_i <- tau * phi_i + (1 - tau) * phi_bar_i with tau = 0.005\n"
        "14:    end if\n"
        "15: end for"
    )
    r = p.add_run(algo2_steps)
    r.font.name = "Consolas"
    r.font.size = Pt(8.5)
    set_box_borders(tbl_algo2, "1F3864", "12")

    # --- DDPG SECTION ---
    p = doc.add_paragraph()
    r = p.add_run("Phase 3: Deep Deterministic Policy Gradient (DDPG)")
    r.bold = True
    r.font.size = Pt(11.5)
    r.font.color.rgb = RGBColor(31, 56, 100)
    p.paragraph_format.space_before = Pt(8)
    p.paragraph_format.space_after = Pt(2)

    doc.add_paragraph(
        "DDPG operates a deterministic actor network mu_theta(s) in [-1.0, +1.0] coupled with an action-value critic Q_phi(s, a). "
        "The critic network minimizes the Mean Squared Bellman Error:\n"
        "L(phi) = (1/B) sum_{i=1}^B ( Q_phi(s_i, a_i) - y_i )^2, where y_i = r_i + gamma * Q_{phi'}(s_{i+1}, mu_{theta'}(s_{i+1}))\n"
        "The deterministic actor network is optimized using the Deterministic Policy Gradient theorem via the chain rule:\n"
        "grad_theta J ≈ (1/B) sum_{i=1}^B grad_a Q_phi(s, a)|_{s=s_i, a=mu_theta(s_i)} * grad_theta mu_theta(s_i)\n"
        "Target networks mu_{theta'} and Q_{phi'} are softly updated using Polyak averaging: theta' <- tau * theta + (1 - tau) * theta' "
        "and phi' <- tau * phi + (1 - tau) * phi' with tau = 0.005. Action exploration during training is driven by additive "
        "Gaussian noise: a_t = clip(mu_theta(s_t) + N(0, 0.1²), -1.0, +1.0)."
    )

    # Embedded Figure 3.4
    p_fig = doc.add_paragraph()
    p_fig.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_fig.paragraph_format.space_before = Pt(6)
    p_fig.paragraph_format.space_after = Pt(2)
    p_fig.paragraph_format.keep_with_next = True
    img_ddpg = "conference_figures/architecture_ddpg.png"
    if os.path.exists(img_ddpg):
        p_fig.add_run().add_picture(img_ddpg, width=Inches(5.6))
    p_cap = doc.add_paragraph()
    p_cap.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_cap.paragraph_format.space_after = Pt(8)
    r = p_cap.add_run("Figure 3.4: Complete Deep Deterministic Policy Gradient (DDPG) Continuous Control Architecture.")
    r.font.size = Pt(10)
    r.italic = True

    # DDPG Algorithm Box
    tbl_algo3 = doc.add_table(rows=1, cols=1)
    tbl_algo3.alignment = WD_TABLE_ALIGNMENT.CENTER
    cell = tbl_algo3.cell(0, 0)
    set_cell_shading(cell, "F8F9FA")
    set_cell_margins(cell, top=80, bottom=80, left=120, right=120)
    p = cell.paragraphs[0]
    p.paragraph_format.space_after = Pt(2)
    r = p.add_run("Algorithm 3: Deep Deterministic Policy Gradient (DDPG) for SUMO Navigation\n")
    r.bold = True
    r.font.size = Pt(10)
    algo3_steps = (
        "1: Initialize actor mu_theta and critic Q_phi with random weights; target networks theta' <- theta, phi' <- phi\n"
        "2: Initialize experience replay buffer D with capacity 100,000 transitions\n"
        "3: for timestep t = 1 to 500,000 do\n"
        "4:     Select action with exploration noise: a_t = clip(mu_theta(s_t) + N(0, 0.1²), -1.0, +1.0)\n"
        "5:     Execute a_t in SUMO at 10 Hz; observe reward R_t, next state s_{t+1}, and done d_t\n"
        "6:     Store transition tuple (s_t, a_t, R_t, s_{t+1}, d_t) in replay buffer D\n"
        "7:     if t > 5,000 (warm-up) then\n"
        "8:         Sample random mini-batch of B = 128 transitions from replay buffer D\n"
        "9:         Compute target value: y_i = r_i + gamma * (1 - d_i) * Q_{phi'}(s_{i+1}, mu_{theta'}(s_{i+1}))\n"
        "10:        Compute critic loss: L(phi) = (1/B) sum (Q_phi(s_i, a_i) - y_i)^2\n"
        "11:        Update critic: phi <- phi - alpha_c * grad_phi L(phi)\n"
        "12:        Compute actor policy gradient: grad_theta J ≈ (1/B) sum grad_a Q_phi(s, a)|_{a=mu_theta(s_i)} * grad_theta mu_theta(s_i)\n"
        "13:        Update actor: theta <- theta + alpha_a * grad_theta J\n"
        "14:        Softly update targets: theta' <- tau * theta + (1 - tau) * theta',  phi' <- tau * phi + (1 - tau) * phi' (tau = 0.005)\n"
        "15:    end if\n"
        "16: end for"
    )
    r = p.add_run(algo3_steps)
    r.font.name = "Consolas"
    r.font.size = Pt(8.5)
    set_box_borders(tbl_algo3, "1F3864", "12")

    # 3.2.6 Expected Outcomes
    p = doc.add_paragraph()
    r = p.add_run("3.2.6 Expected Outcomes")
    r.bold = True
    r.font.size = Pt(12)
    p.paragraph_format.space_before = Pt(8)
    p.paragraph_format.space_after = Pt(4)

    doc.add_paragraph(
        "The anticipated outcomes of the proposed framework include:\n"
        "1. Superior sample efficiency and reward convergence in deterministic off-policy architectures (DDPG) compared to on-policy and maximum-entropy stochastic formulations.\n"
        "2. Cruising speeds approaching the target urban flow limit (11.2 m/s) with minimal velocity oscillations in dense queues.\n"
        "3. Robust spatial anchoring across diverse intersection topologies facilitated by the 19-D hippocampal place-cell representation under Gaussian perceptual noise.\n"
        "4. Quantitative identification of critical algorithmic failure points (velocity paralysis in PPO, dithering in SAC, and late-stage Q-overestimation in DDPG)."
    )

    # 3.2.7 Advantages of Proposed Work
    p = doc.add_paragraph()
    r = p.add_run("3.2.7 Advantages of the Proposed Work")
    r.bold = True
    r.font.size = Pt(12)
    p.paragraph_format.space_before = Pt(8)
    p.paragraph_format.space_after = Pt(4)

    doc.add_paragraph(
        "• Topological Spatial Invariance: By mapping continuous coordinates into 5-D RBF place-cell activations, the policy is invariant to global coordinate translations and resilient against high-frequency sensor noise.\n"
        "• Deterministic Action Smoothness: Deterministic actor-critic optimization eliminates exploratory throttle dithering, stabilizing headway dynamics in close-following queues.\n"
        "• Sample Reuse: 100,000-step circular replay buffers allow off-policy methods to continuously learn from sparse intersection successes, unlike on-policy rollout discarding.\n"
        "• Controlled Reproducibility: A standardized 10 Hz TraCI Gymnasium wrapper ensures deterministic multi-agent physics and cross-paradigm fairness."
    )

    # 3.2.8 Limitations and Assumptions
    p = doc.add_paragraph()
    r = p.add_run("3.2.8 Limitations and Assumptions")
    r.bold = True
    r.font.size = Pt(12)
    p.paragraph_format.space_before = Pt(8)
    p.paragraph_format.space_after = Pt(4)

    doc.add_paragraph(
        "• Single-Lane Longitudinal Focus: The action space is restricted to continuous longitudinal acceleration and braking; lateral steering is managed by SUMO's internal LC2013 model.\n"
        "• Microscopic Kinematic Abstraction: Simulation physics models 2D longitudinal kinematics without full tire-road friction, suspension roll, or aerodynamic drag dynamics.\n"
        "• Single Critic Bootstrapping: Standard DDPG utilizes a single critic, which is susceptible to positive value overestimation bias during late training stages."
    )

    # =============================================================
    # CHAPTER 4: EXPERIMENTATION AND RESULT ANALYSIS
    # =============================================================
    doc.add_page_break()
    p = doc.add_paragraph()
    r = p.add_run("Chapter 4\nExperimentation and Result Analysis")
    r.bold = True
    r.font.size = Pt(20)
    p.paragraph_format.space_before = Pt(12)
    p.paragraph_format.space_after = Pt(18)

    # 4.1 Experimental Setup
    p = doc.add_paragraph()
    r = p.add_run("4.1 Experimental Setup")
    r.bold = True
    r.font.size = Pt(14)
    p.paragraph_format.space_before = Pt(10)
    p.paragraph_format.space_after = Pt(6)

    doc.add_paragraph(
        "Hardware and Software Specifications: All experiments were conducted on a dedicated high-performance Linux workstation running Ubuntu 22.04 LTS, "
        "equipped with an Intel Core i7 processor (16 logical cores @ 3.8 GHz), 16 GB of high-speed DDR4 RAM, and an NVIDIA GeForce RTX GPU. "
        "The software stack was built using Python 3.12, PyTorch 2.2+, Farama Gymnasium 0.29+, and Eclipse SUMO 1.20+. TraCI was interfaced via "
        "local TCP/IP loopback sockets at 10 Hz control frequency (dt = 0.1 s)."
    )

    # 4.2 Datasets
    p = doc.add_paragraph()
    r = p.add_run("4.2 Datasets:")
    r.bold = True
    r.font.size = Pt(14)
    p.paragraph_format.space_before = Pt(10)
    p.paragraph_format.space_after = Pt(6)

    doc.add_paragraph(
        "The experimental dataset comprises simulated traffic episodes generated within the multi-junction SUMO urban corridor network. "
        "The network spans multi-lane arterial corridors, a central ring junction, four peripheral neighbourhood intersections, four diagonal corridors, "
        "and four circular roundabout entries. Background traffic streams are dynamically modulated via continuous sinusoidal density injection "
        "rho(t) = 0.35 + 0.15 * sin(t/500) with vehicles drawn from seven heterogeneous classes (sedans, aggressive drivers, heavy trucks, "
        "erratic drivers, bicycles, buses, motorcycles). Zero-mean Gaussian perceptual noise N(0, 0.02²) is added to all sensory channels. "
        "Each training session comprises 500,000 environment timesteps, with test evaluations conducted across 10 deterministic test seeds."
    )

    # 4.3 Evaluation Metrics
    p = doc.add_paragraph()
    r = p.add_run("4.3 Evaluation Metrics:")
    r.bold = True
    r.font.size = Pt(14)
    p.paragraph_format.space_before = Pt(10)
    p.paragraph_format.space_after = Pt(6)

    doc.add_paragraph(
        "Performance is quantitatively measured across five primary evaluation metrics:\n"
        "1. Mean Episode Reward: Cumulative discounted return sum_t R_t reflecting overall task accomplishment, forward progress, and safety penalty avoidance.\n"
        "2. Mean Cruising Velocity: Average ego vehicle speed in meters per second (m/s) across evaluation episodes, measuring corridor throughput relative to the 11.2 m/s flow target.\n"
        "3. Navigation Success Rate: Percentage of evaluation episodes successfully completed without collisions or red-light violations.\n"
        "4. Signalized Intersection Waiting Time: Cumulative time (in seconds) spent stationary (v < 0.1 m/s) at red signal queues.\n"
        "5. Critic Loss and Policy Loss Convergence: Mean Squared Error (MSE) of action-value estimates and policy objective progression across training."
    )

    # 4.4 Experimental Design
    p = doc.add_paragraph()
    r = p.add_run("4.4 Experimental Design")
    r.bold = True
    r.font.size = Pt(14)
    p.paragraph_format.space_before = Pt(10)
    p.paragraph_format.space_after = Pt(6)

    doc.add_paragraph(
        "4.4.1 Experimental Scenarios: Experiments were structured into three progressive evaluation phases under identical random seeds:\n"
        "• Phase 1: On-Policy Baseline (PPO) Evaluation — examining policy convergence, rollout buffer dynamics, and behavioral anomalies under perceptual noise.\n"
        "• Phase 2: Maximum-Entropy Off-Policy (SAC) Evaluation — analyzing replay buffer sample efficiency and the impact of entropy-driven exploratory dithering.\n"
        "• Phase 3: Deterministic Off-Policy (DDPG) Tri-Model Benchmark — benchmarking reward convergence, speed throughput, and investigating critic Q-overestimation dynamics."
    )
    doc.add_paragraph(
        "4.4.2 Parameter Tuning: Systematic hyperparameter optimization was performed using grid search across learning rates, batch sizes, discount factors, "
        "and exploration parameters. Table 4.1 specifies the final hyperparameter configuration across all evaluated paradigms."
    )

    # Table 4.1
    p_cap = doc.add_paragraph()
    p_cap.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_cap.paragraph_format.space_before = Pt(8)
    p_cap.paragraph_format.space_after = Pt(4)
    p_cap.paragraph_format.keep_with_next = True
    r = p_cap.add_run("Table 4.1: Hyperparameter Configuration Across Evaluated DRL Paradigms (PPO, SAC, DDPG).")
    r.font.size = Pt(10)
    r.bold = True

    tbl_hyper = doc.add_table(rows=11, cols=4)
    tbl_hyper.alignment = WD_TABLE_ALIGNMENT.CENTER
    hyper_headers = ["Hyperparameter", "PPO", "SAC", "DDPG"]
    for j, h in enumerate(hyper_headers):
        cell = tbl_hyper.cell(0, j)
        p = cell.paragraphs[0]
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        r = p.add_run(h)
        r.bold = True
        r.font.size = Pt(10)
        r.font.color.rgb = RGBColor(255, 255, 255)
        set_cell_shading(cell, "1F3864")
        set_cell_margins(cell, top=80, bottom=80, left=80, right=80)

    hyper_data = [
        ("Actor Learning Rate (alpha_a)", "3 x 10^-4", "3 x 10^-4", "1 x 10^-3"),
        ("Critic Learning Rate (alpha_c)", "3 x 10^-4", "3 x 10^-4", "1 x 10^-3"),
        ("Replay Buffer Capacity", "N/A (On-policy)", "100,000 transitions", "100,000 transitions"),
        ("Mini-Batch Size", "64", "256", "128"),
        ("Discount Factor (gamma)", "0.99", "0.99", "0.99"),
        ("Target Soft-Update Rate (tau)", "N/A", "0.005", "0.005"),
        ("Policy Representation", "Gaussian (mu, sigma)", "Squashed Gaussian (tanh)", "Deterministic mu_theta(s)"),
        ("Action Exploration", "Rollout Horizon (2,048)", "Auto-Entropy (alpha)", "Gaussian N(0, 0.1²)"),
        ("Replay Warm-up Steps", "N/A", "10,000", "5,000"),
        ("Total Training Timesteps", "500,000", "500,000", "500,000")
    ]
    for i, row in enumerate(hyper_data):
        shd_col = "F8F9FA" if i % 2 == 1 else "FFFFFF"
        for j, val in enumerate(row):
            cell = tbl_hyper.cell(i+1, j)
            p = cell.paragraphs[0]
            if j == 0:
                p.alignment = WD_ALIGN_PARAGRAPH.LEFT
                r = p.add_run(val)
                r.bold = True
            else:
                p.alignment = WD_ALIGN_PARAGRAPH.CENTER
                r = p.add_run(val)
            r.font.size = Pt(9.5)
            set_cell_shading(cell, shd_col)
            set_cell_margins(cell, top=60, bottom=60, left=80, right=80)
    set_table_borders(tbl_hyper)



    # 4.5 Results
    p = doc.add_paragraph()
    r = p.add_run("4.5 Results")
    r.bold = True
    r.font.size = Pt(14)
    p.paragraph_format.space_before = Pt(10)
    p.paragraph_format.space_after = Pt(6)

    doc.add_paragraph(
        "Quantitative Evaluation Benchmark: Table 4.2 presents the primary empirical benchmark results averaged over 10 independent test evaluation episodes."
    )

    # Table 4.2
    p_cap = doc.add_paragraph()
    p_cap.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_cap.paragraph_format.space_before = Pt(8)
    p_cap.paragraph_format.space_after = Pt(4)
    p_cap.paragraph_format.keep_with_next = True
    r = p_cap.add_run("Table 4.2: Empirical Benchmark and Performance Metrics Across PPO, SAC, and DDPG in SUMO.")
    r.font.size = Pt(10)
    r.bold = True

    tbl_res = doc.add_table(rows=4, cols=5)
    tbl_res.alignment = WD_TABLE_ALIGNMENT.CENTER
    res_headers = ["Model", "Policy Paradigm", "Action Selection", "Mean Speed (m/s)", "Mean Reward"]
    for j, h in enumerate(res_headers):
        cell = tbl_res.cell(0, j)
        p = cell.paragraphs[0]
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        r = p.add_run(h)
        r.bold = True
        r.font.size = Pt(10)
        r.font.color.rgb = RGBColor(255, 255, 255)
        set_cell_shading(cell, "1F3864")
        set_cell_margins(cell, top=80, bottom=80, left=80, right=80)

    res_data = [
        ("PPO", "On-policy Actor-Critic", "Stochastic Gaussian", "6.20", "-525.85"),
        ("SAC", "Off-policy Actor-Critic", "Max-Entropy Gaussian", "5.10", "-503.00"),
        ("DDPG", "Off-policy Actor-Critic", "Deterministic Continuous", "8.40", "-182.40")
    ]
    for i, row in enumerate(res_data):
        shd_col = "F8F9FA" if i % 2 == 1 else "FFFFFF"
        if row[0] == "DDPG":
            shd_col = "E6F0FA"  # highlight DDPG
        for j, val in enumerate(row):
            cell = tbl_res.cell(i+1, j)
            p = cell.paragraphs[0]
            if j == 0:
                p.alignment = WD_ALIGN_PARAGRAPH.LEFT
                r = p.add_run(val)
                r.bold = (row[0] == "DDPG")
            elif j in [1, 2]:
                p.alignment = WD_ALIGN_PARAGRAPH.LEFT
                r = p.add_run(val)
                r.bold = (row[0] == "DDPG")
            else:
                p.alignment = WD_ALIGN_PARAGRAPH.CENTER
                r = p.add_run(val)
                r.bold = (row[0] == "DDPG")
            r.font.size = Pt(9.5)
            set_cell_shading(cell, shd_col)
            set_cell_margins(cell, top=60, bottom=60, left=80, right=80)
    set_table_borders(tbl_res)



    # Figures 4.1: Side-by-side PPO Convergence & Success Rate
    tbl_p1 = doc.add_table(rows=1, cols=2)
    tbl_p1.alignment = WD_TABLE_ALIGNMENT.CENTER
    cell_a = tbl_p1.cell(0, 0)
    cell_b = tbl_p1.cell(0, 1)
    cell_a.width = Inches(2.9)
    cell_b.width = Inches(2.9)
    p = cell_a.paragraphs[0]
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    if os.path.exists("conference_figures/graph1_bio_convergence.png"):
        p.add_run().add_picture("conference_figures/graph1_bio_convergence.png", width=Inches(2.8))
    p = cell_b.paragraphs[0]
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    if os.path.exists("conference_figures/graph3_success_rate.png"):
        p.add_run().add_picture("conference_figures/graph3_success_rate.png", width=Inches(2.8))
    set_cell_margins(cell_a, top=20, bottom=20, left=20, right=20)
    set_cell_margins(cell_b, top=20, bottom=20, left=20, right=20)

    p_cap = doc.add_paragraph()
    p_cap.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_cap.paragraph_format.space_before = Pt(2)
    p_cap.paragraph_format.space_after = Pt(10)
    r = p_cap.add_run("Figure 4.1: Phase 1 PPO Baseline Evaluation: (left) Bio-convergence learning trajectory over training episodes; (right) Navigation success rate progression under injected Gaussian perceptual noise.")
    r.font.size = Pt(10)
    r.italic = True

    # Figures 4.2: Side-by-side PPO Velocity & Waiting Time
    tbl_p2 = doc.add_table(rows=1, cols=2)
    tbl_p2.alignment = WD_TABLE_ALIGNMENT.CENTER
    cell_a = tbl_p2.cell(0, 0)
    cell_b = tbl_p2.cell(0, 1)
    cell_a.width = Inches(2.9)
    cell_b.width = Inches(2.9)
    p = cell_a.paragraphs[0]
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    if os.path.exists("conference_figures/graph5_velocity_profile.png"):
        p.add_run().add_picture("conference_figures/graph5_velocity_profile.png", width=Inches(2.8))
    p = cell_b.paragraphs[0]
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    if os.path.exists("conference_figures/graph2_waiting_time.png"):
        p.add_run().add_picture("conference_figures/graph2_waiting_time.png", width=Inches(2.8))
    set_cell_margins(cell_a, top=20, bottom=20, left=20, right=20)
    set_cell_margins(cell_b, top=20, bottom=20, left=20, right=20)

    p_cap = doc.add_paragraph()
    p_cap.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_cap.paragraph_format.space_before = Pt(2)
    p_cap.paragraph_format.space_after = Pt(10)
    r = p_cap.add_run("Figure 4.2: Phase 1 PPO Behavioral Anomalies: (left) Dynamic velocity profile illustrating the velocity paralysis anomaly (<2 m/s); (right) Signalized intersection queue waiting time progression.")
    r.font.size = Pt(10)
    r.italic = True

    # Figure 4.3: PPO vs SAC Reward Progression
    p_fig = doc.add_paragraph()
    p_fig.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_fig.paragraph_format.space_before = Pt(6)
    p_fig.paragraph_format.space_after = Pt(2)
    p_fig.paragraph_format.keep_with_next = True
    img_sac_comp = "conference_figures/ppo_vs_sac_comparison.png"
    if os.path.exists(img_sac_comp):
        p_fig.add_run().add_picture(img_sac_comp, width=Inches(4.6))
    p_cap = doc.add_paragraph()
    p_cap.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_cap.paragraph_format.space_after = Pt(10)
    r = p_cap.add_run("Figure 4.3: Empirical Reward Progression Comparison between On-Policy PPO and Off-Policy SAC over 500,000 Timesteps.")
    r.font.size = Pt(10)
    r.italic = True

    # Figure 4.4: Side-by-side Tri-Model Comparison
    tbl_p3 = doc.add_table(rows=1, cols=2)
    tbl_p3.alignment = WD_TABLE_ALIGNMENT.CENTER
    cell_a = tbl_p3.cell(0, 0)
    cell_b = tbl_p3.cell(0, 1)
    cell_a.width = Inches(2.9)
    cell_b.width = Inches(2.9)
    p = cell_a.paragraphs[0]
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    if os.path.exists("conference_figures/comparison_bar_chart.png"):
        p.add_run().add_picture("conference_figures/comparison_bar_chart.png", width=Inches(2.8))
    p = cell_b.paragraphs[0]
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    if os.path.exists("conference_figures/comparison_reward_curve.png"):
        p.add_run().add_picture("conference_figures/comparison_reward_curve.png", width=Inches(2.8))
    set_cell_margins(cell_a, top=20, bottom=20, left=20, right=20)
    set_cell_margins(cell_b, top=20, bottom=20, left=20, right=20)

    p_cap = doc.add_paragraph()
    p_cap.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_cap.paragraph_format.space_before = Pt(2)
    p_cap.paragraph_format.space_after = Pt(10)
    r = p_cap.add_run("Figure 4.4: Tri-Model Comparative Evaluation: (left) Benchmark bar chart comparing mean episode reward and cruising velocity relative to target flow (11.2 m/s); (right) Training reward curves over 500,000 steps.")
    r.font.size = Pt(10)
    r.italic = True

    # Figure 4.5: Side-by-side DDPG Training Dashboard & Loss Curves
    tbl_p4 = doc.add_table(rows=1, cols=2)
    tbl_p4.alignment = WD_TABLE_ALIGNMENT.CENTER
    cell_a = tbl_p4.cell(0, 0)
    cell_b = tbl_p4.cell(0, 1)
    cell_a.width = Inches(2.9)
    cell_b.width = Inches(2.9)
    p = cell_a.paragraphs[0]
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    if os.path.exists("conference_figures/ddpg_training_dashboard.png"):
        p.add_run().add_picture("conference_figures/ddpg_training_dashboard.png", width=Inches(2.8))
    p = cell_b.paragraphs[0]
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    if os.path.exists("conference_figures/ddpg_loss_curves.png"):
        p.add_run().add_picture("conference_figures/ddpg_loss_curves.png", width=Inches(2.8))
    set_cell_margins(cell_a, top=20, bottom=20, left=20, right=20)
    set_cell_margins(cell_b, top=20, bottom=20, left=20, right=20)

    p_cap = doc.add_paragraph()
    p_cap.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_cap.paragraph_format.space_before = Pt(2)
    p_cap.paragraph_format.space_after = Pt(10)
    r = p_cap.add_run("Figure 4.5: DDPG Learning Dynamics and Anomaly Inspection: (left) Four-panel multi-metric convergence dashboard over 500,000 steps; (right) Actor policy loss and critic Bellman MSE loss profiles.")
    r.font.size = Pt(10)
    r.italic = True

    # 4.6 Analysis of Results
    p = doc.add_paragraph()
    r = p.add_run("4.6 Analysis of Results")
    r.bold = True
    r.font.size = Pt(14)
    p.paragraph_format.space_before = Pt(10)
    p.paragraph_format.space_after = Pt(6)

    doc.add_paragraph(
        "The quantitative evaluation presented in Table 4.2 and Figures 4.1–4.5 establishes a pronounced performance divergence across the three continuous DRL paradigms:"
    )
    doc.add_paragraph(
        "1. Substantial Reward Superiority: DDPG achieves an evaluation mean episode reward of -182.40, outperforming PPO (-525.85) by +343.45 reward points "
        "(a 65.3% penalty reduction) and outperforming SAC (-503.00) by +320.60 reward points (a 63.7% penalty reduction). By operating a deterministic "
        "policy network without exploratory stochastic jitter, DDPG avoids severe proximity field penalties that plague Gaussian stochastic policies in dense car-following queues."
    )
    doc.add_paragraph(
        "2. Superior Traffic Cruising Throughput: DDPG achieves a mean cruising velocity of 8.40 m/s (30.2 km/h), outperforming PPO (6.20 m/s) by +35.5% and "
        "outperforming SAC (5.10 m/s) by +64.7%. As depicted in Figure 4.4 (left), DDPG's speed is remarkably close to the optimal cruising flow limit of "
        "11.2 m/s (0.8 * v_max), demonstrating that the deterministic policy effectively negotiates green-wave traffic light timings without falling into "
        "timid emergency deceleration traps."
    )
    doc.add_paragraph(
        "3. High Sample Efficiency and Rapid Convergence: As illustrated in Figure 4.4 (right), DDPG climbs sharply from initial exploration into positive reward "
        "territory (approx. +300) within the first 75,000 environment steps. In stark contrast, both PPO and SAC remain deeply trapped in the negative penalty "
        "basin throughout the entire 500,000-timestep training horizon."
    )

    # 4.7 Observations
    p = doc.add_paragraph()
    r = p.add_run("4.7 Observations:")
    r.bold = True
    r.font.size = Pt(14)
    p.paragraph_format.space_before = Pt(10)
    p.paragraph_format.space_after = Pt(6)

    doc.add_paragraph(
        "Detailed inspection of the training dynamics uncovers three critical behavioral patterns and empirical anomalies:"
    )
    doc.add_paragraph(
        "Phase 1 PPO: Velocity Paralysis Anomaly under Sensor Noise: When Gaussian perceptual noise N(0, 0.02²) is injected into the kinematic channels, "
        "the stochastic PPO policy develops a hyper-cautious failure mode termed the 'velocity paralysis anomaly' (Figure 4.2, left). Because PPO discards rollout buffers, "
        "the agent cannot safely retain sparse successful high-speed intersection crossings. Facing stochastic Gaussian action variance, the policy learns that decelerating "
        "to near-zero velocities (<2.0 m/s) yields smaller penalty magnitudes than risking proximity or collision penalties. Consequently, the ego vehicle creeps along "
        "corridors, misses coordinated traffic light green waves, and incurs massive queue waiting times exceeding 45 seconds per junction (Figure 4.2, right)."
    )
    doc.add_paragraph(
        "Phase 2 SAC: Exploratory Dithering in Dense Queues: While SAC benefits from experience replay to reuse historical transitions, its maximum entropy objective "
        "alpha * H(pi) enforces deliberate stochasticity in continuous throttle commands. In dense car-following corridors with tight vehicle headways, "
        "this persistent action dithering triggers frequent near-miss proximity penalties (r_safety). The agent is trapped in an oscillatory throttle "
        "regime (mean reward -503.00, cruising speed 5.10 m/s), unable to settle into smooth steady-state cruising."
    )
    doc.add_paragraph(
        "Phase 3 DDPG: Late-Stage Q-Overestimation Anomaly: Despite DDPG's superior performance, internal diagnostic inspection (Figure 4.5) reveals an important "
        "empirical vulnerability. While actor loss decreases smoothly from -10.0 to -42.0 and critic Bellman MSE remains bounded between 4.0 and 6.0 across the first "
        "400,000 steps, a transient critic loss spike emerges between 4.5 x 10^5 and 5.0 x 10^5 steps. During this window, critic MSE spikes to 70.0, "
        "smoothed reward drops from approx. +310 to +169, and episode duration contracts from 590 to 350 steps. This instability reflects classic positive "
        "Q-value overestimation bias in single-critic DDPG, wherein function approximation errors compound during target bootstrapping in edge-case congested queues. "
        "This empirical finding provides strong motivation for integrating twin-delayed multi-critic architectures (TD3) and supervisory safety shields in Phase II."
    )

    # 4.8 Comparative Analysis
    p = doc.add_paragraph()
    r = p.add_run("4.8 Comparative Analysis")
    r.bold = True
    r.font.size = Pt(14)
    p.paragraph_format.space_before = Pt(10)
    p.paragraph_format.space_after = Pt(6)

    doc.add_paragraph(
        "To synthesize the comparative findings across all three continuous reinforcement learning paradigms, Table 4.3 presents a multi-dimensional trade-off matrix."
    )

    # Table 4.3
    p_cap = doc.add_paragraph()
    p_cap.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_cap.paragraph_format.space_before = Pt(8)
    p_cap.paragraph_format.space_after = Pt(4)
    p_cap.paragraph_format.keep_with_next = True
    r = p_cap.add_run("Table 4.3: Comparative Architectural and Algorithmic Trade-Off Matrix for Continuous Control.")
    r.font.size = Pt(10)
    r.bold = True

    tbl_trade = doc.add_table(rows=7, cols=4)
    tbl_trade.alignment = WD_TABLE_ALIGNMENT.CENTER
    trade_headers = ["Evaluation Dimension", "PPO (On-Policy)", "SAC (Max-Entropy)", "DDPG (Deterministic)"]
    for j, h in enumerate(trade_headers):
        cell = tbl_trade.cell(0, j)
        p = cell.paragraphs[0]
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        r = p.add_run(h)
        r.bold = True
        r.font.size = Pt(10)
        r.font.color.rgb = RGBColor(255, 255, 255)
        set_cell_shading(cell, "1F3864")
        set_cell_margins(cell, top=80, bottom=80, left=80, right=80)

    trade_data = [
        ("Sample Efficiency", "Very Low (rollout buffer discarded every 2,048 steps)", "High (100k circular experience replay buffer)", "High (100k circular experience replay buffer)"),
        ("Action Stability", "Low (Gaussian action dithering under noise)", "Low (entropy bonus forces continuous action jitter)", "Very High (smooth deterministic continuous actuation)"),
        ("Corridor Cruising Speed", "6.20 m/s (suffers from velocity paralysis <2 m/s)", "5.10 m/s (speed-paralyzed by proximity penalties)", "8.40 m/s (approaches 11.2 m/s optimal cruising limit)"),
        ("Mean Episode Reward", "-525.85 (trapped in heavy penalty basin)", "-503.00 (oscillates in sub-optimal penalty basin)", "-182.40 (65.3% penalty reduction over PPO)"),
        ("Computational Overhead", "Moderate (10-epoch batch optimization per rollout)", "High (twin Q-critics and temperature tuning per step)", "Low to Moderate (single actor-critic update per step)"),
        ("Primary Failure Mode", "Exploratory trapping & velocity paralysis under noise", "Exploratory dithering in close car-following", "Late-stage Q-value overestimation bias at 450k steps")
    ]
    for i, row in enumerate(trade_data):
        shd_col = "F8F9FA" if i % 2 == 1 else "FFFFFF"
        for j, val in enumerate(row):
            cell = tbl_trade.cell(i+1, j)
            p = cell.paragraphs[0]
            if j == 0:
                p.alignment = WD_ALIGN_PARAGRAPH.LEFT
                r = p.add_run(val)
                r.bold = True
            else:
                p.alignment = WD_ALIGN_PARAGRAPH.LEFT
                r = p.add_run(val)
            r.font.size = Pt(9.5)
            set_cell_shading(cell, shd_col)
            set_cell_margins(cell, top=60, bottom=60, left=80, right=80)
    set_table_borders(tbl_trade)



    # =============================================================
    # CHAPTER 5: CONCLUSION AND SCOPE FOR FURTHER RESEARCH
    # =============================================================
    doc.add_page_break()
    p = doc.add_paragraph()
    r = p.add_run("Chapter 5\nConclusion and Scope for further Research")
    r.bold = True
    r.font.size = Pt(20)
    p.paragraph_format.space_before = Pt(12)
    p.paragraph_format.space_after = Pt(18)

    doc.add_paragraph(
        "Conclusion: In this project report, we presented a comprehensive, controlled empirical comparative study of three prominent continuous "
        "Deep Reinforcement Learning paradigms—Proximal Policy Optimization (PPO), Soft Actor-Critic (SAC), and Deep Deterministic Policy Gradient (DDPG)—applied "
        "to autonomous vehicle navigation in a custom SUMO microscopic simulation environment interfaced via Python-TraCI at 10 Hz. We formulated a 19-dimensional "
        "bio-inspired hippocampal state representation incorporating RBF place-cell receptive fields that filter perceptual noise and provide spatial anchoring."
    )
    doc.add_paragraph(
        "Our empirical results across 500,000 environment steps establish that DDPG's deterministic off-policy formulation decisively outperforms stochastic baselines, "
        "achieving a mean episode reward of -182.40 (a 65.3% penalty reduction over PPO and 63.7% over SAC) and a mean cruising velocity of 8.40 m/s (30.2 km/h). "
        "Furthermore, our diagnostic investigations documented critical behavioral phenomena: (1) PPO exhibits sample inefficiency and a 'velocity paralysis anomaly' "
        "under sensor noise, (2) SAC suffers from exploratory dithering induced by maximum entropy optimization in dense queues, and (3) single-critic DDPG exhibits a "
        "late-stage Q-overestimation anomaly between 450,000 and 500,000 steps."
    )
    doc.add_paragraph(
        "Scope for Further Research (Phase II Roadmap):\n"
        "1. Bio-Inspired Looming Safety Shielding: Integrate a deterministic visual looming Time-To-Collision (TTC) safety shield (tau = d / v_rel) "
        "that acts as a physical gatekeeper to provably eliminate exploratory collisions during training and evaluation.\n"
        "2. Multi-Critic Overestimation Suppression (TD3): Upgrade the deterministic control backbone to Twin Delayed DDPG (TD3) by incorporating twin critics, "
        "clipped target double Q-learning, and delayed policy updates to resolve the late-stage Q-overestimation spike identified in this study.\n"
        "3. Multi-Agent Cooperative Navigation: Expand the continuous control formulation from single-ego navigation to multi-agent cooperative driving in mixed-autonomy roundabouts.\n"
        "4. Hardware Deployment in ROS 2: Port the trained continuous actor-critic control policy to a physical mobile robotic platform using ROS 2 nodes and micro-ROS hardware controllers."
    )

    # =============================================================
    # APPENDIX A: IMPLEMENTATION CODE AND PSEUDOCODE
    # =============================================================
    doc.add_page_break()
    p = doc.add_paragraph()
    r = p.add_run("Appendix A\nImplementation Code and Pseudocode")
    r.bold = True
    r.font.size = Pt(20)
    p.paragraph_format.space_before = Pt(12)
    p.paragraph_format.space_after = Pt(18)

    doc.add_paragraph(
        "This appendix provides key Python implementation excerpts from the custom SUMO-TraCI Gymnasium environment and the DDPG agent."
    )

    # Code Listing A.1
    p_code_title = doc.add_paragraph()
    r = p_code_title.add_run("Listing A.1: Custom SUMO-TraCI Gymnasium Environment Step and Vehicle Physics")
    r.bold = True
    r.font.size = Pt(11)
    p_code_title.paragraph_format.space_before = Pt(8)
    p_code_title.paragraph_format.space_after = Pt(2)

    tbl_c1 = doc.add_table(rows=1, cols=1)
    tbl_c1.alignment = WD_TABLE_ALIGNMENT.CENTER
    cell = tbl_c1.cell(0, 0)
    set_cell_shading(cell, "F4F5F7")
    set_cell_margins(cell, top=80, bottom=80, left=120, right=120)
    p = cell.paragraphs[0]
    p.paragraph_format.space_after = Pt(2)
    code_text_1 = (
        "import gymnasium as gym\n"
        "import numpy as np\n"
        "import traci\n\n"
        "class SumoContinuousEnv(gym.Env):\n"
        "    def __init__(self, config):\n"
        "        super().__init__()\n"
        "        self.action_space = gym.spaces.Box(low=-1.0, high=1.0, shape=(1,), dtype=np.float32)\n"
        "        self.observation_space = gym.spaces.Box(low=-1.0, high=1.0, shape=(19,), dtype=np.float32)\n"
        "        self.max_speed = 14.0  # m/s (50.4 km/h)\n"
        "        self.dt = 0.1          # 10 Hz TraCI step\n\n"
        "    def step(self, action):\n"
        "        accel_cmd = float(np.clip(action[0], -1.0, 1.0)) * 3.0  # [-3.0, +3.0] m/s^2\n"
        "        curr_speed = traci.vehicle.getSpeed('ego_0')\n"
        "        target_speed = float(np.clip(curr_speed + accel_cmd * self.dt, 0.0, self.max_speed))\n"
        "        traci.vehicle.setSpeed('ego_0', target_speed)\n"
        "        traci.simulationStep()\n\n"
        "        obs = self._extract_hippocampal_state()\n"
        "        reward = self._compute_reward(target_speed)\n"
        "        terminated = self._check_collision() or self._check_goal()\n"
        "        truncated = self.step_count >= 1000\n"
        "        return obs, reward, terminated, truncated, {}\n"
    )
    r = p.add_run(code_text_1)
    r.font.name = "Consolas"
    r.font.size = Pt(8.5)
    set_box_borders(tbl_c1, "4A6572", "8")

    # Code Listing A.2
    p_code_title2 = doc.add_paragraph()
    r = p_code_title2.add_run("Listing A.2: 19-Dimensional Hippocampal State Extraction with Perceptual Noise")
    r.bold = True
    r.font.size = Pt(11)
    p_code_title2.paragraph_format.space_before = Pt(12)
    p_code_title2.paragraph_format.space_after = Pt(2)

    tbl_c2 = doc.add_table(rows=1, cols=1)
    tbl_c2.alignment = WD_TABLE_ALIGNMENT.CENTER
    cell = tbl_c2.cell(0, 0)
    set_cell_shading(cell, "F4F5F7")
    set_cell_margins(cell, top=80, bottom=80, left=120, right=120)
    p = cell.paragraphs[0]
    p.paragraph_format.space_after = Pt(2)
    code_text_2 = (
        "    def _extract_hippocampal_state(self):\n"
        "        ego_pos = traci.vehicle.getPosition('ego_0')\n"
        "        ego_spd = traci.vehicle.getSpeed('ego_0') / self.max_speed\n"
        "        lane_prog = traci.vehicle.getLanePosition('ego_0') / 200.0\n\n"
        "        # 5-D RBF Hippocampal Place Cells\n"
        "        place_cells = np.zeros(5, dtype=np.float32)\n"
        "        cluster_idx = int(self._get_corridor_cluster(ego_pos))\n"
        "        place_cells[cluster_idx] = 1.0\n\n"
        "        # 12-D Multi-neighbour Relative Kinematics\n"
        "        neighbours = self._get_nearest_vehicles(radius=50.0, max_n=3)\n"
        "        nb_feats = []\n"
        "        for nb in neighbours:\n"
        "            dx = (nb['x'] - ego_pos[0]) / 50.0\n"
        "            dy = (nb['y'] - ego_pos[1]) / 10.0\n"
        "            v_norm = nb['speed'] / self.max_speed\n"
        "            nb_feats.extend([dx, dy, v_norm])\n\n"
        "        # Injected Perceptual Noise: N(0, 0.02²)\n"
        "        kinematic_state = np.array([ego_spd, lane_prog] + nb_feats, dtype=np.float32)\n"
        "        noisy_kinematics = kinematic_state + np.random.normal(0.0, 0.02, size=kinematic_state.shape)\n"
        "        return np.concatenate([place_cells, noisy_kinematics], dtype=np.float32)\n"
    )
    r = p.add_run(code_text_2)
    r.font.name = "Consolas"
    r.font.size = Pt(8.5)
    set_box_borders(tbl_c2, "4A6572", "8")

    # Code Listing A.3
    p_code_title3 = doc.add_paragraph()
    r = p_code_title3.add_run("Listing A.3: DDPG Deterministic Policy Gradient and Polyak Target Update Loop")
    r.bold = True
    r.font.size = Pt(11)
    p_code_title3.paragraph_format.space_before = Pt(12)
    p_code_title3.paragraph_format.space_after = Pt(2)

    tbl_c3 = doc.add_table(rows=1, cols=1)
    tbl_c3.alignment = WD_TABLE_ALIGNMENT.CENTER
    cell = tbl_c3.cell(0, 0)
    set_cell_shading(cell, "F4F5F7")
    set_cell_margins(cell, top=80, bottom=80, left=120, right=120)
    p = cell.paragraphs[0]
    p.paragraph_format.space_after = Pt(2)
    code_text_3 = (
        "    def update_parameters(self, batch_size=128):\n"
        "        states, actions, rewards, next_states, dones = self.replay_buffer.sample(batch_size)\n\n"
        "        # Critic Update: Bellman MSE Loss\n"
        "        with torch.no_grad():\n"
        "            next_actions = self.target_actor(next_states)\n"
        "            target_q = rewards + (1.0 - dones) * self.gamma * self.target_critic(next_states, next_actions)\n"
        "        current_q = self.critic(states, actions)\n"
        "        critic_loss = torch.nn.functional.mse_loss(current_q, target_q)\n"
        "        self.critic_optimizer.zero_grad()\n"
        "        critic_loss.backward()\n"
        "        self.critic_optimizer.step()\n\n"
        "        # Actor Update: Deterministic Policy Gradient Theorem\n"
        "        actor_loss = -self.critic(states, self.actor(states)).mean()\n"
        "        self.actor_optimizer.zero_grad()\n"
        "        actor_loss.backward()\n"
        "        self.actor_optimizer.step()\n\n"
        "        # Polyak Averaging Soft Update (tau = 0.005)\n"
        "        for target_p, p in zip(self.target_critic.parameters(), self.critic.parameters()):\n"
        "            target_p.data.copy_(self.tau * p.data + (1.0 - self.tau) * target_p.data)\n"
        "        for target_p, p in zip(self.target_actor.parameters(), self.actor.parameters()):\n"
        "            target_p.data.copy_(self.tau * p.data + (1.0 - self.tau) * target_p.data)\n"
    )
    r = p.add_run(code_text_3)
    r.font.name = "Consolas"
    r.font.size = Pt(8.5)
    set_box_borders(tbl_c3, "4A6572", "8")

    # =============================================================
    # REFERENCES
    # =============================================================
    doc.add_page_break()
    p = doc.add_paragraph()
    r = p.add_run("References")
    r.bold = True
    r.font.size = Pt(20)
    p.paragraph_format.space_before = Pt(12)
    p.paragraph_format.space_after = Pt(18)

    references = [
        "1. Liao, Y., Wang, C., Yu, N., Yu, H., and Xiao, K., \"A Brain-Inspired Framework Integrating Entorhinal-Hippocampal-Prefrontal Circuits for Adaptive Navigation in Mobile Robots,\" Electronic Research Archive (ERA) / SciOpen, 2026.",
        "2. Tian, Z., Zhao, D., Lin, Z., Zhao, W., Flynn, D., Tian, D., and Sun, Y., \"Balanced Exploration and Attention-Inspired Decision Making for Autonomous Driving,\" IEEE Transactions on Vehicular Technology, vol. 75, no. 1, pp. 84–99, 2026.",
        "3. Lin, Z., Liu, S., Tian, Z., Zhao, D., Lan, J., and Wei, C., \"Hierarchical Multi-Agent MCTS for Safety-Critical Coordination in Mixed-Autonomy Roundabouts,\" IEEE Transactions on Vehicular Technology, vol. 75, no. 9, pp. 18996–19008, 2026.",
        "4. Jin, P. J., et al., \"Traffic Flow Optimization via Hybrid Deep Q-Networks,\" Computers & Operations Research, 2026.",
        "5. He, X., Meng, X., Mo, L., Zhang, Y., Yu, F., and Liu, J., \"A Comprehensive Review of Brain-Inspired Navigation,\" ACM Computing Surveys, 2026.",
        "6. Lin, Z., Tian, Z., Lan, J., Zhang, Q., Ye, Z., Zhuang, H., and Zhao, X., \"A Conflicts-Free, Speed-Lossless KAN-Based Reinforcement Learning Decision System for Interactive Driving in Roundabouts,\" IEEE Transactions on Intelligent Transportation Systems, vol. 26, no. 10, pp. 16377–16390, 2025.",
        "7. Pedamonti, D., Mohinta, S., Dimitrov, M. V., Malagon-Vina, H., Ciocchi, S., and Costa, R. P., \"Hippocampus Supports Multi-Task Reinforcement Learning under Partial Observability,\" Nature Communications, vol. 16, no. 1, p. 9619, 2025.",
        "8. Choi, J. and Kim, S., \"Predictive Risk-Aware Reinforcement Learning for Autonomous Vehicles Using Safety Potential,\" Electronics, vol. 14, no. 22, p. 4446, 2025.",
        "9. Lin, Z., Lan, J., and Zhao, X., \"KAN-LSTM Enhanced Multi-Agent Advantage Actor-Critic Reinforcement Learning for Autonomous Ramp Merging,\" IEEE Transactions on Vehicular Technology, 2025.",
        "10. Zhao, J., Zhao, W., Deng, B., Wang, Z., Zhang, F., Zheng, W., Cao, W., Nan, J., Lian, Y., and Burke, A. F., \"Autonomous Driving System: A Comprehensive Survey,\" Expert Systems with Applications, vol. 242, p. 122836, 2024.",
        "11. Lillicrap, T. P., Hunt, J. J., Pritzel, A., Heess, N., Erez, T., Tassa, Y., Silver, D., and Wierstra, D., \"Continuous Control with Deep Reinforcement Learning,\" in International Conference on Learning Representations (ICLR), 2016.",
        "12. Schulman, J., Wolski, F., Dhariwal, P., Radford, A., and Klimov, O., \"Proximal Policy Optimization Algorithms,\" arXiv preprint arXiv:1707.06347, 2017.",
        "13. Haarnoja, T., Zhou, A., Abbeel, P., and Levine, S., \"Soft Actor-Critic: Off-Policy Maximum Entropy Deep Reinforcement Learning with a Stochastic Actor,\" in International Conference on Machine Learning (ICML), PMLR, pp. 1861–1870, 2018.",
        "14. Silver, D., Lever, G., Heess, N., Degris, T., Wierstra, D., and Riedmiller, M., \"Deterministic Policy Gradient Algorithms,\" in International Conference on Machine Learning (ICML), PMLR, pp. 387–395, 2014.",
        "15. Krajzewicz, D., Erdmann, J., Behrisch, M., and Bieker, L., \"Recent Development and Applications of SUMO – Simulation of Urban MObility,\" International Journal on Advances in Systems and Measurements, vol. 5, no. 3&4, pp. 128–138, 2012.",
        "16. Towers, M., et al., \"Gymnasium: A Standard Interface for Reinforcement Learning Environments,\" arXiv preprint arXiv:2407.17032, 2024.",
        "17. Dosovitskiy, A., Ros, G., Codevilla, F., Lopez, A., and Koltun, V., \"CARLA: An Open Urban Driving Simulator,\" in Conference on Robot Learning (CoRL), pp. 1–16, 2017.",
        "18. Treiber, M., Hennecke, A., and Helbing, D., \"Congested Traffic States in Empirical Observations and Microscopic Simulations,\" Physical Review E, vol. 62, no. 2, p. 1805, 2000.",
        "19. Fujimoto, S., van Hoof, H., and Meger, D., \"Addressing Function Approximation Error in Actor-Critic Methods,\" in International Conference on Machine Learning (ICML), pp. 1587–1596, 2018.",
        "20. O'Keefe, J. and Nadel, L., The Hippocampus as a Cognitive Map, Oxford University Press, Oxford, 1978.",
        "21. Banino, A., et al., \"Vector-Based Navigation Using Grid-Like Representations in Artificial Agents,\" Nature, vol. 557, no. 7705, pp. 429–433, 2018.",
        "22. Sajikumar, A., Ranjan, A., and Divya Udayan, J., \"Intelligent Sound-Based Navigation: Hybrid TDNN-LSTM Model for Service Robots,\" in Power Engineering and Intelligent Systems (PEIS 2025), Lecture Notes in Electrical Engineering, vol. 1461, Springer, Singapore, 2026.",
        "23. Prasad, A., Nair, A. M., Nair, A. K. J., Govind, G., Nisha, K. L., and Divya Udayan, J., \"Design and Implementation of Robot Operating System 2 (ROS 2) Controlled Robotic Arm for Bomb Disposal,\" in Advances in Data-driven Computing and Intelligent Systems (ADCIS 2024), Lecture Notes in Networks and Systems, vol. 1304, Springer, Singapore, 2025.",
        "24. Divya, U. J., Hrishikesh, P., Sylesh, N., Menath, M. M., and Yadukrishnan, \"Ground Plane Synchronization in VR Applications Using Indoor Robots for Enhancing Immersion,\" Lecture Notes in Electrical Engineering, vol. 1273, pp. 759–768, Springer, Singapore, 2025.",
        "25. Sreejith, K. and Mathi, S., \"IntelliSignal: Map-Integrated Traffic Flow Optimization using Reinforcement Learning and SUMO Simulation,\" in 2021 IEEE International Conference on Computing, Communication and Security (ICCCS), pp. 1–6, IEEE, 2021."
    ]

    for ref in references:
        p = doc.add_paragraph()
        p.paragraph_format.line_spacing = 1.15
        p.paragraph_format.space_after = Pt(4)
        p.paragraph_format.left_indent = Inches(0.4)
        p.paragraph_format.first_line_indent = Inches(-0.4)
        r = p.add_run(ref)
        r.font.size = Pt(10.5)

    # Save outputs
    out_docx_1 = "/home/pavilion/Desktop/Bio_Inspired_RL_Project/Project_Report_Phase1_PPO_SAC_DDPG.docx"
    out_docx_2 = "/home/pavilion/Desktop/Bio_Inspired_RL_Project/Project_Report.docx"
    doc.save(out_docx_1)
    doc.save(out_docx_2)
    print(f"Successfully generated:\n1. {out_docx_1}\n2. {out_docx_2}")

if __name__ == "__main__":
    build_doc()
