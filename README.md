# Infra Log Analyzer

**A statistical anomaly detection pipeline for identifying infrastructure incidents in synthetic server telemetry using threshold-based analysis on CPU and memory utilization.**

![Python](https://img.shields.io/badge/Python-3.10%2B-3776AB?logo=python&logoColor=white)
![NumPy](https://img.shields.io/badge/NumPy-1.24%2B-013243?logo=numpy&logoColor=white)
![Status](https://img.shields.io/badge/Status-Complete-brightgreen)

---

## Problem Statement

Modern infrastructure environments generate massive volumes of telemetry data — CPU utilization, memory consumption, error logs — across hundreds of servers. Buried within this telemetry are **anomalous spikes** that signal hardware degradation, resource contention, distributed denial-of-service conditions, or cascading application failures.

Manual monitoring does not scale. This project implements an **automated anomaly detection system** that ingests server log data, applies statistical thresholding (mean + 2σ) to identify entries that deviate significantly from baseline behavior, and produces both visual reports and structured summaries of flagged incidents.

The system processes **500 synthetic server log entries** spanning 10 servers over a 7-day observation window, with three injected anomaly bursts designed to test detection sensitivity.

## Approach & Methodology

### Data Generation

Synthetic server logs are generated with the following structure:

| Field          | Type        | Description                                                                |
| -------------- | ----------- | -------------------------------------------------------------------------- |
| `timestamp`    | datetime    | Observation timestamp over a 7-day window                                  |
| `server_id`    | String      | Server identifier (srv-001 through srv-010)                                |
| `cpu_usage`    | Float (%)   | CPU utilization percentage                                                 |
| `memory_usage` | Float (%)   | Memory utilization percentage                                              |
| `error_code`   | Categorical | OK, WARN_DISK_IO, ERR_TIMEOUT, ERR_OOM, ERR_CPU_THROTTLE, ERR_CONN_REFUSED |

**Baseline behavior**: CPU ~ N(45%, σ=12%), Memory ~ N(55%, σ=10%)

**Injected anomaly windows** (3 bursts):

- Entries 50–70: CPU spikes to ~92%, Memory to ~88%
- Entries 200–220: Same spike pattern
- Entries 400–420: Same spike pattern

Error code distribution shifts during anomaly windows — `ERR_OOM`, `ERR_TIMEOUT`, and `ERR_CPU_THROTTLE` become dominant while `OK` drops to 10%.

### Detection Algorithm

The detector applies a **statistical threshold** of mean + 2σ independently on CPU and memory utilization:

```
threshold_cpu    = μ_cpu    + 2 × σ_cpu
threshold_memory = μ_memory + 2 × σ_memory
```

An entry is flagged as anomalous if **either** metric exceeds its threshold. This approach:

- Requires no labeled training data (unsupervised)
- Is computationally inexpensive (O(n) single pass)
- Provides interpretable thresholds grounded in distributional statistics

### Key Results

| Metric                       | Value  |
| ---------------------------- | ------ |
| Total entries analyzed       | 500    |
| Anomalies detected           | 53     |
| Anomaly rate                 | 10.6%  |
| CPU threshold (mean + 2σ)    | 88.26% |
| Memory threshold (mean + 2σ) | 87.34% |

**Error Distribution in Anomaly Windows:**

| Error Code       | Count |
| ---------------- | ----- |
| ERR_OOM          | 13    |
| ERR_CONN_REFUSED | 11    |
| ERR_TIMEOUT      | 11    |
| ERR_CPU_THROTTLE | 9     |
| WARN_DISK_IO     | 5     |
| OK               | 4     |

> **Interpretation:** The detector successfully identified all three injected anomaly bursts (53 flagged entries out of 60 injected spike entries). The error code distribution within flagged windows is dominated by memory and connection errors, consistent with resource exhaustion during high-load incidents.

## Tech Stack

| Component          | Technology                         |
| ------------------ | ---------------------------------- |
| Language           | Python 3.10+                       |
| Data Handling      | pandas, NumPy                      |
| Visualization      | matplotlib                         |
| Statistical Method | Mean + 2σ threshold (unsupervised) |
| Data Source        | Synthetic (generated in-pipeline)  |

## Project Structure

```
infra-log-analyzer/
├── main.py                       # Entry point — runs full pipeline
├── requirements.txt              # Python dependencies
├── README.md
├── src/
│   ├── __init__.py
│   ├── generate_data.py          # Synthetic log generation with anomaly injection
│   ├── analyze.py                # Anomaly detection engine & summary reporting
│   └── visualize.py              # Plot generation (error frequency, CPU/memory anomalies)
└── outputs/
    ├── error_frequency.png       # Error frequency over time (2-hour bins)
    ├── cpu_anomalies.png         # CPU usage with anomaly highlighting
    ├── memory_anomalies.png      # Memory usage with anomaly highlighting
    └── summary_report.txt        # Structured anomaly summary report
```

## How to Run

### Prerequisites

- Python 3.10 or higher
- pip package manager

### Setup & Execution

```bash
# Clone the repository
git clone https://github.com/nischalaaa/infra-log-analyzer.git
cd infra-log-analyzer

# Create and activate virtual environment
python3 -m venv venv
source venv/bin/activate

# Install dependencies
pip install -r requirements.txt

# Run the pipeline
python main.py
```

All outputs (plots and summary report) are saved to the `outputs/` directory automatically.

## Sample Output

### Error Frequency Over Time

Error occurrences are aggregated into 2-hour bins across the 7-day observation window. Clear spikes correlate with the injected anomaly periods, demonstrating that error frequency is a leading indicator of infrastructure stress.

![Error Frequency](outputs/error_frequency.png)

### CPU Utilization — Anomaly Detection

The scatter plot shows per-entry CPU utilization over time. Red points denote entries exceeding the 88.26% threshold (mean + 2σ). Red-shaded bands highlight continuous anomaly windows where multiple consecutive entries were flagged.

![CPU Anomalies](outputs/cpu_anomalies.png)

### Memory Utilization — Anomaly Detection

Memory utilization follows a similar pattern. The threshold of 87.34% captures the memory pressure associated with the injected anomaly bursts. The co-occurrence of CPU and memory anomalies in the same time windows suggests correlated resource exhaustion.

![Memory Anomalies](outputs/memory_anomalies.png)

---

## License

This project is released under the [MIT License](https://opensource.org/licenses/MIT).
