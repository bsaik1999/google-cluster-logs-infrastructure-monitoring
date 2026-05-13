from pathlib import Path

import pandas as pd
from sklearn.ensemble import IsolationForest

PROJECT_ROOT = Path(__file__).resolve().parents[1]
DATA_PATH = PROJECT_ROOT / "data" / "processed" / "machine_health_scored.parquet"
OUTPUT_PATH = PROJECT_ROOT / "data" / "processed" / "machine_anomaly_scores.parquet"

df = pd.read_parquet(DATA_PATH)

features = [
    "total_events",
    "failure_events",
    "unique_collections",
    "avg_priority",
    "max_scheduling_class",
    "evictions",
    "failures",
    "kills",
    "lost_events",
    "failure_rate",
    "risk_score",
]

X = df[features].fillna(0)

model = IsolationForest(
    n_estimators=200,
    contamination=0.01,
    random_state=42,
)

model.fit(X)

# IsolationForest returns -1 for anomaly and 1 for normal.
df["anomaly_flag"] = model.predict(X)

df["anomaly_status"] = df["anomaly_flag"].map({
    -1: "ANOMALY",
    1: "NORMAL",
})

# Higher score means more anomalous.
df["anomaly_score"] = -model.decision_function(X)

df = df.sort_values("anomaly_score", ascending=False)

df.to_parquet(OUTPUT_PATH, index=False)

print("Anomaly detection completed.")
print("Saved to:", OUTPUT_PATH)

print("\nAnomaly counts:")
print(df["anomaly_status"].value_counts())

print("\nTop 15 anomalous machines:")
print(
    df[
        [
            "machine_id",
            "risk_score",
            "failure_rate",
            "total_events",
            "failure_events",
            "anomaly_score",
            "anomaly_status",
        ]
    ].head(15)
)
