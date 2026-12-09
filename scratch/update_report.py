#!/usr/bin/env python3
"""Update Project_Report.docx:
1. Add Section 2.4 Literature Survey Summary (table with years) at end of Chapter 2
2. Update Chapter 3 opening to reference and explain Figure 1.1
"""

from docx import Document
from docx.shared import Pt, Inches, RGBColor, Cm
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.oxml.ns import qn, nsdecls
from docx.oxml import parse_xml
from docx.text.paragraph import Paragraph

PROJECT_DIR = '/home/pavilion/Desktop/Bio_Inspired_RL_Project'
INPUT = f'{PROJECT_DIR}/Project_Report.docx'
OUTPUT = f'{PROJECT_DIR}/Project_Report.docx'

doc = Document(INPUT)
body = doc.element.body

def make_empty_para():
    return parse_xml('<w:p %s/>' % nsdecls('w'))

def make_para_with_text(text, font_name="Times New Roman", font_size=Pt(12), bold=False, alignment=None):
    p_elem = make_empty_para()
    para = Paragraph(p_elem, doc)
    run = para.add_run(text)
    run.font.name = font_name
    run.font.size = font_size
    run.bold = bold
    if alignment is not None:
        para.alignment = alignment
    return p_elem, para

# ============================================================
# CHANGE 1: Add Section 2.4 with literature summary table
# Insert before Chapter 3 (paragraph 135)
# ============================================================

# Find "Chapter 3\nProposed Work" paragraph
ch3_elem = None
for para in doc.paragraphs:
    if para.text.strip().startswith("Chapter 3"):
        ch3_elem = para._element
        break

if ch3_elem is None:
    raise ValueError("Could not find Chapter 3")

ch3_idx = list(body).index(ch3_elem)

# Insert elements before Chapter 3 (in reverse order so they end up correct)
elements_to_insert = []

# 1. Blank line
elements_to_insert.append(make_empty_para())

# 2. Section heading: "2.4 Summary of Literature Survey"
heading_elem, heading_para = make_para_with_text(
    "2.4 Summary of Literature Survey",
    font_size=Pt(14), bold=True
)
elements_to_insert.append(heading_elem)

# 3. Summary text paragraph
summary_text = (
    "Table 2.2 summarizes the key research works reviewed in this chapter, organized chronologically. "
    "The literature spans foundational contributions from 1978 (O'Keefe and Nadel's hippocampal cognitive map theory) "
    "through the establishment of deep RL continuous control methods (Silver et al., 2014; Lillicrap et al., 2016; "
    "Schulman et al., 2017; Haarnoja et al., 2018; Fujimoto et al., 2018), modern traffic simulation frameworks "
    "(Krajzewicz et al., 2012), comprehensive autonomous driving surveys (Zhao et al., 2024), and recent advances "
    "in brain-inspired navigation (He et al., 2026; Liao et al., 2026), multi-agent coordination "
    "(Lin et al., 2025, 2026; Tian et al., 2026), and risk-aware reinforcement learning (Choi and Kim, 2025). "
    "The synthesis of these works reveals that no prior study has combined bio-inspired hippocampal place-cell "
    "state encoding with a controlled cross-paradigm benchmark of PPO, SAC, and DDPG under identical "
    "microscopic urban traffic conditions, motivating the proposed framework described in Chapter 3."
)
text_elem, text_para = make_para_with_text(summary_text, font_size=Pt(12))
elements_to_insert.append(text_elem)

# 4. Blank line before caption
elements_to_insert.append(make_empty_para())

# 5. Table caption
cap_elem, cap_para = make_para_with_text(
    "Table 2.2: Chronological Summary of Key Literature Reviewed.",
    font_size=Pt(10), bold=True, alignment=WD_ALIGN_PARAGRAPH.CENTER
)
elements_to_insert.append(cap_elem)

# Insert all elements before Chapter 3
for elem in elements_to_insert:
    body.insert(list(body).index(ch3_elem), elem)

# 6. Create the literature summary table
lit_data = [
    ["Author(s)", "Year", "Focus Area", "Key Contribution"],
    ["O'Keefe & Nadel", "1978", "Neuroscience", "Hippocampal cognitive map theory for spatial navigation"],
    ["Krajzewicz et al.", "2012", "Traffic simulation", "SUMO — open-source microscopic traffic simulator"],
    ["Silver et al.", "2014", "Reinforcement learning", "Deterministic Policy Gradient (DPG) theorem"],
    ["Lillicrap et al.", "2016", "Continuous RL", "DDPG — deterministic policy gradient for continuous control"],
    ["Schulman et al.", "2017", "On-policy RL", "PPO — clipped surrogate objective for stable policy updates"],
    ["Haarnoja et al.", "2018", "Off-policy RL", "SAC — maximum-entropy actor-critic with twin Q-critics"],
    ["Banino et al.", "2018", "Bio-inspired AI", "Grid-cell-like representations in artificial navigation agents"],
    ["Fujimoto et al.", "2018", "Actor-critic RL", "TD3 — addressing Q-overestimation in actor-critic methods"],
    ["Zhao et al.", "2024", "AV survey", "Comprehensive autonomous driving systems survey"],
    ["Choi & Kim", "2025", "Risk-aware RL", "Safety potential-based predictive RL for autonomous vehicles"],
    ["Lin et al.", "2025", "Multi-agent RL", "KAN-LSTM multi-agent RL for autonomous ramp merging"],
    ["Pedamonti et al.", "2025", "Hippocampal RL", "Hippocampus supports multi-task RL under partial observability"],
    ["He et al.", "2026", "Brain-inspired nav", "Comprehensive review of brain-inspired navigation methods"],
    ["Liao et al.", "2026", "Bio-inspired robots", "Entorhinal-hippocampal-prefrontal framework for mobile robots"],
    ["Tian et al.", "2026", "AV decision making", "Attention-inspired balanced exploration for autonomous driving"],
    ["Lin et al.", "2026", "Multi-agent MCTS", "Hierarchical multi-agent MCTS for roundabout coordination"],
]

table = doc.add_table(rows=len(lit_data), cols=4)
table.alignment = WD_TABLE_ALIGNMENT.CENTER
table.style = 'Table Grid'

# Populate
for r_idx, row_data in enumerate(lit_data):
    for c_idx, cell_text in enumerate(row_data):
        cell = table.cell(r_idx, c_idx)
        cell.text = ''
        p = cell.paragraphs[0]
        run = p.add_run(cell_text)
        run.font.name = "Times New Roman"

        if r_idx == 0:  # Header
            run.font.size = Pt(10)
            run.bold = True
            shading = parse_xml('<w:shd %s w:fill="1F3A5F" w:val="clear"/>' % nsdecls('w'))
            cell._tc.get_or_add_tcPr().append(shading)
            run.font.color.rgb = RGBColor(0xFF, 0xFF, 0xFF)
        else:
            run.font.size = Pt(9)
            if r_idx % 2 == 0:
                shading = parse_xml('<w:shd %s w:fill="E8EEF4" w:val="clear"/>' % nsdecls('w'))
                cell._tc.get_or_add_tcPr().append(shading)

# Set column widths
for row in table.rows:
    row.cells[0].width = Cm(3.5)
    row.cells[1].width = Cm(1.5)
    row.cells[2].width = Cm(3.5)
    row.cells[3].width = Cm(8.0)

# Move the table to just before Chapter 3
tbl_elem = table._tbl
body.remove(tbl_elem)
body.insert(list(body).index(ch3_elem), tbl_elem)

# Add blank line after table
blank_after = make_empty_para()
body.insert(list(body).index(ch3_elem), blank_after)

print("OK Change 1: Added Section 2.4 with literature summary table at end of Chapter 2")

# ============================================================
# CHANGE 2: Update Chapter 3 opening to explain Figure 1.1
# ============================================================

# Find the "3.1 Proposed Work" content paragraph
ch3_content = None
for para in doc.paragraphs:
    text = para.text.strip()
    if text.startswith("The proposed work establishes a bio-inspired"):
        ch3_content = para
        break

if ch3_content:
    # Clear and rewrite
    ch3_content.clear()

    new_text = (
        "The proposed work establishes a bio-inspired continuous reinforcement learning control framework "
        "for autonomous urban navigation. As established in Chapter 2, conventional DRL driving agents "
        "struggle with sample inefficiency, exploratory dithering, and raw-coordinate brittleness. "
        "To overcome these limitations, we design an integrated framework combining a high-fidelity "
        "SUMO-TraCI microscopic simulation engine, a novel 19-dimensional hippocampal place-cell state "
        "representation, and a progressive three-phase DRL evaluation methodology across PPO, SAC, "
        "and DDPG paradigms."
    )

    run = ch3_content.add_run(new_text)
    run.font.size = Pt(12)
    run.font.name = "Times New Roman"

    # Insert Figure 1.1 explanation paragraph after this
    fig_text = (
        "The overall system architecture is illustrated in Figure 1.1. The framework comprises five "
        "interconnected functional layers: (1) the SUMO Microscopic Simulation Layer, which generates "
        "real-time multi-vehicle traffic dynamics through a 10 Hz bi-directional TraCI socket interface; "
        "(2) the Perception and Cognition Layer, which extracts the 19-dimensional hippocampal state vector "
        "combining 5-D RBF place-cell spatial encoding, 2-D ego kinematics (normalized speed and lane "
        "progress), and 12-D multi-neighbour relative motion features under injected Gaussian perceptual "
        "noise N(0, 0.02\u00b2); (3) the Basal Ganglia DRL Decision Engine, which processes the hippocampal "
        "state through the active reinforcement learning paradigm (PPO, SAC, or DDPG) to produce "
        "continuous throttle-brake actuation commands in the range [-1.0, +1.0]; (4) the Actuation "
        "Interface, which maps the normalized action to physical acceleration (\u00b13.0 m/s\u00b2) and applies "
        "kinematic velocity constraints; and (5) the Multi-Objective Biological Reward Engine, which "
        "computes composite feedback signals balancing forward progress, target velocity tracking, "
        "proximity-based collision avoidance, and traffic signal compliance. This layered architecture "
        "enables systematic comparison of different DRL paradigms while maintaining identical environmental "
        "conditions across all experiments."
    )

    fig_elem, fig_para = make_para_with_text(fig_text, font_size=Pt(12))
    ch3_content._element.addnext(fig_elem)

    print("OK Change 2: Updated Ch3 opening with Figure 1.1 explanation")
else:
    print("WARNING: Could not find Chapter 3 content paragraph")

# Save
doc.save(OUTPUT)
print(f"\nSaved: {OUTPUT}")

