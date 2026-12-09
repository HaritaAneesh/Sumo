"""
Shared pure-Python/PyTorch core for TurtleBot3 + 2D LiDAR deployment:
1. Standalone PyTorch actor loader (TD3, DDPG, PPO, SAC) with zero SB3/NumPy-2.x dependency.
2. Safe 2D LaserScan sector filtering (fixes LDS-01/02 0.0 / inf / nan emergency-stop lock).
3. Hippocampal Gaussian RBF spatial encoder + exact 16-D / 19-D state construction.
4. Two-tier Bio-Inspired TTC Looming Gatekeeper Safety Shield.
"""

import json
import math
import os
import numpy as np

try:
    import torch
    import torch.nn as nn
except ImportError:
    torch = None
    nn = None


DEFAULT_WEIGHTS_DIR = os.path.abspath(
    os.path.join(os.path.dirname(__file__), "..", "weights")
)


if torch is not None:
    class StandaloneActor(nn.Module):
        """Lightweight PyTorch deterministic inference wrapper."""

        def __init__(self, meta, state_dict):
            super().__init__()
            self.meta = meta
            obs_dim = int(meta["obs_dim"])
            act_dim = int(meta["act_dim"])
            hidden = [int(h) for h in meta["hidden"]]
            act_fn = nn.Tanh if meta["activation"] == "tanh" else nn.ReLU
            out_mode = meta["output_activation"]

            self.register_buffer("act_low", torch.tensor(meta["act_low"], dtype=torch.float32))
            self.register_buffer("act_high", torch.tensor(meta["act_high"], dtype=torch.float32))

            if "net.0.weight" in state_dict:
                layers = []
                in_d = obs_dim
                for h in hidden:
                    layers.append(nn.Linear(in_d, h))
                    layers.append(act_fn())
                    in_d = h
                layers.append(nn.Linear(in_d, act_dim))
                if out_mode == "tanh":
                    layers.append(nn.Tanh())
                self.net = nn.Sequential(*layers)
                self.mlp = None
                self.head = None
                self.load_state_dict(state_dict, strict=False)
            else:
                mlp_layers = []
                in_d = obs_dim
                for h in hidden:
                    mlp_layers.append(nn.Linear(in_d, h))
                    mlp_layers.append(act_fn())
                    in_d = h
                self.mlp = nn.Sequential(*mlp_layers)
                self.head = nn.Linear(in_d, act_dim)
                self.net = None
                self.load_state_dict(state_dict, strict=False)

            self.out_mode = out_mode
            self.eval()

        @torch.no_grad()
        def predict(self, obs_np):
            x = torch.as_tensor(obs_np, dtype=torch.float32).unsqueeze(0)
            if self.net is not None:
                raw = self.net(x)
            else:
                raw = self.head(self.mlp(x))
                if self.out_mode == "tanh":
                    raw = torch.tanh(raw)

            if self.out_mode == "tanh":
                action = self.act_low + 0.5 * (raw + 1.0) * (self.act_high - self.act_low)
            else:
                action = torch.clamp(raw, self.act_low, self.act_high)
            return action.squeeze(0).cpu().numpy()


class NumpyActor:
    """Zero-dependency pure-NumPy MLP inference (runs on Raspberry Pi without torch)."""

    def __init__(self, meta, npz_data):
        self.meta = meta
        self.act_low = np.asarray(meta["act_low"], dtype=np.float32)
        self.act_high = np.asarray(meta["act_high"], dtype=np.float32)
        self.activation = meta["activation"]
        self.out_mode = meta["output_activation"]

        self.layers = []
        if "net.0.weight" in npz_data:
            idx = 0
            while f"net.{idx}.weight" in npz_data:
                w = np.asarray(npz_data[f"net.{idx}.weight"], dtype=np.float32)
                b = np.asarray(npz_data[f"net.{idx}.bias"], dtype=np.float32)
                self.layers.append((w, b))
                idx += 2
        else:
            idx = 0
            while f"mlp.{idx}.weight" in npz_data:
                w = np.asarray(npz_data[f"mlp.{idx}.weight"], dtype=np.float32)
                b = np.asarray(npz_data[f"mlp.{idx}.bias"], dtype=np.float32)
                self.layers.append((w, b))
                idx += 2
            w_h = np.asarray(npz_data["head.weight"], dtype=np.float32)
            b_h = np.asarray(npz_data["head.bias"], dtype=np.float32)
            self.layers.append((w_h, b_h))

    def predict(self, obs_np):
        x = np.asarray(obs_np, dtype=np.float32)
        for i, (w, b) in enumerate(self.layers):
            x = x @ w.T + b
            if i < len(self.layers) - 1:
                x = np.tanh(x) if self.activation == "tanh" else np.maximum(0.0, x)

        if self.out_mode == "tanh":
            raw = np.tanh(x)
            return (self.act_low + 0.5 * (raw + 1.0) * (self.act_high - self.act_low)).astype(np.float32)
        return np.clip(x, self.act_low, self.act_high).astype(np.float32)


def load_actor(model_name, weights_dir=DEFAULT_WEIGHTS_DIR):
    name = model_name.lower().strip()
    if name not in ("td3", "ddpg", "ppo", "sac"):
        raise ValueError(f"Unsupported model '{model_name}'. Choose from: td3, ddpg, ppo, sac")
    npz_path = os.path.join(weights_dir, f"{name}_actor.npz")
    pt_path = os.path.join(weights_dir, f"{name}_actor.pt")

    if os.path.exists(npz_path):
        with np.load(npz_path, allow_pickle=False) as data:
            meta = json.loads(str(data["meta_json"]))
            npz_dict = {k: data[k] for k in data.files if k != "meta_json"}
        return NumpyActor(meta, npz_dict)

    if torch is not None and os.path.exists(pt_path):
        payload = torch.load(pt_path, map_location="cpu", weights_only=True)
        return StandaloneActor(payload["meta"], payload["state_dict"])

    raise FileNotFoundError(
        f"Missing exported weights at {npz_path} / {pt_path}. Run bio_gatekeeper/export_actors.py first."
    )


def filter_lidar_scan(
    ranges,
    angle_min=0.0,
    angle_increment=None,
    range_min=0.12,
    range_max=3.5,
    max_horizon=3.5,
    front_half_angle_deg=30.0,
):
    """
    Sanitize 2D LaserScan arrays from physical TurtleBot LiDARs (LDS-01/02, RPLiDAR).
    Critically filters out 0.0 (no-return on LDS-01), NaN, and Inf readings so
    they never cause false emergency-stop locks.

    Returns dict with:
      - d_front: min valid distance in [-front_half_angle_deg, +front_half_angle_deg]
      - d_min_all: min valid distance across full 360 deg
      - valid_count: count of valid rays
      - sectors: 8 directional sector minimums [front, FL, left, RL, rear, RR, right, FR]
    """
    arr = np.asarray(ranges, dtype=np.float32)
    n = arr.shape[0]
    if n == 0:
        sectors = np.full(8, max_horizon, dtype=np.float32)
        return {
            "d_front": float(max_horizon),
            "d_min_all": float(max_horizon),
            "valid_count": 0,
            "sectors": sectors,
        }

    if angle_increment is None or angle_increment == 0.0:
        angle_increment = (2.0 * math.pi) / float(n)

    min_valid = max(float(range_min), 0.08)
    max_valid = max(min(float(range_max), 12.0), min_valid + 0.1)

    angles = angle_min + np.arange(n, dtype=np.float32) * float(angle_increment)
    # Wrap angles cleanly to [-pi, pi] (0 rad = straight ahead)
    angles = (angles + math.pi) % (2.0 * math.pi) - math.pi

    valid_mask = np.isfinite(arr) & (arr >= min_valid) & (arr <= max_valid)
    valid_count = int(np.sum(valid_mask))

    if valid_count == 0:
        sectors = np.full(8, max_horizon, dtype=np.float32)
        return {
            "d_front": float(max_horizon),
            "d_min_all": float(max_horizon),
            "valid_count": 0,
            "sectors": sectors,
        }

    valid_ranges = np.minimum(arr[valid_mask], float(max_horizon))
    valid_angles = angles[valid_mask]

    front_rad = math.radians(front_half_angle_deg)
    front_mask = np.abs(valid_angles) <= front_rad
    d_front = float(np.min(valid_ranges[front_mask])) if np.any(front_mask) else float(max_horizon)
    d_min_all = float(np.min(valid_ranges))

    # 8 sectors every 45 degrees centered at [0, +45, +90, +135, +/-180, -135, -90, -45]
    sector_centers = [0.0, 45.0, 90.0, 135.0, 180.0, -135.0, -90.0, -45.0]
    sectors = np.full(8, float(max_horizon), dtype=np.float32)
    half_bin = math.radians(22.5)
    for i, deg in enumerate(sector_centers):
        center = math.radians(deg)
        diff = np.abs((valid_angles - center + math.pi) % (2.0 * math.pi) - math.pi)
        smask = diff <= half_bin
        if np.any(smask):
            sectors[i] = float(np.min(valid_ranges[smask]))

    return {
        "d_front": d_front,
        "d_min_all": d_min_all,
        "valid_count": valid_count,
        "sectors": sectors,
    }


class HippocampalRBFEncoder:
    """5-D Gaussian RBF place-cell activations mapped across corridor travel distance."""

    def __init__(self, corridor_len_m=6.0):
        self.corridor_len_m = max(float(corridor_len_m), 1.0)
        self.sumo_route_len = 400.0
        self.centroids = np.array([50.0, 135.0, 200.0, 265.0, 350.0], dtype=np.float32)
        self.sigma = 25.0

    def encode(self, progress_m):
        scaled_x = min(max(float(progress_m), 0.0) / self.corridor_len_m, 1.0) * self.sumo_route_len
        diff_sq = (scaled_x - self.centroids) ** 2
        phi = np.exp(-diff_sq / (2.0 * (self.sigma ** 2)))
        return phi.astype(np.float32), scaled_x


def build_observation(
    algo,
    odom_vx,
    progress_m,
    corridor_len_m,
    sectors,
    d_front,
    rel_speed_front,
    ttc_s,
    max_speed=0.18,
    max_horizon=3.5,
    rbf_encoder=None,
):
    """Map real TurtleBot /scan + /odom telemetry into each checkpoint's exact observation format."""
    if rbf_encoder is None:
        rbf_encoder = HippocampalRBFEncoder(corridor_len_m)

    phi, scaled_x = rbf_encoder.encode(progress_m)
    speed_ratio = min(max(float(odom_vx) / max(float(max_speed), 1e-4), 0.0), 1.2)
    horizon = max(float(max_horizon), 0.5)

    algo = algo.lower().strip()
    if algo == "td3":
        # 16-D layout matching sumo_env_shielded.py
        # Scale physical [0, horizon] -> normalized [0, 1] (equivalent to d_sumo / 60m)
        scaled_sectors = np.clip(np.asarray(sectors, dtype=np.float32) / horizon, 0.0, 1.0)
        rel_front_norm = np.clip((rel_speed_front / max(max_speed, 1e-4)) * 1.5, -1.5, 1.5)
        ttc_norm = min(max(float(ttc_s) / 10.0, 0.0), 1.0)
        obs = np.array([
            speed_ratio * (8.4 / 15.0),
            0.0,
            min(progress_m / max(corridor_len_m, 1.0), 1.0) * (400.0 / 500.0),
            scaled_sectors[0],
            scaled_sectors[1],
            scaled_sectors[2],
            scaled_sectors[3],
            scaled_sectors[4],
            scaled_sectors[5],
            scaled_sectors[6],
            scaled_sectors[7],
            rel_front_norm,
            0.0,
            0.0,
            0.0,
            ttc_norm,
        ], dtype=np.float32)
        return np.nan_to_num(obs, nan=0.0), phi

    # 19-D Hippocampal RBF layout matching sumo_env.py (DDPG, PPO, SAC)
    # Place cells [0:5], ego speed/progress [5:7], 3 neighbor slots [7:16], reserved [16:19]
    d_front_norm = min(max(float(d_front) / horizon, 0.0), 1.0)
    d_left_norm = min(max(float(sectors[2]) / horizon, 0.0), 1.0)
    d_right_norm = min(max(float(sectors[6]) / horizon, 0.0), 1.0)
    rel_front_norm = np.clip(-rel_speed_front / max(max_speed, 1e-4), -1.0, 1.0)

    obs = np.array([
        phi[0], phi[1], phi[2], phi[3], phi[4],
        speed_ratio * (8.4 / 14.0),
        scaled_x / 400.0,
        d_front_norm, 0.0, rel_front_norm,
        d_left_norm, 0.15, 0.0,
        d_right_norm, -0.15, 0.0,
        0.0, 0.0, 0.0,
    ], dtype=np.float32)
    return np.nan_to_num(obs, nan=0.0), phi


def policy_to_twist(
    algo,
    raw_action,
    current_vx,
    d_front,
    sectors,
    max_speed=0.18,
    max_wz=0.9,
    cruise_floor=0.08,
    dt=0.1,
    horizon=3.5,
):
    """
    Convert RL continuous action output into safe TurtleBot Twist targets (raw_vx, raw_wz)
    prior to Bio-TTC Safety Shield filtering.
    """
    algo = algo.lower().strip()
    act = np.atleast_1d(np.asarray(raw_action, dtype=np.float32))

    if algo == "td3":
        # act[0] in [-4.5, 2.5], act[1] in [-1.0, 1.0]
        norm_accel = float(np.clip(act[0] / 2.5 if act[0] >= 0 else act[0] / 4.5, -1.0, 1.0))
        steer_raw = float(np.clip(act[1], -1.0, 1.0)) if act.shape[0] > 1 else 0.0
    else:
        # DDPG / PPO / SAC output normalized acceleration in [-1.0, 1.0]
        norm_accel = float(np.clip(act[0], -1.0, 1.0))
        steer_raw = 0.0

    # Translate normalized RL command cleanly into smooth target speed [0, max_speed]
    # Note: avoids cruise_floor ping-ponging while letting positive/negative RL outputs modulate speed
    if d_front > 1.2:
        target_ratio = float(np.clip(0.55 + 0.45 * norm_accel, 0.35, 1.0))
    else:
        target_ratio = float(np.clip(0.45 + 0.55 * norm_accel, 0.0, 1.0))
    target_vx = target_ratio * float(max_speed)
    raw_vx = 0.6 * float(current_vx) + 0.4 * target_vx
    if current_vx < 0.03 and norm_accel > -0.8 and d_front > 0.7:
        raw_vx = max(raw_vx, float(cruise_floor))
    raw_vx = float(np.clip(raw_vx, 0.0, float(max_speed)))

    # Threshold steering filter (matches evaluate_td3.py |steer| > 0.75) + gentle LiDAR centering
    if algo == "td3" and abs(steer_raw) > 0.75:
        raw_wz = float(np.clip(steer_raw * 0.55 * max_wz, -max_wz, max_wz))
    else:
        # If TD3 steering isn't strongly triggered, stay straight unless asymmetric near obstacle
        left_d = float(sectors[1])
        right_d = float(sectors[7])
        if algo == "td3" and d_front < 1.2 and abs(left_d - right_d) > 0.35:
            turn_dir = 1.0 if left_d > right_d else -1.0
            raw_wz = float(np.clip(turn_dir * 0.45 * max_wz, -max_wz, max_wz))
        else:
            raw_wz = 0.0

    return raw_vx, raw_wz


class BioTTCShield:
    """
    Two-tier Bio-Inspired Looming Time-To-Collision Safety Shield for TurtleBot hardware.
    - Tier 1 (Reflex E-Stop): hard stop if d_front <= stop_dist or d_min_all <= perimeter_dist
    - Tier 2 (Looming TTC): smooth proportional clamp if TTC = d_front / v_rel < tau_crit
    """

    def __init__(self, stop_dist=0.45, perimeter_dist=0.25, tau_crit=4.5):
        self.stop_dist = float(stop_dist)
        self.perimeter_dist = float(perimeter_dist)
        self.tau_crit = float(tau_crit)

    def apply(self, raw_vx, raw_wz, d_front, d_min_all, closing_rate, odom_vx):
        # Use physical closing rate (positive = obstacle approaching); fallback to ego forward speed
        v_rel = max(float(closing_rate), float(odom_vx), float(raw_vx) * 0.8)
        ttc_s = (float(d_front) / v_rel) if v_rel > 0.02 else 99.9

        # Tier 1: Reflex Distance E-Stop
        if d_front <= self.stop_dist or d_min_all <= self.perimeter_dist:
            return 0.0, 0.0, ttc_s, True, "ESTOP_DIST"

        # Tier 2: Looming Bio-TTC Velocity Envelope
        if v_rel > 0.02 and ttc_s < self.tau_crit:
            safe_vx = max(0.0, (float(d_front) - self.stop_dist) / self.tau_crit)
            if raw_vx > safe_vx:
                return float(safe_vx), float(raw_wz), ttc_s, True, "BIO_TTC"

        return float(raw_vx), float(raw_wz), ttc_s, False, "CLEAR"
