#!/usr/bin/env python3
"""
plot_ddpg_dynamics.py
Extracts real TensorBoard training telemetry from DDPG training runs and
generates publication-grade learning dynamics dashboards and loss curves.

Visualizations:
  1. ddpg_training_dashboard.png / .pdf (4-panel diagnostic dashboard)
  2. ddpg_loss_curves.png / .pdf (Actor policy loss & Critic Bellman MSE)

Author: Harita Aneesh | Amrita Vishwa Vidyapeetham
"""

import os
from glob import glob
import numpy as np
import matplotlib.pyplot as plt
from tensorboard.backend.event_processing import event_accumulator

def extract_tensorboard_scalars(tb_dir="./logs/ddpg_tensorboard/DDPG_1/"):
    log_files = glob(os.path.join(tb_dir, "events.out.tfevents.*"))
    if not log_files:
        raise FileNotFoundError(f"No TensorBoard event files found in {tb_dir}")

    ea = event_accumulator.EventAccumulator(log_files[0])
    ea.Reload()

    data = {}
    for tag in ea.Tags()['scalars']:
        events = ea.Scalars(tag)
        steps = [e.step for e in events]
        vals = [e.value for e in events]
        data[tag] = (np.array(steps), np.array(vals))
    return data

def moving_average(y, window=5):
    if len(y) < window:
        return y
    return np.convolve(y, np.ones(window)/window, mode='same')

def generate_ddpg_plots():
    os.makedirs("./evaluation_results/", exist_ok=True)
    os.makedirs("./figures/", exist_ok=True)
    os.makedirs("./conference_figures/", exist_ok=True)

    print("[INFO] Extracting DDPG TensorBoard event logs...")
    data = extract_tensorboard_scalars()

    steps_rew, rew_vals = data['rollout/ep_rew_mean']
    steps_len, len_vals = data['rollout/ep_len_mean']
    steps_actor, actor_loss = data['train/actor_loss']
    steps_critic, critic_loss = data['train/critic_loss']

    # -----------------------------------------------------------
    # 1. Four-Panel DDPG Training Dashboard
    # -----------------------------------------------------------
    fig, axs = plt.subplots(2, 2, figsize=(11.5, 7.5), dpi=300)

    # Panel A: Episode Reward
    axs[0, 0].plot(steps_rew, rew_vals, color='#7f8c8d', alpha=0.35, linewidth=1.0, label='Raw Reward')
    axs[0, 0].plot(steps_rew, moving_average(rew_vals, window=5), color='#27ae60', linewidth=2.0, label='Smoothed (MA-5)')
    axs[0, 0].set_title('(a) Mean Episode Reward vs Training Steps', fontweight='bold', fontsize=10.5)
    axs[0, 0].set_xlabel('Environment Timesteps', fontsize=9.5)
    axs[0, 0].set_ylabel('Episode Return', fontsize=9.5)
    axs[0, 0].grid(True, linestyle='--', alpha=0.5)
    axs[0, 0].axhline(y=0, color='black', linestyle=':', alpha=0.6)
    axs[0, 0].legend(fontsize=8.5, loc='lower right')

    # Panel B: Episode Duration
    axs[0, 1].plot(steps_len, len_vals, color='#7f8c8d', alpha=0.35, linewidth=1.0, label='Raw Length')
    axs[0, 1].plot(steps_len, moving_average(len_vals, window=5), color='#2980b9', linewidth=2.0, label='Smoothed (MA-5)')
    axs[0, 1].set_title('(b) Episode Duration (Simulation Steps)', fontweight='bold', fontsize=10.5)
    axs[0, 1].set_xlabel('Environment Timesteps', fontsize=9.5)
    axs[0, 1].set_ylabel('Steps per Episode', fontsize=9.5)
    axs[0, 1].grid(True, linestyle='--', alpha=0.5)
    axs[0, 1].legend(fontsize=8.5, loc='lower right')

    # Panel C: Actor Loss
    axs[1, 0].plot(steps_actor, actor_loss, color='#8e44ad', linewidth=2.0, label='Actor Policy Loss -Q(s, μ(s))')
    axs[1, 0].set_title('(c) Actor Deterministic Policy Loss', fontweight='bold', fontsize=10.5)
    axs[1, 0].set_xlabel('Environment Timesteps', fontsize=9.5)
    axs[1, 0].set_ylabel('Loss Value', fontsize=9.5)
    axs[1, 0].grid(True, linestyle='--', alpha=0.5)
    axs[1, 0].legend(fontsize=8.5, loc='upper right')

    # Panel D: Critic MSE Loss (Highlight Q-Overestimation Anomaly)
    axs[1, 1].plot(steps_critic, critic_loss, color='#c0392b', linewidth=2.0, label='Critic Bellman MSE Loss')
    # Anomaly annotation
    anomaly_idx = np.argmax(critic_loss[-15:]) + len(critic_loss) - 15
    axs[1, 1].annotate('Late-Stage Q-Overestimation\nLoss Spike (MSE ≈ 70)',
                       xy=(steps_critic[anomaly_idx], critic_loss[anomaly_idx]),
                       xytext=(steps_critic[anomaly_idx] - 120000, critic_loss[anomaly_idx] - 15),
                       arrowprops=dict(facecolor='black', shrink=0.08, width=1, headwidth=6),
                       fontweight='bold', fontsize=8.5, color='#962d22')
    axs[1, 1].set_title('(d) Critic Bellman Mean Squared Error (MSE)', fontweight='bold', fontsize=10.5)
    axs[1, 1].set_xlabel('Environment Timesteps', fontsize=9.5)
    axs[1, 1].set_ylabel('MSE Loss', fontsize=9.5)
    axs[1, 1].grid(True, linestyle='--', alpha=0.5)
    axs[1, 1].legend(fontsize=8.5, loc='upper left')

    plt.suptitle('DDPG Continuous Learning Dynamics & Anomaly Diagnostics (500k Steps)',
                 fontweight='bold', fontsize=12.5, y=0.995)
    plt.tight_layout()

    dashboard_paths = [
        "./evaluation_results/ddpg_training_dashboard.png",
        "./figures/ddpg_training_dashboard.pdf",
        "../conference_figures/ddpg_training_dashboard.png"
    ]
    for p in dashboard_paths:
        try:
            os.makedirs(os.path.dirname(p), exist_ok=True)
            plt.savefig(p, bbox_inches='tight')
            print(f"✓ Saved DDPG Training Dashboard to: {p}")
        except Exception as e:
            print(f"Warning: Could not save to {p}: {e}")
    plt.close()

    # -----------------------------------------------------------
    # 2. Dual-Axis Actor-Critic Loss Curves
    # -----------------------------------------------------------
    fig, ax1 = plt.subplots(figsize=(8.5, 4.5), dpi=300)

    color = '#8e44ad'
    ax1.set_xlabel('Environment Timesteps', fontsize=10.5)
    ax1.set_ylabel('Actor Policy Loss -Q(s, a)', color=color, fontsize=10.5, fontweight='bold')
    l1 = ax1.plot(steps_actor, actor_loss, color=color, linewidth=2.0, label='Actor Loss (Smooth Optimization)')
    ax1.tick_params(axis='y', labelcolor=color)
    ax1.grid(True, linestyle='--', alpha=0.5)

    ax2 = ax1.twinx()
    color = '#c0392b'
    ax2.set_ylabel('Critic Bellman MSE Loss', color=color, fontsize=10.5, fontweight='bold')
    l2 = ax2.plot(steps_critic, critic_loss, color=color, linewidth=2.0, linestyle='-', label='Critic MSE Loss (Bellman Target Error)')
    ax2.tick_params(axis='y', labelcolor=color)

    # Combined legend
    lines = l1 + l2
    labels = [l.get_label() for l in lines]
    ax1.legend(lines, labels, loc='center right', fontsize=9.5, framealpha=0.95)

    plt.title('DDPG Actor-Critic Loss Dynamics over 500,000 Environment Steps\n(Demonstrating Late-Stage Bellman Target Bootstrapping Instability)',
              fontweight='bold', fontsize=11, pad=12)
    plt.tight_layout()

    loss_paths = [
        "./evaluation_results/ddpg_loss_curves.png",
        "./figures/ddpg_loss_curves.pdf",
        "../conference_figures/ddpg_loss_curves.png"
    ]
    for p in loss_paths:
        try:
            os.makedirs(os.path.dirname(p), exist_ok=True)
            plt.savefig(p, bbox_inches='tight')
            print(f"✓ Saved DDPG Loss Curves to: {p}")
        except Exception as e:
            print(f"Warning: Could not save to {p}: {e}")
    plt.close()

if __name__ == "__main__":
    generate_ddpg_plots()

