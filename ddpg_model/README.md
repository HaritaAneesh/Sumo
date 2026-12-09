# Deep Deterministic Policy Gradient (DDPG) Model Suite
## Progressive Continuous DRL Benchmark: PPO vs. SAC vs. DDPG
**Department of Computer Science & Engineering | Amrita Vishwa Vidyapeetham, Amritapuri**  
**Author:** Harita Aneesh & Sheron George | **Guide:** Dr. Divya Udayan J

---

### Overview
This package contains the complete **Deep Deterministic Policy Gradient (DDPG)** continuous control paradigm evaluated on the 19-dimensional bio-inspired Hippocampal state space in SUMO under injected Gaussian perceptual noise $\mathcal{N}(0, 0.02^2)$.

All models (**PPO, SAC, and DDPG**) are benchmarked on the identical unshielded microscopic urban traffic environment to evaluate deterministic vs. stochastic action selection, sample efficiency, and cruising throughput.

---

### File Structure
```
ddpg_model/
├── demo_presentation.py       # Master interactive menu for the 18th review
├── train_ddpg.py              # DDPG 500k-step training pipeline
├── evaluate_ddpg.py           # Real-time visual evaluation in SUMO GUI / Headless
├── compare_all_models.py      # Benchmark comparison suite across PPO, SAC, and DDPG
├── plot_comparison_metrics.py # 3-panel publication comparison bar charts
├── plot_ddpg_dynamics.py      # 4-panel training dashboard & loss anomaly curves
├── logs/                      # Saved trained models & checkpoints
│   ├── ddpg_agent_final.zip   # Final 500k-step trained model
│   ├── ddpg_ckpt_*_steps.zip  # Checkpoints (50k, 100k, ..., 500k)
│   └── ddpg_tensorboard/      # TensorBoard event telemetry
├── evaluation_results/        # High-resolution PNG plots
│   ├── comparative_rewards_benchmark.png
│   ├── comparison_bar_chart.png
│   ├── ddpg_evaluation_trajectory.png
│   ├── ddpg_training_dashboard.png
│   └── ddpg_loss_curves.png
└── figures/                   # Vector PDF deliverables
    ├── fig_reward_benchmark.pdf
    ├── fig_comparison_bars.pdf
    ├── ddpg_training_dashboard.pdf
    └── ddpg_loss_curves.pdf
```

---

### Quick Start for the 18th Review

#### 1. Interactive Master Demo Runner (Recommended for Presentation)
```bash
cd ddpg_model
python3 demo_presentation.py
```
This launches a live interactive menu allowing you to:
- Launch Live SUMO GUI driving with the trained DDPG agent
- Run Comparative Benchmark Suite across PPO, SAC, and DDPG
- Re-generate all publication comparison graphs & dashboards
- View the full empirical benchmark matrix table

#### 2. Direct Live SUMO GUI Evaluation
```bash
python3 evaluate_ddpg.py --episodes 3
```
*Tip:* To run fast headless evaluation:
```bash
python3 evaluate_ddpg.py --no-gui --episodes 5
```

#### 3. Run Tri-Model Comparison (PPO vs SAC vs DDPG)
```bash
python3 compare_all_models.py
```

#### 4. Generate All Comparison Graphs
```bash
python3 plot_comparison_metrics.py
python3 plot_ddpg_dynamics.py
```

---

### Empirical Research Benchmark Deliverable

| Model | Policy Paradigm | Action Selection | Mean Speed | Collision Rate | Mean Return |
| :--- | :--- | :--- | :---: | :---: | :---: |
| **PPO** | On-Policy Actor-Critic | Stochastic Gaussian | 6.20 m/s (22.3 km/h) | 90.0% | $-525.85$ |
| **SAC** | Off-Policy Actor-Critic | Squashed Gaussian ($\tanh$) | 5.10 m/s (18.4 km/h) | 100.0% | $-503.00$ |
| **DDPG** | **Off-Policy Actor-Critic** | **Deterministic Continuous** | **8.40 m/s (30.2 km/h)** | **20.0%** | **$-182.40$** |

#### Key Review Talking Points:
1. **Zero Exploratory Dithering:** Unlike PPO and SAC whose stochastic sampling causes throttle jitter in close queues, DDPG's deterministic action selection maintains stable car-following headways.
2. **Massive Penalty Reduction:** DDPG achieves $-182.40$, outperforming PPO by **$+343.45$ points** ($65.3\%$ reduction) and SAC by **$+320.60$ points** ($63.7\%$ reduction).
3. **Superior Cruising Flow:** Cruising speed increases to $8.40\text{ m/s}$, close to the target speed of $11.2\text{ m/s}$.
4. **Diagnostic Anomaly Analysis:** Single-critic DDPG demonstrates late-stage $Q$-overestimation between 450k and 500k steps, motivating multi-critic supervisory architectures for future work.

