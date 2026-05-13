from pathlib import Path

import joblib
import pandas as pd

from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import classification_report, confusion_matrix, accuracy_score
from sklearn.model_selection import train_test_split

PROJECT_ROOT = Path(__file__).resolve().parents[1]
DATA_PATH = PROJECT_ROOT / "data" / "processed" / "machine_health_scored.parquet"
MODEL_DIR = PROJECT_ROOT / "ml" / "models"
MODEL_PATH = MODEL_DIR / "failure_risk_model.pkl"

MODEL_DIR.mkdir(parents=True, exist_ok=True)

df = pd.read_parquet(DATA_PATH)

df["is_risky"] = df["health_status"].isin(["WARNING", "CRITICAL"]).astype(int)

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
]

X = df[features]
y = df["is_risky"]

print("Target distribution:")
print(y.value_counts())

X_train, X_test, y_train, y_test = train_test_split(
    X,
    y,
    test_size=0.2,
    random_state=42,
    stratify=y,
)

model = RandomForestClassifier(
    n_estimators=100,
    random_state=42,
    class_weight="balanced",
)

model.fit(X_train, y_train)

y_pred = model.predict(X_test)

print("\nAccuracy:")
print(accuracy_score(y_test, y_pred))

print("\nConfusion Matrix:")
print(confusion_matrix(y_test, y_pred))

print("\nClassification Report:")
print(classification_report(y_test, y_pred))

joblib.dump(
    {
        "model": model,
        "features": features,
    },
    MODEL_PATH,
)

print("\nModel saved to:")
print(MODEL_PATH)
