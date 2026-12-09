# TurtleBot + 2D LiDAR Lab Quick-Start Guide

## What Was Fixed & Prepared
1. **LiDAR `0.0` / `inf` / `nan` Bug Fixed** (`bio_safety_core.py`, `bg_gatekeeper_node.py`):
   Real TurtleBot LiDARs (LDS-01/02) emit `0.0` for missed rays; invalid beams are now filtered cleanly so the robot no longer locks in permanent emergency stop.
2. **Pure-PyTorch Standalone Weights Exported** (`bio_gatekeeper/weights/*.pt`):
   `td3_actor.pt`, `ddpg_actor.pt`, `ppo_actor.pt`, `sac_actor.pt` work without `stable-baselines3` or NumPy 2.x pickle issues.
3. **One-Command Lab Runner + 10 Hz CSV Logger** (`bg_gatekeeper_pkg/turtlebot_bio_runner.py`):
   Reads `/scan` + `/odom`, computes Hippocampal RBF activations + model inference, applies Bio-TTC Safety Shield (`--shield on|off`), publishes `/cmd_vel`, and logs a timestamped CSV inside `bio_gatekeeper/hardware_logs/`.

---

## Step-by-Step Tomorrow in the Lab

### 0. Verify ROS 2 Topics First (After Bringing Up TurtleBot)
```bash
ros2 topic list        # Confirm /scan, /odom, /cmd_vel exist
ros2 topic hz /scan    # Confirm LiDAR is streaming
```

### 1. Dry Run First (Robot Does NOT Move Wheels)
Test that LiDAR `/scan` and model inference run cleanly:
```bash
python3 bio_gatekeeper/bg_gatekeeper_pkg/turtlebot_bio_runner.py --model td3 --shield on --dry-run
```

### 2. Primary Demo: TD3 + Bio-TTC Safety Shield ON
```bash
python3 bio_gatekeeper/bg_gatekeeper_pkg/turtlebot_bio_runner.py --model td3 --shield on --max-speed 0.18 --stop-dist 0.45
```
*Drop a box / step ~1.5 m ahead while cruising $\rightarrow$ robot decelerates and halts cleanly before `0.45 m`.*

### 3. Shield OFF Comparison (Use Slow Crawl Speed + Clear Space!)
```bash
python3 bio_gatekeeper/bg_gatekeeper_pkg/turtlebot_bio_runner.py --model td3 --shield off --max-speed 0.10
```
*Shows what happens without Bio-TTC override (keep hand ready on `Ctrl+C`!).*

### 4. Baseline Algorithm Comparison on TurtleBot (All Protected by Shield)
```bash
python3 bio_gatekeeper/bg_gatekeeper_pkg/turtlebot_bio_runner.py --model ppo  --shield on --max-speed 0.18
python3 bio_gatekeeper/bg_gatekeeper_pkg/turtlebot_bio_runner.py --model sac  --shield on --max-speed 0.18
python3 bio_gatekeeper/bg_gatekeeper_pkg/turtlebot_bio_runner.py --model ddpg --shield on --max-speed 0.18
```

### 5. Plot Logged CSV After Any Run
```bash
python3 bio_gatekeeper/plot_hardware_log.py bio_gatekeeper/hardware_logs/<your_run_file>.csv
```

