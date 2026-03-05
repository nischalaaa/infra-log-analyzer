"""
Infra Log Analyzer — Main Pipeline
====================================
End-to-end pipeline for generating synthetic server logs, detecting
anomalies via statistical thresholding, and producing visual reports.

Usage:
    python main.py
"""

import os
import sys

sys.path.insert(0, os.path.dirname(__file__))

from src.generate_data import generate_logs
from src.analyze import detect_anomalies, print_summary
from src.visualize import (
    plot_error_frequency,
    plot_cpu_anomalies,
    plot_memory_anomalies,
)

OUTPUT_DIR = os.path.join(os.path.dirname(__file__), "outputs")


def main() -> None:
    print("=" * 60)
    print("  Infra Log Analyzer — Pipeline Execution")
    print("=" * 60)

    # ------------------------------------------------------------------
    # 1. Log Generation
    # ------------------------------------------------------------------
    print("\n[1/4] Generating synthetic server logs …")
    df = generate_logs(n_entries=500, random_state=42)
    print(f"      → {len(df)} entries generated")
    print(f"      → Time range: {df['timestamp'].min()} → {df['timestamp'].max()}")
    print(f"      → Servers: {sorted(df['server_id'].unique().tolist())}")

    # ------------------------------------------------------------------
    # 2. Anomaly Detection
    # ------------------------------------------------------------------
    print("\n[2/4] Running anomaly detection (mean + 2σ) …")
    df, summary = detect_anomalies(df)

    # ------------------------------------------------------------------
    # 3. Summary Report
    # ------------------------------------------------------------------
    print("\n[3/4] Summary report:")
    report = print_summary(summary)

    # Save report to file
    os.makedirs(OUTPUT_DIR, exist_ok=True)
    report_path = os.path.join(OUTPUT_DIR, "summary_report.txt")
    with open(report_path, "w") as f:
        f.write(report)
    print(f"\n      → Report saved to: {report_path}")

    # ------------------------------------------------------------------
    # 4. Visualizations
    # ------------------------------------------------------------------
    print("\n[4/4] Generating visualizations …")
    p1 = plot_error_frequency(df, OUTPUT_DIR)
    print(f"      → Saved: {p1}")

    p2 = plot_cpu_anomalies(df, summary, OUTPUT_DIR)
    print(f"      → Saved: {p2}")

    p3 = plot_memory_anomalies(df, summary, OUTPUT_DIR)
    print(f"      → Saved: {p3}")

    print("\n" + "=" * 60)
    print("  Pipeline complete. All outputs saved to ./outputs/")
    print("=" * 60)


if __name__ == "__main__":
    main()
