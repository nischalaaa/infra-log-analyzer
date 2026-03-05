"""
Visualization Module for Infrastructure Log Analysis.

Produces publication-quality plots showing error frequency over time
and CPU/memory usage with anomaly highlighting.
"""

import os

import matplotlib.pyplot as plt
import matplotlib.dates as mdates
import numpy as np
import pandas as pd


# ---------------------------------------------------------------------------
# Style Configuration
# ---------------------------------------------------------------------------
plt.rcParams.update(
    {
        "figure.facecolor": "#0f1117",
        "axes.facecolor": "#161b22",
        "axes.edgecolor": "#30363d",
        "axes.labelcolor": "#c9d1d9",
        "text.color": "#c9d1d9",
        "xtick.color": "#8b949e",
        "ytick.color": "#8b949e",
        "grid.color": "#21262d",
        "font.family": "sans-serif",
        "font.size": 11,
    }
)

ACCENT = "#58a6ff"
ACCENT_ALT = "#f78166"
ANOMALY_COLOR = "#da3633"
SAFE_COLOR = "#3fb950"


def plot_error_frequency(df: pd.DataFrame, output_dir: str = "outputs") -> str:
    """
    Plot error frequency over time (hourly bins) and return the saved path.
    """
    os.makedirs(output_dir, exist_ok=True)

    errors = df[df["error_code"] != "OK"].copy()
    errors["hour"] = errors["timestamp"].dt.floor("2h")
    freq = errors.groupby("hour").size()

    fig, ax = plt.subplots(figsize=(12, 5))
    ax.bar(
        freq.index,
        freq.values,
        width=pd.Timedelta(hours=1.8),
        color=ACCENT,
        edgecolor="#30363d",
        alpha=0.85,
    )
    ax.set_xlabel("Time", fontsize=12, labelpad=10)
    ax.set_ylabel("Error Count", fontsize=12, labelpad=10)
    ax.set_title("Error Frequency Over Time (2-Hour Bins)", fontsize=14, pad=14)
    ax.xaxis.set_major_formatter(mdates.DateFormatter("%b %d\n%H:%M"))
    ax.xaxis.set_major_locator(mdates.HourLocator(interval=12))
    ax.grid(axis="y", linestyle="--", alpha=0.3)
    plt.xticks(rotation=0, fontsize=9)

    path = os.path.join(output_dir, "error_frequency.png")
    fig.tight_layout()
    fig.savefig(path, dpi=180, bbox_inches="tight")
    plt.close(fig)
    return path


def plot_cpu_anomalies(df: pd.DataFrame, summary: dict, output_dir: str = "outputs") -> str:
    """
    Plot CPU usage over time with red anomaly bands and return saved path.
    """
    os.makedirs(output_dir, exist_ok=True)

    fig, ax = plt.subplots(figsize=(14, 5))

    normal = df[~df["is_anomaly"]]
    anomalous = df[df["is_anomaly"]]

    ax.scatter(
        normal["timestamp"], normal["cpu_usage"],
        s=10, color=ACCENT, alpha=0.6, label="Normal", zorder=2,
    )
    ax.scatter(
        anomalous["timestamp"], anomalous["cpu_usage"],
        s=22, color=ANOMALY_COLOR, alpha=0.85, label="Anomaly", edgecolors="white",
        linewidths=0.3, zorder=3,
    )

    # Threshold line
    ax.axhline(
        summary["cpu_threshold"], color=ACCENT_ALT, linestyle="--",
        linewidth=1.2, label=f"Threshold ({summary['cpu_threshold']}%)", zorder=4,
    )

    # Highlight anomaly windows with red shading
    if len(anomalous) > 0:
        anomaly_ts = anomalous["timestamp"].values
        # Find gaps > 2 hours to separate windows
        gaps = np.where(np.diff(anomaly_ts.astype("int64")) > 2 * 3600 * 1e9)[0]
        windows = np.split(np.arange(len(anomaly_ts)), gaps + 1)
        for win_idx in windows:
            if len(win_idx) < 2:
                continue
            start = pd.Timestamp(anomaly_ts[win_idx[0]])
            end = pd.Timestamp(anomaly_ts[win_idx[-1]])
            ax.axvspan(start, end, color=ANOMALY_COLOR, alpha=0.10, zorder=1)

    ax.set_xlabel("Time", fontsize=12, labelpad=10)
    ax.set_ylabel("CPU Usage (%)", fontsize=12, labelpad=10)
    ax.set_title("CPU Utilization — Anomaly Detection (mean + 2σ)", fontsize=14, pad=14)
    ax.legend(fontsize=10, loc="upper left", framealpha=0.7)
    ax.xaxis.set_major_formatter(mdates.DateFormatter("%b %d\n%H:%M"))
    ax.xaxis.set_major_locator(mdates.HourLocator(interval=24))
    ax.set_ylim(0, 105)
    ax.grid(axis="y", linestyle="--", alpha=0.3)

    path = os.path.join(output_dir, "cpu_anomalies.png")
    fig.tight_layout()
    fig.savefig(path, dpi=180, bbox_inches="tight")
    plt.close(fig)
    return path


def plot_memory_anomalies(df: pd.DataFrame, summary: dict, output_dir: str = "outputs") -> str:
    """
    Plot memory usage over time with red anomaly bands and return saved path.
    """
    os.makedirs(output_dir, exist_ok=True)

    fig, ax = plt.subplots(figsize=(14, 5))

    normal = df[~df["is_anomaly"]]
    anomalous = df[df["is_anomaly"]]

    ax.scatter(
        normal["timestamp"], normal["memory_usage"],
        s=10, color=SAFE_COLOR, alpha=0.6, label="Normal", zorder=2,
    )
    ax.scatter(
        anomalous["timestamp"], anomalous["memory_usage"],
        s=22, color=ANOMALY_COLOR, alpha=0.85, label="Anomaly", edgecolors="white",
        linewidths=0.3, zorder=3,
    )

    ax.axhline(
        summary["memory_threshold"], color=ACCENT_ALT, linestyle="--",
        linewidth=1.2, label=f"Threshold ({summary['memory_threshold']}%)", zorder=4,
    )

    if len(anomalous) > 0:
        anomaly_ts = anomalous["timestamp"].values
        gaps = np.where(np.diff(anomaly_ts.astype("int64")) > 2 * 3600 * 1e9)[0]
        windows = np.split(np.arange(len(anomaly_ts)), gaps + 1)
        for win_idx in windows:
            if len(win_idx) < 2:
                continue
            start = pd.Timestamp(anomaly_ts[win_idx[0]])
            end = pd.Timestamp(anomaly_ts[win_idx[-1]])
            ax.axvspan(start, end, color=ANOMALY_COLOR, alpha=0.10, zorder=1)

    ax.set_xlabel("Time", fontsize=12, labelpad=10)
    ax.set_ylabel("Memory Usage (%)", fontsize=12, labelpad=10)
    ax.set_title("Memory Utilization — Anomaly Detection (mean + 2σ)", fontsize=14, pad=14)
    ax.legend(fontsize=10, loc="upper left", framealpha=0.7)
    ax.xaxis.set_major_formatter(mdates.DateFormatter("%b %d\n%H:%M"))
    ax.xaxis.set_major_locator(mdates.HourLocator(interval=24))
    ax.set_ylim(0, 105)
    ax.grid(axis="y", linestyle="--", alpha=0.3)

    path = os.path.join(output_dir, "memory_anomalies.png")
    fig.tight_layout()
    fig.savefig(path, dpi=180, bbox_inches="tight")
    plt.close(fig)
    return path
