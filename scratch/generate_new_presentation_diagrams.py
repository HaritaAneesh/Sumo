#!/usr/bin/env python3
"""
Generate publication-quality diagrams for the 3 new presentation slides:
1. Basal Ganglia Action Selection & DRL Mapping (architecture_basal_ganglia.png)
2. Hippocampal Spatial Mapping & RBF Place Cells (hippocampal_rbf_mapping.png)
3. Markov Decision Process & Multi-Objective Reward Decomposition (mdp_reward_formulation.png)
"""

import os
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import matplotlib.patches as patches
import numpy as np

OUTPUT_DIR = '/home/pavilion/Desktop/Bio_Inspired_RL_Project/conference_figures'
os.makedirs(OUTPUT_DIR, exist_ok=True)

# Colors matching presentation theme
NAVY = '#1B365D'
BURGUNDY = '#800020'
TEAL = '#008080'
GOLD = '#D4AF37'
SLATE = '#4A607A'
LIGHT_BG = '#F8F9FA'
BOX_BORDER = '#2C3E50'
ACCENT_GREEN = '#2E7D32'
ACCENT_RED = '#C62828'
ACCENT_BLUE = '#1565C0'
ACCENT_PURPLE = '#6A1B9A'

# ==============================================================================
# DIAGRAM 1: Basal Ganglia Action Selection & Continuous DRL Mapping
# ==============================================================================
def generate_basal_ganglia_diagram():
    fig, ax = plt.subplots(figsize=(12, 6.5), dpi=300)
    ax.set_facecolor(LIGHT_BG)
    fig.patch.set_facecolor('white')

    ax.set_xlim(0, 12)
    ax.set_ylim(0, 7)
    ax.axis('off')

    # Title
    ax.text(6, 6.6, "Basal Ganglia Action Selection Circuit vs. Continuous Actor-Critic DRL",
            fontsize=15, fontweight='bold', ha='center', color=NAVY)
    ax.text(6, 6.25, "Biological Striatal Action Competition mapped to Continuous Actor-Critic Control",
            fontsize=10.5, ha='center', color='#555555', style='italic')

    # Left Column: Biological Basal Ganglia
    ax.add_patch(patches.FancyBboxPatch((0.5, 0.4), 5.2, 5.5, boxstyle="round,pad=0.2",
                                        facecolor='#FFFFFF', edgecolor=BURGUNDY, linewidth=2, linestyle='--'))
    ax.text(3.1, 5.65, "Biological Basal Ganglia Circuit", fontsize=12, fontweight='bold', color=BURGUNDY, ha='center')

    # Cortex / Hippocampus
    ax.add_patch(patches.FancyBboxPatch((0.9, 4.6), 4.4, 0.75, boxstyle="round,pad=0.1",
                                        facecolor='#E8EAF6', edgecolor='#3F51B5', linewidth=1.5))
    ax.text(3.1, 4.97, "Cortex & Hippocampus", fontsize=10.5, fontweight='bold', ha='center', color='#1A237E')
    ax.text(3.1, 4.75, "Sensory Context & Cognitive Spatial Map", fontsize=8.5, ha='center', color='#3949AB')

    # Striatum (Input Stage)
    ax.add_patch(patches.FancyBboxPatch((0.9, 3.4), 4.4, 0.8, boxstyle="round,pad=0.1",
                                        facecolor='#E1F5FE', edgecolor='#0288D1', linewidth=1.5))
    ax.text(3.1, 3.82, "Striatum (Caudate / Putamen)", fontsize=10.5, fontweight='bold', ha='center', color='#01579B')
    ax.text(3.1, 3.55, "Action Candidate Generation & State Value Reception", fontsize=8.5, ha='center', color='#0277BD')

    # GPi / SNr (Inhibition / Gating)
    ax.add_patch(patches.FancyBboxPatch((0.9, 2.1), 4.4, 0.9, boxstyle="round,pad=0.1",
                                        facecolor='#FFF3E0', edgecolor='#FB8C00', linewidth=1.5))
    ax.text(3.1, 2.65, "GPi / Subthalamic Nucleus (STN)", fontsize=10.5, fontweight='bold', ha='center', color='#E65100')
    ax.text(3.1, 2.38, "Tonic Motor Inhibition (The 'Brake')", fontsize=9, fontweight='bold', ha='center', color=BURGUNDY)
    ax.text(3.1, 2.2, "Disinhibition releases winning motor program", fontsize=8, ha='center', color='#BF360C')

    # SNc / VTA (Dopamine RPE)
    ax.add_patch(patches.FancyBboxPatch((0.9, 0.7), 4.4, 0.9, boxstyle="round,pad=0.1",
                                        facecolor='#F3E5F5', edgecolor='#8E24AA', linewidth=1.5))
    ax.text(3.1, 1.25, "Substantia Nigra (SNc) & VTA", fontsize=10.5, fontweight='bold', ha='center', color='#4A148C')
    ax.text(3.1, 1.0, "Phasic Dopamine Burst / Pause", fontsize=9, fontweight='bold', ha='center', color='#6A1B9A')
    ax.text(3.1, 0.8, "Encodes Reward Prediction Error (RPE)", fontsize=8, ha='center', color='#7B1FA2')

    # Biological internal arrows
    ax.annotate("", xy=(3.1, 4.2), xytext=(3.1, 4.6), arrowprops=dict(arrowstyle="->", lw=1.5, color='#333333'))
    ax.annotate("", xy=(3.1, 3.0), xytext=(3.1, 3.4), arrowprops=dict(arrowstyle="->", lw=1.5, color='#333333'))
    ax.annotate("", xy=(1.5, 3.4), xytext=(1.5, 1.6), arrowprops=dict(arrowstyle="->", lw=1.5, color='#8E24AA', linestyle=':'))
    ax.text(0.7, 2.5, "Dopamine\nModulation", fontsize=7.5, color='#8E24AA', fontweight='bold', ha='center')

    # Right Column: Computational DRL Mapping
    ax.add_patch(patches.FancyBboxPatch((6.3, 0.4), 5.2, 5.5, boxstyle="round,pad=0.2",
                                        facecolor='#FFFFFF', edgecolor=NAVY, linewidth=2))
    ax.text(8.9, 5.65, "Continuous DRL Mapping (Our Model)", fontsize=12, fontweight='bold', color=NAVY, ha='center')

    # 19-D State Input
    ax.add_patch(patches.FancyBboxPatch((6.7, 4.6), 4.4, 0.75, boxstyle="round,pad=0.1",
                                        facecolor='#E8EAF6', edgecolor='#3F51B5', linewidth=1.5))
    ax.text(8.9, 4.97, "19-D Hippocampal State Vector O_t", fontsize=10.5, fontweight='bold', ha='center', color='#1A237E')
    ax.text(8.9, 4.75, "5-D Place Cells + 2-D Ego Kinematics + 9-D Neighbors + TLS", fontsize=7.5, ha='center', color='#3949AB')

    # Actor Network (Striatal Action Selection)
    ax.add_patch(patches.FancyBboxPatch((6.7, 3.4), 4.4, 0.8, boxstyle="round,pad=0.1",
                                        facecolor='#E1F5FE', edgecolor='#0288D1', linewidth=1.5))
    ax.text(8.9, 3.82, "Actor Policy Network μ_θ(s) / π_θ(a|s)", fontsize=10.5, fontweight='bold', ha='center', color='#01579B')
    ax.text(8.9, 3.55, "Computes continuous action a_t ∈ [-1.0, +1.0] (Throttle/Brake)", fontsize=8, ha='center', color='#0277BD')

    # Actuation & Physical Vehicle
    ax.add_patch(patches.FancyBboxPatch((6.7, 2.1), 4.4, 0.9, boxstyle="round,pad=0.1",
                                        facecolor='#E8F5E9', edgecolor='#43A047', linewidth=1.5))
    ax.text(8.9, 2.65, "TraCI Actuation Layer (ego_0)", fontsize=10.5, fontweight='bold', ha='center', color='#1B5E20')
    ax.text(8.9, 2.38, "setSpeedMode(0) — 100% Autonomous Control", fontsize=8.5, fontweight='bold', ha='center', color=ACCENT_GREEN)
    ax.text(8.9, 2.2, "Physical Acceleration ±3.0 m/s² applied at 10 Hz", fontsize=8, ha='center', color='#2E7D32')

    # Critic & TD-Error
    ax.add_patch(patches.FancyBboxPatch((6.7, 0.7), 4.4, 0.9, boxstyle="round,pad=0.1",
                                        facecolor='#F3E5F5', edgecolor='#8E24AA', linewidth=1.5))
    ax.text(8.9, 1.25, "Critic Network Q_φ(s, a) & TD-Error δ_t", fontsize=10.5, fontweight='bold', ha='center', color='#4A148C')
    ax.text(8.9, 1.0, "δ_t = r_t + γ Q(s', a') - Q(s, a)", fontsize=9, fontweight='bold', ha='center', color='#6A1B9A')
    ax.text(8.9, 0.8, "Biological equivalent of phasic dopamine RPE", fontsize=8, ha='center', color='#7B1FA2')

    # DRL internal arrows
    ax.annotate("", xy=(8.9, 4.2), xytext=(8.9, 4.6), arrowprops=dict(arrowstyle="->", lw=1.5, color='#333333'))
    ax.annotate("", xy=(8.9, 3.0), xytext=(8.9, 3.4), arrowprops=dict(arrowstyle="->", lw=1.5, color='#333333'))
    ax.annotate("", xy=(7.3, 3.4), xytext=(7.3, 1.6), arrowprops=dict(arrowstyle="->", lw=1.5, color='#8E24AA', linestyle=':'))
    ax.text(6.5, 2.5, "Critic Gradient\nUpdate ∇_θ J", fontsize=7.5, color='#8E24AA', fontweight='bold', ha='center')

    # Horizontal bridging arrows
    for y_pos in [5.0, 3.8, 2.5, 1.15]:
        ax.annotate("", xy=(6.6, y_pos), xytext=(5.8, y_pos),
                    arrowprops=dict(arrowstyle="<->", lw=1.2, color='#666666', linestyle='--'))
    ax.text(6.2, 5.2, "maps to", fontsize=8, color='#666666', ha='center', style='italic')
    ax.text(6.2, 4.0, "maps to", fontsize=8, color='#666666', ha='center', style='italic')
    ax.text(6.2, 2.7, "maps to", fontsize=8, color='#666666', ha='center', style='italic')
    ax.text(6.2, 1.35, "maps to", fontsize=8, color='#666666', ha='center', style='italic')

    plt.tight_layout()
    path = os.path.join(OUTPUT_DIR, 'architecture_basal_ganglia.png')
    fig.savefig(path, dpi=300, bbox_inches='tight')
    plt.close()
    print(f"✓ Saved Basal Ganglia diagram to: {path}")

# ==============================================================================
# DIAGRAM 2: Hippocampal Spatial Mapping & RBF Place Cells
# ==============================================================================
def generate_hippocampal_rbf_diagram():
    fig = plt.figure(figsize=(12, 6.5), dpi=300)
    fig.patch.set_facecolor('white')

    # Two subplots: Top = Spatial Zone Map, Bottom = Gaussian RBF Activations
    gs = fig.add_gridspec(2, 1, height_ratios=[1.2, 1.0], hspace=0.35)
    ax_top = fig.add_subplot(gs[0])
    ax_bot = fig.add_subplot(gs[1])

    ax_top.set_facecolor(LIGHT_BG)
    ax_bot.set_facecolor('white')

    # Top: Spatial Zones along Urban Route
    ax_top.set_xlim(0, 100)
    ax_top.set_ylim(-2, 12)
    ax_top.axis('off')

    ax_top.text(50, 11, "Hippocampal Topological Road Segmentation & Receptive Fields",
                fontsize=13, fontweight='bold', ha='center', color=NAVY)

    # Road representation
    road_rect = patches.Rectangle((5, 1.5), 90, 4, facecolor='#CFD8DC', edgecolor='#455A64', linewidth=2)
    ax_top.add_patch(road_rect)
    # Centerline
    ax_top.plot([5, 95], [3.5, 3.5], color='#FFE082', linestyle='--', linewidth=2)

    # 5 Zones
    zones = [
        ("Place Cell 0\n(Corridor n_in)", 5, 23, '#E3F2FD', '#1976D2', "Entry Corridor"),
        ("Place Cell 1\n(Ring ring_12)", 23, 41, '#E8F5E9', '#388E3C', "Roundabout 1"),
        ("Place Cell 2\n(Ring ring_23)", 41, 59, '#FFF3E0', '#F57C00', "Roundabout 2"),
        ("Place Cell 3\n(Ring ring_34)", 59, 77, '#F3E5F5', '#7B1FA2', "Roundabout 3"),
        ("Place Cell 4\n(Corridor s_out)", 77, 95, '#FFEBEE', '#D32F2F', "Exit Corridor")
    ]

    for label, x_start, x_end, bg_col, edge_col, sub_desc in zones:
        width = x_end - x_start
        z_rect = patches.FancyBboxPatch((x_start, 1.7), width, 3.6, boxstyle="round,pad=0.1",
                                         facecolor=bg_col, edgecolor=edge_col, linewidth=1.5, alpha=0.85)
        ax_top.add_patch(z_rect)
        mid_x = (x_start + x_end) / 2
        ax_top.text(mid_x, 3.5, label, fontsize=9.5, fontweight='bold', ha='center', va='center', color=edge_col)
        ax_top.text(mid_x, 6.2, sub_desc, fontsize=8.5, style='italic', ha='center', color='#555555')

    # Ego vehicle indicator
    car_patch = patches.FancyBboxPatch((32, 2.5), 6, 2, boxstyle="round,pad=0.05",
                                       facecolor=BURGUNDY, edgecolor='black', linewidth=1)
    ax_top.add_patch(car_patch)
    ax_top.text(35, 3.5, "ego_0", fontsize=8.5, fontweight='bold', color='white', ha='center', va='center')
    ax_top.annotate("Vehicle in Sector 1", xy=(35, 4.6), xytext=(35, 8.5),
                    arrowprops=dict(arrowstyle="->", lw=1.5, color=BURGUNDY),
                    fontsize=9, fontweight='bold', color=BURGUNDY, ha='center')

    # Bottom: Gaussian RBF Activation Curves
    x = np.linspace(0, 100, 1000)
    centers = [14, 32, 50, 68, 86]
    colors = ['#1976D2', '#388E3C', '#F57C00', '#7B1FA2', '#D32F2F']
    sigma = 8.5

    for i, (c, col) in enumerate(zip(centers, colors)):
        rbf = np.exp(-((x - c) ** 2) / (2 * sigma ** 2))
        ax_bot.plot(x, rbf, label=f"Place Cell {i} (c={c}m)", color=col, linewidth=2.5)
        ax_bot.fill_between(x, rbf, alpha=0.15, color=col)

    # Highlight ego position on RBF curves
    ax_bot.axvline(35, color=BURGUNDY, linestyle=':', linewidth=2, label="ego_0 Position")
    ax_bot.scatter([35], [np.exp(-((35 - 32) ** 2) / (2 * sigma ** 2))], color=BURGUNDY, s=80, zorder=5)

    ax_bot.set_xlim(0, 100)
    ax_bot.set_ylim(-0.05, 1.15)
    ax_bot.set_xlabel("Longitudinal Route Progress (meters) [0 to 400m scaled]", fontsize=10, fontweight='bold', color=NAVY)
    ax_bot.set_ylabel("RBF Activation φ_i(x) ∈ [0, 1]", fontsize=10, fontweight='bold', color=NAVY)
    ax_bot.set_title("Radial Basis Function (RBF) Place Cell Activations: φ_i(x) = exp(-||x - c_i||² / 2σ²)",
                     fontsize=11, fontweight='bold', color=NAVY)
    ax_bot.legend(loc='upper right', framealpha=0.95, fontsize=8.5, ncol=3)
    ax_bot.grid(True, linestyle='--', alpha=0.4)

    plt.tight_layout()
    path = os.path.join(OUTPUT_DIR, 'hippocampal_rbf_mapping.png')
    fig.savefig(path, dpi=300, bbox_inches='tight')
    plt.close()
    print(f"✓ Saved Hippocampal RBF diagram to: {path}")

# ==============================================================================
# DIAGRAM 3: Markov Decision Process (MDP) & Multi-Objective Reward Engine
# ==============================================================================
def generate_mdp_reward_diagram():
    fig, ax = plt.subplots(figsize=(12, 6.5), dpi=300)
    ax.set_facecolor(LIGHT_BG)
    fig.patch.set_facecolor('white')

    ax.set_xlim(0, 12)
    ax.set_ylim(0, 7)
    ax.axis('off')

    # Title
    ax.text(6, 6.6, "Markov Decision Process (MDP) & Multi-Objective Reward Decomposition",
            fontsize=14.5, fontweight='bold', ha='center', color=NAVY)
    ax.text(6, 6.25, "Formal MDP 5-Tuple: M = < S, A, P, R, γ > with 10 Hz SUMO Simulation Dynamics",
            fontsize=10.5, ha='center', color='#555555', style='italic')

    # Left: Agent Box
    ax.add_patch(patches.FancyBboxPatch((0.5, 2.2), 3.0, 3.2, boxstyle="round,pad=0.15",
                                        facecolor='#E8EAF6', edgecolor=NAVY, linewidth=2))
    ax.text(2.0, 5.0, "AGENT", fontsize=13, fontweight='bold', ha='center', color=NAVY)
    ax.text(2.0, 4.65, "Basal Ganglia DRL", fontsize=10, fontweight='bold', ha='center', color='#3949AB')
    ax.text(2.0, 4.25, "Actor: π_θ(a|s) or μ_θ(s)", fontsize=9, ha='center', color='#1A237E')
    ax.text(2.0, 3.95, "Critic: Q_φ(s, a)", fontsize=9, ha='center', color='#1A237E')
    ax.text(2.0, 3.5, "Algorithms:", fontsize=9, fontweight='bold', ha='center', color=NAVY)
    ax.text(2.0, 3.15, "• PPO (On-Policy Baseline)", fontsize=8, ha='center', color='#333333')
    ax.text(2.0, 2.85, "• SAC (Max-Entropy)", fontsize=8, ha='center', color='#333333')
    ax.text(2.0, 2.55, "• DDPG (Deterministic)", fontsize=8, ha='center', color=BURGUNDY, fontweight='bold')

    # Right: Environment Box
    ax.add_patch(patches.FancyBboxPatch((8.5, 2.2), 3.0, 3.2, boxstyle="round,pad=0.15",
                                        facecolor='#E0F2F1', edgecolor=TEAL, linewidth=2))
    ax.text(10.0, 5.0, "ENVIRONMENT", fontsize=13, fontweight='bold', ha='center', color=TEAL)
    ax.text(10.0, 4.65, "Eclipse SUMO Simulator", fontsize=10, fontweight='bold', ha='center', color='#004D40')
    ax.text(10.0, 4.25, "Microscopic Physics (10 Hz)", fontsize=9, ha='center', color='#00695C')
    ax.text(10.0, 3.85, "Components:", fontsize=9, fontweight='bold', ha='center', color=TEAL)
    ax.text(10.0, 3.5, "• 8 Signalized Junctions (TLS)", fontsize=8, ha='center', color='#333333')
    ax.text(10.0, 3.2, "• Krauss Car-Following NPCs", fontsize=8, ha='center', color='#333333')
    ax.text(10.0, 2.9, "• 19-D Observation Extractor", fontsize=8, ha='center', color='#333333')
    ax.text(10.0, 2.55, "• Sensor Noise N(0, 0.02²)", fontsize=8, ha='center', color=ACCENT_RED)

    # Top Arrow: Action A_t
    ax.annotate("", xy=(8.5, 4.6), xytext=(3.5, 4.6),
                arrowprops=dict(arrowstyle="->", lw=2.5, color=BURGUNDY))
    ax.text(6.0, 4.85, "Action A_t ∈ [-1.0, +1.0]", fontsize=10.5, fontweight='bold', ha='center', color=BURGUNDY)
    ax.text(6.0, 4.4, "Throttle / Brake command → Δv = a · 3.0 m/s² · Δt", fontsize=8.5, ha='center', color='#555555')

    # Bottom Arrow: State S_{t+1}
    ax.annotate("", xy=(3.5, 2.6), xytext=(8.5, 2.6),
                arrowprops=dict(arrowstyle="->", lw=2.5, color='#1565C0'))
    ax.text(6.0, 2.85, "State S_{t+1} ∈ R^{19}", fontsize=10.5, fontweight='bold', ha='center', color='#1565C0')
    ax.text(6.0, 2.4, "5 Place Cells + 2 Kinematics + 9 Neighbors + 3 TLS", fontsize=8.5, ha='center', color='#555555')

    # Center Middle: The Multi-Objective Reward Decomposition Box
    ax.add_patch(patches.FancyBboxPatch((4.0, 0.3), 4.0, 1.8, boxstyle="round,pad=0.1",
                                        facecolor='#FFFDE7', edgecolor=GOLD, linewidth=2))
    ax.text(6.0, 1.85, "Composite Reward Engine R_total", fontsize=10.5, fontweight='bold', ha='center', color='#F57F17')

    # 4 channels
    ax.text(4.2, 1.45, "1. R_progress = v / v_max", fontsize=8.5, fontweight='bold', color=ACCENT_BLUE)
    ax.text(4.2, 1.15, "2. R_velocity = -|v - 11.2| / v_max", fontsize=8.5, fontweight='bold', color=ACCENT_PURPLE)
    ax.text(4.2, 0.85, "3. R_safety = -exp(-dist² / 2σ²)", fontsize=8.5, fontweight='bold', color=ACCENT_GREEN)
    ax.text(4.2, 0.55, "4. R_signal = -2.0 (Red) / -1.0 (Idle)", fontsize=8.5, fontweight='bold', color=ACCENT_RED)

    # Collision box
    ax.text(7.6, 1.0, "Collision: -100\nR_total = Σ w_i R_i", fontsize=8.5, fontweight='bold', ha='center', color=BURGUNDY)

    # Arrow from Environment to Reward to Agent
    ax.annotate("", xy=(6.0, 2.1), xytext=(8.5, 3.2),
                arrowprops=dict(arrowstyle="->", lw=1.5, color=GOLD, connectionstyle="arc3,rad=0.2"))
    ax.annotate("", xy=(3.5, 3.2), xytext=(6.0, 2.1),
                arrowprops=dict(arrowstyle="->", lw=1.5, color=GOLD, connectionstyle="arc3,rad=0.2"))
    ax.text(6.0, 3.65, "Reward Feedback R_t", fontsize=10, fontweight='bold', ha='center', color='#F57F17')

    plt.tight_layout()
    path = os.path.join(OUTPUT_DIR, 'mdp_reward_formulation.png')
    fig.savefig(path, dpi=300, bbox_inches='tight')
    plt.close()
    print(f"✓ Saved MDP Reward diagram to: {path}")

if __name__ == '__main__':
    generate_basal_ganglia_diagram()
    generate_hippocampal_rbf_diagram()
    generate_mdp_reward_diagram()

