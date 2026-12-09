"""
Generate 4 separate publication-quality MDP diagrams, one for each reward channel:
1. mdp_reward_1_progress.png: Forward Progress Reward Channel (R_progress = v / v_max)
2. mdp_reward_2_velocity.png: Cruising Velocity Tracking Channel (R_velocity = -|v - 11.2| / v_max)
3. mdp_reward_3_safety.png: Repulsive Safety Field Channel (R_safety = -exp(-d^2 / 2sigma^2))
4. mdp_reward_4_signal.png: Traffic Signal Compliance Channel (R_signal = Red breach / Green stall)
"""

import os
import matplotlib.pyplot as plt
import matplotlib.patches as patches

OUTPUT_DIR = 'conference_figures'
os.makedirs(OUTPUT_DIR, exist_ok=True)
plt.rcParams['font.family'] = 'DejaVu Sans'

NAVY = '#1A365D'
DARK_BLUE = '#1A237E'
MID_BLUE = '#1E88E5'
TEAL = '#00695C'
BURGUNDY = '#880E4F'
LIGHT_BG = '#F8FAFC'

REWARD_CONFIGS = [
    {
        'id': 'progress',
        'filename': 'mdp_reward_1_progress.png',
        'title': 'Markov Decision Process (MDP) — Forward Progress Channel',
        'subtitle': r'Formal Channel Formulation: $R_{\mathrm{progress}} = \frac{v}{v_{\mathrm{max}}}$  |  Weight: $w_1 = 1.0$',
        'accent_color': '#1E88E5',
        'badge_bg': '#E3F2FD',
        'reward_box_title': 'Channel 1: Forward Progress Reward Engine',
        'reward_formula': r'$R_{\mathrm{progress}} = \frac{v}{v_{\mathrm{max}}} \in [0.0, 1.0]$  ($v_{\mathrm{max}} = 14.0\,\mathrm{m/s}$)',
        'reward_details': [
            '• State Feature: Ego longitudinal velocity v & corridor displacement Δx',
            '• Action Effect: Throttle command a > 0 increases velocity towards destination',
            '• Optimization Goal: Maximizes corridor throughput, prevents vehicle stalling',
            '• Contribution: Directly incentivizes steady traversal through green-wave corridors'
        ],
        'action_note': 'Throttle / Cruise Command → Δv = a · 3.0 m/s² · Δt',
        'state_note': 'Ego Kinematics (v, normalized lane progress x)',
        'feedback_label': r'Progress Reward Feedback $R_{\mathrm{progress}}$'
    },
    {
        'id': 'velocity',
        'filename': 'mdp_reward_2_velocity.png',
        'title': 'Markov Decision Process (MDP) — Cruising Velocity Channel',
        'subtitle': r'Formal Channel Formulation: $R_{\mathrm{velocity}} = -\frac{|v - v_{\mathrm{target}}|}{v_{\mathrm{max}}}$  |  Weight: $w_2 = 0.5$',
        'accent_color': '#00897B',
        'badge_bg': '#E0F2F1',
        'reward_box_title': 'Channel 2: Velocity Tracking Reward Engine',
        'reward_formula': r'$R_{\mathrm{velocity}} = -\frac{|v - 11.2|}{14.0} \in [-1.0, 0.0]$  ($v^* = 0.8 \cdot v_{\mathrm{max}} = 11.2\,\mathrm{m/s}$)',
        'reward_details': [
            '• State Feature: Absolute velocity error |v - 11.2 m/s|',
            '• Peak Value: Reaches optimal 0.0 penalty at exact target cruise speed (40.3 km/h)',
            '• Crawling Penalty: Penalizes overly cautious stagnation below 11.2 m/s',
            '• Overspeed Penalty: Penalizes reckless speeding above 11.2 m/s to preserve stability'
        ],
        'action_note': 'Fine Acceleration Adjustment → Smooth Velocity Maintenance',
        'state_note': 'Ego Velocity Deviation from Corridor Target Speed (11.2 m/s)',
        'feedback_label': r'Velocity Error Penalty Feedback $R_{\mathrm{velocity}}$'
    },
    {
        'id': 'safety',
        'filename': 'mdp_reward_3_safety.png',
        'title': 'Markov Decision Process (MDP) — Repulsive Safety Potential Field Channel',
        'subtitle': r'Formal Channel Formulation: $R_{\mathrm{safety}} = -\exp\left(-\frac{d^2}{2\sigma^2}\right)\,(d < 20\,\mathrm{m})$  |  Weight: $w_3 = 0.5$  |  Collision: $-50.0$',
        'accent_color': '#D32F2F',
        'badge_bg': '#FFEBEE',
        'reward_box_title': 'Channel 3: Safety Field & Collision Penalty Engine',
        'reward_formula': r'$R_{\mathrm{safety}} = -\exp\left(-\frac{d^2}{2 \cdot 10^2}\right)\,(d < 20\,\mathrm{m}),\quad R_{\mathrm{collision}} = -50.0$',
        'reward_details': [
            '• State Feature: Euclidean distance d to 3 nearest surrounding Krauss NPC vehicles',
            '• Safety Horizon: Active buffer zone triggers when inter-vehicle distance d < 20 m',
            '• Non-Linear Repulsion: Gradient escalates exponentially as vehicle closes headway',
            '• Terminal Collision: Imposes heavy -50.0 penalty and terminates episode upon impact'
        ],
        'action_note': 'Regenerative Braking / Headway Adjustment (a < 0)',
        'state_note': '12-D Multi-Neighbour Relative Distance & Velocities (Δx, Δy, Δv)',
        'feedback_label': r'Safety Field & Collision Penalty $R_{\mathrm{safety}}$'
    },
    {
        'id': 'signal',
        'filename': 'mdp_reward_4_signal.png',
        'title': 'Markov Decision Process (MDP) — Traffic Signal Compliance Channel',
        'subtitle': r'Formal Channel Formulation: $R_{\mathrm{signal}} \in \{-2.0, -1.0, 0.0\}$  |  Weight: $w_4 = 1.0$',
        'accent_color': '#F57C00',
        'badge_bg': '#FFF3E0',
        'reward_box_title': 'Channel 4: Signal Awareness & Compliance Engine',
        'reward_formula': r'$R_{\mathrm{signal}} = -2.0\,(\mathrm{Red/Yellow},\,v > 1) \quad|\quad -1.0\,(\mathrm{Green},\,v < 1) \quad|\quad 0.0\,(\mathrm{Compliant})$',
        'reward_details': [
            '• State Feature: Approaching TLS state (r/y/G), distance to stop line, ego speed',
            '• Red Breach Penalty: Severe -2.0 penalty for crossing stop line on Red or Yellow',
            '• Green Stalling Penalty: -1.0 penalty for idling or hesitation on Green phase',
            '• Compliant Navigation: 0.0 penalty when stopping cleanly on Red or passing on Green'
        ],
        'action_note': 'Junction Deceleration to Stop Line (Red) or Acceleration (Green)',
        'state_note': 'Next TLS State (Phase, Time-to-Switch, Distance to Intersection)',
        'feedback_label': r'Signal Compliance Feedback $R_{\mathrm{signal}}$'
    }
]

def render_mdp_diagram(cfg):
    fig, ax = plt.subplots(figsize=(12, 6.5), dpi=300)
    ax.set_facecolor(LIGHT_BG)
    fig.patch.set_facecolor('white')

    ax.set_xlim(0, 12)
    ax.set_ylim(0, 7)
    ax.axis('off')

    col = cfg['accent_color']

    # Title & Subtitle
    ax.text(6, 6.62, cfg['title'], fontsize=14, fontweight='bold', ha='center', color=NAVY)
    ax.text(6, 6.22, cfg['subtitle'], fontsize=10.5, ha='center', color='#444444')

    # Left: Agent Box (Basal Ganglia DRL)
    ax.add_patch(patches.FancyBboxPatch((0.5, 2.3), 3.1, 3.3, boxstyle="round,pad=0.15",
                                        facecolor='#E8EAF6', edgecolor=NAVY, linewidth=2))
    ax.text(2.05, 5.25, "AGENT", fontsize=13, fontweight='bold', ha='center', color=NAVY)
    ax.text(2.05, 4.90, "Basal Ganglia DRL", fontsize=10.5, fontweight='bold', ha='center', color='#3949AB')
    ax.text(2.05, 4.45, "Actor Network: π_θ(a|s) / μ_θ(s)", fontsize=8.5, ha='center', color='#1A237E')
    ax.text(2.05, 4.15, "Critic Network: Q_φ(s, a)", fontsize=8.5, ha='center', color='#1A237E')
    
    ax.text(2.05, 3.65, "Evaluated Algorithms:", fontsize=8.5, fontweight='bold', ha='center', color=NAVY)
    ax.text(2.05, 3.35, "• PPO (On-Policy Baseline)", fontsize=8, ha='center', color='#333333')
    ax.text(2.05, 3.05, "• SAC (Max-Entropy Off-Policy)", fontsize=8, ha='center', color='#333333')
    ax.text(2.05, 2.75, "• DDPG (Deterministic Continuous)", fontsize=8, ha='center', color=BURGUNDY, fontweight='bold')

    # Right: Environment Box (SUMO)
    ax.add_patch(patches.FancyBboxPatch((8.4, 2.3), 3.1, 3.3, boxstyle="round,pad=0.15",
                                        facecolor='#E0F2F1', edgecolor=TEAL, linewidth=2))
    ax.text(9.95, 5.25, "ENVIRONMENT", fontsize=13, fontweight='bold', ha='center', color=TEAL)
    ax.text(9.95, 4.90, "Eclipse SUMO Simulator", fontsize=10.5, fontweight='bold', ha='center', color='#004D40')
    ax.text(9.95, 4.45, "Microscopic Physics (10 Hz, Δt=0.1s)", fontsize=8.5, ha='center', color='#00695C')
    
    ax.text(9.95, 4.0, "Network Components:", fontsize=8.5, fontweight='bold', ha='center', color=TEAL)
    ax.text(9.95, 3.65, "• 12 Total TLS (8 Coordinated)", fontsize=8, ha='center', color='#222222', fontweight='bold')
    ax.text(9.95, 3.35, "• Krauss NPCs (ego setSpeedMode=0)", fontsize=8, ha='center', color='#333333')
    ax.text(9.95, 3.05, "• 19-D State Vector Generator", fontsize=8, ha='center', color='#333333')
    ax.text(9.95, 2.75, "• Sensor Noise N(0, 0.02²)", fontsize=8, ha='center', color=BURGUNDY)

    # Top Arrow: Action A_t
    ax.annotate("", xy=(8.4, 4.8), xytext=(3.6, 4.8),
                arrowprops=dict(arrowstyle="->", lw=2.5, color=BURGUNDY))
    ax.text(6.0, 5.05, "Action A_t ∈ [-1.0, +1.0]", fontsize=10.5, fontweight='bold', ha='center', color=BURGUNDY)
    ax.text(6.0, 4.55, cfg['action_note'], fontsize=8.5, ha='center', color='#444444')

    # Bottom Arrow: State S_{t+1}
    ax.annotate("", xy=(3.6, 2.7), xytext=(8.4, 2.7),
                arrowprops=dict(arrowstyle="->", lw=2.5, color='#1565C0'))
    ax.text(6.0, 2.95, "State S_{t+1} ∈ R^{19}", fontsize=10.5, fontweight='bold', ha='center', color='#1565C0')
    ax.text(6.0, 2.50, cfg['state_note'], fontsize=8.5, ha='center', color='#444444')

    # Center-Bottom: Highlighted Reward Engine Box
    ax.add_patch(patches.FancyBboxPatch((3.5, 0.35), 5.0, 1.85, boxstyle="round,pad=0.12",
                                        facecolor=cfg['badge_bg'], edgecolor=col, linewidth=2.2))
    
    ax.text(6.0, 1.95, cfg['reward_box_title'], fontsize=11, fontweight='bold', ha='center', color=col)
    ax.text(6.0, 1.62, cfg['reward_formula'], fontsize=10, fontweight='bold', ha='center', color=NAVY)

    # Details
    y_pos = 1.30
    for det in cfg['reward_details']:
        ax.text(3.7, y_pos, det, fontsize=8.2, ha='left', color='#2D3748')
        y_pos -= 0.25

    # Feedback Curved Arrows: Env -> Reward Box -> Agent
    ax.annotate("", xy=(6.0, 2.22), xytext=(8.4, 3.4),
                arrowprops=dict(arrowstyle="->", lw=2.0, color=col, connectionstyle="arc3,rad=0.2"))
    ax.annotate("", xy=(3.6, 3.4), xytext=(6.0, 2.22),
                arrowprops=dict(arrowstyle="->", lw=2.0, color=col, connectionstyle="arc3,rad=0.2"))
    
    # Feedback Label
    ax.text(6.0, 3.82, cfg['feedback_label'], fontsize=10.5, fontweight='bold', ha='center', color=col)

    plt.tight_layout()
    out_path = os.path.join(OUTPUT_DIR, cfg['filename'])
    fig.savefig(out_path, dpi=300, bbox_inches='tight')
    plt.close()
    print(f"✅ Generated: {out_path}")

if __name__ == '__main__':
    for cfg in REWARD_CONFIGS:
        render_mdp_diagram(cfg)

