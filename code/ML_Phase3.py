from pathlib import Path

import pandas as pd

PROJECT_ROOT = Path(__file__).resolve().parents[1]
INPUT_PATH = PROJECT_ROOT / "data" / "processed" / "machine_anomaly_scores.parquet"
OUTPUT_PATH = PROJECT_ROOT / "data" / "processed" / "machine_ai_insights.parquet"

df = pd.read_parquet(INPUT_PATH)


def generate_root_cause(row):
    reasons = []

    if row["failure_rate"] >= 0.7:
        reasons.append("very high failure rate")

    if row["evictions"] > 0:
        reasons.append("eviction activity detected")

    if row["kills"] > 0:
        reasons.append("kill events detected")

    if row["lost_events"] > 0:
        reasons.append("lost events detected")

    if row["total_events"] > df["total_events"].quantile(0.95):
        reasons.append("unusually high event volume")

    if row["unique_collections"] > df["unique_collections"].quantile(0.95):
        reasons.append("high workload diversity")

    if row["avg_priority"] > df["avg_priority"].quantile(0.90):
        reasons.append("high-priority workloads involved")

    if not reasons:
        return "No major root-cause signal detected"

    return ", ".join(reasons)


def generate_recommendation(row):
    if row["anomaly_status"] == "ANOMALY" and row["failure_rate"] >= 0.7:
        return "Investigate machine instability; consider draining workloads and restarting node."

    if row["evictions"] > 0:
        return "Review resource allocation and scheduling pressure; evictions may indicate overload."

    if row["kills"] > 0 or row["lost_events"] > 0:
        return "Check node reliability, lost tasks, and possible infrastructure interruptions."

    if row["total_events"] > df["total_events"].quantile(0.95):
        return "Monitor workload concentration; redistribute tasks if event volume continues rising."

    return "Continue monitoring; no immediate remediation required."


df["root_cause_summary"] = df.apply(generate_root_cause, axis=1)
df["recommendation"] = df.apply(generate_recommendation, axis=1)

df.to_parquet(OUTPUT_PATH, index=False)

print("AI insights saved to:")
print(OUTPUT_PATH)

print("\nTop 10 AI insights:")
print(
    df[
        [
            "machine_id",
            "risk_score",
            "anomaly_status",
            "root_cause_summary",
            "recommendation",
        ]
    ].head(10)
)
