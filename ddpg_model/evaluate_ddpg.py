#!/usr/bin/env python3
"""
evaluate_ddpg.py
Interactive & Visual Evaluation Script for Trained DDPG Agent in SUMO
Author: Harita Aneesh | Amrita Vishwa Vidyapeetham

Features:
  - Interactive GUI visualization in SUMO with real-time tracking
  - Enforces right-of-way and traffic signal compliance (SpeedMode=31)
  - Computes Mean Reward, Cruising Velocity, Collision Rate, and Navigation Success
  - Generates detailed single-agent trajectory diagnostic plots

Usage:
  python3 evaluate_ddpg.py          # Runs with SUMO GUI (Live presentation mode)
  python3 evaluate_ddpg.py --no-gui # Runs fast in headless mode
"""

import os
import sys
import time
import argparse
import numpy as np
import matplotlib.pyplot as plt

# Route path to the SUMO environment
SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
PROJECT_ROOT = os.path.dirname(SCRIPT_DIR)
sys.path.append(os.path.join(PROJECT_ROOT, 'sumo_environment'))
from sumo_env import SumoTrafficEnv
from stable_baselines3 import DDPG
import traci

DEFAULT_MODEL_PATH = os.path.join(SCRIPT_DIR, "logs", "ddpg_agent_final.zip")


def evaluate_ddpg(model_path=None, num_episodes=5, gui=True, delay=0.03):
    if model_path is None:
        model_path = DEFAULT_MODEL_PATH
    print("\n" + "=" * 65)
    print("      DDPG AUTONOMOUS URBAN NAVIGATION EVALUATION (SUMO)      ")
    print("      Model: Deep Deterministic Policy Gradient (Lillicrap)   ")
    print("=" * 65)

    if not os.path.exists(model_path):
        print(f"[ERROR] Trained DDPG model not found at {model_path}!")
        return

    print(f"\n[INFO] Loading trained DDPG weights from: {model_path}")
    model = DDPG.load(model_path)
    expected_obs_dim = model.observation_space.shape[0]

    print(f"[INFO] Initializing SUMO Environment (GUI={gui})...")
    env = SumoTrafficEnv(gui=gui)

    all_rewards = []
    all_velocities = []
    all_collisions = []
    all_steps = []

    # Telemetry storage for trajectory plotting (from Episode 1)
    trajectory_data = {
        "steps": [],
        "velocities": [],
        "actions": [],
        "rewards": []
    }

    for ep in range(num_episodes):
        obs, _ = env.reset()
        done = False
        ep_reward = 0
        step = 0
        ep_vel = []

        # Enforce traffic light signal compliance on ego vehicle
        ego_id = "ego_0"
        try:
            traci.vehicle.setSpeedMode(ego_id, 31)
        except Exception:
            pass

        print(f"\n>>> Starting Evaluation Episode {ep + 1}/{num_episodes} ...")

        while not done:
            # Dimension alignment check
            current_dim = obs.shape[0]
            if current_dim < expected_obs_dim:
                eval_obs = np.pad(obs, (0, expected_obs_dim - current_dim), 'constant')
            elif current_dim > expected_obs_dim:
                eval_obs = obs[:expected_obs_dim]
            else:
                eval_obs = obs

            # DDPG deterministic action prediction
            action, _ = model.predict(eval_obs, deterministic=True)
            action = np.atleast_1d(action)

            # Query real-time velocity and collision directly from TraCI
            try:
                if ego_id in traci.vehicle.getIDList():
                    current_speed = float(traci.vehicle.getSpeed(ego_id))
                else:
                    current_speed = 0.0
            except Exception:
                current_speed = 0.0

            obs, reward, terminated, truncated, info = env.step(action)

            # Check collision directly from TraCI
            try:
                collided = ego_id in traci.simulation.getCollidingVehiclesIDList()
            except Exception:
                collided = False
            ep_vel.append(current_speed)
            ep_reward += reward

            if ep == 0:
                trajectory_data["steps"].append(step)
                trajectory_data["velocities"].append(current_speed)
                trajectory_data["actions"].append(action[0])
                trajectory_data["rewards"].append(reward)

            if gui and delay > 0:
                time.sleep(delay)

            if collided:
                print(f"    [!] Collision detected at simulation step {step}!")

            step += 1
            done = terminated or truncated

        is_collision = 1 if (collided or "collision" in info) else 0
        mean_ep_speed = np.mean(ep_vel) if ep_vel else 0.0

        all_rewards.append(ep_reward)
        all_velocities.append(mean_ep_speed)
        all_collisions.append(is_collision)
        all_steps.append(step)

        status_str = "COLLISION" if is_collision else "SUCCESS"
        print(f"    Finished Episode {ep + 1}: Status={status_str} | Steps={step} | Speed={mean_ep_speed:.2f} m/s ({mean_ep_speed*3.6:.1f} km/h) | Reward={ep_reward:.2f}")

    env.close()

    # -----------------------------------------------------------
    # Print Comprehensive Evaluation Summary
    # -----------------------------------------------------------
    mean_reward = np.mean(all_rewards)
    mean_speed = np.mean(all_velocities)
    collision_pct = (np.sum(all_collisions) / num_episodes) * 100.0
    success_pct = 100.0 - collision_pct

    print("\n" + "=" * 65)
    print("               DDPG EVALUATION PERFORMANCE SUMMARY             ")
    print("=" * 65)
    print(f"  Episodes Evaluated     : {num_episodes}")
    print(f"  Mean Episode Reward    : {mean_reward:.2f}")
    print(f"  Mean Cruising Velocity : {mean_speed:.2f} m/s ({mean_speed * 3.6:.1f} km/h)")
    print(f"  Target Speed Benchmark : 11.20 m/s (40.3 km/h)")
    print(f"  Collision Rate         : {collision_pct:.1f}%")
    print(f"  Navigation Success Rate: {success_pct:.1f}%")
    print(f"  Average Episode Length : {np.mean(all_steps):.1f} steps")
    print("=" * 65 + "\n")

    # -----------------------------------------------------------
    # Generate and Save Diagnostic Trajectory Plot
    # -----------------------------------------------------------
    os.makedirs("./evaluation_results/", exist_ok=True)
    if trajectory_data["steps"]:
        fig, axs = plt.subplots(3, 1, figsize=(10, 7), sharex=True, dpi=300)

        # 1. Velocity Profile
        axs[0].plot(trajectory_data["steps"], trajectory_data["velocities"], color='#2980b9', linewidth=2.0)
        axs[0].axhline(y=11.2, color='#c0392b', linestyle='--', label='Target Flow Limit (11.2 m/s)')
        axs[0].set_ylabel('Speed (m/s)', fontweight='bold')
        axs[0].set_title('DDPG Test Episode Kinematic Profile & Action Execution', fontweight='bold', fontsize=11)
        axs[0].grid(True, linestyle='--', alpha=0.5)
        axs[0].legend(loc='lower right', fontsize=9)

        # 2. Continuous Action (Throttle / Brake)
        axs[1].plot(trajectory_data["steps"], trajectory_data["actions"], color='#8e44ad', linewidth=1.8)
        axs[1].axhline(y=0.0, color='black', linestyle=':', alpha=0.5)
        axs[1].set_ylabel('Action $a_t$ [-1, +1]', fontweight='bold')
        axs[1].set_ylim(-1.15, 1.15)
        axs[1].grid(True, linestyle='--', alpha=0.5)

        # 3. Step Reward
        axs[2].plot(trajectory_data["steps"], trajectory_data["rewards"], color='#27ae60', linewidth=1.5)
        axs[2].set_xlabel('Simulation Step (dt = 0.1 s, 10 Hz)', fontweight='bold')
        axs[2].set_ylabel('Step Reward $\\mathcal{R}_t$', fontweight='bold')
        axs[2].grid(True, linestyle='--', alpha=0.5)

        plt.tight_layout()
        traj_path = "./evaluation_results/ddpg_evaluation_trajectory.png"
        plt.savefig(traj_path)
        plt.close()
        print(f"✓ Saved DDPG evaluation trajectory plot to: {traj_path}")

    return {
        "mean_reward": mean_reward,
        "mean_speed": mean_speed,
        "collision_rate": collision_pct
    }


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Evaluate Trained DDPG Policy")
    parser.add_argument("--gui", action="store_true", default=True, help="Run with SUMO GUI (default)")
    parser.add_argument("--no-gui", action="store_true", help="Run without SUMO GUI (headless)")
    parser.add_argument("--episodes", type=int, default=5, help="Number of evaluation episodes")
    parser.add_argument("--delay", type=float, default=0.03, help="Visualization delay per step in seconds")
    parser.add_argument("--model", type=str, default=DEFAULT_MODEL_PATH, help="Path to trained DDPG model")
    args = parser.parse_args()

    use_gui = False if args.no_gui else True

    evaluate_ddpg(
        model_path=args.model,
        num_episodes=args.episodes,
        gui=use_gui,
        delay=args.delay
    )
