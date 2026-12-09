#!/usr/bin/env python3
"""Generate Phase II (S8) End-to-End System Architecture Diagram."""

import matplotlib.pyplot as plt
import matplotlib.patches as mpatches


def draw_box(ax, x, y, w, h, title, lines, header_color="#142E54", fill_color="#F8FAFC", border_color="#142E54"):
    """Draw a rounded card with dark header strip and body text."""
    outer = mpatches.FancyBboxPatch(
        (x, y), w, h,
        boxstyle="round,pad=0.015,rounding_size=0.025",
        facecolor=fill_color, edgecolor=border_color, linewidth=1.6, zorder=2
    )
    ax.add_patch(outer)

    hdr_h = 0.085
    hdr = mpatches.FancyBboxPatch(
        (x, y + h - hdr_h), w, hdr_h,
        boxstyle="round,pad=0.015,rounding_size=0.02",
        facecolor=header_color, edgecolor=border_color, linewidth=1.2, zorder=3
    )
    ax.add_patch(hdr)

    ax.text(
        x + w / 2, y + h - hdr_h / 2, title,
        ha="center", va="center", color="white",
        fontsize=9.5, fontweight="bold", zorder=4
    )

    body_y = y + h - hdr_h - 0.035
    step = (h - hdr_h - 0.04) / max(len(lines), 1)
    for idx, line in enumerate(lines):
        ax.text(
            x + w / 2, body_y - idx * step, line,
            ha="center", va="top", color="#1E293B",
            fontsize=8.2, zorder=4
        )


def draw_arrow(ax, x1, y1, x2, y2, label="", color="#142E54", rad=0.0):
    """Draw curved or straight arrow between workflow modules."""
    ax.annotate(
        "", xy=(x2, y2), xytext=(x1, y1),
        arrowprops=dict(
            arrowstyle="-|>,head_length=0.55,head_width=0.32",
            color=color, lw=1.8, connectionstyle=f"arc3,rad={rad}"
        ),
        zorder=5
    )
    if label:
        mx = (x1 + x2) / 2
        my = (y1 + y2) / 2 + 0.028
        ax.text(
            mx, my, label, ha="center", va="bottom",
            fontsize=7.6, fontweight="bold", color=color,
            bbox=dict(boxstyle="round,pad=0.18", facecolor="white", edgecolor="none", alpha=0.88),
            zorder=6
        )


def main():
    fig, ax = plt.subplots(figsize=(12.0, 5.2), dpi=300)
    ax.set_xlim(0, 1)
    ax.set_ylim(0, 1)
    ax.axis("off")

    ax.text(
        0.5, 0.95,
        "Phase II (S8) End-to-End Architecture: Shielded TD3 to ROS 2 Hardware Pipeline",
        ha="center", va="center", fontsize=12.5, fontweight="bold", color="#0F172A"
    )

    # Top row: Main real-time control flow (Left -> Right)
    w, h = 0.205, 0.44
    y_top = 0.41

    draw_box(
        ax, 0.025, y_top, w, h,
        "1. Ingestion & RBF State",
        [
            "• SUMO-TraCI (10 Hz) /",
            "  ROS 2 /scan & Odom",
            "• Hippocampal RBF",
            "  place cells φ_i(x)",
            "• Relative lead dist d",
            "  & velocity (19-D / 16-D)"
        ],
        header_color="#1D4ED8", fill_color="#EFF6FF", border_color="#1D4ED8"
    )

    draw_box(
        ax, 0.275, y_top, w, h,
        "2. Core Policy (TD3)",
        [
            "• Deterministic Actor",
            "  μ_θ(s_t) → a_RL",
            "• Clipped Double-Q",
            "  min(Q_1, Q_2) critics",
            "• Delayed updates (d=2)",
            "  & target smoothing"
        ],
        header_color="#0F766E", fill_color="#F0FDFA", border_color="#0F766E"
    )

    draw_box(
        ax, 0.525, y_top, w, h,
        "3. Bio-TTC Gatekeeper",
        [
            "• Looming TTC Check:",
            "  τ = d / v_rel < τ_crit",
            "• Braking Override:",
            "  a_safe = -v_rel² / 2d_eff",
            "• ROS 2 Watchdog:",
            "  E-Stop if min(scan)<0.5m"
        ],
        header_color="#B91C1C", fill_color="#FEF2F2", border_color="#B91C1C"
    )

    draw_box(
        ax, 0.775, y_top, w, h,
        "4. Actuation & Output",
        [
            "• ROS 2 ActionSignal →",
            "  /cmd_vel (Twist)",
            "• Gazebo 3D Twin",
            "  (gazal_car URDF)",
            "• Physical Mobile Robot",
            "  Motor & Safety E-Stop"
        ],
        header_color="#142E54", fill_color="#F8FAFC", border_color="#142E54"
    )

    draw_arrow(ax, 0.238, y_top + h / 2, 0.268, y_top + h / 2, "s_t", "#1D4ED8")
    draw_arrow(ax, 0.488, y_top + h / 2, 0.518, y_top + h / 2, "a_RL", "#0F766E")
    draw_arrow(ax, 0.738, y_top + h / 2, 0.768, y_top + h / 2, "a_safe", "#B91C1C")

    # Bottom feedback / transfer loop strip
    fb = mpatches.FancyBboxPatch(
        (0.06, 0.08), 0.88, 0.19,
        boxstyle="round,pad=0.015,rounding_size=0.025",
        facecolor="#F1F5F9", edgecolor="#64748B", linewidth=1.2, linestyle="--", zorder=2
    )
    ax.add_patch(fb)
    ax.text(
        0.5, 0.205,
        "Closed-Loop Verification & Sim-to-Real Progression (Phase I → Phase II)",
        ha="center", va="center", fontsize=9.2, fontweight="bold", color="#142E54"
    )
    ax.text(
        0.5, 0.135,
        "Phase I Baseline (PPO / SAC / DDPG in SUMO)  ▶  TD3 Overestimation Fix (100K Replay)  ▶  SUMO Stress Test (0% Collisions)  ▶  Gazebo & Physical Hardware Validation",
        ha="center", va="center", fontsize=8.3, color="#334155"
    )

    # Vertical feedback arrows connecting Actuation -> Loop -> Ingestion
    draw_arrow(ax, 0.88, y_top - 0.02, 0.88, 0.285, "Odom / Scan", "#475569")
    draw_arrow(ax, 0.125, 0.285, 0.125, y_top - 0.02, "State Update", "#475569")

    out_path = "/home/pavilion/Desktop/Bio_Inspired_RL_Project/scratch/s8_phase2_architecture.png"
    plt.tight_layout(pad=0.3)
    plt.savefig(out_path, dpi=300, bbox_inches="tight", facecolor="white")
    print("Saved:", out_path)


if __name__ == "__main__":
    main()

