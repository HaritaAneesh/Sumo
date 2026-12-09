# Bio-Inspired Deep Reinforcement Learning for Autonomous Urban Navigation in SUMO
## *Master Evaluation Preparation Guide for the November 18th Review*

---

## 1. Executive Summary & Review Scope

* **Core Innovation**: Bio-inspired autonomous driving framework coupling a **19-Dimensional Hippocampal State Vector** (spatial RBF place cells + ego kinematics + neighbor relative telemetry under Gaussian sensor noise $\mathcal{N}(0, 0.02^2)$) with a **Basal Ganglia Decision Engine** (continuous actor-critic reinforcement learning).
* **Evaluation Scope**: Strict focus on **PPO (Phase 1)**, **SAC (Phase 2)**, and **DDPG (Phase 3)**. *(TD3 is positioned strictly as Phase II Future Scope to address DDPG's single-critic Q-overestimation).*
* **Simulation Frequency**: $10\text{ Hz}$ ($0.1\text{ s}$ per step) across an 8-junction urban arterial network in Eclipse SUMO.

### Ground Truth Benchmark Results (PPO vs. SAC vs. DDPG)
| Metric | PPO (On-Policy) | SAC (Max-Entropy) | DDPG (Deterministic) | Target / Ideal |
| :--- | :---: | :---: | :---: | :---: |
| **Mean Velocity** | $6.20\text{ m/s}$ | $5.10\text{ m/s}$ | **$8.40\text{ m/s}$** ($30.2\text{ km/h}$) | $11.2\text{ m/s}$ |
| **Collision Rate** | $90.0\%$ | $100.0\%$ | **$20.0\%$** | $0.0\%$ |
| **Mean Episode Return** | $-525.85$ | $-503.00$ | **$-182.40$** | $> 0$ |
| **Penalty Reduction** | *Baseline* | $+4.3\%$ | **$+65.3\%$** | — |
| **Primary Failure / Anomaly** | Velocity Paralysis ($<2\text{ m/s}$) | Throttle Dithering | Late Q-Overestimation (at 450k) | — |

---

## 2. Two-Day Preparation Schedule (Nov 16 & Nov 17)

```
DAY 1 (Nov 16) ────────► CODE MASTERY & LIVE DEMO REHEARSAL
DAY 2 (Nov 17) ────────► SLIDE REHEARSAL, NUMBERS & DEFENSE DRILL
NOV 18 MORNING ────────► 15-MIN WARM-UP & CONFIDENT PRESENTATION
```

### Day 1: Monday, Nov 16 — Code & Live Demo Rehearsal
* **Morning (9:30 AM – 1:00 PM)**: Master `sumo_environment/sumo_env.py` (lines 183–295: `step`, `_get_obs`, and `_compute_reward`).
* **Afternoon (2:00 PM – 5:00 PM)**: Compare algorithm implementations (`train_ppo.py`, `train_sac.py`, `train_ddpg.py`).
* **Evening (6:00 PM – 9:00 PM)**: Practice running live evaluation in the terminal:
  ```bash
  python3 ddpg_model/demo_presentation.py
  python3 ddpg_model/evaluate_ddpg.py --gui
  ```

### Day 2: Tuesday, Nov 17 — Slides & Examiner Defense Drill
* **Morning (9:30 AM – 1:00 PM)**: Slide-by-slide rehearsal with `Final_Review_PPT.pptx` (1 minute per slide).
* **Afternoon (2:00 PM – 5:00 PM)**: Memorize the 3 core numbers ($8.40\text{ m/s}$, $20\%$ collisions, $-182.40$ return) and 3 anomalies.
* **Evening (6:00 PM – 8:30 PM)**: Full mock presentation with smooth `Alt+Tab` transition to the live SUMO GUI demo.

### Nov 18 Morning — 10-Minute Pre-Evaluation Checklist
1. Open terminal: `cd /home/pavilion/Desktop/Bio_Inspired_RL_Project`.
2. Test launch: `python3 ddpg_model/evaluate_ddpg.py --gui` (close after verifying).
3. Open `Final_Review_PPT.pptx` in presentation mode; keep the terminal minimized behind it.

---

## 3. The Genesis: Road Network & SUMO World Construction

Before writing RL code, the microscopic city was compiled from raw XML files in `sumo_environment/network/`:
1. **`urban.nod.xml`**: Defines $(x, y)$ coordinate nodes for intersections, roundabout circle anchors (`r1`, `r2`, `r3`, `r4`), and corridors.
2. **`urban.edg.xml`**: Defines roads connecting nodes (2 lanes each, $14.0\text{ m/s}$ speed limit).
3. **`urban.con.xml`**: Dictates turning movements and lane connectivity.
4. **`urban.tll.xml`**: Defines traffic light signal logic and yellow clearance durations ($5\text{ s}$).
5. **Compilation (`urban.net.xml`)**: Compiled via SUMO’s `netconvert`:
   ```bash
   netconvert --node-files=urban.nod.xml --edge-files=urban.edg.xml \
              --connection-files=urban.con.xml --tllogic-files=urban.tll.xml \
              -o urban.net.xml
   ```
6. **`urban.rou.xml`**: Injects 300 background NPC vehicles (Krauss car-following model) to generate genuine urban traffic congestion.
7. **`urban.sumocfg`**: Master configuration specifying `<step-length value="0.1"/>` ($10\text{ Hz}$ physics).

---

## 4. Code Breakdown: Line-by-Line & Concept-by-Concept

### CODE 1: `sumo_environment/sumo_env.py`
* **Role**: Main Gymnasium environment bridging SUMO via TraCI.

#### Key Sections:
1. **TraCI & Path Initialization (Lines 1–17)**:
   * Dynamically adds `$SUMO_HOME/tools` to `sys.path`.
   * Resolves absolute path to `network/urban.sumocfg`.
   * Sets `EGO_ID = "ego_0"`.
2. **Traffic Light Green Wave Logic (Lines 18–73)**:
   * Sets $70\text{ s}$ cycle across 8 intersections with staggered offsets ($0\text{s}, 18\text{s}, 36\text{s}, 54\text{s}$).
   * Cruising at $\approx 8.4\text{ m/s}$ synchronizes with consecutive green lights.
3. **Space Definitions (Lines 77–90)**:
   * `action_space`: Continuous Box $[-1.0, 1.0]$ (longitudinal throttle/brake command).
   * `observation_space`: Continuous Box $(19,)$ (Hippocampal state).
4. **Action Actuation (`_apply_action`, Lines 206–220)**:
   * `traci.vehicle.setSpeedMode(EGO_ID, 0)`: **Disables SUMO's internal safety nanny**. Gives the RL agent 100% full autonomous authority.
   * Acceleration mapping: $\text{new\_speed} = \min(14.0, \max(0.0, v + \text{act} \times 3.0 \times 0.1))$.
5. **19-D Hippocampal State Vector (`_get_obs`, Lines 221–249)**:
   * `obs[0:5]` (5 Place Cells): Topological sector encoding (0 = `n_in`, 1 = `ring_12`, 2 = `ring_23`, 3 = `ring_34`, 4 = exit). Invariant to raw $(x, y)$ coordinate drift.
   * `obs[5:7]` (2 Ego Kinematics): Speed normalized by $14.0\text{ m/s}$, lane position normalized by $400.0\text{ m}$.
   * `obs[7:16]` (9 Neighbor Telemetry): 3 nearest vehicles $\times$ 3 relative features ($\Delta x/100$, $\Delta y/100$, $v_{\text{neighbor}}/14$).
   * `obs[16:19]` (3 Traffic Light States): Encodings of local traffic signals.
   * `get_noisy_observation()`: Adds zero-mean Gaussian sensor noise $\mathcal{N}(0, 0.02^2)$ to kinematic channels (indices 5–18).
6. **Multi-Objective Reward Engine (`_compute_reward`, Lines 250–295)**:
   * Forward Progress: $r_{\text{progress}} = \text{speed} / \text{max\_speed}$.
   * Velocity Tracking: $r_{\text{velocity}} = -|\text{speed} - 11.2| / \text{max\_speed}$.
   * Bio-Safety Field: Repulsive Gaussian field when distance $< 20\text{ m}$:
     $$r_{\text{safety}} = -\exp\left(-\frac{\text{dist}^2}{2 \times 10^2}\right)$$
   * Traffic Light Awareness: $-2.0$ for entering on red/yellow; $-1.0$ for idling on green.
   * Terminal Collision Penalty: $-50.0$ to $-100.0$.
   * Composite: $R_{\text{total}} = 1.0\,r_{\text{progress}} + 0.5\,r_{\text{velocity}} + 0.5\,r_{\text{safety}} + 1.0\,r_{\text{signal}}$.

---

### CODE 2: `ppo_model/train_ppo.py` & `track_agent_behavior.py`
* **Algorithm**: Proximal Policy Optimization (PPO, Schulman et al., 2017).
* **Setup**: 2,048-step rollout buffer, mini-batch size 64, learning rate $3\times 10^{-4}$, clipped surrogate $\epsilon = 0.2$.
* **The Failure**: **Velocity Paralysis Anomaly**. Because PPO is on-policy and discards rollouts, facing stochastic Gaussian action variance under sensor noise, it learned to crawl at $<2.0\text{ m/s}$ to minimize immediate collision penalties, causing it to miss green waves and stall in traffic ($90\%$ collisions).

---

### CODE 3: `sac_model/train_sac.py`
* **Algorithm**: Soft Actor-Critic (SAC, Haarnoja et al., 2018).
* **Setup**: Off-policy $100,000$-transition replay buffer, mini-batch size 256, twin Q-critics ($Q_1, Q_2$), auto-tuned entropy temperature $\alpha$.
* **The Failure**: **Throttle Dithering Anomaly**. The entropy term $\alpha \mathcal{H}(\pi)$ forced continuous exploratory randomness into continuous actions, causing high-frequency throttle/brake oscillation ($100\%$ collision rate in dense roundabouts).

---

### CODE 4: `ddpg_model/train_ddpg.py` & `plot_ddpg_dynamics.py`
* **Algorithm**: Deep Deterministic Policy Gradient (DDPG, Lillicrap et al., 2015).
* **Setup**: Deterministic actor $\mu_\theta(s) \in [-1.0, 1.0]$, external Gaussian action noise $\sigma = 0.1$, Polyak soft target averaging $\tau = 0.005$, learning rate $1\times 10^{-3}$, $100\text{k}$ replay buffer.
* **The Victory**: Eliminating action sampling eliminated dithering $\rightarrow$ **$8.40\text{ m/s}$ cruise, $20\%$ collisions, $-182.40$ return ($+65.3\%$ penalty reduction over PPO)**.
* **The Anomaly**: Between $450\text{k}$ and $500\text{k}$ steps, single-critic target bootstrapping accumulated overestimation error $\rightarrow$ **critic loss spiked to $70.0$** and return dropped from $+310$ to $+169$. Provides exact motivation for **Twin Delayed DDPG (TD3)** in Phase II.

---

### CODE 5: `ddpg_model/evaluate_ddpg.py`
* **Role**: Primary live demo script.
* **Usage**:
  ```bash
  python3 ddpg_model/evaluate_ddpg.py --gui
  ```
* **Logic**: Loads `ddpg_agent_final.zip`, runs SUMO in GUI mode, predicts actions deterministically (`deterministic=True`), queries true vehicle velocity and collisions directly from TraCI, and plots 773-step evaluation trajectories (`ddpg_evaluation_trajectory.png`).

---

### CODE 6: `ddpg_model/compare_all_models.py` & `plot_comparison_metrics.py`
* **Role**: Evaluates PPO, SAC, and DDPG under identical environmental seeds.
* **Outputs**:
  * Terminal comparison table.
  * Comparative bar charts: `evaluation_results/comparison_bar_chart.png` / `figures/fig_comparison_bars.pdf`.
  * Reward progression curves: `evaluation_results/comparative_rewards_benchmark.png` / `figures/fig_reward_benchmark.pdf`.

---

### CODE 7: `ddpg_model/demo_presentation.py`
* **Role**: Interactive 1-click terminal menu for the evaluation on the 18th:
  * `[1]` Live DDPG Autonomous Driving Demo (SUMO GUI)
  * `[2]` Run Comparative Benchmark Suite (PPO vs SAC vs DDPG)
  * `[3]` Generate All Comparison Graphs & Figures
  * `[4]` Generate DDPG Training Dynamics Dashboard
  * `[5]` Display Empirical Benchmark Results Table
  * `[0]` Exit

---

### CODE 8: `bio_gatekeeper/bg_gatekeeper_pkg/bg_gatekeeper_node.py`
* **Role**: Biological Basal Ganglia Motor Gating Node (ROS 2).
* **Concept**: Models basal ganglia motor inhibition/disinhibition. If obstacle distance $< 0.5\text{ m}$ or action confidence $< 0.5$, it vetoes the motor signal and forces emergency stop; otherwise, disinhibits and allows continuous commands through to `/cmd_vel`. Forms the **Phase II Hardware Deployment bridge**.

---

## 5. Master File Inventory (What Each File in the Repo Does)

| File Path | Category | Role & Purpose |
| :--- | :--- | :--- |
| `sumo_environment/sumo_env.py` | Environment | Core Gymnasium environment; 19-D state, reward, TraCI stepping. |
| `sumo_environment/tl_controller.py` | Environment | $70\text{ s}$ 4-phase traffic light controller with green-wave offsets. |
| `sumo_environment/visualize_hbg.py` | Environment | Visualizer printing active place cells in real time. |
| `sumo_environment/export_model.py` | Environment | TorchScript C++ model compiler (`traced_actor.pt`). |
| `sumo_environment/network/urban.*` | Map | XML road network, routes, traffic light definitions, and configs. |
| `ppo_model/train_ppo.py` | PPO | Trains on-policy PPO baseline for 500k steps. |
| `ppo_model/track_agent_behavior.py` | PPO | Logs velocity profiles; proves the velocity paralysis anomaly. |
| `ppo_model/logs/ppo_agent_final.zip` | PPO | Trained PPO neural network weights ($158\text{ KB}$). |
| `sac_model/train_sac.py` | SAC | Trains off-policy maximum-entropy SAC for 500k steps. |
| `sac_model/logs/sac_agent_final.zip` | SAC | Trained SAC neural network weights ($3.1\text{ MB}$). |
| `ddpg_model/train_ddpg.py` | DDPG | Trains deterministic actor-critic DDPG for 500k steps. |
| `ddpg_model/evaluate_ddpg.py` | DDPG | Live GUI driving evaluation script with TraCI telemetry. |
| `ddpg_model/compare_all_models.py` | DDPG | Tri-model benchmark suite evaluating PPO vs. SAC vs. DDPG. |
| `ddpg_model/plot_comparison_metrics.py` | DDPG | Generates 3-panel publication comparison bar charts. |
| `ddpg_model/plot_ddpg_dynamics.py` | DDPG | Plots 4-panel training dashboard showing Q-overestimation. |
| `ddpg_model/demo_presentation.py` | DDPG | Interactive review demo launcher for the 18th. |
| `ddpg_model/logs/ddpg_agent_final.zip` | DDPG | Trained DDPG neural network weights ($4.15\text{ MB}$). |
| `Final_Review_PPT.pptx` | Presentation | Primary 27-slide presentation deck. |
| `Project_Report.docx` | Report | Comprehensive academic project report. |

---

## 6. Top 10 Examiner Defense Q&A

1. **Q: What is the biological inspiration in this project?**
   * **A**: *The Hippocampus builds an invariant spatial cognitive map using 5 RBF place cells, and the Basal Ganglia performs action selection and reinforcement learning using continuous Actor-Critic networks modulated by multi-objective dopamine reward signals.*
2. **Q: What are the 19 dimensions in your state space?**
   * **A**: *5 Place Cells (topological road sector) + 2 Ego Kinematics (speed and progress) + 9 Neighbor Telemetry (3 nearest cars $\times$ relative $\Delta x, \Delta y, \Delta v$) + 3 Traffic Light state encodings.*
3. **Q: Why use Place Cells instead of raw $(x, y)$ coordinates?**
   * **A**: *Raw coordinates cause neural networks to memorize a fixed grid. Place cells provide topological invariance, allowing the agent to generalize across coordinate translations and different road networks.*
4. **Q: Why is sensor noise $\mathcal{N}(0, 0.02^2)$ added?**
   * **A**: *Real automotive radar and GPS sensors have physical jitter. Adding noise rigorously tests if the policy can navigate safely despite perceptual inaccuracies.*
5. **Q: Why did PPO suffer from 'Velocity Paralysis'?**
   * **A**: *PPO is on-policy and discards rollout buffers. Facing action variance under sensor noise, it learned that crawling at $<2.0\text{ m/s}$ avoids collision penalties, causing it to miss green waves and accumulate $>45\text{s}$ waiting times.*
6. **Q: Why did SAC suffer from 'Throttle Dithering'?**
   * **A**: *SAC maximizes policy entropy $\alpha \mathcal{H}(\pi)$, which forces continuous exploratory noise into motor actions. In traffic, this rapid gas/brake oscillation caused hesitant driving and trailing collisions.*
7. **Q: Why did DDPG outperform both PPO and SAC?**
   * **A**: *DDPG uses a deterministic actor $\mu_\theta(s)$, completely eliminating throttle dithering. Its off-policy replay buffer preserved sparse successful green-wave crossings, achieving $8.40\text{ m/s}$ and an 80% collision-free rate.*
8. **Q: What is the anomaly you discovered in DDPG?**
   * **A**: *Between $450\text{k}$ and $500\text{k}$ steps, single-critic DDPG suffered from positive Q-value overestimation bias: critic loss spiked to $70.0$ and return dipped from $+310$ to $+169$.*
9. **Q: What is your Phase II proposal?**
   * **A**: *Implementing Twin Delayed DDPG (TD3) with clipped double Q-critics and target policy smoothing to eliminate DDPG's overestimation anomaly, paired with the ROS 2 Bio-Gatekeeper for physical TurtleBot deployment.*
10. **Q: How is the simulation stepped?**
    * **A**: *Eclipse SUMO runs via TraCI at $10\text{ Hz}$ ($0.1\text{ s}$ per step). SUMO's internal automatic braking is disabled (`setSpeedMode(0)`) to give the RL agent 100% full autonomous authority.*

