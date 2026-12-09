import os
import sys
import time

# Auto-resolve paths relative to project root
SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
PROJECT_ROOT = os.path.dirname(SCRIPT_DIR)
sys.path.insert(0, os.path.join(PROJECT_ROOT, 'sumo_environment'))
from sumo_env import SumoTrafficEnv
from stable_baselines3 import SAC

# Initialize environment with GUI enabled to watch the agent
env = SumoTrafficEnv(gui=True)

# Look for final model or checkpoint
candidates = [
    os.path.join(PROJECT_ROOT, 'sac_model', 'logs', 'sac_agent_final.zip'),
    os.path.join(SCRIPT_DIR, 'logs', 'sac_ckpt_150000_steps.zip'),
    os.path.join(PROJECT_ROOT, 'sac_model', 'logs', 'sac_ckpt_150000_steps.zip')
]
model_path = next((p for p in candidates if os.path.exists(p)), candidates[0])

print(f"Loading SAC model from {model_path}...")
model = SAC.load(model_path, env=env)

print("Starting SAC evaluation visualization...")
obs, info = env.reset()
done = False
episode_reward = 0
step_count = 0

while not done:
    # Predict action using the trained SAC model (deterministic=True for evaluation)
    action, _states = model.predict(obs, deterministic=True)
    obs, reward, terminated, truncated, info = env.step(action)
    done = terminated or truncated
    
    episode_reward += reward
    step_count += 1
    
    # Print real-time info to terminal just like the PPO script
    print(f"Step {step_count}: Reward = {reward:.2f} | Info: {info}")

print(f"Episode finished! Total Reward: {episode_reward:.2f} in {step_count} steps.")
env.close()
