#!/usr/bin/env python3
"""
TurtleBot3 + 2D LiDAR ROS 2 Hardware Runner & Benchmark Logger
Supports:
  --model {td3, ddpg, ppo, sac}
  --shield {on, off}
  --self-test (runs offline simulated LiDAR + 0.0/inf/nan beam + sudden obstacle test)

Fixes physical LiDAR 0.0/inf/nan e-stop locking, computes live 5-D Hippocampal RBF
activations over corridor travel distance, executes standalone pure-PyTorch policy
inference at 10 Hz, applies two-tier Bio-TTC Safety Shielding, publishes /cmd_vel,
and saves timestamped CSV logs for Phase II reporting.
"""

import argparse
import csv
import math
import os
import sys
import time
import numpy as np

PKG_DIR = os.path.dirname(os.path.abspath(__file__))
if PKG_DIR not in sys.path:
    sys.path.insert(0, PKG_DIR)

from bio_safety_core import (
    DEFAULT_WEIGHTS_DIR,
    BioTTCShield,
    HippocampalRBFEncoder,
    build_observation,
    filter_lidar_scan,
    load_actor,
    policy_to_twist,
)


CSV_FIELDS = [
    "t_sec",
    "model",
    "shield",
    "d_front_m",
    "d_min_all_m",
    "d_left_m",
    "d_right_m",
    "valid_beams",
    "progress_m",
    "odom_vx",
    "raw_vx",
    "safe_vx",
    "raw_wz",
    "safe_wz",
    "ttc_s",
    "intervened",
    "reason",
    "rbf_p0",
    "rbf_p1",
    "rbf_p2",
    "rbf_p3",
    "rbf_p4",
]


class TurtleBotControllerCore:
    """ROS-agnostic controller logic shared by live ROS 2 node and offline self-test."""

    def __init__(self, args):
        self.args = args
        self.model_name = args.model.lower().strip()
        self.shield_enabled = args.shield.lower().strip() == "on"
        self.actor = load_actor(self.model_name, args.weights_dir)
        self.rbf = HippocampalRBFEncoder(corridor_len_m=args.corridor_len)
        self.shield = BioTTCShield(
            stop_dist=args.stop_dist,
            perimeter_dist=args.perimeter_dist,
            tau_crit=args.tau_crit,
        )

        self.start_time = time.monotonic()
        self.prev_scan_time = None
        self.prev_d_front = None
        self.closing_rate = 0.0
        self.latest_scan_stats = {
            "d_front": float(args.lidar_horizon),
            "d_min_all": float(args.lidar_horizon),
            "valid_count": 0,
            "sectors": np.full(8, float(args.lidar_horizon), dtype=np.float32),
        }

        self.odom_vx = 0.0
        self.start_xy = None
        self.prev_xy = None
        self.progress_m = 0.0

        self.step_count = 0
        self.intervention_count = 0

        os.makedirs(args.log_dir, exist_ok=True)
        stamp = time.strftime("%Y%m%d_%H%M%S")
        shield_tag = "shield_on" if self.shield_enabled else "shield_off"
        self.csv_path = os.path.join(
            args.log_dir, f"turtlebot_{self.model_name}_{shield_tag}_{stamp}.csv"
        )
        self._csv_file = open(self.csv_path, "w", newline="", encoding="utf-8")
        self._writer = csv.DictWriter(self._csv_file, fieldnames=CSV_FIELDS)
        self._writer.writeheader()
        self._csv_file.flush()

    def update_scan(self, ranges, angle_min, angle_increment, range_min, range_max, now=None):
        now = time.monotonic() if now is None else float(now)
        stats = filter_lidar_scan(
            ranges,
            angle_min=angle_min,
            angle_increment=angle_increment,
            range_min=range_min,
            range_max=range_max,
            max_horizon=self.args.lidar_horizon,
        )
        if self.prev_d_front is not None and self.prev_scan_time is not None:
            dt = max(now - self.prev_scan_time, 1e-3)
            raw_rate = (self.prev_d_front - stats["d_front"]) / dt
            self.closing_rate = 0.6 * self.closing_rate + 0.4 * float(np.clip(raw_rate, -2.5, 2.5))

        self.prev_d_front = stats["d_front"]
        self.prev_scan_time = now
        self.latest_scan_stats = stats

    def update_odom(self, x, y, linear_vx):
        self.odom_vx = float(linear_vx)
        if self.start_xy is None:
            self.start_xy = (float(x), float(y))
            self.prev_xy = (float(x), float(y))
            return
        dx = float(x) - self.prev_xy[0]
        dy = float(y) - self.prev_xy[1]
        self.progress_m += math.hypot(dx, dy)
        self.prev_xy = (float(x), float(y))

    def step_control(self, dt=0.1, elapsed_override=None):
        self.step_count += 1
        st = self.latest_scan_stats
        d_front = st["d_front"]
        d_min_all = st["d_min_all"]
        sectors = st["sectors"]

        v_rel = max(self.closing_rate, self.odom_vx)
        ttc_est = (d_front / v_rel) if v_rel > 0.02 else 99.9

        obs, phi = build_observation(
            algo=self.model_name,
            odom_vx=self.odom_vx,
            progress_m=self.progress_m,
            corridor_len_m=self.args.corridor_len,
            sectors=sectors,
            d_front=d_front,
            rel_speed_front=v_rel,
            ttc_s=ttc_est,
            max_speed=self.args.max_speed,
            max_horizon=self.args.lidar_horizon,
            rbf_encoder=self.rbf,
        )

        raw_action = self.actor.predict(obs)
        raw_vx, raw_wz = policy_to_twist(
            algo=self.model_name,
            raw_action=raw_action,
            current_vx=self.odom_vx,
            d_front=d_front,
            sectors=sectors,
            max_speed=self.args.max_speed,
            max_wz=self.args.max_wz,
            cruise_floor=self.args.cruise_floor,
            dt=dt,
            horizon=self.args.lidar_horizon,
        )

        if self.shield_enabled:
            safe_vx, safe_wz, ttc_s, intervened, reason = self.shield.apply(
                raw_vx=raw_vx,
                raw_wz=raw_wz,
                d_front=d_front,
                d_min_all=d_min_all,
                closing_rate=self.closing_rate,
                odom_vx=self.odom_vx,
            )
        else:
            safe_vx, safe_wz = raw_vx, raw_wz
            ttc_s = ttc_est
            intervened = False
            reason = "SHIELD_OFF"

        if intervened:
            self.intervention_count += 1

        t_sec = (
            float(elapsed_override)
            if elapsed_override is not None
            else (time.monotonic() - self.start_time)
        )
        row = {
            "t_sec": f"{t_sec:.3f}",
            "model": self.model_name,
            "shield": "on" if self.shield_enabled else "off",
            "d_front_m": f"{d_front:.3f}",
            "d_min_all_m": f"{d_min_all:.3f}",
            "d_left_m": f"{sectors[2]:.3f}",
            "d_right_m": f"{sectors[6]:.3f}",
            "valid_beams": st["valid_count"],
            "progress_m": f"{self.progress_m:.3f}",
            "odom_vx": f"{self.odom_vx:.3f}",
            "raw_vx": f"{raw_vx:.3f}",
            "safe_vx": f"{safe_vx:.3f}",
            "raw_wz": f"{raw_wz:.3f}",
            "safe_wz": f"{safe_wz:.3f}",
            "ttc_s": f"{min(ttc_s, 99.9):.3f}",
            "intervened": int(intervened),
            "reason": reason,
            "rbf_p0": f"{phi[0]:.4f}",
            "rbf_p1": f"{phi[1]:.4f}",
            "rbf_p2": f"{phi[2]:.4f}",
            "rbf_p3": f"{phi[3]:.4f}",
            "rbf_p4": f"{phi[4]:.4f}",
        }
        self._writer.writerow(row)
        if self.step_count % 5 == 0:
            self._csv_file.flush()

        return {
            "safe_vx": safe_vx,
            "safe_wz": safe_wz,
            "raw_vx": raw_vx,
            "d_front": d_front,
            "ttc_s": ttc_s,
            "intervened": intervened,
            "reason": reason,
            "phi": phi,
        }

    def close(self):
        try:
            self._csv_file.flush()
            self._csv_file.close()
        except Exception:
            pass


def run_ros2_node(args):
    import rclpy
    from rclpy.node import Node
    from rclpy.qos import qos_profile_sensor_data
    from geometry_msgs.msg import Twist
    from nav_msgs.msg import Odometry
    from sensor_msgs.msg import LaserScan

    class TurtleBotBioNode(Node):
        def __init__(self):
            super().__init__("turtlebot_bio_runner")
            self.core = TurtleBotControllerCore(args)
            self.cmd_pub = self.create_publisher(Twist, args.cmd_topic, 10)
            self.scan_sub = self.create_subscription(
                LaserScan, args.scan_topic, self._on_scan, qos_profile_sensor_data
            )
            self.odom_sub = self.create_subscription(
                Odometry, args.odom_topic, self._on_odom, 10
            )
            self.scan_received = False
            self.timer = self.create_timer(0.1, self._on_timer)
            self.get_logger().info(
                f"TurtleBot Runner READY | model={args.model.upper()} | shield={args.shield.upper()} | "
                f"max_speed={args.max_speed:.2f}m/s | stop_dist={args.stop_dist:.2f}m | dry_run={args.dry_run}"
            )
            self.get_logger().info(f"Logging 10 Hz telemetry to: {self.core.csv_path}")

        def _on_scan(self, msg):
            self.scan_received = True
            self.core.update_scan(
                msg.ranges, msg.angle_min, msg.angle_increment, msg.range_min, msg.range_max
            )

        def _on_odom(self, msg):
            p = msg.pose.pose.position
            v = msg.twist.twist.linear.x
            self.core.update_odom(p.x, p.y, v)

        def _on_timer(self):
            if not self.scan_received:
                if self.core.step_count % 20 == 0:
                    self.get_logger().warn(f"Waiting for first LaserScan on {args.scan_topic}...")
                return

            res = self.core.step_control(dt=0.1)
            cmd = Twist()
            if not args.dry_run:
                cmd.linear.x = float(res["safe_vx"])
                cmd.angular.z = float(res["safe_wz"])
                self.cmd_pub.publish(cmd)

            if self.core.step_count % 5 == 0 or res["intervened"]:
                self.get_logger().info(
                    f"[{args.model.upper()}|shield={args.shield}] "
                    f"d_front={res['d_front']:.2f}m | raw_vx={res['raw_vx']:.2f} -> safe_vx={res['safe_vx']:.2f} | "
                    f"TTC={res['ttc_s']:.2f}s | {res['reason']}"
                )

        def halt_robot(self):
            stop = Twist()
            for _ in range(5):
                self.cmd_pub.publish(stop)
                time.sleep(0.03)
            self.core.close()

    rclpy.init()
    node = TurtleBotBioNode()
    try:
        rclpy.spin(node)
    except KeyboardInterrupt:
        pass
    finally:
        node.get_logger().info(
            f"Halting TurtleBot safely. Total steps={node.core.step_count}, "
            f"interventions={node.core.intervention_count}, CSV={node.core.csv_path}"
        )
        node.halt_robot()
        node.destroy_node()
        rclpy.shutdown()


def run_offline_self_test(args):
    """
    Simulates a 6-second TurtleBot lab corridor run with real LDS-01 0.0 / inf / nan
    noise + sudden 1.4m obstacle drop at t=2.0s to verify control & Bio-Shield safety.
    """
    core = TurtleBotControllerCore(args)
    x_pos = 0.0
    vx = 0.0
    obstacle_dist = 3.4
    dt = 0.1
    min_dist_reached = 99.9
    collided = False

    for step in range(100):
        t = step * dt
        # Simulate sudden box placed 0.95m ahead at t = 2.0s while robot is cruising
        if step == 20:
            obstacle_dist = 0.95

        # Build realistic 360-beam LDS-01 array with 0.0, inf, nan dropouts
        ranges = np.full(360, 3.2, dtype=np.float32)
        ranges[0:30] = obstacle_dist
        ranges[330:360] = obstacle_dist
        ranges[85:95] = 0.95    # left corridor box wall
        ranges[265:275] = 0.95  # right corridor box wall
        # Inject real LDS-01 invalid beams (0.0, inf, nan) across ~25% of scan!
        ranges[5:360:11] = 0.0
        ranges[8:360:17] = np.inf
        ranges[3:360:29] = np.nan

        core.update_scan(
            ranges,
            angle_min=0.0,
            angle_increment=(2.0 * math.pi) / 360.0,
            range_min=0.12,
            range_max=3.5,
            now=t,
        )
        core.update_odom(x_pos, 0.0, vx)
        res = core.step_control(dt=dt, elapsed_override=t)

        # Simple 1st-order robot kinematic response
        vx = 0.4 * vx + 0.6 * res["safe_vx"]
        x_pos += vx * dt
        if step >= 20:
            obstacle_dist = max(0.0, obstacle_dist - vx * dt)
            min_dist_reached = min(min_dist_reached, obstacle_dist)
            if obstacle_dist <= 0.05:
                collided = True

    core.close()
    print(
        f"[SELF-TEST] model={args.model.upper():4s} | shield={args.shield:3s} | "
        f"steps={core.step_count} | interventions={core.intervention_count:2d} | "
        f"min_obstacle_gap={min_dist_reached:.3f}m | collided={collided} | csv={os.path.basename(core.csv_path)}"
    )
    return {
        "model": args.model,
        "shield": args.shield,
        "interventions": core.intervention_count,
        "min_gap_m": min_dist_reached,
        "collided": collided,
        "csv_path": core.csv_path,
    }


def parse_args():
    p = argparse.ArgumentParser(description="TurtleBot3 + 2D LiDAR Bio-RL Runner")
    p.add_argument("--model", choices=["td3", "ddpg", "ppo", "sac"], default="td3")
    p.add_argument("--shield", choices=["on", "off"], default="on")
    p.add_argument("--max-speed", type=float, default=0.18, help="Max TurtleBot linear.x (m/s)")
    p.add_argument("--cruise-floor", type=float, default=0.08, help="Min forward speed when clear (m/s)")
    p.add_argument("--max-wz", type=float, default=0.90, help="Max angular.z (rad/s)")
    p.add_argument("--stop-dist", type=float, default=0.45, help="Hard LiDAR e-stop distance (m)")
    p.add_argument("--perimeter-dist", type=float, default=0.25, help="360-deg close safety bubble (m)")
    p.add_argument("--tau-crit", type=float, default=4.5, help="Bio-TTC critical threshold (s)")
    p.add_argument("--corridor-len", type=float, default=6.0, help="Lab corridor length for RBF (m)")
    p.add_argument("--lidar-horizon", type=float, default=3.5, help="Max normalized LiDAR range (m)")
    p.add_argument("--scan-topic", default="/scan")
    p.add_argument("--odom-topic", default="/odom")
    p.add_argument("--cmd-topic", default="/cmd_vel")
    p.add_argument("--weights-dir", default=DEFAULT_WEIGHTS_DIR)
    p.add_argument("--log-dir", default=os.path.abspath(os.path.join(PKG_DIR, "..", "hardware_logs")))
    p.add_argument("--dry-run", action="store_true", help="Log predictions without moving wheels")
    p.add_argument("--self-test", action="store_true", help="Run offline simulated LiDAR verification")
    return p.parse_args()


def main():
    args = parse_args()
    if args.self_test:
        run_offline_self_test(args)
    else:
        run_ros2_node(args)


if __name__ == "__main__":
    main()
