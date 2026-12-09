import os
import sys
import numpy as np
from stable_baselines3 import DDPG
from stable_baselines3.common.noise import NormalActionNoise
from stable_baselines3.common.callbacks import CheckpointCallback

# ---------------------------------------------------------------
# DDPG Baseline Training Script
# Conference Paper: PPO -> SAC -> DDPG Progression
#
# Algorithm: Deep Deterministic Policy Gradient (DDPG)
#            Lillicrap et al., 2015
#
# Environment: SumoTrafficEnv (19D Unshielded Baseline)
# Author: Harita Aneesh | Amrita Vishwa Vidyapeetham
# ---------------------------------------------------------------

# Point to the SUMO environment
sys.path.append('/home/pavilion/Desktop/Bio_Inspired_RL_Project/sumo_environment')
from sumo_env import SumoTrafficEnv


def train():
    # -----------------------------------------------------------
    # 1. Directory Setup
    # -----------------------------------------------------------
    log_dir = './logs/'
    os.makedirs(log_dir, exist_ok=True)
    os.makedirs('./logs/ddpg_tensorboard/', exist_ok=True)

    print("=" * 55)
    print("   DDPG Baseline Training on SUMO Urban Traffic Env   ")
    print("=" * 55)

    # -----------------------------------------------------------
    # 2. Initialize the Unshielded SUMO Environment
    # -----------------------------------------------------------
    # Uses sumo_env.py (19D observation vector, no Bio-Shield)
    # to maintain a fair baseline comparison against PPO and SAC.
    env = SumoTrafficEnv(gui=False)
    print(f"[INFO] Observation Space: {env.observation_space.shape}D")
    print(f"[INFO] Action Space:      {env.action_space.shape}D")

    # -----------------------------------------------------------
    # 3. Exploration Noise (Ornstein-Uhlenbeck / Normal Noise)
    #
    # DDPG is a DETERMINISTIC algorithm - it does NOT explore
    # by itself like SAC (entropy) or PPO (stochastic policy).
    # We must explicitly add external Gaussian exploration noise
    # to the actions during training.
    #
    # NormalActionNoise(mean=0, sigma=0.1):
    #   - mean=0:     No directional bias in noise
    #   - sigma=0.1:  Modest exploration; avoids excessive jitter
    # -----------------------------------------------------------
    n_actions = env.action_space.shape[-1]
    action_noise = NormalActionNoise(
        mean=np.zeros(n_actions),
        sigma=0.1 * np.ones(n_actions)
    )

    # -----------------------------------------------------------
    # 4. Checkpoint Callback
    # Saves model weights every 50,000 steps to ./logs/
    # File names: ddpg_ckpt_50000_steps.zip, ddpg_ckpt_100000_steps.zip ...
    # -----------------------------------------------------------
    checkpoint_callback = CheckpointCallback(
        save_freq=50000,
        save_path=log_dir,
        name_prefix='ddpg_ckpt'
    )

    # -----------------------------------------------------------
    # 5. DDPG Model Configuration
    #
    # Key Hyperparameters:
    #   learning_rate=1e-3   : Actor & Critic weight update step size
    #   buffer_size=100000   : Replay Buffer capacity (100K transitions)
    #   learning_starts=5000 : Wait for 5K random steps before training
    #   batch_size=128       : Sample 128 transitions per gradient update
    #   tau=0.005            : Polyak soft update for target networks
    #                          theta_target = tau*theta + (1-tau)*theta_target
    #   gamma=0.99           : Discount factor (future reward importance)
    #   action_noise=...     : Gaussian exploration noise sigma=0.1
    # -----------------------------------------------------------
    model = DDPG(
        policy="MlpPolicy",
        env=env,
        learning_rate=1e-3,
        buffer_size=100000,
        learning_starts=5000,
        batch_size=128,
        tau=0.005,
        gamma=0.99,
        action_noise=action_noise,
        tensorboard_log='./logs/ddpg_tensorboard/',
        verbose=1
    )

    print("\n[INFO] DDPG Model Architecture:")
    print(f"       Actor  Network -> MLP Policy (19D -> Action)")
    print(f"       Critic Network -> Q(s,a) (19D + Action -> Reward Score)")
    print(f"       Replay Buffer  -> {model.buffer_size} transitions")
    print(f"       Exploration Noise sigma -> {0.1}")

    # -----------------------------------------------------------
    # 6. Training Execution
    # Trains for 500,000 timesteps (consistent with PPO & SAC)
    # -----------------------------------------------------------
    print("\n[INFO] Starting DDPG training on SUMO Urban Traffic...")
    model.learn(
        total_timesteps=500000,
        callback=checkpoint_callback,
        log_interval=10
    )

    # -----------------------------------------------------------
    # 7. Save Final Trained Model
    # -----------------------------------------------------------
    final_path = os.path.join(log_dir, 'ddpg_agent_final')
    model.save(final_path)
    print(f"\n[INFO] Training complete!")
    print(f"[INFO] Final DDPG model saved to: {final_path}.zip")

    env.close()


if __name__ == "__main__":
    train()
