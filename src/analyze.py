"""
Anomaly Detection Engine.

Uses statistical thresholding (mean + 2σ) on CPU and memory utilization
to flag anomalous log entries and produce a structured summary report.
"""

import pandas as pd
import numpy as np


def detect_anomalies(df: pd.DataFrame) -> tuple[pd.DataFrame, dict]:
    """
    Flag entries where cpu_usage or memory_usage exceeds mean + 2σ.

    Parameters
    ----------
    df : pd.DataFrame
        Server log data with cpu_usage and memory_usage columns.

    Returns
    -------
    df : pd.DataFrame
        Original dataframe with added boolean columns:
        cpu_anomaly, memory_anomaly, is_anomaly.
    summary : dict
        Summary statistics about detected anomalies.
    """
    df = df.copy()

    # --- Thresholds ---
    cpu_mean, cpu_std = df["cpu_usage"].mean(), df["cpu_usage"].std()
    mem_mean, mem_std = df["memory_usage"].mean(), df["memory_usage"].std()

    cpu_threshold = cpu_mean + 2 * cpu_std
    mem_threshold = mem_mean + 2 * mem_std

    df["cpu_anomaly"] = df["cpu_usage"] > cpu_threshold
    df["memory_anomaly"] = df["memory_usage"] > mem_threshold
    df["is_anomaly"] = df["cpu_anomaly"] | df["memory_anomaly"]

    # --- Anomaly windows (consecutive anomaly groups) ---
    anomaly_df = df[df["is_anomaly"]].copy()

    # --- Summary ---
    summary = {
        "total_entries": len(df),
        "total_anomalies": int(df["is_anomaly"].sum()),
        "cpu_anomalies": int(df["cpu_anomaly"].sum()),
        "memory_anomalies": int(df["memory_anomaly"].sum()),
        "cpu_threshold": round(cpu_threshold, 2),
        "memory_threshold": round(mem_threshold, 2),
        "cpu_mean": round(cpu_mean, 2),
        "cpu_std": round(cpu_std, 2),
        "memory_mean": round(mem_mean, 2),
        "memory_std": round(mem_std, 2),
        "anomaly_rate": round(df["is_anomaly"].sum() / len(df) * 100, 2),
        "affected_servers": sorted(anomaly_df["server_id"].unique().tolist()) if len(anomaly_df) > 0 else [],
        "error_distribution_in_anomalies": (
            anomaly_df["error_code"].value_counts().to_dict() if len(anomaly_df) > 0 else {}
        ),
    }

    return df, summary


def print_summary(summary: dict) -> str:
    """Format and print the anomaly summary report. Returns the report string."""
    lines = [
        "",
        "=" * 60,
        "  ANOMALY DETECTION SUMMARY REPORT",
        "=" * 60,
        "",
        f"  Total log entries analyzed   : {summary['total_entries']}",
        f"  Total anomalies detected     : {summary['total_anomalies']}",
        f"  Anomaly rate                 : {summary['anomaly_rate']}%",
        "",
        "  ── Thresholds (mean + 2σ) ─────────────────────────────",
        f"  CPU    : mean={summary['cpu_mean']}  σ={summary['cpu_std']}  → threshold={summary['cpu_threshold']}",
        f"  Memory : mean={summary['memory_mean']}  σ={summary['memory_std']}  → threshold={summary['memory_threshold']}",
        "",
        "  ── Breakdown ──────────────────────────────────────────",
        f"  CPU-only anomalies           : {summary['cpu_anomalies']}",
        f"  Memory-only anomalies        : {summary['memory_anomalies']}",
        f"  Affected servers             : {', '.join(summary['affected_servers'])}",
        "",
        "  ── Error codes in anomaly window ─────────────────────",
    ]
    for code, count in summary["error_distribution_in_anomalies"].items():
        lines.append(f"    {code:>20s} : {count}")

    lines.append("")
    lines.append("=" * 60)

    report = "\n".join(lines)
    print(report)
    return report
