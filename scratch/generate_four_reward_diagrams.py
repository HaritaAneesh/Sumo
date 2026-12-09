"""
Generate 4 separate publication-quality diagrams for the 4 reward functions:
1. R_progress: Forward Progress Reward (v / v_max)
2. R_velocity: Target Cruising Velocity Tracking (-|v - v_target| / v_max)
3. R_safety: Repulsive Safety Potential Field (-exp(-d^2 / (2*sigma^2))) + Collision Penalty
4. R_signal: Traffic Light Compliance (Red breach penalty -2.0, Green stalling -1.0)
"""

import os
import numpy as np
import matplotlib.pyplot as plt
import matplotlib.patches as patches
from matplotlib.gridspec import GridSpec

os.makedirs('conference_figures', exist_ok=True)
plt.rcParams['font.family'] = 'DejaVu Sans'

NAVY = '#1A365D'
BLUE = '#2B6CB0'
TEAL = '#2C7A7B'
RED = '#C53030'
GREEN = '#2F855A'
AMBER = '#D69E2E'
GRAY = '#4A5568'
LIGHT_BG = '#F7FAFC'

# ==============================================================================
# 1. R_PROGRESS DIAGRAM
# ==============================================================================
def generate_r_progress():
    fig, (ax_plot, ax_vis) = plt.subplots(1, 2, figsize=(10, 4.8), dpi=300, 
                                          gridspec_kw={'width_ratios': [1.3, 1]})
    fig.patch.set_facecolor('white')

    # Curve
    v = np.linspace(0, 14.0, 300)
    v_max = 14.0
    r_prog = v / v_max

    ax_plot.plot(v, r_prog, color=BLUE, lw=3, label=r'$R_{\mathrm{progress}} = \frac{v}{v_{\mathrm{max}}}$')
    ax_plot.fill_between(v, 0, r_prog, color=BLUE, alpha=0.15)
    ax_plot.axvline(11.2, color=GREEN, ls='--', lw=2, label=r'Target Cruise $v=11.2\,\mathrm{m/s}$ (0.8)')
    ax_plot.scatter([11.2], [0.8], color=GREEN, s=90, zorder=5)

    ax_plot.set_xlim(0, 14.5)
    ax_plot.set_ylim(0, 1.1)
    ax_plot.set_xlabel('Ego Speed $v$ (m/s)', fontsize=12, fontweight='bold', color=NAVY)
    ax_plot.set_ylabel('Reward Value $R_{\mathrm{progress}}$', fontsize=12, fontweight='bold', color=NAVY)
    ax_plot.set_title('Forward Progress Reward Curve\nWeight: $w_1 = 1.0$', fontsize=13, fontweight='bold', color=NAVY, pad=12)
    ax_plot.grid(True, linestyle=':', alpha=0.6)
    ax_plot.legend(loc='upper left', framealpha=0.9, fontsize=10)

    # Physical Visualization on right
    ax_vis.set_xlim(0, 10)
    ax_vis.set_ylim(0, 10)
    ax_vis.axis('off')
    
    # Road schematic
    road = patches.Rectangle((1, 2), 8, 6, facecolor='#EDF2F7', edgecolor='#CBD5E0', lw=2)
    ax_vis.add_patch(road)
    ax_vis.plot([1, 9], [5, 5], color='#A0AEC0', ls='--', lw=2) # Lane line

    # Ego vehicle
    ego = patches.Rectangle((3, 4.2), 2.2, 1.4, facecolor=BLUE, edgecolor=NAVY, lw=2, zorder=3)
    ax_vis.add_patch(ego)
    ax_vis.text(4.1, 4.9, 'EGO\nVEHICLE', color='white', ha='center', va='center', fontsize=9, fontweight='bold', zorder=4)

    # Arrow forward
    ax_vis.annotate('', xy=(8.2, 4.9), xytext=(5.6, 4.9),
                    arrowprops=dict(facecolor=GREEN, edgecolor=GREEN, width=3, headwidth=10), zorder=4)
    ax_vis.text(6.8, 5.8, 'Velocity $v$\nTowards Destination', color=GREEN, ha='center', fontsize=10, fontweight='bold')

    # Info box
    info_box = patches.FancyBboxPatch((1, 0.4), 8, 1.8, boxstyle="round,pad=0.2",
                                      facecolor='#EBF8FF', edgecolor=BLUE, lw=1.5)
    ax_vis.add_patch(info_box)
    ax_vis.text(5, 1.3, r'$\mathbf{Objective:}$ Incentivizes forward arterial motion' + '\n' +
                        r'Eliminates standstill and stagnation along corridor',
                ha='center', va='center', fontsize=9.5, color=NAVY)

    plt.tight_layout()
    path = 'conference_figures/reward_1_progress.png'
    plt.savefig(path, dpi=300, bbox_inches='tight')
    plt.close()
    print(f"✅ Generated {path}")

# ==============================================================================
# 2. R_VELOCITY DIAGRAM
# ==============================================================================
def generate_r_velocity():
    fig, (ax_plot, ax_vis) = plt.subplots(1, 2, figsize=(10, 4.8), dpi=300,
                                          gridspec_kw={'width_ratios': [1.3, 1]})
    fig.patch.set_facecolor('white')

    v = np.linspace(0, 14.0, 300)
    v_max = 14.0
    v_target = 11.2  # 0.8 * 14
    r_vel = -np.abs(v - v_target) / v_max

    ax_plot.plot(v, r_vel, color=TEAL, lw=3, label=r'$R_{\mathrm{velocity}} = -\frac{|v - v_{\mathrm{target}}|}{v_{\mathrm{max}}}$')
    ax_plot.fill_between(v, -1.0, r_vel, color=TEAL, alpha=0.15)
    ax_plot.axvline(v_target, color=GREEN, ls='--', lw=2, label=r'Optimal Target $v^* = 11.2\,\mathrm{m/s}$')
    ax_plot.scatter([v_target], [0.0], color=GREEN, s=110, zorder=5)

    ax_plot.annotate('Optimal Speed\n(Zero Penalty)', xy=(v_target, 0.0), xytext=(v_target - 4.5, -0.25),
                     arrowprops=dict(facecolor=GREEN, shrink=0.08, width=1.5, headwidth=6),
                     fontweight='bold', color=GREEN, fontsize=10)

    ax_plot.annotate('Crawling Penalty\n(Too Slow)', xy=(2.0, -0.65), xytext=(0.5, -0.45),
                     arrowprops=dict(facecolor=RED, shrink=0.08, width=1.5, headwidth=6),
                     fontweight='bold', color=RED, fontsize=9.5)

    ax_plot.annotate('Overspeed Penalty\n(Too Fast)', xy=(13.5, -0.16), xytext=(10.5, -0.45),
                     arrowprops=dict(facecolor=AMBER, shrink=0.08, width=1.5, headwidth=6),
                     fontweight='bold', color=AMBER, fontsize=9.5)

    ax_plot.set_xlim(0, 14.5)
    ax_plot.set_ylim(-0.9, 0.15)
    ax_plot.set_xlabel('Ego Speed $v$ (m/s)', fontsize=12, fontweight='bold', color=NAVY)
    ax_plot.set_ylabel('Reward Penalty $R_{\mathrm{velocity}}$', fontsize=12, fontweight='bold', color=NAVY)
    ax_plot.set_title('Velocity Tracking Reward Curve\nWeight: $w_2 = 0.5$', fontsize=13, fontweight='bold', color=NAVY, pad=12)
    ax_plot.grid(True, linestyle=':', alpha=0.6)
    ax_plot.legend(loc='lower left', framealpha=0.9, fontsize=10)

    # Visualization
    ax_vis.set_xlim(0, 10)
    ax_vis.set_ylim(0, 10)
    ax_vis.axis('off')

    # Speedometer gauge schematic
    gauge_bg = patches.Wedge((5, 5.2), 3.5, 0, 180, facecolor='#EDF2F7', edgecolor='#CBD5E0', lw=2)
    ax_vis.add_patch(gauge_bg)
    # Slow zone
    slow_wedge = patches.Wedge((5, 5.2), 3.5, 120, 180, facecolor='#FED7D7', alpha=0.7)
    ax_vis.add_patch(slow_wedge)
    # Sweet zone
    sweet_wedge = patches.Wedge((5, 5.2), 3.5, 30, 120, facecolor='#C6F6D5', alpha=0.8)
    ax_vis.add_patch(sweet_wedge)
    # Fast zone
    fast_wedge = patches.Wedge((5, 5.2), 3.5, 0, 30, facecolor='#FEEBC8', alpha=0.7)
    ax_vis.add_patch(fast_wedge)

    # Needle
    ax_vis.plot([5, 5], [5.2, 8.2], color=NAVY, lw=3)
    ax_vis.scatter([5], [5.2], color=NAVY, s=120, zorder=5)
    ax_vis.text(5, 8.6, r'$11.2\,\mathrm{m/s}$ (Target)', color=GREEN, ha='center', fontweight='bold', fontsize=10)
    ax_vis.text(1.8, 5.5, 'Slow', color=RED, ha='center', fontsize=9, fontweight='bold')
    ax_vis.text(8.2, 5.5, 'Fast', color=AMBER, ha='center', fontsize=9, fontweight='bold')

    # Info box
    info_box = patches.FancyBboxPatch((1, 0.4), 8, 2.0, boxstyle="round,pad=0.2",
                                      facecolor='#E6FFFA', edgecolor=TEAL, lw=1.5)
    ax_vis.add_patch(info_box)
    ax_vis.text(5, 1.4, r'$\mathbf{Objective:}$ Enforces smooth cruising speed' + '\n' +
                        r'Penalizes throttle indecision & traffic disruption',
                ha='center', va='center', fontsize=9.5, color=NAVY)

    plt.tight_layout()
    path = 'conference_figures/reward_2_velocity.png'
    plt.savefig(path, dpi=300, bbox_inches='tight')
    plt.close()
    print(f"✅ Generated {path}")

# ==============================================================================
# 3. R_SAFETY DIAGRAM
# ==============================================================================
def generate_r_safety():
    fig, (ax_plot, ax_vis) = plt.subplots(1, 2, figsize=(10, 4.8), dpi=300,
                                          gridspec_kw={'width_ratios': [1.3, 1]})
    fig.patch.set_facecolor('white')

    d = np.linspace(0.1, 35.0, 350)
    sigma_s = 10.0
    r_safe = np.where(d < 20.0, -np.exp(- (d**2) / (2 * sigma_s**2)), 0.0)

    ax_plot.plot(d, r_safe, color=RED, lw=3, label=r'$R_{\mathrm{safety}} = -\exp\left(-\frac{d^2}{2\sigma^2}\right)\,(d < 20\,\mathrm{m})$')
    ax_plot.fill_between(d, -1.1, r_safe, color=RED, alpha=0.15)
    ax_plot.axvline(20.0, color=GRAY, ls=':', lw=2, label=r'Activation Horizon $d = 20\,\mathrm{m}$')
    ax_plot.axvline(0.0, color='darkred', ls='-', lw=2.5)

    # Collision marker
    ax_plot.scatter([0.5], [-1.0], color='darkred', s=120, zorder=5)
    ax_plot.annotate('CRITICAL ZONE\n' + r'Collision: $-50.0$', xy=(0.5, -1.0), xytext=(5.0, -0.85),
                     arrowprops=dict(facecolor='darkred', shrink=0.08, width=1.5, headwidth=6),
                     fontweight='bold', color='darkred', fontsize=10)

    ax_plot.annotate('Safe Zone\n(Penalty = 0)', xy=(25.0, 0.0), xytext=(22.0, -0.3),
                     arrowprops=dict(facecolor=GREEN, shrink=0.08, width=1.5, headwidth=6),
                     fontweight='bold', color=GREEN, fontsize=10)

    ax_plot.set_xlim(-1, 35)
    ax_plot.set_ylim(-1.15, 0.15)
    ax_plot.set_xlabel('Inter-Vehicle Headway Distance $d$ (m)', fontsize=12, fontweight='bold', color=NAVY)
    ax_plot.set_ylabel('Safety Penalty $R_{\mathrm{safety}}$', fontsize=12, fontweight='bold', color=NAVY)
    ax_plot.set_title('Repulsive Safety Potential Field\nWeight: $w_3 = 0.5$  |  Terminal: $-50.0$', fontsize=13, fontweight='bold', color=NAVY, pad=12)
    ax_plot.grid(True, linestyle=':', alpha=0.6)
    ax_plot.legend(loc='lower right', framealpha=0.9, fontsize=9.5)

    # Visualization
    ax_vis.set_xlim(0, 10)
    ax_vis.set_ylim(0, 10)
    ax_vis.axis('off')

    # Road schematic
    road = patches.Rectangle((1, 3), 8, 4.5, facecolor='#EDF2F7', edgecolor='#CBD5E0', lw=2)
    ax_vis.add_patch(road)

    # Buffer zone (Gaussian field)
    for r, a in [(3.0, 0.15), (2.0, 0.3), (1.2, 0.5)]:
        circ = patches.Circle((7, 5.2), r, facecolor=RED, alpha=a, zorder=2)
        ax_vis.add_patch(circ)

    # Leading car
    lead = patches.Rectangle((6.2, 4.6), 1.6, 1.2, facecolor='#718096', edgecolor=NAVY, lw=2, zorder=4)
    ax_vis.add_patch(lead)
    ax_vis.text(7.0, 5.2, 'LEADER\nNPC', color='white', ha='center', va='center', fontsize=8, fontweight='bold', zorder=5)

    # Ego car
    ego = patches.Rectangle((1.5, 4.6), 1.6, 1.2, facecolor=BLUE, edgecolor=NAVY, lw=2, zorder=4)
    ax_vis.add_patch(ego)
    ax_vis.text(2.3, 5.2, 'EGO', color='white', ha='center', va='center', fontsize=8, fontweight='bold', zorder=5)

    # Gap dimension line
    ax_vis.annotate('', xy=(6.2, 3.8), xytext=(3.1, 3.8),
                    arrowprops=dict(arrowstyle='<->', color='darkred', lw=2))
    ax_vis.text(4.65, 3.3, 'Headway Gap $d$', color='darkred', ha='center', fontweight='bold', fontsize=10)

    # Info box
    info_box = patches.FancyBboxPatch((1, 0.4), 8, 2.0, boxstyle="round,pad=0.2",
                                      facecolor='#FFF5F5', edgecolor=RED, lw=1.5)
    ax_vis.add_patch(info_box)
    ax_vis.text(5, 1.4, r'$\mathbf{Objective:}$ Non-linear virtual bumper' + '\n' +
                        r'Steep gradient repels ego vehicle from tailgating',
                ha='center', va='center', fontsize=9.5, color=NAVY)

    plt.tight_layout()
    path = 'conference_figures/reward_3_safety.png'
    plt.savefig(path, dpi=300, bbox_inches='tight')
    plt.close()
    print(f"✅ Generated {path}")

# ==============================================================================
# 4. R_SIGNAL DIAGRAM
# ==============================================================================
def generate_r_signal():
    fig, (ax_plot, ax_vis) = plt.subplots(1, 2, figsize=(10, 4.8), dpi=300,
                                          gridspec_kw={'width_ratios': [1.3, 1]})
    fig.patch.set_facecolor('white')

    categories = ['Red Breach\n(v > 1 m/s)', 'Green Stalling\n(v < 1 m/s)', 'Compliant Stop\n(v < 1 m/s)', 'Compliant Pass\n(v > 1 m/s)']
    values = [-2.0, -1.0, 0.0, 0.0]
    colors = [RED, AMBER, GREEN, GREEN]

    bars = ax_plot.bar(categories, values, color=colors, width=0.55, edgecolor=NAVY, lw=1.5)
    ax_plot.axhline(0, color=NAVY, lw=1.2)

    for bar, val in zip(bars, values):
        h = bar.get_height()
        va = 'top' if val < 0 else 'bottom'
        y_pos = h - 0.15 if val < 0 else 0.05
        ax_plot.text(bar.get_x() + bar.get_width()/2, y_pos, f'{val:+.1f}',
                     ha='center', va=va, fontweight='bold', fontsize=11, color=NAVY)

    ax_plot.set_ylim(-2.6, 0.6)
    ax_plot.set_ylabel('Signal Reward $R_{\mathrm{signal}}$', fontsize=12, fontweight='bold', color=NAVY)
    ax_plot.set_title('Signal Awareness & Compliance Logic\nWeight: $w_4 = 1.0$', fontsize=13, fontweight='bold', color=NAVY, pad=12)
    ax_plot.grid(True, linestyle=':', alpha=0.6, axis='y')

    # Physical Visualization on right (Traffic light intersection)
    ax_vis.set_xlim(0, 10)
    ax_vis.set_ylim(0, 10)
    ax_vis.axis('off')

    # Traffic light housing
    tl_box = patches.FancyBboxPatch((6.8, 4.5), 1.8, 4.8, boxstyle="round,pad=0.2",
                                    facecolor='#2D3748', edgecolor='#1A202C', lw=2)
    ax_vis.add_patch(tl_box)

    # Red, Yellow, Green bulbs
    red_bulb = patches.Circle((7.7, 8.3), 0.6, facecolor='#E53E3E', edgecolor='white', lw=1.5)
    yel_bulb = patches.Circle((7.7, 6.9), 0.6, facecolor='#718096', edgecolor='white', lw=1.5)
    grn_bulb = patches.Circle((7.7, 5.5), 0.6, facecolor='#718096', edgecolor='white', lw=1.5)
    ax_vis.add_patch(red_bulb)
    ax_vis.add_patch(yel_bulb)
    ax_vis.add_patch(grn_bulb)

    # Ego approaching
    ego = patches.Rectangle((1.5, 4.8), 2.0, 1.4, facecolor=BLUE, edgecolor=NAVY, lw=2)
    ax_vis.add_patch(ego)
    ax_vis.text(2.5, 5.5, 'EGO', color='white', ha='center', va='center', fontsize=9, fontweight='bold')

    # Stop line
    ax_vis.plot([5.5, 5.5], [3.5, 8.5], color='white', lw=4, ls='-')
    ax_vis.plot([5.2, 5.2], [3.5, 8.5], color=NAVY, lw=1)
    ax_vis.text(5.5, 3.0, 'Stop Line', color=NAVY, ha='center', fontsize=9, fontweight='bold')

    # Action arrows
    ax_vis.annotate('Running Red!\nPenalty: -2.0', xy=(5.2, 5.5), xytext=(3.8, 7.5),
                    arrowprops=dict(facecolor=RED, shrink=0.08, width=2, headwidth=6),
                    fontweight='bold', color=RED, fontsize=9.5, ha='center')

    # Info box
    info_box = patches.FancyBboxPatch((1, 0.4), 8, 2.0, boxstyle="round,pad=0.2",
                                      facecolor='#FEFCBF', edgecolor=AMBER, lw=1.5)
    ax_vis.add_patch(info_box)
    ax_vis.text(5, 1.4, r'$\mathbf{Objective:}$ Enforces TLS junction compliance' + '\n' +
                        r'Deters red running (-2.0) and green paralysis (-1.0)',
                ha='center', va='center', fontsize=9.5, color=NAVY)

    plt.tight_layout()
    path = 'conference_figures/reward_4_signal.png'
    plt.savefig(path, dpi=300, bbox_inches='tight')
    plt.close()
    print(f"✅ Generated {path}")

if __name__ == '__main__':
    generate_r_progress()
    generate_r_velocity()
    generate_r_safety()
    generate_r_signal()

