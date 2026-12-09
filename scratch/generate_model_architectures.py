import matplotlib.pyplot as plt
import matplotlib.patches as patches
from matplotlib.patches import FancyBboxPatch
import os

def draw_box(ax, x, y, w, h, title, subtitle_lines, box_color="#E0F2FE", border_color="#0284C7",
             title_color="#111827", title_fontsize=10.5, sub_fontsize=8.0):
    rect = FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0.015,rounding_size=0.025",
                          facecolor=box_color, edgecolor=border_color, linewidth=1.6, zorder=2)
    ax.add_patch(rect)
    cx = x + w / 2.0
    cy = y + h - 0.04
    ax.text(cx, cy, title, ha='center', va='top', fontsize=title_fontsize, fontweight='bold', color=title_color, zorder=3)
    line_y = cy - 0.055
    for line in subtitle_lines:
        ax.text(cx, line_y, line, ha='center', va='top', fontsize=sub_fontsize, color="#374151", zorder=3)
        line_y -= 0.045

def draw_arrow(ax, x1, y1, x2, y2, label="", color="#4B5563", rad=0.0, lw=1.6, label_pos=0.5, label_offset=(0, 0.02)):
    connectionstyle = f"arc3,rad={rad}" if rad != 0 else "arc3"
    ax.annotate("", xy=(x2, y2), xytext=(x1, y1),
                arrowprops=dict(arrowstyle="-|>", color=color, lw=lw,
                                mutation_scale=13, connectionstyle=connectionstyle), zorder=4)
    if label:
        lx = x1 + (x2 - x1) * label_pos + label_offset[0]
        ly = y1 + (y2 - y1) * label_pos + label_offset[1]
        ax.text(lx, ly, label, ha='center', va='bottom', fontsize=7.5, fontweight='semibold', color=color,
                bbox=dict(boxstyle='round,pad=0.12', facecolor='white', edgecolor='none', alpha=0.9), zorder=5)

# ==========================================
# 1. PPO ARCHITECTURE
# ==========================================
def create_ppo_diagram(output_path):
    fig, ax = plt.subplots(figsize=(12.5, 6.8), dpi=300)
    ax.set_xlim(-0.02, 1.38)
    ax.set_ylim(-0.02, 1.02)
    ax.axis('off')
    
    bg = FancyBboxPatch((0.0, 0.0), 1.36, 1.0, boxstyle="round,pad=0.01,rounding_size=0.02",
                        facecolor="#F9FAFB", edgecolor="#D1D5DB", linewidth=1.2, zorder=1)
    ax.add_patch(bg)
    ax.text(0.68, 0.965, "Proximal Policy Optimization (PPO) - On-Policy Continuous Control Architecture",
            ha='center', va='top', fontsize=12.5, fontweight='bold', color='#1E3A8A', zorder=3)
    
    # Left: SUMO Environment
    draw_box(ax, 0.03, 0.44, 0.23, 0.44, "SUMO Micro-Sim",
             ["TraCI API (10 Hz)", "Urban Corridor Network", "7 Vehicle Classes", "Fixed Green-Wave (12 TLS)", "Krauss Safety Disabled"],
             box_color="#E0F2FE", border_color="#0284C7", title_color="#0369A1")
             
    # 19D Observation
    draw_box(ax, 0.31, 0.44, 0.25, 0.44, r"19-D Hippocampal State $s_t$",
             ["• 5-D Place Cells (RBF)", "• 2-D Ego Kinematics (v, x)", "• 12-D 3 Nearest Neighbours", r"  $(\Delta x_i, \Delta y_i, \hat{v}_i)$", r"• Gaussian Noise $\mathcal{N}(0, 0.02^2)$"],
             box_color="#F3E8FF", border_color="#9333EA", title_color="#7E22CE")
             
    # Actor Network
    draw_box(ax, 0.62, 0.68, 0.29, 0.22, r"PPO Actor $\pi_\theta(a|s)$",
             [r"MLP: [19 $\to$ 64 $\to$ 64 $\to$ Out]", r"Output: Mean $\mu(s)$, Log-Std $\sigma$", "Stochastic Gaussian Policy"],
             box_color="#FEF3C7", border_color="#D97706", title_color="#B45309")

    # Critic Network
    draw_box(ax, 0.62, 0.40, 0.29, 0.22, r"PPO Critic $V_\phi(s)$",
             [r"MLP: [19 $\to$ 64 $\to$ 64 $\to$ 1]", r"Baseline State Value $\hat{V}(s)$", r"TD Error: $\delta_t^V = r_t + \gamma V' - V$"],
             box_color="#CCFBF1", border_color="#0D9488", title_color="#0F766E")
             
    # Action Sampling
    draw_box(ax, 0.97, 0.68, 0.35, 0.22, r"Stochastic Action Sampling",
             [r"$a_t \sim \mathcal{N}(\mu(s_t), \sigma^2(s_t))$", r"$a_t \in [-1, 1]$ (Throttle / Brake)", r"Action Probability $\log\pi_\theta(a_t|s_t)$"],
             box_color="#DCFCE7", border_color="#16A34A", title_color="#15803D")

    # Rollout Buffer
    draw_box(ax, 0.97, 0.40, 0.35, 0.22, "On-Policy Rollout Buffer",
             [r"Fixed Horizon $T = 2,048$ steps", r"Stores $(s_t, a_t, r_t, v_t, \log\pi_{\mathrm{old}})$", "Buffer cleared after 10 epochs"],
             box_color="#FEF9C3", border_color="#CA8A04", title_color="#A16207")

    # GAE & Loss
    draw_box(ax, 0.62, 0.06, 0.70, 0.28, "GAE Advantage & Clipped Objective Optimization",
             [r"GAE Advantage: $\hat{A}_t^{\mathrm{GAE}} = \sum_{l=0}^\infty (\gamma\lambda)^l \delta_{t+l}^V$,   $\gamma=0.99, \lambda=0.95$",
              r"Clipped Policy Objective: $L^{\mathrm{CLIP}}(\theta) = \hat{\mathbb{E}}_t [\min(r_t(\theta)\hat{A}_t, \mathrm{clip}(r_t(\theta), 1\pm\epsilon)\hat{A}_t)], \; \epsilon=0.2$",
              r"Value Function MSE Loss: $L^{\mathrm{VF}}(\phi) = \frac{1}{2}\hat{\mathbb{E}}_t [(V_\phi(s_t) - V_t^{\mathrm{targ}})^2]$",
              r"Update: Adam Optimizer, $\alpha=3\times 10^{-4}$, Mini-batch=64, 10 Epochs / Update"],
             box_color="#FEE2E2", border_color="#DC2626", title_color="#B91C1C", sub_fontsize=7.8)

    # Connections
    draw_arrow(ax, 0.26, 0.66, 0.31, 0.66, label="Observe")
    draw_arrow(ax, 0.56, 0.72, 0.62, 0.79, label=r"$s_t$")
    draw_arrow(ax, 0.56, 0.60, 0.62, 0.51, label=r"$s_t$")
    draw_arrow(ax, 0.91, 0.79, 0.97, 0.79, label=r"$\mu, \sigma$")
    draw_arrow(ax, 0.91, 0.51, 0.97, 0.51, label=r"$V_\phi$")
    
    # Action back to SUMO
    draw_arrow(ax, 1.15, 0.90, 0.14, 0.88, label=r"Action $a_t \in [-1, 1]$ (TraCI setSpeed)", color="#16A34A", rad=-0.22, label_offset=(0, 0.025))
    # Experience to Buffer
    draw_arrow(ax, 0.14, 0.44, 1.15, 0.40, label=r"Step Feedback $(s_t, a_t, r_t, s_{t+1})$", color="#0284C7", rad=0.22, label_offset=(0, -0.035))
    
    draw_arrow(ax, 1.15, 0.40, 1.15, 0.34, label="Rollout Data")
    draw_arrow(ax, 0.76, 0.34, 0.76, 0.40, label=r"Value Grad $\nabla_\phi$", color="#DC2626")
    draw_arrow(ax, 0.68, 0.34, 0.68, 0.68, label=r"Policy Grad $\nabla_\theta$", color="#DC2626", rad=0.12)
    
    plt.tight_layout()
    plt.savefig(output_path, dpi=300, bbox_inches='tight')
    plt.close()
    print(f"PPO diagram saved to {output_path}")

# ==========================================
# 2. SAC ARCHITECTURE
# ==========================================
def create_sac_diagram(output_path):
    fig, ax = plt.subplots(figsize=(12.5, 6.8), dpi=300)
    ax.set_xlim(-0.02, 1.38)
    ax.set_ylim(-0.02, 1.02)
    ax.axis('off')
    
    bg = FancyBboxPatch((0.0, 0.0), 1.36, 1.0, boxstyle="round,pad=0.01,rounding_size=0.02",
                        facecolor="#F9FAFB", edgecolor="#D1D5DB", linewidth=1.2, zorder=1)
    ax.add_patch(bg)
    ax.text(0.68, 0.965, "Soft Actor-Critic (SAC) - Maximum Entropy Off-Policy Control Architecture",
            ha='center', va='top', fontsize=12.5, fontweight='bold', color='#1E3A8A', zorder=3)
    
    # SUMO Environment
    draw_box(ax, 0.03, 0.44, 0.23, 0.44, "SUMO Micro-Sim",
             ["TraCI API (10 Hz)", "Urban Corridor Network", "7 Vehicle Classes", "Krauss Safety Disabled", "Multi-Lane Dense Traffic"],
             box_color="#E0F2FE", border_color="#0284C7", title_color="#0369A1")
             
    # 19D Observation
    draw_box(ax, 0.31, 0.44, 0.25, 0.44, r"19-D Hippocampal State $s_t$",
             ["• 5-D Place Cells (RBF)", "• 2-D Ego Kinematics (v, x)", "• 12-D 3 Nearest Neighbours", "• Gaussian Sensor Noise"],
             box_color="#F3E8FF", border_color="#9333EA", title_color="#7E22CE")

    # SAC Squashed Gaussian Actor
    draw_box(ax, 0.62, 0.69, 0.30, 0.21, r"SAC Actor $\pi_\theta(a|s)$",
             [r"MLP: [19 $\to$ 256 $\to$ 256]", "Squashed Gaussian Policy", r"$\tilde{a} = \tanh(\mu(s) + \sigma(s) \odot \xi)$"],
             box_color="#FEF3C7", border_color="#D97706", title_color="#B45309")

    # Twin Q-Critics
    draw_box(ax, 0.62, 0.39, 0.30, 0.25, r"Twin Q-Critics $Q_{\phi_1}, Q_{\phi_2}$",
             [r"Twin Networks: [20D $\to$ 256 $\to$ 256]", r"State-Action Value $Q_{\phi_1}(s, a), Q_{\phi_2}(s, a)$", r"Overestimation Suppression: $\min(Q_1, Q_2)$"],
             box_color="#CCFBF1", border_color="#0D9488", title_color="#0F766E")

    # Action Execution
    draw_box(ax, 0.98, 0.69, 0.34, 0.21, r"Continuous Action $a_t$",
             [r"$a_t \in [-1, 1]$ (Throttle/Brake)", "Enforces Entropy Exploration", "Applied via TraCI setSpeed()"],
             box_color="#DCFCE7", border_color="#16A34A", title_color="#15803D")

    # Replay Buffer
    draw_box(ax, 0.98, 0.39, 0.34, 0.25, r"Experience Replay $\mathcal{D}$",
             ["Capacity: 100,000 Transitions", "Mini-Batch Sampling (256)", r"Transitions $(s_t, a_t, r_t, s_{t+1})$", "Warm-up Steps: 10,000"],
             box_color="#FEF9C3", border_color="#CA8A04", title_color="#A16207")

    # Entropy & Bellman Loss
    draw_box(ax, 0.62, 0.06, 0.70, 0.28, "Clipped Double-Q Bellman Loss & Auto-Entropy Optimization",
             [r"Target Value: $y = r + \gamma (\min_{i=1,2} Q_{\bar{\phi}_i}(s', \tilde{a}') - \alpha \log \pi_\theta(\tilde{a}'|s')),   \gamma=0.99$",
              r"Critic Loss: $J_Q(\phi_i) = \mathbb{E}_{(s,a,r,s')\sim \mathcal{D}} [(Q_{\phi_i}(s,a) - y)^2]$   (Polyak $\tau=0.005$)",
              r"Policy Objective: $J_\pi(\theta) = \mathbb{E}_{s\sim\mathcal{D}, a\sim\pi_\theta} [\alpha \log \pi_\theta(a|s) - \min_{i=1,2} Q_{\phi_i}(s,a)]$",
              r"Auto-Tuning Entropy $\alpha$: $J(\alpha) = \mathbb{E}_{a\sim\pi_t} [-\alpha \log \pi_t(a|s_t) - \alpha \bar{\mathcal{H}}]$"],
             box_color="#FEE2E2", border_color="#DC2626", title_color="#B91C1C", sub_fontsize=7.8)

    # Arrows
    draw_arrow(ax, 0.26, 0.66, 0.31, 0.66, label="Observe")
    draw_arrow(ax, 0.56, 0.72, 0.62, 0.79, label=r"$s_t$")
    draw_arrow(ax, 0.56, 0.60, 0.62, 0.51, label=r"$s_t$")
    draw_arrow(ax, 0.92, 0.79, 0.98, 0.79, label=r"$\tilde{a}_t$")
    
    # Action back to SUMO
    draw_arrow(ax, 1.15, 0.90, 0.14, 0.88, label=r"Action $a_t \in [-1, 1]$", color="#16A34A", rad=-0.22, label_offset=(0, 0.025))
    # Experience to Buffer
    draw_arrow(ax, 0.14, 0.44, 1.15, 0.39, label=r"Store $(s_t, a_t, r_t, s_{t+1})$", color="#0284C7", rad=0.22, label_offset=(0, -0.035))
    
    draw_arrow(ax, 1.15, 0.39, 1.15, 0.34, label="Sample Batch (256)")
    draw_arrow(ax, 0.77, 0.34, 0.77, 0.39, label=r"Bellman MSE $\nabla_{\phi_i}$", color="#DC2626")
    draw_arrow(ax, 0.68, 0.34, 0.68, 0.69, label=r"Actor Grad + Entropy $\alpha$", color="#DC2626", rad=0.12)
    
    plt.tight_layout()
    plt.savefig(output_path, dpi=300, bbox_inches='tight')
    plt.close()
    print(f"SAC diagram saved to {output_path}")

# ==========================================
# 3. DDPG ARCHITECTURE
# ==========================================
def create_ddpg_diagram(output_path):
    fig, ax = plt.subplots(figsize=(12.5, 6.8), dpi=300)
    ax.set_xlim(-0.02, 1.38)
    ax.set_ylim(-0.02, 1.02)
    ax.axis('off')
    
    bg = FancyBboxPatch((0.0, 0.0), 1.36, 1.0, boxstyle="round,pad=0.01,rounding_size=0.02",
                        facecolor="#F9FAFB", edgecolor="#D1D5DB", linewidth=1.2, zorder=1)
    ax.add_patch(bg)
    ax.text(0.68, 0.965, "Deep Deterministic Policy Gradient (DDPG) - Continuous Actor-Critic Architecture",
            ha='center', va='top', fontsize=12.5, fontweight='bold', color='#1E3A8A', zorder=3)
    
    # SUMO Environment
    draw_box(ax, 0.03, 0.44, 0.23, 0.44, "SUMO Micro-Sim",
             ["TraCI API (10 Hz)", "Urban Corridor Network", "7 Vehicle Classes", "Krauss Safety Disabled", "Continuous Longitudinal Control"],
             box_color="#E0F2FE", border_color="#0284C7", title_color="#0369A1")
             
    # 19D Observation
    draw_box(ax, 0.31, 0.44, 0.25, 0.44, r"19-D Hippocampal State $s_t$",
             ["• 5-D Place Cells (RBF)", "• 2-D Ego Kinematics (v, x)", "• 12-D 3 Nearest Neighbours", "• Gaussian Perceptual Noise"],
             box_color="#F3E8FF", border_color="#9333EA", title_color="#7E22CE")

    # Deterministic Actor
    draw_box(ax, 0.62, 0.69, 0.30, 0.21, r"Deterministic Actor $\mu_\theta(s)$",
             [r"MLP: [19 $\to$ 128 $\to$ 128 $\to$ $\tanh$]", r"Direct Action Mapping: $\mu_\theta(s) \in [-1, 1]$", "No High-Frequency Action Dithering"],
             box_color="#FEF3C7", border_color="#D97706", title_color="#B45309")

    # Q-Critic Network
    draw_box(ax, 0.62, 0.39, 0.30, 0.25, r"DDPG Critic $Q_\phi(s, a)$",
             [r"MLP: [(19+1)D $\to$ 128 $\to$ 128 $\to$ 1]", r"Action-Value Prediction $Q_\phi(s, a)$", r"Direct Action Gradient $\nabla_a Q_\phi(s, a)$"],
             box_color="#CCFBF1", border_color="#0D9488", title_color="#0F766E")

    # Exploration & Execution
    draw_box(ax, 0.98, 0.69, 0.34, 0.21, "Action Selection + Noise",
             [r"$a_t = \mathrm{clip}(\mu_\theta(s_t) + \mathcal{N}(0, 0.1^2), -1, 1)$", "Smooth Headway Control", "Applied via TraCI setSpeed()"],
             box_color="#DCFCE7", border_color="#16A34A", title_color="#15803D")

    # Replay Buffer
    draw_box(ax, 0.98, 0.39, 0.34, 0.25, r"Experience Replay $\mathcal{D}$",
             ["Capacity: 100,000 Transitions", "Random Mini-Batch (128)", r"Transitions $(s_t, a_t, r_t, s_{t+1})$", "Warm-up Steps: 5,000"],
             box_color="#FEF9C3", border_color="#CA8A04", title_color="#A16207")

    # Polyak & DPG Loss
    draw_box(ax, 0.62, 0.06, 0.70, 0.28, "Deterministic Policy Gradient & Polyak Target Architecture",
             [r"Target Bootstrapping: $y = r + \gamma Q_{\phi'}(s', \mu_{\theta'}(s')),   \gamma=0.99$",
              r"Critic Bellman MSE Loss: $L(\phi) = \frac{1}{B} \sum_{i=1}^B (Q_\phi(s_i, a_i) - y_i)^2$",
              r"Deterministic Policy Gradient: $\nabla_\theta J \approx \frac{1}{B} \sum_{i=1}^B \nabla_a Q_\phi(s, a)|_{a=\mu_\theta(s)} \nabla_\theta \mu_\theta(s)$",
              r"Polyak Soft Updates: $\theta' \leftarrow \tau\theta + (1-\tau)\theta',   \phi' \leftarrow \tau\phi + (1-\tau)\phi',   \tau=0.005$"],
             box_color="#FEE2E2", border_color="#DC2626", title_color="#B91C1C", sub_fontsize=7.8)

    # Arrows
    draw_arrow(ax, 0.26, 0.66, 0.31, 0.66, label="Observe")
    draw_arrow(ax, 0.56, 0.72, 0.62, 0.79, label=r"$s_t$")
    draw_arrow(ax, 0.56, 0.60, 0.62, 0.51, label=r"$s_t$")
    draw_arrow(ax, 0.92, 0.79, 0.98, 0.79, label=r"$\mu_\theta(s)$")
    
    # Action back to SUMO
    draw_arrow(ax, 1.15, 0.90, 0.14, 0.88, label=r"Action $a_t \in [-1, 1]$", color="#16A34A", rad=-0.22, label_offset=(0, 0.025))
    # Experience to Buffer
    draw_arrow(ax, 0.14, 0.44, 1.15, 0.39, label=r"Store $(s_t, a_t, r_t, s_{t+1})$", color="#0284C7", rad=0.22, label_offset=(0, -0.035))
    
    draw_arrow(ax, 1.15, 0.39, 1.15, 0.34, label="Sample Batch (128)")
    draw_arrow(ax, 0.77, 0.34, 0.77, 0.39, label=r"Bellman MSE $\nabla_\phi$", color="#DC2626")
    draw_arrow(ax, 0.68, 0.34, 0.68, 0.69, label=r"Chain Rule: $\nabla_a Q \cdot \nabla_\theta \mu$", color="#DC2626", rad=0.12)
    
    plt.tight_layout()
    plt.savefig(output_path, dpi=300, bbox_inches='tight')
    plt.close()
    print(f"DDPG diagram saved to {output_path}")

if __name__ == "__main__":
    out_dir = "/home/pavilion/Desktop/Bio_Inspired_RL_Project/conference_figures"
    os.makedirs(out_dir, exist_ok=True)
    create_ppo_diagram(os.path.join(out_dir, "architecture_ppo.png"))
    create_sac_diagram(os.path.join(out_dir, "architecture_sac.png"))
    create_ddpg_diagram(os.path.join(out_dir, "architecture_ddpg.png"))
    print("All architecture diagrams created successfully!")
