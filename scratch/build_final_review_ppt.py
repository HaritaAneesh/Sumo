#!/usr/bin/env python3
"""
Build the Final Review PPT for Bio-Inspired RL Project.
Covers PPO, SAC, and DDPG only (Phase I).
Uses the uploaded template for styling/layout.
"""

from pptx import Presentation
from pptx.util import Inches, Pt, Emu
from pptx.enum.text import PP_ALIGN, MSO_ANCHOR
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_SHAPE
import copy, os

TEMPLATE = '/home/pavilion/.gemini/antigravity/brain/11f9fbd1-a7f3-4747-a0ec-3d3516efe642/.user_uploaded/media_1793973116508_3829b5a1.pptx'
PROJECT_DIR = '/home/pavilion/Desktop/Bio_Inspired_RL_Project'
FIGS = os.path.join(PROJECT_DIR, 'conference_figures')
OUTPUT = os.path.join(PROJECT_DIR, 'Final_Review_PPT.pptx')

PROJECT_TITLE = "Bio-Inspired Hippocampal State Encoding for Continuous\nAutonomous Urban Navigation using Deep Reinforcement Learning in SUMO"
SHORT_TITLE = "Bio-Inspired DRL for Autonomous Urban Navigation in SUMO"

# Colors
DARK_BLUE = RGBColor(0x1F, 0x3A, 0x5F)
NAVY = RGBColor(0x00, 0x2B, 0x5C)
WHITE = RGBColor(0xFF, 0xFF, 0xFF)
BLACK = RGBColor(0x00, 0x00, 0x00)
ACCENT_RED = RGBColor(0xC0, 0x00, 0x00)
DARK_GRAY = RGBColor(0x33, 0x33, 0x33)
MED_GRAY = RGBColor(0x55, 0x55, 0x55)

def load_template():
    """Load template and keep first two slides (title + outline)."""
    prs = Presentation(TEMPLATE)
    return prs

def get_content_layout(prs):
    """Get the '1_Title and Content' layout (index 12)."""
    return prs.slide_layouts[12]

def add_content_slide(prs, title_text):
    """Add a slide using the content layout and set the title."""
    layout = get_content_layout(prs)
    slide = prs.slides.add_slide(layout)

    # Set title
    for shape in slide.placeholders:
        if shape.placeholder_format.idx == 0:  # Title
            shape.text = title_text
            break

    # Add the project title footer (matching slide 2)
    txBox = slide.shapes.add_textbox(
        Emu(2976282), Emu(6488668), Emu(6714565), Emu(323165)
    )
    tf = txBox.text_frame
    p = tf.paragraphs[0]
    p.text = SHORT_TITLE
    run = p.runs[0]
    run.font.size = Pt(15)

    return slide

def get_content_placeholder(slide):
    """Get the content placeholder (idx=1)."""
    for shape in slide.placeholders:
        if shape.placeholder_format.idx == 1:
            return shape
    return None

# Default content placeholder dimensions from the layout
PH_LEFT = Emu(571499)
PH_TOP = Emu(1137256)
PH_WIDTH = Emu(11209376)
PH_HEIGHT = Emu(4908082)

def resize_placeholder(ph, top=None, height=None):
    """Safely resize a placeholder, preserving left/width."""
    ph.left = PH_LEFT
    ph.width = PH_WIDTH
    ph.top = top if top is not None else PH_TOP
    ph.height = height if height is not None else PH_HEIGHT

def clear_placeholder(ph):
    """Clear all paragraphs from a placeholder."""
    tf = ph.text_frame
    tf.clear()
    return tf

def add_bullet(tf, text, level=0, font_size=Pt(18), bold=False, color=None, space_before=Pt(4), space_after=Pt(2)):
    """Add a bullet point to the text frame."""
    p = tf.add_paragraph()
    p.level = level
    p.space_before = space_before
    p.space_after = space_after
    run = p.add_run()
    run.text = text
    run.font.size = font_size
    if bold:
        run.font.bold = True
    if color:
        run.font.color.rgb = color
    return p

def add_bold_and_normal(tf, bold_text, normal_text, level=0, font_size=Pt(18), bold_color=None):
    """Add a paragraph with bold prefix and normal continuation."""
    p = tf.add_paragraph()
    p.level = level
    p.space_before = Pt(4)
    p.space_after = Pt(2)

    run_bold = p.add_run()
    run_bold.text = bold_text
    run_bold.font.size = font_size
    run_bold.font.bold = True
    if bold_color:
        run_bold.font.color.rgb = bold_color

    run_normal = p.add_run()
    run_normal.text = normal_text
    run_normal.font.size = font_size

    return p

# ============================================================
# BUILD THE PRESENTATION
# ============================================================
prs = load_template()

# --- FIX SLIDE 1: Update title and author info ---
slide1 = prs.slides[0]
for shape in slide1.shapes:
    if shape.has_text_frame:
        if shape.name == "TextBox 1":  # Project title
            shape.text_frame.clear()
            p = shape.text_frame.paragraphs[0]
            run = p.add_run()
            run.text = PROJECT_TITLE
            run.font.name = "Segoe UI"
            run.font.size = Pt(28)
            run.font.bold = True
        elif shape.name == "TextBox 3":  # Student names
            shape.text_frame.clear()
            names = [
                ("Harita Aneesh", "AM.AI.U4AID23042"),
                ("Sheron George", "AM.AI.U4AID23059"),
            ]
            for i, (name, roll) in enumerate(names):
                if i == 0:
                    p = shape.text_frame.paragraphs[0]
                else:
                    p = shape.text_frame.add_paragraph()
                run = p.add_run()
                run.text = f"{name}   {roll}"
                run.font.name = "Times New Roman"
                run.font.size = Pt(14)
        elif shape.name == "TextBox 9":  # Guide
            shape.text_frame.clear()
            p1 = shape.text_frame.paragraphs[0]
            run1 = p1.add_run()
            run1.text = "Guided by,"
            run1.font.name = "Times New Roman"
            run1.font.size = Pt(14)

            p2 = shape.text_frame.add_paragraph()
            run2 = p2.add_run()
            run2.text = "Dr. Divya Udayan J"
            run2.font.name = "Times New Roman"
            run2.font.size = Pt(14)
            run2.font.bold = True

# --- FIX SLIDE 2 (Outline): Update footer ---
slide2 = prs.slides[1]
for shape in slide2.shapes:
    if shape.name == "TextBox 5":
        shape.text_frame.paragraphs[0].runs[0] if shape.text_frame.paragraphs[0].runs else None
        shape.text_frame.clear()
        p = shape.text_frame.paragraphs[0]
        run = p.add_run()
        run.text = SHORT_TITLE
        run.font.size = Pt(15)

# ============================================================
# SLIDE 3: Introduction
# ============================================================
slide = add_content_slide(prs, "Introduction")
ph = get_content_placeholder(slide)
tf = clear_placeholder(ph)
tf.word_wrap = True

p = tf.paragraphs[0]
run = p.add_run()
run.text = "Autonomous vehicle (AV) navigation in high-density urban environments is one of the most demanding problems in AI research."
run.font.size = Pt(18)
p.space_after = Pt(6)

add_bullet(tf, "Encompasses real-time continuous control, multi-agent co-existence, signalized intersection compliance, and dynamic traffic density.", level=0, font_size=Pt(16))
add_bullet(tf, "Classical rule-based and Model Predictive Control (MPC) methods struggle with non-linearity, stochasticity, and computational scaling.", level=0, font_size=Pt(16))
add_bullet(tf, "Deep Reinforcement Learning (DRL) enables agents to learn direct mappings from sensory observations to continuous control commands.", level=0, font_size=Pt(16))
add_bullet(tf, "This work presents a systematic comparative study of three DRL paradigms — PPO, SAC, and DDPG — within a custom SUMO-based Gymnasium environment.", level=0, font_size=Pt(16))
add_bullet(tf, "We incorporate a biologically inspired 19-dimensional Hippocampal state representation with radial basis function (RBF) place-cell encoding.", level=0, font_size=Pt(16))

# ============================================================
# SLIDE 4: Problem Definition
# ============================================================
slide = add_content_slide(prs, "Problem Definition")
ph = get_content_placeholder(slide)
tf = clear_placeholder(ph)
tf.word_wrap = True

p = tf.paragraphs[0]
run = p.add_run()
run.text = "Key challenges in applying DRL to autonomous urban navigation:"
run.font.size = Pt(18)
run.font.bold = True
p.space_after = Pt(8)

add_bold_and_normal(tf, "1. Sample Inefficiency & Exploratory Failures: ", "On-policy algorithms (PPO) discard experience after every update, causing catastrophic collisions during early training in congested arterials.", font_size=Pt(16))
add_bold_and_normal(tf, "2. Continuous Action-Value Instability: ", "Stochastic Gaussian action sampling causes high-frequency throttle dithering, destabilizing vehicle dynamics in close-headway car-following.", font_size=Pt(16))
add_bold_and_normal(tf, "3. Spatial Representation Brittleness: ", "Raw coordinate representations fail to provide invariant spatial abstractions across heterogeneous road networks, impeding generalized policy convergence.", font_size=Pt(16))
add_bullet(tf, "", level=0, font_size=Pt(8))  # spacer
add_bullet(tf, "These gaps create a disconnect between theoretical RL algorithms and deployable continuous control solutions for high-density urban traffic.", level=0, font_size=Pt(16), bold=True, color=ACCENT_RED)

# ============================================================
# SLIDE 5: Objectives
# ============================================================
slide = add_content_slide(prs, "Objectives")
ph = get_content_placeholder(slide)
tf = clear_placeholder(ph)
tf.word_wrap = True

objectives = [
    "Design a biologically inspired simulation framework integrating SUMO-TraCI with a 19-D hippocampal place-cell state representation, dynamic traffic density injection, and a multi-objective reward engine.",
    "Formulate and implement complete architectural designs for three DRL paradigms: on-policy stochastic (PPO), maximum-entropy actor-critic (SAC), and off-policy deterministic (DDPG).",
    "Conduct a progressive three-phase empirical benchmark evaluating policy stability, reward convergence, and cruising velocity under identical dense traffic conditions.",
    "Perform explainable failure analysis identifying exploratory dithering in SAC and Q-value overestimation anomaly in single-critic DDPG.",
    "Establish a reproducible simulation-to-control workflow connecting microscopic vehicle kinematics with 10 Hz TraCI actuation and Gymnasium-compatible continuous control.",
]

for i, obj in enumerate(objectives):
    p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
    p.level = 0
    p.space_before = Pt(6)
    p.space_after = Pt(4)

    run_num = p.add_run()
    run_num.text = f"{i+1}. "
    run_num.font.size = Pt(16)
    run_num.font.bold = True
    run_num.font.color.rgb = DARK_BLUE

    run_text = p.add_run()
    run_text.text = obj
    run_text.font.size = Pt(16)

# ============================================================
# SLIDE 6: Research Contribution and Innovation
# ============================================================
slide = add_content_slide(prs, "Research Contribution and Innovation")
ph = get_content_placeholder(slide)
tf = clear_placeholder(ph)
tf.word_wrap = True

contributions = [
    ("Bio-inspired Simulation Framework: ", "Custom SUMO-TraCI Gymnasium environment with 19-D hippocampal place-cell state encoding, sinusoidal traffic density, and multi-objective reward."),
    ("Complete DRL Architecture Formulations: ", "Full architectural specifications and network designs for PPO (on-policy stochastic), SAC (max-entropy), and DDPG (deterministic off-policy)."),
    ("Progressive Three-Phase Benchmark: ", "Systematic empirical evaluation of policy stability, reward convergence, and cruising velocity under identical dense traffic conditions."),
    ("Explainable Failure Analysis: ", "Identification of exploratory trapping and velocity paralysis in stochastic methods, and late-stage Q-overestimation in single-critic DDPG."),
    ("Reproducible Workflow: ", "End-to-end simulation-to-control pipeline connecting microscopic vehicle kinematics, 10 Hz TraCI actuation, and Gymnasium continuous control."),
]

for i, (bold_part, normal_part) in enumerate(contributions):
    if i == 0:
        p = tf.paragraphs[0]
    else:
        p = tf.add_paragraph()
    p.level = 0
    p.space_before = Pt(6)
    p.space_after = Pt(4)

    run_b = p.add_run()
    run_b.text = bold_part
    run_b.font.size = Pt(16)
    run_b.font.bold = True
    run_b.font.color.rgb = DARK_BLUE

    run_n = p.add_run()
    run_n.text = normal_part
    run_n.font.size = Pt(16)

# ============================================================
# SLIDE 7: Literature Review Summary (Table)
# ============================================================
slide = add_content_slide(prs, "Literature Review Summary")
ph = get_content_placeholder(slide)
tf = clear_placeholder(ph)
# Make placeholder smaller to leave room for table
resize_placeholder(ph, top=Emu(1137256), height=Emu(300000))
# (handled above)
p = tf.paragraphs[0]
p.space_after = Pt(2)

# Add table
rows_data = [
    ["Author(s)", "Year", "Focus Area", "Key Contribution", "Limitation"],
    ["Schulman et al.", "2017", "On-policy RL", "PPO with clipped surrogate objective", "Sample inefficient, discards trajectories"],
    ["Haarnoja et al.", "2018", "Off-policy RL", "SAC max-entropy actor-critic", "Entropy causes throttle dithering"],
    ["Lillicrap et al.", "2016", "Deterministic RL", "DDPG continuous actor-critic", "Single-critic Q-overestimation"],
    ["He et al.", "2026", "Cognitive mapping", "Brain-inspired navigation review", "No integration with DRL traffic"],
    ["Liao et al.", "2026", "Bio-inspired nav", "Entorhinal-Hippocampal framework", "Limited to mobile robotics"],
    ["Tian et al.", "2026", "Decision making", "Attention-based hierarchical AV", "No cross-paradigm benchmark"],
    ["Lin et al.", "2025", "Multi-agent RL", "KAN-LSTM ramp merging", "Not applied to urban corridors"],
    ["Zhao et al.", "2024", "AV survey", "Comprehensive ADS review", "No bio-inspired state encoding"],
]

table_left = Emu(300000)
table_top = Emu(1350000)
table_width = Emu(11600000)
table_height = Emu(5100000)

table = slide.shapes.add_table(len(rows_data), 5, table_left, table_top, table_width, table_height).table

# Set column widths
col_widths = [Emu(1800000), Emu(900000), Emu(2200000), Emu(3600000), Emu(3100000)]
for i, w in enumerate(col_widths):
    table.columns[i].width = w

# Set row heights
for i, row in enumerate(table.rows):
    if i == 0:
        row.height = Emu(450000)
    else:
        row.height = Emu(550000)

for r_idx, row_data in enumerate(rows_data):
    for c_idx, cell_text in enumerate(row_data):
        cell = table.cell(r_idx, c_idx)
        cell.text = ""
        p = cell.text_frame.paragraphs[0]
        run = p.add_run()
        run.text = cell_text
        p.alignment = PP_ALIGN.LEFT
        cell.vertical_anchor = MSO_ANCHOR.MIDDLE

        if r_idx == 0:  # Header row
            run.font.size = Pt(12)
            run.font.bold = True
            run.font.color.rgb = WHITE
            # Set header background
            from pptx.oxml.ns import qn
            tcPr = cell._tc.get_or_add_tcPr()
            solidFill = tcPr.makeelement(qn('a:solidFill'), {})
            srgbClr = solidFill.makeelement(qn('a:srgbClr'), {'val': '1F3A5F'})
            solidFill.append(srgbClr)
            tcPr.append(solidFill)
        else:
            run.font.size = Pt(11)
            run.font.color.rgb = DARK_GRAY
            # Alternate row colors
            if r_idx % 2 == 0:
                tcPr = cell._tc.get_or_add_tcPr()
                solidFill = tcPr.makeelement(qn('a:solidFill'), {})
                srgbClr = solidFill.makeelement(qn('a:srgbClr'), {'val': 'E8EEF4'})
                solidFill.append(srgbClr)
                tcPr.append(solidFill)

# ============================================================
# SLIDE 8: Research Gap
# ============================================================
slide = add_content_slide(prs, "Research Gap")
ph = get_content_placeholder(slide)
tf = clear_placeholder(ph)
tf.word_wrap = True

p = tf.paragraphs[0]
run = p.add_run()
run.text = "Three fundamental gaps identified in the literature:"
run.font.size = Pt(18)
run.font.bold = True
p.space_after = Pt(10)

gaps = [
    ("Absence of Controlled Cross-Paradigm Benchmarks: ",
     "Most prior vehicular RL studies evaluate a single algorithm in isolation, leaving comparative trade-offs between on-policy (PPO), maximum-entropy (SAC), and deterministic off-policy (DDPG) uncharacterized under identical traffic densities."),
    ("Brittleness Under Perceptual Uncertainty: ",
     "Existing DRL models overwhelmingly assume ideal, noiseless sensory telemetry. Realistic Gaussian sensor inaccuracies rapidly degrade raw spatial representations, inducing exploratory paralysis or erratic braking."),
    ("Unexamined Critic Divergence in Driving: ",
     "While Q-value overestimation is acknowledged in abstract continuous control benchmarks, its concrete manifestation and safety implications within microscopic vehicular navigation have not been empirically documented."),
]

for i, (bold_text, normal_text) in enumerate(gaps):
    add_bold_and_normal(tf, f"{i+1}. {bold_text}", normal_text, font_size=Pt(16), bold_color=ACCENT_RED)

add_bullet(tf, "", level=0, font_size=Pt(6))
add_bullet(tf, "This work directly addresses these gaps by embedding a 19-D hippocampal state representation into PPO, SAC, and DDPG within a standardized SUMO-TraCI framework.", level=0, font_size=Pt(16), bold=True, color=DARK_BLUE)

# ============================================================
# SLIDE 9: Dataset Description
# ============================================================
slide = add_content_slide(prs, "Dataset Description")
ph = get_content_placeholder(slide)
tf = clear_placeholder(ph)
tf.word_wrap = True

p = tf.paragraphs[0]
run = p.add_run()
run.text = "SUMO Simulation Environment (No external dataset — Online RL):"
run.font.size = Pt(18)
run.font.bold = True
p.space_after = Pt(8)

items = [
    ("Road Network: ", "Complex multi-junction SUMO network with multi-lane arterial corridors, central ring junction, 4 peripheral intersections, 4 diagonal corridors, and 4 roundabout entries."),
    ("Traffic Light Signals (TLS): ", "12 total TLS in network (urban.net.xml): 8 key corridor junctions coordinated with staggered 70s green-wave offsets (0s, 18s, 36s, 54s) + 4 roundabout entry signals."),
    ("Krauss Car-Following Model: ", "Background traffic governed by Stefan Krauss stochastic car-following physics (v_safe based on gap, reaction time τ=1.0s, deceleration b=4.5 m/s²). Crucially disabled for ego_0 (setSpeedMode=0), granting 100% full autonomous authority without safety overrides."),
    ("Traffic Density: ", "Dynamic sinusoidal profile ρ(t) = 0.35 + 0.15·sin(t/500) for realistic rush-hour volume variations."),
    ("Control Interface: ", "Python-TraCI at 10 Hz (Δt = 0.1s), 1-D continuous action space a ∈ [−1, +1] mapping to acceleration ±3.0 m/s²."),
    ("Training Data: ", "500,000 environment timesteps generated online per algorithm under identical random seeds and route distributions."),
]

for bold_text, normal_text in items:
    add_bold_and_normal(tf, bold_text, normal_text, font_size=Pt(15))

# ============================================================
# SLIDE 10: Methodology / Proposed Method
# ============================================================
slide = add_content_slide(prs, "Methodology / Proposed Method")
ph = get_content_placeholder(slide)
tf = clear_placeholder(ph)
tf.word_wrap = True

p = tf.paragraphs[0]
run = p.add_run()
run.text = "Progressive Three-Phase DRL Evaluation Framework:"
run.font.size = Pt(18)
run.font.bold = True
p.space_after = Pt(8)

add_bold_and_normal(tf, "Phase 1 — PPO (On-Policy Baseline): ", "Establish continuous control baseline using clipped surrogate objective with 2,048-step rollout buffer and GAE.", font_size=Pt(16))
add_bold_and_normal(tf, "Phase 2 — SAC (Off-Policy Max-Entropy): ", "Overcome sample inefficiency with experience replay + entropy-regularized exploration using twin Q-critics.", font_size=Pt(16))
add_bold_and_normal(tf, "Phase 3 — DDPG (Deterministic Off-Policy): ", "Eliminate stochastic action jitter via deterministic actor with Gaussian exploration noise and Polyak-averaged targets.", font_size=Pt(16))

add_bullet(tf, "", font_size=Pt(6))

add_bullet(tf, "Core Innovation — 19-D Hippocampal State Representation:", font_size=Pt(17), bold=True, color=DARK_BLUE)
add_bullet(tf, "5-D RBF place-cell spatial encoding (hippocampal inspired)", level=1, font_size=Pt(15))
add_bullet(tf, "2-D ego vehicle kinematics (normalized speed + lane progress)", level=1, font_size=Pt(15))
add_bullet(tf, "12-D multi-neighbour relative motion (3 nearest vehicles × 4 features)", level=1, font_size=Pt(15))
add_bullet(tf, "Gaussian perceptual noise N(0, 0.02²) on all kinematic channels", level=1, font_size=Pt(14))
add_bullet(tf, "Zero-Override Autonomy: Background traffic uses Krauss model; ego setSpeedMode(0) disables all safety overrides.", level=1, font_size=Pt(14))

# ============================================================
# SLIDE 11: Overall System Architecture (with image)
# ============================================================
slide = add_content_slide(prs, "Design / Architecture — Overall System")
ph = get_content_placeholder(slide)
tf = clear_placeholder(ph)
tf.word_wrap = True

p = tf.paragraphs[0]
run = p.add_run()
run.text = "Bio-Inspired Autonomous Traffic Navigation Framework"
run.font.size = Pt(16)
run.font.bold = True
p.space_after = Pt(4)

# Shrink placeholder and add image below
resize_placeholder(ph, height=Emu(600000))

img_path = os.path.join(FIGS, 'architecture_overall.png')
slide.shapes.add_picture(img_path, Emu(800000), Emu(1800000), Emu(10500000), Emu(4000000))

# ============================================================
# SLIDE 12: Hippocampal Spatial Mapping & Gaussian RBF
# ============================================================
slide = add_content_slide(prs, "Perception Layer — Hippocampal Spatial Mapping & RBF")
ph = get_content_placeholder(slide)
tf = clear_placeholder(ph)
tf.word_wrap = True
resize_placeholder(ph, top=Emu(1050000), height=Emu(1250000))

p = tf.paragraphs[0]
p.space_after = Pt(2)
add_bold_and_normal(tf, "Hippocampal Place Cells: ", "Mammalian navigation relies on CA1/CA3 place cells that fire selectively within localized receptive fields, forming an internal cognitive map.", font_size=Pt(14))
add_bold_and_normal(tf, "Gaussian RBF Continuous Encoding: ", "Corridor progress x ∈ [0, 1000m] activates 5 Gaussian RBFs: φᵢ(x) = exp(-||x - cᵢ||² / 2σ²) with centers cᵢ ∈ {0, 250, 500, 750, 1000}m and σ = 125m.", font_size=Pt(14))
add_bold_and_normal(tf, "Noise Resilient Gradients: ", "Replaces discrete cell grids with smooth spatial activations, preserving informative policy gradients under realistic sensor noise N(0, 0.02²).", font_size=Pt(14))

img_path = os.path.join(FIGS, 'hippocampal_rbf_mapping.png')
slide.shapes.add_picture(img_path, Emu(2445000), Emu(2350000), Emu(7303000), Emu(4050000))

# ============================================================
# SLIDE 13: Basal Ganglia Action Selection Engine
# ============================================================
slide = add_content_slide(prs, "Decision Layer — Basal Ganglia Action Selection")
ph = get_content_placeholder(slide)
tf = clear_placeholder(ph)
tf.word_wrap = True
resize_placeholder(ph, top=Emu(1050000), height=Emu(1250000))

p = tf.paragraphs[0]
p.space_after = Pt(2)
add_bold_and_normal(tf, "Biological Action Selection: ", "The brain keeps actions on hold by default ('holding the brake') and selectively releases the brake to execute only the winning action.", font_size=Pt(14))
add_bold_and_normal(tf, "Actor Network Mapping: ", "Maps to the brain's motor circuit, selecting the ego vehicle's continuous longitudinal acceleration between -1.0 and +1.0 m/s².", font_size=Pt(14))
add_bold_and_normal(tf, "Dopaminergic Learning (Critic): ", "Dopamine bursts act as temporal difference prediction errors, training the Critic network on which driving actions maximize safety and progress.", font_size=Pt(14))

img_path = os.path.join(FIGS, 'architecture_basal_ganglia.png')
slide.shapes.add_picture(img_path, Emu(2331000), Emu(2350000), Emu(7530000), Emu(4050000))

# ============================================================
# SLIDE 14: MDP Channel 1 — Forward Progress (R_progress)
# ============================================================
slide = add_content_slide(prs, "MDP Formulation — Forward Progress (R_progress)")
ph = get_content_placeholder(slide)
tf = clear_placeholder(ph)
tf.word_wrap = True
resize_placeholder(ph, top=Emu(1050000), height=Emu(1150000))

p = tf.paragraphs[0]
p.space_after = Pt(2)
add_bold_and_normal(tf, "Reward Formulation: ", "R_progress = v / v_max ∈ [0.0, 1.0] with weight w₁ = 1.0 (v_max = 14.0 m/s).", font_size=Pt(14), bold_color=DARK_BLUE)
add_bold_and_normal(tf, "State Feedback: ", "Measures ego longitudinal speed v and forward corridor progression Δx toward destination.", font_size=Pt(14))
add_bold_and_normal(tf, "Navigation Objective: ", "Incentivizes active forward transit through arterial corridors, preventing standstill and vehicle hesitation.", font_size=Pt(14))

img_path = os.path.join(FIGS, 'mdp_reward_1_progress.png')
slide.shapes.add_picture(img_path, Emu(2331000), Emu(2300000), Emu(7530000), Emu(4100000))

# ============================================================
# SLIDE 15: MDP Channel 2 — Cruising Velocity (R_velocity)
# ============================================================
slide = add_content_slide(prs, "MDP Formulation — Cruising Velocity (R_velocity)")
ph = get_content_placeholder(slide)
tf = clear_placeholder(ph)
tf.word_wrap = True
resize_placeholder(ph, top=Emu(1050000), height=Emu(1150000))

p = tf.paragraphs[0]
p.space_after = Pt(2)
add_bold_and_normal(tf, "Reward Formulation: ", "R_velocity = -|v - v_target| / v_max ∈ [-1.0, 0.0] with weight w₂ = 0.5 (v_target = 11.2 m/s).", font_size=Pt(14), bold_color=DARK_BLUE)
add_bold_and_normal(tf, "State Feedback: ", "Monitors absolute velocity error |v - 11.2 m/s| relative to green-wave synchronized speed.", font_size=Pt(14))
add_bold_and_normal(tf, "Navigation Objective: ", "Reaches 0.0 penalty at exact target speed (40.3 km/h); penalizes both sluggish crawling and overspeeding.", font_size=Pt(14))

img_path = os.path.join(FIGS, 'mdp_reward_2_velocity.png')
slide.shapes.add_picture(img_path, Emu(2331000), Emu(2300000), Emu(7530000), Emu(4100000))

# ============================================================
# SLIDE 16: MDP Channel 3 — Repulsive Safety Field (R_safety)
# ============================================================
slide = add_content_slide(prs, "MDP Formulation — Safety Potential Field (R_safety)")
ph = get_content_placeholder(slide)
tf = clear_placeholder(ph)
tf.word_wrap = True
resize_placeholder(ph, top=Emu(1050000), height=Emu(1150000))

p = tf.paragraphs[0]
p.space_after = Pt(2)
add_bold_and_normal(tf, "Reward Formulation: ", "R_safety = -exp(-d² / 2σ²) for d < 20m (σ = 10m, weight w₃ = 0.5), Terminal Collision = -50.0.", font_size=Pt(14), bold_color=DARK_BLUE)
add_bold_and_normal(tf, "State Feedback: ", "Evaluates Euclidean headway d to 3 nearest surrounding Krauss-model NPC vehicles.", font_size=Pt(14))
add_bold_and_normal(tf, "Navigation Objective: ", "Creates a non-linear virtual buffer that escalates steeply as headway closes, enforcing safe vehicle following.", font_size=Pt(14))

img_path = os.path.join(FIGS, 'mdp_reward_3_safety.png')
slide.shapes.add_picture(img_path, Emu(2331000), Emu(2300000), Emu(7530000), Emu(4100000))

# ============================================================
# SLIDE 17: MDP Channel 4 — Signal Compliance (R_signal)
# ============================================================
slide = add_content_slide(prs, "MDP Formulation — Signal Compliance (R_signal)")
ph = get_content_placeholder(slide)
tf = clear_placeholder(ph)
tf.word_wrap = True
resize_placeholder(ph, top=Emu(1050000), height=Emu(1150000))

p = tf.paragraphs[0]
p.space_after = Pt(2)
add_bold_and_normal(tf, "Reward Formulation: ", "R_signal = -2.0 (Red breach, v > 1 m/s) | -1.0 (Green stall, v < 1 m/s) | 0.0 (Compliant), weight w₄ = 1.0.", font_size=Pt(14), bold_color=DARK_BLUE)
add_bold_and_normal(tf, "State Feedback: ", "Monitors upcoming TLS state (r/y/G), distance to stop line, and ego approach speed across 12 TLS junctions.", font_size=Pt(14))
add_bold_and_normal(tf, "Navigation Objective: ", "Enforces strict stopping on red signals and eliminates hesitation or stalling during green-wave phases.", font_size=Pt(14))

img_path = os.path.join(FIGS, 'mdp_reward_4_signal.png')
slide.shapes.add_picture(img_path, Emu(2331000), Emu(2300000), Emu(7530000), Emu(4100000))

# ============================================================
# SLIDE 15: PPO Architecture
# ============================================================
slide = add_content_slide(prs, "Architecture — PPO (Phase 1)")
ph = get_content_placeholder(slide)
tf = clear_placeholder(ph)
resize_placeholder(ph, height=Emu(500000))

p = tf.paragraphs[0]
run = p.add_run()
run.text = "On-Policy Stochastic Actor-Critic with Clipped Surrogate Objective"
run.font.size = Pt(16)
run.font.bold = True

img_path = os.path.join(FIGS, 'architecture_ppo.png')
slide.shapes.add_picture(img_path, Emu(800000), Emu(1700000), Emu(10500000), Emu(4200000))

# ============================================================
# SLIDE 13: SAC Architecture
# ============================================================
slide = add_content_slide(prs, "Architecture — SAC (Phase 2)")
ph = get_content_placeholder(slide)
tf = clear_placeholder(ph)
resize_placeholder(ph, height=Emu(500000))

p = tf.paragraphs[0]
run = p.add_run()
run.text = "Off-Policy Maximum-Entropy Actor-Critic with Twin Q-Critics"
run.font.size = Pt(16)
run.font.bold = True

img_path = os.path.join(FIGS, 'architecture_sac.png')
slide.shapes.add_picture(img_path, Emu(800000), Emu(1700000), Emu(10500000), Emu(4200000))

# ============================================================
# SLIDE 14: DDPG Architecture
# ============================================================
slide = add_content_slide(prs, "Architecture — DDPG (Phase 3)")
ph = get_content_placeholder(slide)
tf = clear_placeholder(ph)
resize_placeholder(ph, height=Emu(500000))

p = tf.paragraphs[0]
run = p.add_run()
run.text = "Off-Policy Deterministic Actor-Critic with Polyak-Averaged Target Networks"
run.font.size = Pt(16)
run.font.bold = True

img_path = os.path.join(FIGS, 'architecture_ddpg.png')
slide.shapes.add_picture(img_path, Emu(800000), Emu(1700000), Emu(10500000), Emu(4200000))

# ============================================================
# SLIDE 15: Algorithms
# ============================================================
slide = add_content_slide(prs, "Algorithms")
ph = get_content_placeholder(slide)
tf = clear_placeholder(ph)
tf.word_wrap = True
resize_placeholder(ph, top=Emu(1000000), height=Emu(5200000))
# (handled above)

# PPO
add_bold_and_normal(tf, "PPO — Clipped Surrogate Objective:", "", font_size=Pt(16), bold_color=DARK_BLUE)
add_bullet(tf, "L(θ) = E[min(r(θ)·Â, clip(r(θ), 1−ε, 1+ε)·Â)],  ε = 0.2", level=1, font_size=Pt(14))
add_bullet(tf, "GAE advantage estimation, 2,048-step rollout buffer, 10 epochs per update", level=1, font_size=Pt(14))

add_bullet(tf, "", font_size=Pt(4))

# SAC
add_bold_and_normal(tf, "SAC — Maximum Entropy Objective:", "", font_size=Pt(16), bold_color=DARK_BLUE)
add_bullet(tf, "J(π) = Σ E[R + α·H(π(·|s))],  α = auto-tuned temperature", level=1, font_size=Pt(14))
add_bullet(tf, "Twin Q-critics: y = R + γ(min Q̄ᵢ − α·log π), 100K replay buffer, batch=256", level=1, font_size=Pt(14))

add_bullet(tf, "", font_size=Pt(4))

# DDPG
add_bold_and_normal(tf, "DDPG — Deterministic Policy Gradient:", "", font_size=Pt(16), bold_color=DARK_BLUE)
add_bullet(tf, "∇J ≈ (1/B) Σ ∇ₐQ(s,a)|ₐ=μ(s) · ∇θμ(s)", level=1, font_size=Pt(14))
add_bullet(tf, "Bellman MSE critic loss, Polyak target update τ=0.005, Gaussian noise σ=0.1", level=1, font_size=Pt(14))
add_bullet(tf, "100K replay buffer, batch=128, 5K warm-up steps", level=1, font_size=Pt(14))

add_bullet(tf, "", font_size=Pt(4))

# Hyperparameter table
table_data = [
    ["Hyperparameter", "PPO", "SAC", "DDPG"],
    ["Learning Rate", "3×10⁻⁴", "3×10⁻⁴", "1×10⁻³"],
    ["Replay Buffer", "N/A (On-policy)", "100,000", "100,000"],
    ["Mini-Batch Size", "64", "256", "128"],
    ["Discount γ", "0.99", "0.99", "0.99"],
    ["Policy Type", "Gaussian (μ, σ)", "Squashed Gaussian", "Deterministic"],
    ["Training Steps", "500,000", "500,000", "500,000"],
]

table = slide.shapes.add_table(len(table_data), 4, Emu(800000), Emu(3800000), Emu(10500000), Emu(2150000)).table

col_widths = [Emu(3000000), Emu(2500000), Emu(2500000), Emu(2500000)]
for i, w in enumerate(col_widths):
    table.columns[i].width = w

for r_idx, row_data in enumerate(table_data):
    for c_idx, cell_text in enumerate(row_data):
        cell = table.cell(r_idx, c_idx)
        cell.text = ""
        p = cell.text_frame.paragraphs[0]
        run = p.add_run()
        run.text = cell_text
        p.alignment = PP_ALIGN.CENTER
        cell.vertical_anchor = MSO_ANCHOR.MIDDLE

        from pptx.oxml.ns import qn
        if r_idx == 0:
            run.font.size = Pt(12)
            run.font.bold = True
            run.font.color.rgb = WHITE
            tcPr = cell._tc.get_or_add_tcPr()
            solidFill = tcPr.makeelement(qn('a:solidFill'), {})
            srgbClr = solidFill.makeelement(qn('a:srgbClr'), {'val': '1F3A5F'})
            solidFill.append(srgbClr)
            tcPr.append(solidFill)
        else:
            run.font.size = Pt(11)
            run.font.color.rgb = DARK_GRAY

# Add takeaway banner below table
banner_box = slide.shapes.add_textbox(Emu(800000), Emu(6050000), Emu(10500000), Emu(550000))
banner_tf = banner_box.text_frame
banner_tf.word_wrap = True
bp = banner_tf.paragraphs[0]
brun1 = bp.add_run()
brun1.text = "Key Algorithmic Finding: "
brun1.font.bold = True
brun1.font.size = Pt(13)
brun1.font.color.rgb = DARK_BLUE
brun2 = bp.add_run()
brun2.text = "DDPG achieves highest cruising velocity (8.22 m/s) by replacing stochastic action entropy dithering with deterministic continuous actor-critic gradients, eliminating exploratory velocity paralysis."
brun2.font.size = Pt(13)
brun2.font.color.rgb = DARK_GRAY

# ============================================================
# SLIDE 16: Evaluation Metrics
# ============================================================
slide = add_content_slide(prs, "Evaluation Metrics")
ph = get_content_placeholder(slide)
tf = clear_placeholder(ph)
tf.word_wrap = True

p = tf.paragraphs[0]
run = p.add_run()
run.text = "Metrics used for comparative evaluation across all three DRL paradigms:"
run.font.size = Pt(18)
run.font.bold = True
p.space_after = Pt(8)

metrics = [
    ("Mean Episode Reward: ", "Cumulative reward per episode averaged over 10 test episodes — measures overall policy quality under the multi-objective reward engine."),
    ("Mean Cruising Velocity (m/s): ", "Average ego vehicle speed during evaluation — captures traffic throughput and velocity paralysis anomalies."),
    ("Reward Convergence Trajectory: ", "Training reward progression over 500,000 timesteps — reveals sample efficiency and learning stability."),
    ("Success Rate: ", "Percentage of episodes reaching the destination without collision — measures navigation reliability under Gaussian noise."),
    ("Signal Waiting Time: ", "Average time spent waiting at red traffic signals per junction crossing — captures intersection negotiation ability."),
    ("Actor/Critic Loss Dynamics: ", "Training loss curves for policy and value networks — used for anomaly detection (Q-overestimation in DDPG)."),
]

for bold_text, normal_text in metrics:
    add_bold_and_normal(tf, bold_text, normal_text, font_size=Pt(15))

# ============================================================
# SLIDE 17: Hippocampal Heatmap
# ============================================================
slide = add_content_slide(prs, "Evaluation — Hippocampal Sensory Heatmap")
ph = get_content_placeholder(slide)
tf = clear_placeholder(ph)
resize_placeholder(ph, height=Emu(500000))

p = tf.paragraphs[0]
run = p.add_run()
run.text = "Place-cell feature activation across road network corridors under Gaussian noise"
run.font.size = Pt(16)
run.font.bold = True

img_path = os.path.join(FIGS, 'graph4_sensory_heatmap.png')
slide.shapes.add_picture(img_path, Emu(2000000), Emu(1700000), Emu(8000000), Emu(4500000))

# ============================================================
# SLIDE 18: Result Analysis — Phase 1 PPO
# ============================================================
slide = add_content_slide(prs, "Result Analysis — Phase 1: PPO Baseline")
ph = get_content_placeholder(slide)
tf = clear_placeholder(ph)
resize_placeholder(ph, height=Emu(600000))

p = tf.paragraphs[0]
run = p.add_run()
run.text = "PPO Convergence Trajectory & Success Rate | Velocity Profile & Waiting Time"
run.font.size = Pt(14)
run.font.bold = True

# Add 4 graphs in 2x2 grid
img1 = os.path.join(FIGS, 'graph1_bio_convergence.png')
img2 = os.path.join(FIGS, 'graph3_success_rate.png')
img3 = os.path.join(FIGS, 'graph5_velocity_profile.png')
img4 = os.path.join(FIGS, 'graph2_waiting_time.png')

w = Emu(5200000)
h = Emu(2400000)
slide.shapes.add_picture(img1, Emu(300000), Emu(1750000), w, h)
slide.shapes.add_picture(img2, Emu(5800000), Emu(1750000), w, h)
slide.shapes.add_picture(img3, Emu(300000), Emu(4200000), w, h)
slide.shapes.add_picture(img4, Emu(5800000), Emu(4200000), w, h)

# ============================================================
# SLIDE 19: Result Analysis — Phase 2 PPO vs SAC
# ============================================================
slide = add_content_slide(prs, "Result Analysis — Phase 2: SAC vs PPO")
ph = get_content_placeholder(slide)
tf = clear_placeholder(ph)
resize_placeholder(ph, height=Emu(600000))

p = tf.paragraphs[0]
run = p.add_run()
run.text = "SAC's max-entropy objective causes throttle dithering comparable to PPO in dense queues"
run.font.size = Pt(15)
run.font.bold = True

img_path = os.path.join(FIGS, 'ppo_vs_sac_comparison.png')
slide.shapes.add_picture(img_path, Emu(2500000), Emu(1700000), Emu(7000000), Emu(4500000))

# ============================================================
# SLIDE 20: Result Analysis — Phase 3 Tri-Model Benchmark
# ============================================================
slide = add_content_slide(prs, "Result Analysis — Phase 3: Tri-Model Benchmark")
ph = get_content_placeholder(slide)
tf = clear_placeholder(ph)
resize_placeholder(ph, height=Emu(400000))

p = tf.paragraphs[0]
run = p.add_run()
run.text = "PPO vs SAC vs DDPG — Comparative Evaluation"
run.font.size = Pt(15)
run.font.bold = True

# Add bar chart and reward curve side by side
img1 = os.path.join(FIGS, 'comparison_bar_chart.png')
img2 = os.path.join(FIGS, 'comparison_reward_curve.png')
slide.shapes.add_picture(img1, Emu(200000), Emu(1500000), Emu(5800000), Emu(3200000))
slide.shapes.add_picture(img2, Emu(6200000), Emu(1500000), Emu(5800000), Emu(3200000))

# Results table below
results_data = [
    ["Model", "Policy Paradigm", "Action Selection", "Mean Speed (m/s)", "Mean Reward"],
    ["PPO", "On-policy Actor-Critic", "Stochastic Gaussian", "6.20", "−525.85"],
    ["SAC", "Off-policy Actor-Critic", "Max-Entropy Gaussian", "5.10", "−503.00"],
    ["DDPG", "Off-policy Actor-Critic", "Deterministic Continuous", "8.40", "−182.40"],
]

tbl = slide.shapes.add_table(4, 5, Emu(400000), Emu(4800000), Emu(11400000), Emu(1600000)).table
col_widths_r = [Emu(1200000), Emu(3000000), Emu(3000000), Emu(2100000), Emu(2100000)]
for i, w in enumerate(col_widths_r):
    tbl.columns[i].width = w

from pptx.oxml.ns import qn
for r_idx, row_data in enumerate(results_data):
    for c_idx, cell_text in enumerate(row_data):
        cell = tbl.cell(r_idx, c_idx)
        cell.text = ""
        p = cell.text_frame.paragraphs[0]
        run = p.add_run()
        run.text = cell_text
        p.alignment = PP_ALIGN.CENTER
        cell.vertical_anchor = MSO_ANCHOR.MIDDLE

        if r_idx == 0:
            run.font.size = Pt(11)
            run.font.bold = True
            run.font.color.rgb = WHITE
            tcPr = cell._tc.get_or_add_tcPr()
            solidFill = tcPr.makeelement(qn('a:solidFill'), {})
            srgbClr = solidFill.makeelement(qn('a:srgbClr'), {'val': '1F3A5F'})
            solidFill.append(srgbClr)
            tcPr.append(solidFill)
        elif r_idx == 3:  # DDPG row - highlight
            run.font.size = Pt(11)
            run.font.bold = True
            run.font.color.rgb = DARK_BLUE
            tcPr = cell._tc.get_or_add_tcPr()
            solidFill = tcPr.makeelement(qn('a:solidFill'), {})
            srgbClr = solidFill.makeelement(qn('a:srgbClr'), {'val': 'D4E6F1'})
            solidFill.append(srgbClr)
            tcPr.append(solidFill)
        else:
            run.font.size = Pt(11)
            run.font.color.rgb = DARK_GRAY

# ============================================================
# SLIDE 21: DDPG Convergence & Anomaly Analysis
# ============================================================
slide = add_content_slide(prs, "Result Analysis — DDPG Convergence & Anomaly")
ph = get_content_placeholder(slide)
tf = clear_placeholder(ph)
resize_placeholder(ph, height=Emu(500000))

p = tf.paragraphs[0]
run = p.add_run()
run.text = "DDPG Training Dashboard & Loss Curves — Late-Stage Q-Overestimation"
run.font.size = Pt(15)
run.font.bold = True

img1 = os.path.join(FIGS, 'ddpg_training_dashboard.png')
img2 = os.path.join(FIGS, 'ddpg_loss_curves.png')
slide.shapes.add_picture(img1, Emu(200000), Emu(1600000), Emu(5800000), Emu(3500000))
slide.shapes.add_picture(img2, Emu(6200000), Emu(1600000), Emu(5800000), Emu(3500000))

# Key findings below
txBox = slide.shapes.add_textbox(Emu(300000), Emu(5200000), Emu(11500000), Emu(1200000))
ttf = txBox.text_frame
ttf.word_wrap = True
p = ttf.paragraphs[0]
run = p.add_run()
run.text = "Key Finding: "
run.font.size = Pt(13)
run.font.bold = True
run.font.color.rgb = ACCENT_RED
run2 = p.add_run()
run2.text = "Late-stage Q-overestimation at 450K–500K steps: reward degrades +310→+169, critic MSE spikes to 70.0, episode duration drops 590→350 steps. Motivates twin-critic (TD3) or safety shield architectures."
run2.font.size = Pt(13)

# ============================================================
# SLIDE 22: Limitations
# ============================================================
slide = add_content_slide(prs, "Limitations")
ph = get_content_placeholder(slide)
tf = clear_placeholder(ph)
tf.word_wrap = True

limitations = [
    "Single-critic DDPG suffers from Q-value overestimation bias, causing late-stage performance degradation and potential unsafe aggressive maneuvers.",
    "All models use 1-D longitudinal control only — no lateral (steering) control is implemented in the current framework.",
    "Training and evaluation performed in simulation (SUMO) only — no real-world or hardware deployment in Phase I.",
    "Fixed traffic signal timings — no adaptive or learned traffic signal control is incorporated.",
    "Gaussian perceptual noise is simplistic — real-world sensor noise (LiDAR, camera) exhibits more complex distributions.",
    "No multi-agent cooperative training — only single ego vehicle trained against scripted background traffic.",
    "Hippocampal encoding uses fixed RBF centers — no online adaptation of place-cell receptive fields.",
]

for i, lim in enumerate(limitations):
    if i == 0:
        p = tf.paragraphs[0]
    else:
        p = tf.add_paragraph()
    p.level = 0
    p.space_before = Pt(4)
    p.space_after = Pt(3)
    run = p.add_run()
    run.text = f"• {lim}"
    run.font.size = Pt(15)

# ============================================================
# SLIDE 23: Phase II Plan
# ============================================================
slide = add_content_slide(prs, "Phase II Plan")
ph = get_content_placeholder(slide)
tf = clear_placeholder(ph)
tf.word_wrap = True

p = tf.paragraphs[0]
run = p.add_run()
run.text = "Planned Extensions for Phase II:"
run.font.size = Pt(18)
run.font.bold = True
p.space_after = Pt(8)

plans = [
    ("Bio-Inspired Looming Safety Shield: ", "Integrate Time-To-Collision (TTC) optical looming detector inspired by locust LGMD neurons to guarantee collision-free execution during DDPG deployment."),
    ("Shielded TD3 Architecture: ", "Implement Twin Delayed DDPG (TD3) with clipped double Q-learning, delayed policy updates, and target policy smoothing to address Q-overestimation."),
    ("Multi-Agent Cooperative Navigation: ", "Extend the framework to multi-ego-vehicle cooperative intersection navigation with shared reward signals."),
    ("ROS2 Hardware Deployment: ", "Deploy trained policies on physical TurtleBot3 via ROS2 bio-gatekeeper node for real-world validation."),
    ("Adaptive Place-Cell Encoding: ", "Implement online adaptation of hippocampal RBF place-cell centers based on policy gradient signals."),
]

for i, (bold_text, normal_text) in enumerate(plans):
    if i == 0:
        p2 = tf.paragraphs[0] if False else tf.add_paragraph()
    else:
        p2 = tf.add_paragraph()
    p2.level = 0
    p2.space_before = Pt(6)
    p2.space_after = Pt(3)

    run_num = p2.add_run()
    run_num.text = f"{i+1}. "
    run_num.font.size = Pt(16)
    run_num.font.bold = True
    run_num.font.color.rgb = DARK_BLUE

    run_b = p2.add_run()
    run_b.text = bold_text
    run_b.font.size = Pt(16)
    run_b.font.bold = True

    run_n = p2.add_run()
    run_n.text = normal_text
    run_n.font.size = Pt(15)

# ============================================================
# SLIDE 24: Publication Plan
# ============================================================
slide = add_content_slide(prs, "Publication Plan")
ph = get_content_placeholder(slide)
tf = clear_placeholder(ph)
tf.word_wrap = True

p = tf.paragraphs[0]
run = p.add_run()
run.text = "Publication Strategy:"
run.font.size = Pt(18)
run.font.bold = True
p.space_after = Pt(10)

pubs = [
    ("Phase I Conference Paper (Submitted): ",
     "\"Bio-Inspired Looming Safety Shielding for Continuous Autonomous Navigation: A Progressive DRL Paradigm in SUMO\" — Springer Nature Conference Proceedings (LNCS format)."),
    ("Target Venues: ",
     "IEEE International Conference on Intelligent Transportation Systems (ITSC), IEEE Intelligent Vehicles Symposium (IV), or Springer LNAI/LNCS proceedings."),
    ("Phase II Journal Extension: ",
     "Extended journal version incorporating Shielded TD3, multi-agent results, and ROS2 hardware deployment — targeting IEEE Transactions on Intelligent Transportation Systems or IEEE Transactions on Vehicular Technology."),
    ("Guide Publications in Related Domain: ",
     "Dr. Divya Udayan J has published in ROS2 robotics (PEIS 2025, ADCIS 2024) and VR-robot synchronization (Springer LNEE 2025), providing strong domain alignment."),
]

for bold_text, normal_text in pubs:
    add_bold_and_normal(tf, bold_text, normal_text, font_size=Pt(15), bold_color=DARK_BLUE)

# ============================================================
# SLIDE 25: References
# ============================================================
slide = add_content_slide(prs, "References")
ph = get_content_placeholder(slide)
tf = clear_placeholder(ph)
tf.word_wrap = True
resize_placeholder(ph, top=Emu(900000), height=Emu(5500000))
# (handled above)

refs = [
    "[1] Schulman, J., et al. (2017). Proximal Policy Optimization Algorithms. arXiv:1707.06347.",
    "[2] Haarnoja, T., et al. (2018). Soft Actor-Critic: Off-Policy Maximum Entropy Deep RL. ICML.",
    "[3] Lillicrap, T. P., et al. (2016). Continuous Control with Deep RL. ICLR.",
    "[4] Silver, D., et al. (2014). Deterministic Policy Gradient Algorithms. ICML.",
    "[5] He, X., et al. (2026). A Comprehensive Review of Brain-Inspired Navigation. ACM Comp. Surv.",
    "[6] Liao, Y., et al. (2026). Brain-Inspired Framework for Adaptive Navigation. ERA/SciOpen.",
    "[7] Tian, Z., et al. (2026). Balanced Exploration for Autonomous Driving. IEEE Trans. Veh. Tech.",
    "[8] Lin, Z., et al. (2026). Hierarchical Multi-Agent MCTS for Roundabouts. IEEE Trans. Veh. Tech.",
    "[9] Lin, Z., et al. (2025). KAN-Based RL Decision System for Roundabouts. IEEE Trans. ITS.",
    "[10] Zhao, J., et al. (2024). Autonomous Driving System: A Comprehensive Survey. Expert Sys. App.",
    "[11] Krajzewicz, D., et al. (2012). SUMO — Simulation of Urban Mobility. IJASM.",
    "[12] Fujimoto, S., et al. (2018). Addressing Function Approximation Error in Actor-Critic. ICML.",
    "[13] O'Keefe, J. & Nadel, L. (1978). The Hippocampus as a Cognitive Map. Oxford Univ. Press.",
    "[14] Banino, A., et al. (2018). Vector-based Navigation Using Grid-Like Representations. Nature.",
    "[15] Sajikumar, A., Divya Udayan, J. (2026). Intelligent Sound-Based Navigation. Springer LNEE.",
    "[16] Prasad, A., Divya Udayan, J. (2025). ROS 2 Controlled Robotic Arm. Springer LNNS.",
]

for i, ref in enumerate(refs):
    if i == 0:
        p = tf.paragraphs[0]
    else:
        p = tf.add_paragraph()
    p.level = 0
    p.space_before = Pt(1)
    p.space_after = Pt(1)
    run = p.add_run()
    run.text = ref
    run.font.size = Pt(11)
    run.font.name = "Georgia"
    run.font.color.rgb = DARK_GRAY

# ============================================================
# SLIDE 26: Thank You
# ============================================================
layout_title = prs.slide_layouts[11]  # 1_Title Slide
slide = prs.slides.add_slide(layout_title)

# Add a large "Thank You" text box
txBox = slide.shapes.add_textbox(Emu(2000000), Emu(2000000), Emu(8000000), Emu(2000000))
ttf = txBox.text_frame
p = ttf.paragraphs[0]
p.alignment = PP_ALIGN.CENTER
run = p.add_run()
run.text = "Thank You!"
run.font.size = Pt(48)
run.font.bold = True
run.font.name = "Segoe UI"

p2 = ttf.add_paragraph()
p2.alignment = PP_ALIGN.CENTER
p2.space_before = Pt(20)
run2 = p2.add_run()
run2.text = "Questions?"
run2.font.size = Pt(28)
run2.font.name = "Segoe UI"

p3 = ttf.add_paragraph()
p3.alignment = PP_ALIGN.CENTER
p3.space_before = Pt(30)
run3 = p3.add_run()
run3.text = "Harita Aneesh & Sheron George"
run3.font.size = Pt(16)
run3.font.name = "Times New Roman"

p4 = ttf.add_paragraph()
p4.alignment = PP_ALIGN.CENTER
p4.space_before = Pt(4)
run4 = p4.add_run()
run4.text = "Dept. of CSE, Amrita Vishwa Vidyapeetham, Amritapuri"
run4.font.size = Pt(14)
run4.font.name = "Times New Roman"

# ============================================================
# SAVE
# ============================================================
prs.save(OUTPUT)
print(f"✅ Saved: {OUTPUT}")
print(f"   Total slides: {len(prs.slides)}")

