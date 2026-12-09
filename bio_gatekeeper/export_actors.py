#!/usr/bin/env python3
"""
Export standalone pure-PyTorch actor weights from Stable-Baselines3 .zip checkpoints.
Avoids NumPy 2.x pickle incompatibilities (numpy._core.numeric) and removes
stable_baselines3 / gymnasium dependencies during TurtleBot ROS 2 deployment.
"""

import io
import json
import os
import zipfile
import numpy as np
import torch


PROJECT_ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
WEIGHTS_DIR = os.path.join(os.path.dirname(__file__), "weights")


def extract_actor(zip_path, prefix_map, out_path, meta):
    with zipfile.ZipFile(zip_path, "r") as zf:
        raw_sd = torch.load(io.BytesIO(zf.read("policy.pth")), map_location="cpu", weights_only=True)

    actor_sd = {}
    for src_prefix, dst_prefix in prefix_map:
        for k, v in raw_sd.items():
            if k.startswith(src_prefix):
                new_key = dst_prefix + k[len(src_prefix):]
                actor_sd[new_key] = v.cpu()

    if not actor_sd:
        raise RuntimeError(f"No matching actor weights found in {zip_path}")

    payload = {"meta": meta, "state_dict": actor_sd}
    torch.save(payload, out_path)

    npz_path = os.path.splitext(out_path)[0] + ".npz"
    npz_dict = {"meta_json": np.array(json.dumps(meta))}
    for k, v in actor_sd.items():
        npz_dict[k] = v.numpy()
    np.savez(npz_path, **npz_dict)
    print(f"Exported {meta['algo']:4s} -> {out_path} & {os.path.basename(npz_path)} ({len(actor_sd)} tensors)")


def main():
    os.makedirs(WEIGHTS_DIR, exist_ok=True)

    specs = [
        (
            os.path.join(PROJECT_ROOT, "td3_model/logs/td3_model_final.zip"),
            [("actor.mu.", "net.")],
            os.path.join(WEIGHTS_DIR, "td3_actor.pt"),
            {"algo": "td3", "obs_dim": 16, "act_dim": 2, "hidden": [400, 300],
             "activation": "relu", "output_activation": "tanh",
             "act_low": [-4.5, -1.0], "act_high": [2.5, 1.0]},
        ),
        (
            os.path.join(PROJECT_ROOT, "ddpg_model/logs/ddpg_agent_final.zip"),
            [("actor.mu.", "net.")],
            os.path.join(WEIGHTS_DIR, "ddpg_actor.pt"),
            {"algo": "ddpg", "obs_dim": 19, "act_dim": 1, "hidden": [400, 300],
             "activation": "relu", "output_activation": "tanh",
             "act_low": [-1.0], "act_high": [1.0]},
        ),
        (
            os.path.join(PROJECT_ROOT, "ppo_model/logs/ppo_agent_final.zip"),
            [("mlp_extractor.policy_net.", "mlp."), ("action_net.", "head.")],
            os.path.join(WEIGHTS_DIR, "ppo_actor.pt"),
            {"algo": "ppo", "obs_dim": 19, "act_dim": 1, "hidden": [64, 64],
             "activation": "tanh", "output_activation": "clip",
             "act_low": [-1.0], "act_high": [1.0]},
        ),
        (
            os.path.join(PROJECT_ROOT, "sac_model/logs/sac_agent_final.zip"),
            [("actor.latent_pi.", "mlp."), ("actor.mu.", "head.")],
            os.path.join(WEIGHTS_DIR, "sac_actor.pt"),
            {"algo": "sac", "obs_dim": 19, "act_dim": 1, "hidden": [256, 256],
             "activation": "relu", "output_activation": "tanh",
             "act_low": [-1.0], "act_high": [1.0]},
        ),
    ]

    for zip_path, prefix_map, out_path, meta in specs:
        extract_actor(zip_path, prefix_map, out_path, meta)


if __name__ == "__main__":
    main()

