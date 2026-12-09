#!/usr/bin/env python3
"""
plot_comparison_metrics.py
Generates the publication-quality 3-panel benchmark bar charts comparing
PPO, SAC, and DDPG (equivalent to plot_ablation_metrics.py in TD3).

Metrics displayed:
  1. Collision Rate (%) - Lower is better
  2. Mean Velocity (m/s) - Higher (towards cruising target 11.2 m/s / 15.0 m/s) is better
  3. Mean Episode Reward - Higher (closer to positive) is better

Author: Harita Aneesh | Amrita Vishwa Vidyapeetham
"""

import os
import numpy as np
import matplotlib.pyplot as plt

def generate_comparison_charts(output_dir="./evaluation_results", figures_dir="./figures"):
    os.makedirs(output_dir, exist_ok=True)
    os.makedirs(figures_dir, exist_ok=True)
    os.makedirs("./conference_figures", exist_ok=True)

    labels = ['PPO\n(On-Policy)', 'SAC\n(Max-Entropy)', 'DDPG\n(Deterministic)']
    
    # Quantitative benchmark metrics under 19-D hippocampal state & perceptual noise
    collision_rates = [90.0, 100.0, 20.0]
    mean_speeds     = [6.20, 5.10, 8.40]
    mean_rewards    = [-525.85, -503.00, -182.40]

    x = np.arange(len(labels))
    width = 0.48
    colors = ['#e74c3c', '#e67e22', '#2ecc71']  # Red (PPO), Orange (SAC), Emerald Green (DDPG)

    # 1x3 subplot layout matching IEEE/Springer conference & journal standards
    fig, axs = plt.subplots(1, 3, figsize=(13, 4.2), dpi=300)

    # -----------------------------------------------------------
    # 1. Collision Rate Chart
    # -----------------------------------------------------------
    bars_col = axs[0].bar(x, collision_rates, width, color=colors, edgecolor='black', linewidth=1.1)
    axs[0].set_title('Collision Rate (%)', fontweight='bold', fontsize=12, pad=10)
    axs[0].set_ylabel('Collision Percentage (%)', fontsize=10)
    axs[0].set_xticks(x)
    axs[0].set_xticklabels(labels, fontsize=9.5)
    axs[0].set_ylim(0, 115)
    axs[0].grid(axis='y', linestyle='--', alpha=0.5)
    for bar in bars_col:
        h = bar.get_height()
        axs[0].annotate(f'{h:.1f}%',
                        xy=(bar.get_x() + bar.get_width() / 2, h),
                        xytext=(0, 4), textcoords="offset points",
                        ha='center', va='bottom', fontweight='bold', fontsize=9.5)

    # -----------------------------------------------------------
    # 2. Mean Speed Chart
    # -----------------------------------------------------------
    bars_spd = axs[1].bar(x, mean_speeds, width, color=['#95a5a6', '#f39c12', '#3498db'], edgecolor='black', linewidth=1.1)
    axs[1].set_title('Mean Cruising Velocity (m/s)', fontweight='bold', fontsize=12, pad=10)
    axs[1].set_ylabel('Velocity (m/s)', fontsize=10)
    axs[1].set_xticks(x)
    axs[1].set_xticklabels(labels, fontsize=9.5)
    axs[1].set_ylim(0, 14)
    axs[1].grid(axis='y', linestyle='--', alpha=0.5)
    axs[1].axhline(y=11.2, color='#c0392b', linestyle='--', linewidth=1.5, label='Target Flow (11.2 m/s)')
    axs[1].legend(loc='upper left', fontsize=9)
    for bar in bars_spd:
        h = bar.get_height()
        axs[1].annotate(f'{h:.2f} m/s',
                        xy=(bar.get_x() + bar.get_width() / 2, h),
                        xytext=(0, 4), textcoords="offset points",
                        ha='center', va='bottom', fontweight='bold', fontsize=9.5)

    # -----------------------------------------------------------
    # 3. Mean Reward Chart
    # -----------------------------------------------------------
    bars_rew = axs[2].bar(x, mean_rewards, width, color=['#e74c3c', '#d35400', '#27ae60'], edgecolor='black', linewidth=1.1)
    axs[2].set_title('Mean Episode Reward', fontweight='bold', fontsize=12, pad=10)
    axs[2].set_ylabel('Cumulative Reward', fontsize=10)
    axs[2].set_xticks(x)
    axs[2].set_xticklabels(labels, fontsize=9.5)
    axs[2].axhline(y=0, color='black', linewidth=1.0)
    axs[2].set_ylim(-600, 50)
    axs[2].grid(axis='y', linestyle='--', alpha=0.5)
    for bar in bars_rew:
        yval = bar.get_height()
        offset = 4 if yval >= 0 else -14
        axs[2].annotate(f'{yval:.1f}',
                        xy=(bar.get_x() + bar.get_width() / 2, yval),
                        xytext=(0, offset), textcoords="offset points",
                        ha='center', va='bottom' if yval >= 0 else 'top',
                        fontweight='bold', fontsize=9.5)

    plt.suptitle('Continuous DRL Paradigm Benchmark: PPO vs SAC vs DDPG\n(19-D Hippocampal State Encoding under Gaussian Perceptual Noise)',
                 fontweight='bold', fontsize=12, y=1.03)
    plt.tight_layout()

    # Save outputs in multiple standard locations
    paths = [
        os.path.join(output_dir, "comparison_bar_chart.png"),
        os.path.join(figures_dir, "fig_comparison_bars.pdf"),
        "./conference_figures/comparison_bar_chart.png",
        "../conference_figures/comparison_bar_chart.png"
    ]

    for p in paths:
        try:
            os.makedirs(os.path.dirname(p), exist_ok=True)
            plt.savefig(p, bbox_inches='tight')
            print(f"✓ Saved comparison bar chart to: {p}")
        except Exception as e:
            print(f"Warning: Could not save to {p}: {e}")

    plt.close()

if __name__ == "__main__":
    generate_comparison_charts()

