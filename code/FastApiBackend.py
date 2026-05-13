from pathlib import Path

import pandas as pd
from fastapi import FastAPI

PROJECT_ROOT = Path(__file__).resolve().parents[1]
MACHINE_HEALTH_PATH = PROJECT_ROOT / "data" / "processed" / "machine_health_scored.parquet"

app = FastAPI(title="Distributed Infrastructure Failure Monitoring API")

machine_health = pd.read_parquet(MACHINE_HEALTH_PATH)


@app.get("/")
def root():
    return {
        "message": "Distributed Infrastructure Failure Monitoring API is running"
    }


@app.get("/health")
def health():
    return {
        "status": "ok",
        "total_machines": int(machine_health["machine_id"].nunique()),
        "total_records": int(len(machine_health)),
    }


@app.get("/machines")
def get_machines(limit: int = 20):
    data = machine_health.head(limit)
    return data.to_dict(orient="records")


@app.get("/machines/critical")
def get_critical_machines(limit: int = 20):
    data = machine_health[
        machine_health["health_status"] == "CRITICAL"
    ].head(limit)

    return data.to_dict(orient="records")


@app.get("/machines/warning")
def get_warning_machines(limit: int = 20):
    data = machine_health[
        machine_health["health_status"] == "WARNING"
    ].head(limit)

    return data.to_dict(orient="records")


@app.get("/machines/{machine_id}")
def get_machine(machine_id: int):
    data = machine_health[
        machine_health["machine_id"] == machine_id
    ]

    if data.empty:
        return {"error": "Machine not found"}

    return data.iloc[0].to_dict()


@app.get("/summary")
def get_summary():
    status_counts = machine_health["health_status"].value_counts().to_dict()

    avg_risk = machine_health["risk_score"].mean()
    max_risk = machine_health["risk_score"].max()
    avg_failure_rate = machine_health["failure_rate"].mean()

    return {
        "status_counts": status_counts,
        "average_risk_score": round(float(avg_risk), 2),
        "max_risk_score": round(float(max_risk), 2),
        "average_failure_rate": round(float(avg_failure_rate), 4),
    }
