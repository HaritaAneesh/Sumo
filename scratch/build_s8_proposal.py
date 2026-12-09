#!/usr/bin/env python3
"""Build S8 B.Tech AI & DS Extended Project Proposal (23AID499 - Project Phase II)
faithfully matching the official 7-page template layout and visual styling.
"""

from docx import Document
from docx.shared import Inches, Pt, RGBColor, Cm
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT, WD_ALIGN_VERTICAL
from docx.oxml import OxmlElement, parse_xml
from docx.oxml.ns import nsdecls, qn

NAVY_HEX = "153057"
LIGHT_BG_HEX = "F1F5F9"
ALT_ROW_HEX = "F8FAFC"
BORDER_HEX = "CBD5E1"
WHITE_HEX = "FFFFFF"

NAVY_RGB = RGBColor(0x15, 0x30, 0x57)
TEXT_RGB = RGBColor(0x1E, 0x29, 0x3B)
MUTED_RGB = RGBColor(0x47, 0x55, 0x69)
WHITE_RGB = RGBColor(0xFF, 0xFF, 0xFF)


def set_cell_shading(cell, hex_color):
    tcPr = cell._tc.get_or_add_tcPr()
    shd = parse_xml(f'<w:shd {nsdecls("w")} w:fill="{hex_color}"/>')
    tcPr.append(shd)


def set_cell_margins(cell, top=90, bottom=90, left=130, right=130):
    tcPr = cell._tc.get_or_add_tcPr()
    tcMar = OxmlElement("w:tcMar")
    for side, val in (("top", top), ("bottom", bottom), ("left", left), ("right", right)):
        node = OxmlElement(f"w:{side}")
        node.set(qn("w:w"), str(val))
        node.set(qn("w:type"), "dxa")
        tcMar.append(node)
    tcPr.append(tcMar)


def set_cell_borders(cell, top=None, bottom=None, left=None, right=None):
    tcPr = cell._tc.get_or_add_tcPr()
    tcBorders = OxmlElement("w:tcBorders")
    for side, spec in (("top", top), ("bottom", bottom), ("left", left), ("right", right)):
        if spec is None:
            continue
        val, sz, color = spec
        el = OxmlElement(f"w:{side}")
        el.set(qn("w:val"), val)
        el.set(qn("w:sz"), str(sz))
        el.set(qn("w:space"), "0")
        el.set(qn("w:color"), color)
        tcBorders.append(el)
    tcPr.append(tcBorders)


def set_table_borders(table, color=BORDER_HEX, sz="4"):
    tblPr = table._tbl.tblPr
    borders = parse_xml(
        f'<w:tblBorders {nsdecls("w")}>'
        f'<w:top w:val="single" w:sz="{sz}" w:space="0" w:color="{color}"/>'
        f'<w:left w:val="single" w:sz="{sz}" w:space="0" w:color="{color}"/>'
        f'<w:bottom w:val="single" w:sz="{sz}" w:space="0" w:color="{color}"/>'
        f'<w:right w:val="single" w:sz="{sz}" w:space="0" w:color="{color}"/>'
        f'<w:insideH w:val="single" w:sz="{sz}" w:space="0" w:color="{color}"/>'
        f'<w:insideV w:val="single" w:sz="{sz}" w:space="0" w:color="{color}"/>'
        f'</w:tblBorders>'
    )
    tblPr.append(borders)


def set_col_widths(table, widths_inches):
    table.autofit = False
    tblPr = table._tbl.tblPr
    tblLayout = parse_xml(f'<w:tblLayout {nsdecls("w")} w:type="fixed"/>')
    tblPr.append(tblLayout)
    tblGrid = table._tbl.tblGrid
    for grid_col, w in zip(tblGrid.gridCol_lst, widths_inches):
        grid_col.w = Inches(w)
    for idx, w in enumerate(widths_inches):
        table.columns[idx].width = Inches(w)
    for row in table.rows:
        for idx, w in enumerate(widths_inches):
            row.cells[idx].width = Inches(w)


def prevent_row_split(row):
    trPr = row._tr.get_or_add_trPr()
    trPr.append(OxmlElement("w:cantSplit"))


def repeat_header_row(row):
    trPr = row._tr.get_or_add_trPr()
    trPr.append(OxmlElement("w:tblHeader"))


def add_run(p, text, size=9.5, bold=False, italic=False, color=TEXT_RGB, font="Cambria"):
    r = p.add_run(text)
    r.font.name = font
    r.font.size = Pt(size)
    r.bold = bold
    r.italic = italic
    r.font.color.rgb = color
    return r


def add_spacer(doc, pt=4):
    p = doc.add_paragraph()
    p.paragraph_format.space_before = Pt(0)
    p.paragraph_format.space_after = Pt(pt)
    p.paragraph_format.line_spacing = 1.0


def add_section_heading(doc, text, is_major=True):
    p = doc.add_paragraph()
    p.paragraph_format.space_before = Pt(9 if is_major else 6)
    p.paragraph_format.space_after = Pt(3)
    p.paragraph_format.keep_with_next = True
    add_run(p, text, size=12 if is_major else 10.5, bold=True, color=NAVY_RGB)
    if is_major:
        pPr = p._p.get_or_add_pPr()
        pBdr = parse_xml(
            f'<w:pBdr {nsdecls("w")}>'
            f'<w:bottom w:val="single" w:sz="12" w:space="2" w:color="{NAVY_HEX}"/>'
            f'</w:pBdr>'
        )
        pPr.append(pBdr)
    return p


def add_instruction_box(doc, bullets):
    tbl = doc.add_table(rows=1, cols=1)
    tbl.alignment = WD_TABLE_ALIGNMENT.CENTER
    set_col_widths(tbl, [7.1])
    cell = tbl.cell(0, 0)
    set_cell_shading(cell, LIGHT_BG_HEX)
    set_cell_margins(cell, top=75, bottom=75, left=140, right=120)
    set_cell_borders(
        cell,
        top=("single", 4, BORDER_HEX),
        bottom=("single", 4, BORDER_HEX),
        right=("single", 4, BORDER_HEX),
        left=("single", 18, NAVY_HEX),
    )
    prevent_row_split(tbl.rows[0])

    p0 = cell.paragraphs[0]
    p0.paragraph_format.space_before = Pt(0)
    p0.paragraph_format.space_after = Pt(2)
    add_run(p0, "Instructions:", size=9.0, bold=True, italic=True, color=NAVY_RGB)

    for b in bullets:
        pb = cell.add_paragraph()
        pb.paragraph_format.space_before = Pt(0)
        pb.paragraph_format.space_after = Pt(1.5)
        pb.paragraph_format.left_indent = Inches(0.18)
        pb.paragraph_format.first_line_indent = Inches(-0.12)
        pb.paragraph_format.line_spacing = 1.08
        add_run(pb, f"•  {b}", size=8.6, italic=False, color=MUTED_RGB)

    add_spacer(doc, pt=3)


def add_response_box(doc, heading, paragraphs, image_path=None, image_width=6.6):
    tbl = doc.add_table(rows=1, cols=1)
    tbl.alignment = WD_TABLE_ALIGNMENT.CENTER
    set_col_widths(tbl, [7.1])
    cell = tbl.cell(0, 0)
    set_cell_shading(cell, WHITE_HEX)
    set_cell_margins(cell, top=95, bottom=95, left=140, right=140)
    set_cell_borders(
        cell,
        top=("single", 6, BORDER_HEX),
        bottom=("single", 6, BORDER_HEX),
        left=("single", 6, BORDER_HEX),
        right=("single", 6, BORDER_HEX),
    )

    p0 = cell.paragraphs[0]
    p0.paragraph_format.space_before = Pt(0)
    p0.paragraph_format.space_after = Pt(4)
    add_run(p0, heading, size=9.5, bold=True, color=NAVY_RGB)

    if image_path:
        p_img = cell.add_paragraph()
        p_img.alignment = WD_ALIGN_PARAGRAPH.CENTER
        p_img.paragraph_format.space_before = Pt(2)
        p_img.paragraph_format.space_after = Pt(6)
        p_img.add_run().add_picture(image_path, width=Inches(image_width))

    for item in paragraphs:
        p = cell.add_paragraph()
        p.paragraph_format.space_before = Pt(1)
        p.paragraph_format.space_after = Pt(3.5)
        p.paragraph_format.line_spacing = 1.13
        if isinstance(item, tuple):
            lead, body = item
            add_run(p, lead, size=9.3, bold=True, color=TEXT_RGB)
            add_run(p, body, size=9.3, bold=False, color=TEXT_RGB)
        else:
            add_run(p, item, size=9.3, bold=False, color=TEXT_RGB)

    add_spacer(doc, pt=4)


def build_styled_table(doc, headers, rows_data, col_widths, alignments=None, font_size=8.7):
    tbl = doc.add_table(rows=1 + len(rows_data), cols=len(headers))
    tbl.alignment = WD_TABLE_ALIGNMENT.CENTER
    set_table_borders(tbl, color=BORDER_HEX, sz="4")

    hdr_row = tbl.rows[0]
    repeat_header_row(hdr_row)
    prevent_row_split(hdr_row)
    for idx, htext in enumerate(headers):
        cell = hdr_row.cells[idx]
        cell.vertical_alignment = WD_ALIGN_VERTICAL.CENTER
        set_cell_shading(cell, NAVY_HEX)
        set_cell_margins(cell, top=80, bottom=80, left=100, right=100)
        p = cell.paragraphs[0]
        p.alignment = alignments[idx] if alignments else WD_ALIGN_PARAGRAPH.LEFT
        p.paragraph_format.space_before = Pt(0)
        p.paragraph_format.space_after = Pt(0)
        add_run(p, htext, size=font_size + 0.2, bold=True, color=WHITE_RGB)

    for r_idx, row_vals in enumerate(rows_data):
        row = tbl.rows[r_idx + 1]
        prevent_row_split(row)
        bg = ALT_ROW_HEX if r_idx % 2 == 1 else WHITE_HEX
        for c_idx, val in enumerate(row_vals):
            cell = row.cells[c_idx]
            cell.vertical_alignment = WD_ALIGN_VERTICAL.CENTER
            set_cell_shading(cell, bg)
            set_cell_margins(cell, top=70, bottom=70, left=100, right=100)
            p = cell.paragraphs[0]
            p.alignment = alignments[c_idx] if alignments else WD_ALIGN_PARAGRAPH.LEFT
            p.paragraph_format.space_before = Pt(0)
            p.paragraph_format.space_after = Pt(0)
            p.paragraph_format.line_spacing = 1.12
            if isinstance(val, tuple):
                lead, rest = val
                add_run(p, lead, size=font_size, bold=True, color=NAVY_RGB if c_idx == 0 else TEXT_RGB)
                add_run(p, rest, size=font_size, bold=False, color=TEXT_RGB)
            else:
                is_col0_bold = c_idx == 0 and (len(val) <= 18)
                add_run(p, val, size=font_size, bold=is_col0_bold, color=TEXT_RGB)

    set_col_widths(tbl, col_widths)
    add_spacer(doc, pt=4)
    return tbl


def main():
    doc = Document()

    # Standard Letter / A4 compact margins matching template
    section = doc.sections[0]
    section.page_width = Inches(8.27)
    section.page_height = Inches(11.69)
    section.top_margin = Inches(0.62)
    section.bottom_margin = Inches(0.62)
    section.left_margin = Inches(0.58)
    section.right_margin = Inches(0.58)
    section.header_distance = Inches(0.28)
    section.footer_distance = Inches(0.28)

    # Running Header & Footer
    hdr = section.header
    hp = hdr.paragraphs[0]
    hp.alignment = WD_ALIGN_PARAGRAPH.RIGHT
    add_run(hp, "B.Tech AI & DS | Semester 8 | Project Phase II – Extended Proposal Submission", size=8.2, color=MUTED_RGB)

    ftr = section.footer
    fp = ftr.paragraphs[0]
    fp.alignment = WD_ALIGN_PARAGRAPH.CENTER
    add_run(fp, "Artificial Intelligence & Data Science • S8 Project Documentation", size=8.2, color=MUTED_RGB)

    # ==============================================================
    # TOP NAVY BANNER
    # ==============================================================
    banner = doc.add_table(rows=1, cols=1)
    banner.alignment = WD_TABLE_ALIGNMENT.CENTER
    set_col_widths(banner, [7.1])
    bcell = banner.cell(0, 0)
    set_cell_shading(bcell, NAVY_HEX)
    set_cell_margins(bcell, top=150, bottom=150, left=140, right=140)
    bp1 = bcell.paragraphs[0]
    bp1.alignment = WD_ALIGN_PARAGRAPH.CENTER
    bp1.paragraph_format.space_after = Pt(2)
    add_run(bp1, "S8 B.Tech AI & DS – Extended Project Proposal Submission", size=14.5, bold=True, color=WHITE_RGB)
    bp2 = bcell.add_paragraph()
    bp2.alignment = WD_ALIGN_PARAGRAPH.CENTER
    bp2.paragraph_format.space_before = Pt(0)
    bp2.paragraph_format.space_after = Pt(0)
    add_run(bp2, "23AID499 – Project Phase II", size=13.0, bold=True, color=WHITE_RGB)

    add_spacer(doc, pt=6)

    # ==============================================================
    # PROJECT TEAM DETAILS TABLE
    # ==============================================================
    team_tbl = doc.add_table(rows=6, cols=3)
    team_tbl.alignment = WD_TABLE_ALIGNMENT.CENTER
    set_table_borders(team_tbl, color=BORDER_HEX, sz="4")

    # Row 0: Navy Title
    r0 = team_tbl.rows[0]
    prevent_row_split(r0)
    r0.cells[0].merge(r0.cells[2])
    set_cell_shading(r0.cells[0], NAVY_HEX)
    set_cell_margins(r0.cells[0], top=75, bottom=75, left=100, right=100)
    p = r0.cells[0].paragraphs[0]
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    add_run(p, "Project Team Details", size=9.5, bold=True, color=WHITE_RGB)

    # Row 1: Team No
    r1 = team_tbl.rows[1]
    prevent_row_split(r1)
    r1.cells[0].merge(r1.cells[2])
    set_cell_margins(r1.cells[0], top=65, bottom=65, left=100, right=100)
    p = r1.cells[0].paragraphs[0]
    add_run(p, "Team No:  04", size=9.3, bold=True, color=NAVY_RGB)

    # Row 2: Column headers
    r2 = team_tbl.rows[2]
    prevent_row_split(r2)
    team_cols = ["Roll Number", "Student Name", "Email & Contact Number"]
    for idx, cname in enumerate(team_cols):
        c = r2.cells[idx]
        set_cell_shading(c, LIGHT_BG_HEX)
        set_cell_margins(c, top=65, bottom=65, left=100, right=100)
        p = c.paragraphs[0]
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        add_run(p, cname, size=9.0, bold=True, color=NAVY_RGB)

    team_rows = [
        ["AM.AI.U4AID23042", "Harita Aneesh", "am.ai.u4aid23042@am.students.amrita.edu\n[Add Contact No.]"],
        ["AM.AI.U4AID23059", "Sheron George", "am.ai.u4aid23059@am.students.amrita.edu\n[Add Contact No.]"],
        ["—", "—", "—"],
    ]
    for idx, vals in enumerate(team_rows):
        row = team_tbl.rows[3 + idx]
        prevent_row_split(row)
        for c_i, val in enumerate(vals):
            c = row.cells[c_i]
            set_cell_margins(c, top=65, bottom=65, left=100, right=100)
            p = c.paragraphs[0]
            p.alignment = WD_ALIGN_PARAGRAPH.CENTER if c_i == 0 else WD_ALIGN_PARAGRAPH.LEFT
            add_run(p, val, size=8.8, color=TEXT_RGB)

    set_col_widths(team_tbl, [1.55, 1.65, 3.90])
    add_spacer(doc, pt=5)

    # ==============================================================
    # SUPERVISOR & SUBMISSION METADATA TABLE
    # ==============================================================
    sup_tbl = doc.add_table(rows=3, cols=3)
    sup_tbl.alignment = WD_TABLE_ALIGNMENT.CENTER
    set_table_borders(sup_tbl, color=BORDER_HEX, sz="4")

    sr0 = sup_tbl.rows[0]
    prevent_row_split(sr0)
    sr0.cells[0].merge(sr0.cells[2])
    set_cell_shading(sr0.cells[0], NAVY_HEX)
    set_cell_margins(sr0.cells[0], top=75, bottom=75, left=100, right=100)
    p = sr0.cells[0].paragraphs[0]
    add_run(p, "Supervisor & Submission Metadata", size=9.5, bold=True, color=WHITE_RGB)

    sr1 = sup_tbl.rows[1]
    prevent_row_split(sr1)
    for idx, cname in enumerate(["Supervisor Name", "Department", "Email & Contact Number"]):
        c = sr1.cells[idx]
        set_cell_shading(c, LIGHT_BG_HEX)
        set_cell_margins(c, top=65, bottom=65, left=100, right=100)
        p = c.paragraphs[0]
        add_run(p, cname, size=9.0, bold=True, color=NAVY_RGB)

    sr2 = sup_tbl.rows[2]
    prevent_row_split(sr2)
    sup_vals = [
        "Dr. Divya Udayan J\n(Assistant Professor, Senior Grade)",
        "Computer Science and Engineering (AI & DS)",
        "divyaudayanj@am.amrita.edu\n[Add Contact No.]",
    ]
    for idx, val in enumerate(sup_vals):
        c = sr2.cells[idx]
        set_cell_margins(c, top=65, bottom=65, left=100, right=100)
        p = c.paragraphs[0]
        add_run(p, val, size=8.8, color=TEXT_RGB)

    set_col_widths(sup_tbl, [2.15, 2.25, 2.70])
    add_spacer(doc, pt=4)

    # ==============================================================
    # 1. PROJECT TITLE
    # ==============================================================
    add_section_heading(doc, "1. Project Title", is_major=True)
    add_instruction_box(doc, [
        "Keep the title concise (8–15 words) and clearly indicate the application/domain.",
        "Avoid generic titles such as 'AI-based System' or 'Smart Application'.",
        "Indicate whether the title has been refined from the S7 initial submission.",
    ])
    add_response_box(doc, "Project Title:", [
        ("Finalized S8 Title (Refined from S7): ",
         "Shielded Twin-Delayed Deep Reinforcement Learning with Bio-Inspired Safety Gatekeeping and ROS 2 Hardware Deployment"),
        ("S7 Phase I Title Reference: ",
         "Bio-Inspired Continuous Autonomous Urban Navigation: A Progressive Deep Reinforcement Learning Paradigm (PPO, SAC, and DDPG) in SUMO. "
         "The S8 title narrows and advances the Phase I scope directly toward twin-critic stabilization (TD3), analytical looming safety shielding, Gazebo simulation, and physical hardware validation."),
    ])

    # ==============================================================
    # 2. PROJECT ABSTRACT & EVOLUTION FROM S7
    # ==============================================================
    add_section_heading(doc, "2. Project Abstract & Evolution from S7", is_major=True)
    add_section_heading(doc, "2.1 Extended Abstract", is_major=False)
    add_instruction_box(doc, [
        "Provide a cohesive 200–300 word summary covering the real-world problem, proposed AI/ML methodology, dataset, experimental validation strategy, and expected outcomes.",
    ])
    add_response_box(doc, "Extended Abstract (approx. 245 words):", [
        "Autonomous vehicles and ground robots operating in dense urban corridors must make high-frequency continuous acceleration and steering decisions amid unmodeled multi-agent interactions, sudden cut-ins, and sensor noise. "
        "In Project Phase I (S7), our team developed a 10 Hz SUMO-TraCI simulation framework with a 19-dimensional Hippocampal Radial Basis Function (RBF) spatial encoder and benchmarked PPO, SAC, and DDPG. While deterministic DDPG outperformed stochastic PPO (-525.85) and SAC (-503.00) with -182.40 mean return and 8.40 m/s green-wave cruising, it exhibited late-stage single-critic Q-value overestimation (critic MSE spiking to 70.0) and lacked formal collision prevention or physical deployment.",
        "Project Phase II (S8) advances this pipeline from simulation baseline to hardware-ready safe autonomy through four coupled modules: (i) Twin-Delayed Deep Deterministic Policy Gradient (TD3) utilizing clipped double Q-critics, delayed actor updates (d = 2), and target smoothing to eliminate Q-overestimation; "
        "(ii) a Bio-Inspired Time-To-Collision (TTC) Optical Looming Safety Shield (sumo_env_shielded.py) enforcing analytical emergency braking bounds whenever τ = d/v_rel drops below critical thresholds; "
        "(iii) asynchronous ROS 2 middleware (bg_gatekeeper_node, Observation.msg, ActionSignal.msg) integrated with a 3D gazal_car URDF digital twin in Gazebo; and (iv) sim-to-real deployment onto physical mobile robot hardware equipped with 2D LiDAR (/scan < 0.5 m emergency watchdog) and motor actuation (/cmd_vel).",
        "Using our custom SUMO urban arterial dataset (300 Krauss NPCs across 12 intersections), deterministic phantom-obstacle stress tests, Gazebo sensor streams, and physical hardware corridor trials, we evaluate collision rate, cruising velocity, cumulative reward, and shield interventions. Preliminary Phase II runs confirm 0.0% collisions, 11.03 m/s speed, and +249.99 mean reward for Shielded TD3.",
    ])

    add_section_heading(doc, "2.2 Scope Evolution Since S7", is_major=False)
    add_instruction_box(doc, [
        "Summarize refinements made since the S7 initial submission (e.g., narrowed scope, updated objectives, architectural pivots, or supervisor/panel feedback incorporated).",
    ])
    add_response_box(doc, "Key Updates & Feedback Incorporated Since S7:", [
        ("Phase I Scope Completed in S7: ",
         "Designed the 10 Hz SUMO-TraCI urban network (12 traffic signals), 19-D Hippocampal RBF place-cell encoder (place.py), and progressive benchmarking of PPO, SAC, and DDPG (submitted/formatted for CML 2027 Springer LNNS)."),
        ("Architectural Pivot for S8 (TD3 -> Shield -> Hardware): ",
         "Rather than re-evaluating Phase I algorithms (PPO, SAC, DDPG), S8 executes everything downstream from TD3 through physical hardware: (1) replacing single-critic DDPG with twin-critic TD3 to cure the 450K-step Q-overestimation anomaly observed in S7; "
         "(2) wrapping policy outputs inside a deterministic Bio-Inspired TTC Gatekeeper safety layer to bring collisions down to 0.0%; and (3) porting policies from SUMO kinematics into ROS 2 nodes, the gazal_car Gazebo digital twin, and physical mobile-robot hardware."),
        ("Panel & Supervisor Feedback Actioned: ",
         "Based on S7 review recommendations by Dr. Divya Udayan J and the evaluation panel, we decoupled unsafe exploration from actuation using a non-learnable looming shield, verified phantom-obstacle braking responses deterministically, and scoped hardware validation around ROS 2 LiDAR /scan emergency gating."),
    ])

    # ==============================================================
    # 3. MOTIVATION & PROBLEM STATEMENT
    # ==============================================================
    add_section_heading(doc, "3. Motivation & Problem Statement", is_major=True)
    add_section_heading(doc, "3.1 Motivation", is_major=False)
    add_instruction_box(doc, [
        "Explain the real-world problem and identify key stakeholders or beneficiaries.",
        "Mention why the problem is important and support with facts, observations, or statistics (150–250 words).",
    ])
    add_response_box(doc, "Motivation (approx. 190 words):", [
        "Urban intersections and congested mixed-traffic arterials account for a disproportionate share of road collisions due to delayed human perception, sudden lane intrusions, and nonlinear car-following dynamics. While Deep Reinforcement Learning (DRL) offers adaptive closed-loop control without hand-crafted rules, raw neural policies fail real-world safety certification. "
        "In our empirical Phase I SUMO evaluations under realistic Gaussian sensor noise N(0, 0.02^2), unshielded stochastic algorithms suffered extreme collision rates—90.0% for PPO and 100.0% for SAC—driven by Gaussian throttle dithering and velocity paralysis (< 2.0 m/s in queues). Even deterministic off-policy DDPG suffered 20.0% collisions and experienced severe late-training critic MSE spikes reaching 70.0 near 450K–500K steps.",
        "Key beneficiaries of this work include autonomous vehicle researchers seeking mathematically bounded DRL policies, intelligent transportation systems engineers evaluating green-wave corridor throughput, and embedded robotics developers deploying lightweight ROS 2 navigation controllers. "
        "By combining biologically inspired Hippocampal spatial abstraction and brainstem looming reflexes with Twin-Delayed DDPG (TD3) and ROS 2 hardware gating, Phase II directly bridges the gap between unsafe simulation benchmarks and dependable real-world robotic navigation.",
    ])

    add_section_heading(doc, "3.2 Problem Statement", is_major=False)
    add_instruction_box(doc, [
        "Clearly define the specific technical gap to be addressed.",
        "Mention the limitations of current practices or existing solutions.",
        "Ensure the problem is feasible to solve within the Semester 8 project timeline.",
    ])
    add_response_box(doc, "Problem Statement:", [
        "Current unshielded DRL controllers suffer from two critical deployment blockers: (1) function-approximation Q-overestimation in single-critic deterministic policies (causing late-training instability), and (2) absence of formal runtime collision guarantees when unmodeled obstacles cut inside short stopping distances—rendering direct transfer from 10 Hz kinematic SUMO networks to 3D physics simulators and physical robots unsafe. "
        "Within the 12-week Semester 8 timeline, this project addresses the problem by formulating a Shielded TD3 architecture paired with an analytical Time-To-Collision (TTC) gatekeeper, validating 0% collision robustness under worst-case stress tests, integrating ROS 2 Gazebo physics (gazal_car), and verifying real-time closed-loop execution on physical ground robot hardware.",
    ])

    # ==============================================================
    # 4. OBJECTIVES & QUANTITATIVE SUCCESS CRITERIA
    # ==============================================================
    add_section_heading(doc, "4. Objectives & Quantitative Success Criteria", is_major=True)
    add_instruction_box(doc, [
        "Provide 3–5 clear, measurable objectives starting with strong action verbs (Design, Develop, Analyze, Evaluate, Benchmark, Optimize, etc.).",
    ])
    build_styled_table(
        doc,
        ["No.", "Measurable Objective"],
        [
            ["1", ("Formulate & Train Shielded TD3: ", "Implement Twin-Delayed DDPG (clipped double-Q critics, target smoothing σ=0.2, policy delay d=2) over 150K+ timesteps to eliminate DDPG's MSE 70.0 divergence and achieve positive mean return (> +200).")],
            ["2", ("Develop & Stress-Test Bio-TTC Shield: ", "Integrate the optical looming Time-To-Collision gatekeeper (τ_crit ∈ [2.0, 4.0] s, max decel -4.5 to -6.0 m/s²) achieving 0.0% collision rate and ≤ 5 interventions/episode in dense and phantom-obstacle traffic.")],
            ["3", ("Architect ROS 2 & Gazebo Digital Twin: ", "Deploy modular ROS 2 Humble nodes (rl_agent_node, bg_gatekeeper_node, traffic_env_node) with custom messages driving the gazal_car URDF model in Gazebo at ≤ 50 ms loop latency.")],
            ["4", ("Validate Sim-to-Real Hardware Execution: ", "Port the TD3 inference and BasalGangliaGatekeeper LiDAR watchdog (min /scan < 0.5 m hard stop) onto a physical ground rover platform and verify collision-free corridor traversal.")],
            ["5", ("Benchmark & Disseminate Research: ", "Compile full ablation metrics (Unshielded vs. Shielded PPO/SAC/DDPG/TD3 + real-world telemetry) and complete IEEE/Springer conference (CML 2027) and journal manuscripts.")],
        ],
        [0.55, 6.55],
        alignments=[WD_ALIGN_PARAGRAPH.CENTER, WD_ALIGN_PARAGRAPH.LEFT],
    )

    # ==============================================================
    # 5. EXTENDED LITERATURE SURVEY
    # ==============================================================
    add_section_heading(doc, "5. Extended Literature Survey", is_major=True)
    add_instruction_box(doc, [
        "Identify at least 8 relevant peer-reviewed papers from reputed journals/conferences (include at least 4 papers published within the last three years).",
        "Summarize the methodology/key contribution and explicitly identify the limitation or research gap your work addresses.",
    ])
    build_styled_table(
        doc,
        ["No.", "Author(s) & Paper Title", "Year & Venue", "Methodology / Key Contribution", "Identified Limitation / Gap"],
        [
            ["1", "Fujimoto, S., van Hoof, H., Meger, D. — Addressing Function Approximation Error in Actor-Critic Methods", "2018\nICML",
             "Introduced TD3 with clipped double Q-learning, delayed actor updates, and target smoothing to curb value overestimation.",
             "No runtime collision-avoidance safety shield or real-world vehicular hardware validation."],
            ["2", "Alshiekh, M., Bloem, R., Ehlers, R., et al. — Safe Reinforcement Learning via Shielding", "2018\nAAAI",
             "Proposed reactive post-posed safety shields overriding unsafe RL commands using temporal logic synthesis.",
             "Discrete symbolic synthesis does not scale cleanly to continuous 2D longitudinal/LiDAR kinematics."],
            ["3", "Ames, A. D., Coogan, S., Egerstedt, M., et al. — Control Barrier Functions: Theory and Applications", "2019\nECC",
             "Formalized forward-invariance Control Barrier Functions (CBFs) for continuous-time safety filtering.",
             "Requires accurate analytical dynamics models that break down under multi-agent SUMO/real-sensor noise."],
            ["4", "Pedamonti, D., Mohinta, S., Costa, R. P., et al. — Hippocampus Supports Multi-Task RL Under Partial Observability", "2025\nNat. Commun.",
             "Demonstrated hippocampal recurrent spatial representations stabilize policy learning under noisy/partial observability.",
             "Evaluated in grid/cognitive mazes without continuous urban driving traffic or ROS 2 physical robot actuation."],
            ["5", "Lin, Z., Tian, Z., Lan, J., et al. — Conflicts-Free, Speed-Lossless KAN-Based RL Decision System for Roundabouts", "2025\nIEEE Trans. ITS",
             "Applied Kolmogorov-Arnold Networks in RL for conflict-free roundabout merging with smooth continuous speed profiles.",
             "Lacks bio-inspired looming TTC override guarantees and physical ROS 2/Gazebo vehicle middleware."],
            ["6", "Prasad, A., Divya Udayan, J., et al. — Design and Implementation of ROS 2 Controlled Robotic Arm", "2025\nSpringer LNNS",
             "Validated deterministic ROS 2 node communication, URDF kinematics, and hardware motor actuation pipelines.",
             "Focused on teleoperated manipulation rather than closed-loop autonomous DRL navigation under dynamic traffic."],
            ["7", "Lin, Z., Liu, S., Tian, Z., et al. — Hierarchical Multi-Agent MCTS for Mixed-Autonomy Roundabouts", "2026\nIEEE Trans. Veh. Technol.",
             "Combined hierarchical tree search with safety-critical prediction in mixed human/autonomous roundabout traffic.",
             "Planning tree search incurs higher online latency than single-pass deterministic actor inference + TTC shielding."],
            ["8", "Liao, Y., Wang, C., Yu, N., et al. — Brain-Inspired Entorhinal-Hippocampal-Prefrontal Framework for Mobile Robots", "2026\nElectron. Res. Arch.",
             "Coupled biologically inspired place/grid cell spatial memory with prefrontal goal selection on mobile robots.",
             "Does not benchmark clipped double-Q DRL (TD3) or provide quantitative unshielded vs. TTC-shielded collision ablations."],
        ],
        [0.36, 1.85, 0.90, 2.00, 1.99],
        alignments=[WD_ALIGN_PARAGRAPH.CENTER, WD_ALIGN_PARAGRAPH.LEFT, WD_ALIGN_PARAGRAPH.CENTER, WD_ALIGN_PARAGRAPH.LEFT, WD_ALIGN_PARAGRAPH.LEFT],
        font_size=8.2,
    )

    # ==============================================================
    # 6. PROPOSED METHODOLOGY & SYSTEM ARCHITECTURE
    # ==============================================================
    add_section_heading(doc, "6. Proposed Methodology & System Architecture", is_major=True)
    add_section_heading(doc, "6.1 System / Model Architecture Pipeline", is_major=False)
    add_instruction_box(doc, [
        "Insert a clear block diagram or architectural workflow figure illustrating end-to-end data flow (ingestion -> preprocessing -> core model/algorithm -> post-processing -> output).",
        "Provide a concise step-by-step walkthrough of each module below the diagram.",
    ])
    add_response_box(
        doc,
        "System Architecture Diagram & Pipeline Walkthrough:",
        [
            ("Step 1 — Ingestion & Hippocampal Spatial Encoding (sumo_env_shielded.py / traffic_env_node.py): ",
             "Ingests 10 Hz SUMO-TraCI kinematics (lead gap d, ego/neighbor velocities, intersection proximity) or live ROS 2 sensor feeds (/scan 2D LiDAR + wheel odometry via Observation.msg) and normalizes them alongside Gaussian Hippocampal RBF place-cell activations φ_i(x)."),
            ("Step 2 — Core Policy Inference (TD3, td3_model/): ",
             "The deterministic actor μ_θ(s_t) maps normalized spatial-kinematic states to continuous longitudinal acceleration and lateral steering commands a_RL = [a_lon, a_lat]. Clipped twin critics min(Q_1, Q_2), delayed policy updates (d = 2), and target policy noise prevent Q-overestimation."),
            ("Step 3 — Post-Processing Bio-Inspired Safety Gatekeeper (S_TTC / bg_gatekeeper_node.py): ",
             "Computes instantaneous Time-To-Collision τ = d / (v_ego − v_lead). If τ < τ_crit (2.0–4.0 s), analytical braking a_safe = clip(-v_rel² / (2·d_eff), a_min, 0) overrides unsafe acceleration. On ROS 2/hardware, BasalGangliaGatekeeper additionally enforces zero-velocity e-stop when min(/scan.ranges) < 0.5 m or action confidence < 0.5."),
            ("Step 4 — Actuation & Sim-to-Real Output (gazal_car / Hardware): ",
             "Safe commands publish via ActionSignal.msg → geometry_msgs/Twist (/cmd_vel) to drive either SUMO vehicles, the 3D gazal_car URDF model in Gazebo, or the physical rover motor controller."),
        ],
        image_path="/home/pavilion/Desktop/Bio_Inspired_RL_Project/scratch/s8_phase2_architecture.png",
        image_width=6.65,
    )

    add_section_heading(doc, "6.2 Algorithmic & Technical Design", is_major=False)
    add_instruction_box(doc, [
        "Detail the model architectures, feature representations, loss functions/objectives, training strategies, or optimization methods.",
        "Justify why these technical choices are well-suited to your problem compared to standard alternatives.",
    ])
    add_response_box(doc, "Technical Design & Justification:", [
        ("TD3 Actor-Critic Formulation: ",
         "Critics minimize Bellman MSE L(φ_i) = E[(Q_φi(s,a) − y)²] against clipped twin targets y = r + γ·min_{i=1,2} Q_φ̄_i(s', clip(μ_θ̄(s') + clip(ε, -0.5, 0.5))) with replay buffer 100,000, batch size 256, α = 3×10⁻⁴, τ = 0.005, and policy_delay = 2. Why suited: In Phase I, single-critic DDPG spiked to MSE ≈ 70.0; TD3's minimum over two critics mathematically suppresses positive overestimation bias while retaining zero-jitter deterministic inference unlike stochastic PPO/SAC."),
        ("Bio-Inspired Looming TTC Shield Algorithm: ",
         "Inspired by locust LGMD looming neurons, whenever closing speed v_rel > 0.05 m/s and τ = d/v_rel < τ_crit, effective stopping gap d_eff = max(d − d_safe, 0.5 m) computes required deceleration a_req = -v_rel² / (2·d_eff). Why suited: Unlike penalty-only reward shaping or heavy symbolic verification, this closed-form 10 Hz filter introduces < 1 ms overhead and guarantees physical stopping margins even before RL converges."),
        ("ROS 2 Gatekeeper & Hardware Safety Abstraction: ",
         "Custom ROS 2 interfaces (Observation.msg: velocity, steering_angle, distance_to_intersection, lidar_proximity[3], traffic_light_green; ActionSignal.msg: steering_angle, throttle, confidence_score) cleanly isolate policy inference from actuator hardware interrupts (/scan < 0.5 m)."),
    ])

    add_section_heading(doc, "6.3 Tools, Frameworks & Hardware Environment", is_major=False)
    build_styled_table(
        doc,
        ["Component Category", "Selected Tools, Libraries & Specifications"],
        [
            ["Languages, Frameworks & Libraries", "Python 3.10–3.12, PyTorch, Stable-Baselines3 (TD3), Gymnasium, NumPy, Matplotlib, rclpy (ROS 2 Humble/Jazzy)"],
            ["Simulation & Middleware Stack", "Eclipse SUMO & TraCI (10 Hz microscopic corridor), Gazebo Classic/Harmonic (gazal_car_description URDF & gazal_car_gazebo), RViz2"],
            ["Computing Resources & Hardware", "Workstation GPU/CPU for 150K-step RL training; Target Hardware: Embedded Linux controller (Jetson/Raspberry Pi), 2D LiDAR (/scan), Wheel Encoders, Motor Driver (/cmd_vel Twist)"],
        ],
        [2.35, 4.75],
        font_size=8.6,
    )

    # ==============================================================
    # 7. DATASET, DATA PIPELINE & ETHICAL CONSIDERATIONS
    # ==============================================================
    add_section_heading(doc, "7. Dataset, Data Pipeline & Ethical Considerations", is_major=True)
    add_section_heading(doc, "7.1 Dataset Details & Split Strategy", is_major=False)
    add_instruction_box(doc, [
        "Specify dataset name(s), source/URL, access type (public, proprietary, or self-collected), sample size/modalities, and train/validation/test split strategy.",
    ])
    build_styled_table(
        doc,
        ["Dataset Name", "Source / URL", "Access Type", "Size & Modalities", "Train / Val / Test Split"],
        [
            ["SUMO Urban Corridor Rollouts", "Self-generated via\nsumo_environment/\nnetwork/\nurban.net.xml\n(12 TLS, Krauss NPCs)", "Self-collected (Open Simulation)", "150K–500K timesteps at 10 Hz; continuous 16-D/19-D state-action tuples", "100K Replay Buffer training; 10–50 unseen random seeds for evaluation"],
            ["Phantom-Obstacle Stress Suite", "Self-generated via\ntd3_model/\nstress_test_shield.py\n(TraCI obstacle mock)", "Self-collected", "300-step deterministic hazard injection runs at v > 12 m/s (40 m stop test)", "100% Out-of-Distribution safety validation benchmark"],
            ["Gazebo gazal_car Telemetry", "Self-generated via\ngazal_car_gazebo + ROS 2\n(/traffic_env/\nobservation)", "Self-collected", "Continuous /scan 2D LiDAR arrays, twist odometry, traffic light boolean", "80% Calibration / 20% Closed-Loop Navigation Evaluation"],
            ["Physical Rover Corridor Logs", "Onboard hardware ROS 2 bag recordings\n(/scan, /cmd_vel, odom)", "Self-collected (Lab Hardware)", "Live real-time 10–20 Hz LiDAR ranges & actuator logs across indoor obstacle runs", "Hardware Sim-to-Real Validation (Zero-shot + fine-tuned trials)"],
        ],
        [1.35, 1.75, 1.05, 1.50, 1.45],
        font_size=8.1,
    )

    add_section_heading(doc, "7.2 Preprocessing, Data Ethics & Risk Mitigation", is_major=False)
    add_instruction_box(doc, [
        "Describe preprocessing/augmentation steps, data licensing/privacy considerations, class imbalance, bias, and potential failure modes.",
    ])
    add_response_box(doc, "Preprocessing Pipeline & Ethical / Risk Considerations:", [
        ("State Normalization & Noise Augmentation: ",
         "Ego speed is scaled by v_max (14.0–15.0 m/s), longitudinal positions by corridor length (400 m), and neighbor distances by sensor horizon (100 m); zero-padding handles dimension alignment between 16-D shielded and 19-D Hippocampal states. Perceptual Gaussian noise N(0, 0.02²) and threshold steering filtering (|a_lat| > 0.75) suppress erratic lane weaving and sensor jitter."),
        ("Data Licensing & Privacy: ",
         "All SUMO road topologies, TraCI trajectories, ROS 2 messages, and Gazebo assets are locally generated or built on open-source tools (Eclipse Public License 2.0 / ROS 2 Apache 2.0). Physical hardware tests use purely geometric LiDAR range scans (/scan) with zero camera PII or external biometric capture."),
        ("Failure Modes & Risk Mitigation: ",
         "Key hardware failure modes include infinite/NaN LiDAR returns, motor latency overshoot, and sim-to-real friction mismatch. Mitigation: (i) finite-range clamping on LiDAR scans, (ii) non-bypassable BasalGangliaGatekeeper emergency stop at min(/scan) < 0.5 m or action confidence < 0.5, and (iii) velocity capping during physical indoor trials."),
    ])

    # ==============================================================
    # 8. BASELINE, EXPERIMENTAL PLAN & VALIDATION STRATEGY
    # ==============================================================
    add_section_heading(doc, "8. Baseline, Experimental Plan & Validation Strategy", is_major=True)
    add_instruction_box(doc, [
        "Baselines: Specify classical, heuristic, or standard deep learning reference models for comparison.",
        "Experiments & Ablations: Detail planned ablation studies, hyperparameter sensitivity checks, and robustness/edge-case tests.",
        "Preliminary Findings: Include initial exploratory data analysis (EDA) or baseline results obtained during the 2-week proposal window.",
    ])
    add_response_box(doc, "Experimental Plan, Ablation Studies & Preliminary Baseline Findings:", [
        ("Reference Baselines (Completed in S7 Phase I): ",
         "Heuristic Krauss car-following law plus unshielded PPO (-525.85 reward, 6.20 m/s, 90.0% collision rate), unshielded SAC (-503.00 reward, 5.10 m/s, 100.0% collision rate), unshielded DDPG (-182.40 reward, 8.40 m/s, 20.0% collision rate, MSE spike 70.0), and unshielded TD3 (70.0% collision rate in dense emergency tests)."),
        ("Planned Ablation & Hardware Validation Studies (S8): ",
         "(1) Unshielded vs. Bio-TTC Shielded cross-paradigm matrix (PPO, SAC, TD3); (2) Shield threshold sensitivity sweep (τ_crit ∈ {2.0 s, 3.0 s, 4.0 s}, decel ∈ {-4.5, -6.0 m/s²}); (3) Deterministic phantom-obstacle emergency braking test (40 m stationary hazard at v > 12 m/s); (4) Gazebo gazal_car closed-loop ROS 2 latency & tracking error measurement; and (5) Physical ground-robot obstacle avoidance & hardware e-stop verification."),
        ("Preliminary Phase II Pilot Findings (Verified in td3_model/): ",
         "Early 150K-step TD3 pilot runs with Bio-TTC Gatekeeper active (compare_all_models.py & stress_test_shield.py) already reduced collisions across all models from 70–100% down to 0.0%. Notably, Shielded TD3 achieved +249.99 mean cumulative reward and 11.03 m/s mean velocity with only 3.1 shield interventions/episode—outperforming Shielded PPO (+85.20 reward, 6.20 m/s, 18.4 interventions/ep) and Shielded SAC (-45.10 reward, 5.10 m/s, 24.7 interventions/ep)—and forced a complete safe stop ahead of injected 40 m phantom obstacles."),
    ])

    # ==============================================================
    # 9. EXPECTED DELIVERABLES & S8 IMPLEMENTATION SCHEDULE
    # ==============================================================
    add_section_heading(doc, "9. Expected Deliverables & S8 Implementation Schedule", is_major=True)
    add_section_heading(doc, "9.1 Tangible Deliverables", is_major=False)
    add_instruction_box(doc, [
        "List concrete outputs to be submitted at the end of Semester 8 (e.g., documented GitHub repository, trained model weights, web/mobile/API prototype, benchmark dataset, final thesis/report, research manuscript).",
    ])
    add_response_box(doc, "Expected Tangible Deliverables:", [
        "1. Documented & Reproducible GitHub Repository containing unified Hippocampal-RBF + Shielded TD3 training/ablation scripts (td3_model/, sumo_environment/sumo_env_shielded.py) and trained final model weights (td3_model_final.zip).",
        "2. ROS 2 Autonomy Software Stack (ros2_interfaces, bg_gatekeeper_pkg, gazal_car_description, gazal_car_gazebo) executable in Gazebo 3D physics and physical robot platforms.",
        "3. Live Hardware Demonstration & Logged Field Telemetry (2D LiDAR /scan + /cmd_vel traces proving < 0.5 m emergency braking safety on physical mobile robot hardware).",
        "4. Peer-Reviewed Conference Paper (formatted for CML 2027 / Springer LNNS) + Extended Journal Manuscript + Complete S8 B.Tech Phase II Thesis Report.",
    ])

    add_section_heading(doc, "9.2 Semester 8 Milestone Roadmap", is_major=False)
    build_styled_table(
        doc,
        ["Timeline", "Milestone / Phase", "Key Tasks & Concrete Outputs", "Assigned Member(s)"],
        [
            ["Weeks 1–2", "Phase I -> II Migration & Extended Proposal", "Audit S7 DDPG MSE divergence; formalize TD3 twin-critic & Bio-TTC math; submit S8 Extended Proposal & finalize CML 2027 conference manuscript.", "Harita Aneesh & Sheron George"],
            ["Weeks 3–5", "Shielded TD3 Training & Stress Ablations", "Complete 150K–500K TD3 training, tune τ_crit / decel margins, execute compare_all_models.py & phantom-obstacle stress tests (0% collisions).", "Harita Aneesh"],
            ["Weeks 6–7", "ROS 2 Middleware & Gazebo Twin", "Bridge trained TD3 policy to rl_agent_node & BasalGangliaGatekeeper; configure gazal_car URDF + /scan LiDAR simulation in Gazebo.", "Sheron George"],
            ["Weeks 8–10", "Sim-to-Real Hardware Deployment", "Calibrate motor /cmd_vel gains, deploy ROS 2 stack on physical rover hardware, verify real-time LiDAR < 0.5 m e-stop & corridor runs.", "Harita Aneesh & Sheron George"],
            ["Weeks 11–12", "Final Benchmarking, Paper & Thesis Defense", "Synthesize simulation + hardware telemetry plots, finalize journal draft, compile S8 B.Tech Phase II thesis, and present final demo.", "Harita Aneesh & Sheron George"],
        ],
        [0.95, 1.55, 3.15, 1.45],
        font_size=8.3,
    )

    # ==============================================================
    # 10. POTENTIAL PUBLICATION VENUES
    # ==============================================================
    add_section_heading(doc, "10. Potential Publication Venues", is_major=True)
    add_instruction_box(doc, [
        "Identify at least 3 conferences (including at least one hosted in India) and 3 reputed journals relevant to the proposed work.",
        "Select venues appropriate for the project scope (AI, ML, Data Science, Computer Vision, NLP, Cybersecurity, IoT, Healthcare AI, Software Engineering) and justify relevance.",
    ])
    build_styled_table(
        doc,
        ["Venue Name", "Venue Type", "Publisher / Indexing", "Scope & Relevance Justification"],
        [
            ["IEEE INDICON / ADCIS (International Conference on Data Science & Intelligent Computing)", "Conference (India)", "IEEE Xplore (Scopus)",
             "Premier Indian flagship conference covering AI/ML, autonomous control architectures, and ROS 2 robotics integration."],
            ["CML 2027 – International Conference on Computational & Machine Learning (AIAT Adelaide)", "Conference", "Springer LNNS (Scopus)",
             "Direct match for bio-inspired RL spatial encoding and progressive PPO/SAC/DDPG benchmarking (manuscript prepared)."],
            ["IEEE Intelligent Transportation Systems Conference (ITSC) / Intelligent Vehicles Symposium (IV)", "Conference", "IEEE Xplore (Scopus)",
             "Leading international venue for microscopic SUMO/TraCI evaluation, TTC safety shielding, and autonomous driving RL."],
            ["IEEE Transactions on Intelligent Transportation Systems (T-ITS)", "Journal", "IEEE (SCIE, Q1)",
             "Top-tier journal targeting urban intersection autonomy, deterministic traffic RL, and safety-guaranteed vehicle controllers."],
            ["IEEE Transactions on Vehicular Technology (TVT)", "Journal", "IEEE (SCIE, Q1)",
             "Ideal for extended Shielded TD3 ablations, perceptual noise robustness, and HIL/ROS 2 connected autonomous vehicles."],
            ["Engineering Applications of Artificial Intelligence (EAAI)", "Journal", "Elsevier (SCIE, Q1)",
             "Focuses strongly on applied bio-inspired AI systems transitioning cleanly from simulation into physical robotic hardware."],
        ],
        [1.90, 1.15, 1.35, 2.70],
        font_size=8.2,
    )

    # ==============================================================
    # 11. REFERENCES (IEEE FORMAT)
    # ==============================================================
    add_section_heading(doc, "11. References (IEEE Format)", is_major=True)
    add_instruction_box(doc, [
        "Use standard IEEE citation format for all papers, datasets, tools, and reports cited.",
        "Provide a DOI or URL whenever available.",
    ])
    refs = [
        "[1] S. Fujimoto, H. van Hoof, and D. Meger, \"Addressing function approximation error in actor-critic methods,\" in Proc. Int. Conf. Mach. Learn. (ICML), 2018, pp. 1587–1596.",
        "[2] M. Alshiekh, R. Bloem, R. Ehlers, B. König, S. Niekum, and U. Topcu, \"Safe reinforcement learning via shielding,\" in Proc. AAAI Conf. Artif. Intell., 2018.",
        "[3] A. D. Ames, S. Coogan, M. Egerstedt, G. Notomista, K. Sreenath, and P. Tabuada, \"Control barrier functions: Theory and applications,\" in Proc. Eur. Control Conf. (ECC), 2019, pp. 3420–3431.",
        "[4] D. Pedamonti, S. Mohinta, M. V. Dimitrov, H. Malagon-Vina, S. Ciocchi, and R. P. Costa, \"Hippocampus supports multi-task reinforcement learning under partial observability,\" Nature Commun., vol. 16, Art. no. 9619, 2025.",
        "[5] Z. Lin, Z. Tian, J. Lan, Q. Zhang, Z. Ye, H. Zhuang, and X. Zhao, \"A conflicts-free, speed-lossless KAN-based reinforcement learning decision system for interactive driving in roundabouts,\" IEEE Trans. Intell. Transp. Syst., vol. 26, no. 10, pp. 16377–16390, 2025.",
        "[6] A. Prasad et al., \"Design and implementation of ROS 2 controlled robotic arm for bomb disposal,\" in Lecture Notes in Networks and Systems (LNNS), vol. 1304. Springer, 2025.",
        "[7] Z. Lin, S. Liu, Z. Tian, D. Zhao, J. Lan, and C. Wei, \"Hierarchical multi-agent MCTS for safety-critical coordination in mixed-autonomy roundabouts,\" IEEE Trans. Veh. Technol., vol. 75, no. 9, pp. 18996–19008, 2026.",
        "[8] Y. Liao, C. Wang, N. Yu, H. Yu, and K. Xiao, \"A brain-inspired framework integrating entorhinal-hippocampal-prefrontal circuits for adaptive navigation in mobile robots,\" Electron. Res. Arch., 2026.",
    ]
    add_response_box(doc, "References (IEEE Style):", refs)

    # ==============================================================
    # 12. FACULTY REMARKS & SUPERVISOR APPROVAL
    # ==============================================================
    add_section_heading(doc, "12. Faculty Remarks & Supervisor Approval", is_major=True)
    app_tbl = doc.add_table(rows=3, cols=2)
    app_tbl.alignment = WD_TABLE_ALIGNMENT.CENTER
    set_table_borders(app_tbl, color=BORDER_HEX, sz="6")

    ar0 = app_tbl.rows[0]
    prevent_row_split(ar0)
    ar0.cells[0].merge(ar0.cells[1])
    set_cell_margins(ar0.cells[0], top=80, bottom=720, left=120, right=120)
    p = ar0.cells[0].paragraphs[0]
    add_run(p, "Supervisor’s Remarks & Evaluation Feedback:", size=9.5, bold=True, color=NAVY_RGB)

    ar1 = app_tbl.rows[1]
    prevent_row_split(ar1)
    ar1.cells[0].merge(ar1.cells[1])
    set_cell_margins(ar1.cells[0], top=75, bottom=75, left=120, right=120)
    p = ar1.cells[0].paragraphs[0]
    add_run(p, "Proposal Decision:     ☐  Approved          ☐  Approved with Minor Revisions          ☐  Resubmit", size=9.3, bold=True, color=NAVY_RGB)

    ar2 = app_tbl.rows[2]
    prevent_row_split(ar2)
    for idx, label in enumerate(["Supervisor Signature & Name:", "Date:"]):
        c = ar2.cells[idx]
        set_cell_margins(c, top=80, bottom=140, left=120, right=120)
        p = c.paragraphs[0]
        add_run(p, label, size=9.3, bold=True, color=NAVY_RGB)

    set_col_widths(app_tbl, [3.6, 3.5])

    out_docx = "/home/pavilion/Desktop/Bio_Inspired_RL_Project/S8_Extended_Project_Proposal_Phase2_Team04.docx"
    doc.save(out_docx)
    print("Saved DOCX:", out_docx)


if __name__ == "__main__":
    main()
