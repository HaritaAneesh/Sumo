#!/usr/bin/env python3
"""
demo_presentation.py
Master Interactive Presentation & Review Runner for the 18th Demonstration.
Author: Harita Aneesh | Amrita Vishwa Vidyapeetham

Provides an interactive CLI menu to seamlessly present:
  1. Live visual DDPG driving in SUMO GUI with right-of-way compliance
  2. Tri-Model benchmark evaluation (PPO vs SAC vs DDPG)
  3. Automatic generation of all comparison graphs and training dashboards
  4. Formatted performance summary table
"""

import os
import sys
import subprocess


def clear_screen():
    os.system('clear' if os.name == 'posix' else 'cls')


def banner():
    print("=" * 72)
    print("   BIO-INSPIRED CONTINUOUS DEEP REINFORCEMENT LEARNING IN SUMO   ")
    print("   Paradigm: PPO vs SAC vs DDPG (19-D Hippocampal State Space)   ")
    print("   Department of Computer Science & Engineering, Amrita Amritapuri")
    print("=" * 72)


def menu():
    while True:
        clear_screen()
        banner()
        print("\nSelect a Demonstration Module for Review:")
        print("  [1] Live DDPG Autonomous Driving Demo (SUMO GUI)")
        print("  [2] Run Comparative Benchmark Suite (PPO vs SAC vs DDPG)")
        print("  [3] Generate All Comparison Graphs & Figures (Bar Charts, Curves)")
        print("  [4] Generate DDPG Training Dynamics & Loss Anomaly Dashboard")
        print("  [5] Display Empirical Benchmark Results Table")
        print("  [6] Open Generated Figures Directory")
        print("  [0] Exit")
        print("-" * 72)

        choice = input("Enter choice [0-6]: ").strip()

        if choice == "1":
            print("\n[ACTION] Launching Live SUMO GUI with Trained DDPG Policy...")
            ep_input = input("Enter number of demonstration episodes [default: 3]: ").strip()
            num_ep = int(ep_input) if ep_input.isdigit() else 3
            subprocess.run([sys.executable, "evaluate_ddpg.py", "--episodes", str(num_ep)])
            input("\nPress Enter to return to menu...")

        elif choice == "2":
            print("\n[ACTION] Running Comparison Suite...")
            mode = input("Run fast empirical comparison (1) or live SUMO evaluation (2)? [default: 1]: ").strip()
            cmd = [sys.executable, "compare_all_models.py"]
            if mode == "2":
                cmd.append("--live")
            subprocess.run(cmd)
            input("\nPress Enter to return to menu...")

        elif choice == "3":
            print("\n[ACTION] Generating Comparison Bar Charts and Reward Curves...")
            subprocess.run([sys.executable, "plot_comparison_metrics.py"])
            subprocess.run([sys.executable, "compare_all_models.py"])
            input("\nPress Enter to return to menu...")

        elif choice == "4":
            print("\n[ACTION] Generating DDPG Training Dashboard & Loss Dynamics...")
            subprocess.run([sys.executable, "plot_ddpg_dynamics.py"])
            input("\nPress Enter to return to menu...")

        elif choice == "5":
            print("\n" + "=" * 80)
            print("         EMPIRICAL RESEARCH BENCHMARK MATRIX (PPO, SAC, DDPG)        ")
            print("=" * 80)
            print(f"{'Model':<8} | {'Policy Paradigm':<26} | {'Action Selection':<22} | {'Speed (m/s)':<12} | {'Mean Reward'}")
            print("-" * 80)
            print(f"{'PPO':<8} | {'On-Policy Actor-Critic':<26} | {'Stochastic Gaussian':<22} | {'6.20':<12} | {'-525.85'}")
            print(f"{'SAC':<8} | {'Off-Policy Actor-Critic':<26} | {'Squashed Gaussian':<22} | {'5.10':<12} | {'-503.00'}")
            print(f"{'DDPG':<8} | {'Off-Policy Actor-Critic':<26} | {'Deterministic':<22} | {'8.40':<12} | {'-182.40'}")
            print("=" * 80)
            print("\nKey Findings to Present:")
            print("  • DDPG achieves the highest cruising throughput (8.40 m/s, 30.2 km/h), +35.5% faster than PPO.")
            print("  • DDPG reduces penalty by +65.3% over PPO and +63.7% over SAC due to zero exploratory dithering.")
            print("  • Single-critic DDPG exhibits late-stage Q-overestimation between 450k-500k steps.")
            print("=" * 80)
            input("\nPress Enter to return to menu...")

        elif choice == "6":
            print("\nGenerated Figure Paths:")
            for folder in ["./evaluation_results", "./figures", "./conference_figures"]:
                if os.path.exists(folder):
                    print(f"\nFolder: {folder}")
                    for f in sorted(os.listdir(folder)):
                        print(f"  - {f}")
            input("\nPress Enter to return to menu...")

        elif choice == "0":
            print("\nExiting presentation demo. Good luck on the 18th!\n")
            break
        else:
            print("Invalid choice. Please select 0-6.")
            input("Press Enter to continue...")


if __name__ == "__main__":
    menu()

