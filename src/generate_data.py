"""
Synthetic Server Log Generator.

Produces 500 timestamped server log entries with realistic CPU/memory
utilization patterns and injected anomaly spikes for detection testing.
"""

import pandas as pd
import numpy as np


# ---------------------------------------------------------------------------
# Constants
# ---------------------------------------------------------------------------
SERVER_IDS = [f"srv-{str(i).zfill(3)}" for i in range(1, 11)]  # 10 servers

ERROR_CODES = [
    "OK",
    "WARN_DISK_IO",
    "ERR_TIMEOUT",
    "ERR_OOM",
    "ERR_CPU_THROTTLE",
    "ERR_CONN_REFUSED",
]

ANOMALY_WINDOWS = [
    (50, 70),    # early anomaly burst
    (200, 220),  # mid anomaly burst
    (400, 420),  # late anomaly burst
]


def generate_logs(n_entries: int = 500, random_state: int = 42) -> pd.DataFrame:
    """
    Generate synthetic server log entries.

    Parameters
    ----------
    n_entries : int
        Number of log entries.
    random_state : int
        Seed for reproducibility.

    Returns
    -------
    pd.DataFrame
        Columns: timestamp, server_id, cpu_usage, memory_usage, error_code.
    """
    rng = np.random.default_rng(random_state)

    # Timestamps spanning ~7 days at irregular intervals
    base_ts = pd.Timestamp("2025-01-06 00:00:00")
    offsets = np.sort(rng.integers(0, 7 * 24 * 3600, size=n_entries))
    timestamps = [base_ts + pd.Timedelta(seconds=int(s)) for s in offsets]

    server_ids = rng.choice(SERVER_IDS, n_entries)

    # --- Normal baseline metrics ---
    cpu_usage = rng.normal(loc=45.0, scale=12.0, size=n_entries).clip(5, 95)
    memory_usage = rng.normal(loc=55.0, scale=10.0, size=n_entries).clip(10, 95)

    # --- Inject anomaly spikes in defined windows ---
    for start, end in ANOMALY_WINDOWS:
        window = slice(start, min(end, n_entries))
        window_len = min(end, n_entries) - start
        if window_len <= 0:
            continue
        cpu_usage[window] = rng.normal(loc=92.0, scale=4.0, size=window_len).clip(80, 100)
        memory_usage[window] = rng.normal(loc=88.0, scale=5.0, size=window_len).clip(75, 100)

    # --- Error codes (higher error probability in anomaly windows) ---
    error_probs_normal = [0.70, 0.12, 0.06, 0.04, 0.04, 0.04]
    error_probs_anomaly = [0.10, 0.10, 0.25, 0.25, 0.20, 0.10]

    error_codes = []
    for i in range(n_entries):
        in_anomaly = any(s <= i < e for s, e in ANOMALY_WINDOWS)
        probs = error_probs_anomaly if in_anomaly else error_probs_normal
        error_codes.append(rng.choice(ERROR_CODES, p=probs))

    df = pd.DataFrame(
        {
            "timestamp": timestamps,
            "server_id": server_ids,
            "cpu_usage": np.round(cpu_usage, 2),
            "memory_usage": np.round(memory_usage, 2),
            "error_code": error_codes,
        }
    )
    return df


if __name__ == "__main__":
    df = generate_logs()
    print(f"Generated {len(df)} log entries")
    print(df.head(10))
    print(f"\nError code distribution:\n{df['error_code'].value_counts()}")
