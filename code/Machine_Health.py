from pathlib import Path

import pandas as pd

PROJECT_ROOT = Path(__file__).resolve().parents[1]
INPUT_PATH = PROJECT_ROOT / "data" / "processed" / "instance_events_processed.parquet"
OUTPUT_DIR = PROJECT_ROOT / "data" / "processed"

OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

OUTPUT_PATH = OUTPUT_DIR / "machine_health_scored.parquet"

df = pd.read_parquet(INPUT_PATH)

print("Loaded processed rows:", len(df))

# Precompute event flags for faster machine-level aggregation.
df["is_evict"] = (df["event_name"] == "EVICT").astype(int)
df["is_fail"] = (df["event_name"] == "FAIL").astype(int)
df["is_kill"] = (df["event_name"] == "KILL").astype(int)
df["is_lost"] = (df["event_name"] == "LOST").astype(int)

machine_health = (
    df.groupby("machine_id")
    .agg(
        total_events=("type", "count"),
        failure_events=("is_failure_event", "sum"),
        unique_collections=("collection_id", "nunique"),
        avg_priority=("priority", "mean"),
        max_scheduling_class=("scheduling_class", "max"),
        evictions=("is_evict", "sum"),
        failures=("is_fail", "sum"),
        kills=("is_kill", "sum"),
        lost_events=("is_lost", "sum"),
    )
    .reset_index()
)

machine_health["failure_rate"] = (
    machine_health["failure_events"] / machine_health["total_events"]
)

# Normalize feature groups before weighting them into a single risk score.
machine_health["event_volume_score"] = (
    machine_health["total_events"] / machine_health["total_events"].max()
)

machine_health["collection_load_score"] = (
    machine_health["unique_collections"] / machine_health["unique_collections"].max()
)

machine_health["priority_score"] = (
    machine_health["avg_priority"] / machine_health["avg_priority"].max()
)

machine_health["scheduling_score"] = (
    machine_health["max_scheduling_class"] / machine_health["max_scheduling_class"].max()
)

machine_health["risk_score"] = (
    0.45 * machine_health["failure_rate"]
    + 0.20 * machine_health["event_volume_score"]
    + 0.15 * machine_health["collection_load_score"]
    + 0.10 * machine_health["priority_score"]
    + 0.10 * machine_health["scheduling_score"]
)

machine_health["risk_score"] = (
    machine_health["risk_score"] * 100
).round(2)


def classify_health(score):
    if score >= 70:
        return "CRITICAL"
    if score >= 40:
        return "WARNING"
    return "HEALTHY"


machine_health["health_status"] = machine_health["risk_score"].apply(classify_health)

machine_health = machine_health.sort_values("risk_score", ascending=False)

machine_health.to_parquet(OUTPUT_PATH, index=False)

print("\nSaved scored machine health dataset.")
print("\nHealth counts:")
print(machine_health["health_status"].value_counts())

print("\nTop risky machines:")
print(
    machine_health[
        [
            "machine_id",
            "risk_score",
            "failure_rate",
            "health_status",
        ]
    ].head(15)
)
