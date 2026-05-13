from pathlib import Path

import pandas as pd

PROJECT_ROOT = Path(__file__).resolve().parents[1]
INPUT_PATH = PROJECT_ROOT / "data" / "instance_events-000000000000.parquet.gz"
OUTPUT_DIR = PROJECT_ROOT / "data" / "processed"

OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

OUTPUT_PATH = OUTPUT_DIR / "instance_events_processed.parquet"
MACHINE_OUTPUT_PATH = OUTPUT_DIR / "machine_health_summary.parquet"

df = pd.read_parquet(INPUT_PATH)

print("Loaded rows:", len(df))
print("Columns:", df.columns.tolist())

# Basic cleaning
df["machine_id"] = df["machine_id"].fillna(-1).astype(int)
df["alloc_instance_index"] = df["alloc_instance_index"].fillna(-1).astype(int)
df["missing_type"] = df["missing_type"].fillna(-1).astype(int)

# Create readable event labels
event_type_map = {
    0: "SUBMIT",
    1: "QUEUE",
    2: "ENABLE",
    3: "SCHEDULE",
    4: "EVICT",
    5: "FAIL",
    6: "FINISH",
    7: "KILL",
    8: "LOST",
    9: "UPDATE_PENDING",
    10: "UPDATE_RUNNING",
}

df["event_name"] = df["type"].map(event_type_map).fillna("UNKNOWN")

# Failure/anomaly label
failure_events = ["EVICT", "FAIL", "KILL", "LOST"]
df["is_failure_event"] = df["event_name"].isin(failure_events).astype(int)

# Machine-level aggregation
machine_summary = (
    df.groupby("machine_id")
    .agg(
        total_events=("type", "count"),
        failure_events=("is_failure_event", "sum"),
        unique_collections=("collection_id", "nunique"),
        avg_priority=("priority", "mean"),
        max_scheduling_class=("scheduling_class", "max"),
    )
    .reset_index()
)

machine_summary["failure_rate"] = (
    machine_summary["failure_events"] / machine_summary["total_events"]
)

machine_summary["health_status"] = machine_summary["failure_rate"].apply(
    lambda x: "CRITICAL" if x > 0.30 else "WARNING" if x > 0.10 else "HEALTHY"
)

df.to_parquet(OUTPUT_PATH, index=False)
machine_summary.to_parquet(MACHINE_OUTPUT_PATH, index=False)

print("Processed event data saved:", OUTPUT_PATH)
print("Machine health summary saved:", MACHINE_OUTPUT_PATH)

print("\nEvent counts:")
print(df["event_name"].value_counts())

print("\nMachine health counts:")
print(machine_summary["health_status"].value_counts())

print("\nTop unhealthy machines:")
print(machine_summary.sort_values("failure_rate", ascending=False).head(10))
