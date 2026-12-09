import os
import sys
import numpy as np
import matplotlib.pyplot as plt

sys.path.append('/home/pavilion/Desktop/Bio_Inspired_RL_Project/sumo_environment')
from sumo_env import SumoTrafficEnv

from stable_baselines3 import PPO, SAC, DDPG

# ---------------------------------------------------------------
# Conference Paper: PPO vs SAC vs DDPG Comparison Script
# All 3 baselines on UNSHIELDED environment (sumo_env.py)
# Author: Harita Aneesh | Amrita Vishwa Vidyapeetham
# ---------------------------------------------------------------


def evaluate_model(model_cls, model_path, env, num_episodes=10):
    """Run a model for num_episodes and collect metrics."""
    try:
        model = model_cls.load(model_path)
    except Exception as e:
        print(f"[WARNING] Could not load {model_path}: {e}")
        return 0.0, 0.0, 0.0

    expected_obs_dim = model.observation_space.shape[0]
    rewards, collisions, velocities = [], [], []

    for ep in range(num_episodes):
        obs, _ = env.reset()
        done = False
        ep_reward = 0
        ep_collision = 0

        while not done:
            current_dim = obs.shape[0]
            if current_dim < expected_obs_dim:
                eval_obs = np.pad(obs, (0, expected_obs_dim - current_dim), 'constant')
            else:
                eval_obs = obs[:expected_obs_dim]

            action, _ = model.predict(eval_obs, deterministic=True)
            obs, reward, terminated, truncated, info = env.step(action)

            ep_reward += reward
            if info.get("collision", False):
                ep_collision = 1

            done = terminated or truncated

        rewards.append(ep_reward)
        collisions.append(ep_collision)
        velocities.append(info.get("velocity", 0.0))

    return np.mean(rewards), np.mean(collisions) * 100, np.mean(velocities)


def run_conference_comparison(num_episodes=10):
    print("=" * 60)
    print("  CONFERENCE PAPER: PPO vs SAC vs DDPG Benchmark")
    print("  (All Unshielded | sumo_env.py | 19D Observations)")
    print("=" * 60)

    env = SumoTrafficEnv(gui=False)

    models = [
        ("PPO",  PPO,  "../ppo_model/logs/ppo_agent_final"),
        ("SAC",  SAC,  "../sac_model/logs/sac_agent_final"),
        ("DDPG", DDPG, "./logs/ddpg_agent_final"),
    ]

    results = {}
    for name, cls, path in models:
        print(f"\n[INFO] Evaluating {name}...")
        reward, collision_rate, velocity = evaluate_model(cls, path, env, num_episodes)
        results[name] = {
            "Mean Reward": round(reward, 2),
            "Collision Rate (%)": round(collision_rate, 1),
            "Mean Speed (m/s)": round(velocity, 2),
        }
        print(f"  -> {name}: Reward={reward:.2f} | Collision={collision_rate:.1f}% | Speed={velocity:.2f} m/s")

    env.close()

    # -------------------------------------------------------
    # Print Results Table
    # -------------------------------------------------------
    print("\n")
    print("=" * 60)
    print(f"{'Model':<10} {'Collision Rate':<20} {'Mean Speed':<20} {'Mean Reward'}")
    print("-" * 60)
    for name, metrics in results.items():
        print(f"{name:<10} {str(metrics['Collision Rate (%)'])+'%':<20} "
              f"{str(metrics['Mean Speed (m/s)'])+'m/s':<20} {metrics['Mean Reward']}")
    print("=" * 60)

    # -------------------------------------------------------
    # Generate Conference Comparison Bar Charts
    # -------------------------------------------------------
    labels = list(results.keys())
    collision_rates = [results[m]["Collision Rate (%)"] for m in labels]
    mean_speeds     = [results[m]["Mean Speed (m/s)"]   for m in labels]
    mean_rewards    = [results[m]["Mean Reward"]         for m in labels]

    x = np.arange(len(labels))
    width = 0.5
    colors = ['#e74c3c', '#e67e22', '#3498db']

    fig, axs = plt.subplots(1, 3, figsize=(13, 4), dpi=300)

    # Chart 1: Collision Rate
    bars = axs[0].bar(x, collision_rates, width, color=colors, edgecolor='black')
    axs[0].set_title('Collision Rate (%)', fontweight='bold')
    axs[0].set_ylabel('Collision Rate (%)')
    axs[0].set_xticks(x); axs[0].set_xticklabels(labels)
    axs[0].set_ylim(0, 115)
    for bar in bars:
        axs[0].annotate(f'{bar.get_height()}%',
                        xy=(bar.get_x() + bar.get_width() / 2, bar.get_height()),
                        xytext=(0, 3), textcoords="offset points", ha='center', va='bottom')

    # Chart 2: Mean Speed
    bars = axs[1].bar(x, mean_speeds, width, color=colors, edgecolor='black')
    axs[1].set_title('Mean Velocity (m/s)', fontweight='bold')
    axs[1].set_ylabel('Speed (m/s)')
    axs[1].set_xticks(x); axs[1].set_xticklabels(labels)
    axs[1].axhline(y=15.0, color='black', linestyle='--', alpha=0.7, label='Target (15 m/s)')
    axs[1].legend(fontsize=8)
    for bar in bars:
        axs[1].annotate(f'{bar.get_height()}',
                        xy=(bar.get_x() + bar.get_width() / 2, bar.get_height()),
                        xytext=(0, 3), textcoords="offset points", ha='center', va='bottom')

    # Chart 3: Mean Reward
    bars = axs[2].bar(x, mean_rewards, width, color=colors, edgecolor='black')
    axs[2].set_title('Mean Episode Reward', fontweight='bold')
    axs[2].set_ylabel('Cumulative Reward')
    axs[2].set_xticks(x); axs[2].set_xticklabels(labels)
    axs[2].axhline(y=0, color='black', linewidth=0.8)
    for bar in bars:
        yval = bar.get_height()
        offset = 3 if yval >= 0 else -12
        axs[2].annotate(f'{yval}',
                        xy=(bar.get_x() + bar.get_width() / 2, yval),
                        xytext=(0, offset), textcoords="offset points", ha='center', va='bottom')

    plt.suptitle('Conference Benchmark: PPO vs SAC vs DDPG (Unshielded Baseline)',
                 fontweight='bold', fontsize=11)
    plt.tight_layout()

    os.makedirs("./conference_figures/", exist_ok=True)
    save_path = "./conference_figures/ppo_sac_ddpg_comparison.pdf"
    plt.savefig(save_path)
    print(f"\n[INFO] Conference comparison chart saved to: {save_path}")


if __name__ == "__main__":
    run_conference_comparison(num_episodes=10)
