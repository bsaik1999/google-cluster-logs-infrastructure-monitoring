import pandas as pd
from fastapi import FastAPI
from backend.database import engine
from fastapi.middleware.cors import CORSMiddleware

app = FastAPI(
    title="Distributed Infrastructure Failure Monitoring API"
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.get("/")
def root():
    return {
        "message": "Infrastructure Monitoring API Running"
    }

@app.get("/health")
def health():
    query = """
    SELECT 
        COUNT(*) AS total_machines
    FROM machine_health
    """

    df = pd.read_sql(query, engine)

    return {
        "status": "ok",
        "total_machines": int(df.iloc[0]["total_machines"])
    }

@app.get("/summary")
def summary():
    status_query = """
    SELECT health_status, COUNT(*) AS count
    FROM machine_health
    GROUP BY health_status
    """

    risk_query = """
    SELECT
        AVG(risk_score) AS avg_risk,
        MAX(risk_score) AS max_risk,
        AVG(failure_rate) AS avg_failure_rate
    FROM machine_health
    """

    status_df = pd.read_sql(status_query, engine)
    risk_df = pd.read_sql(risk_query, engine)

    return {
        "health_distribution": status_df.to_dict(orient="records"),
        "avg_risk_score": round(float(risk_df.iloc[0]["avg_risk"]), 2),
        "max_risk_score": round(float(risk_df.iloc[0]["max_risk"]), 2),
        "avg_failure_rate": round(float(risk_df.iloc[0]["avg_failure_rate"]), 4)
    }

@app.get("/machines")
def get_machines(limit: int = 20):
    query = f"""
    SELECT *
    FROM machine_health
    ORDER BY risk_score DESC
    LIMIT {limit}
    """

    df = pd.read_sql(query, engine)
    return df.to_dict(orient="records")

@app.get("/machines/critical")
def critical_machines(limit: int = 20):
    query = f"""
    SELECT *
    FROM machine_health
    WHERE health_status = 'CRITICAL'
    ORDER BY risk_score DESC
    LIMIT {limit}
    """

    df = pd.read_sql(query, engine)
    return df.to_dict(orient="records")

@app.get("/machines/warning")
def warning_machines(limit: int = 20):
    query = f"""
    SELECT *
    FROM machine_health
    WHERE health_status = 'WARNING'
    ORDER BY risk_score DESC
    LIMIT {limit}
    """

    df = pd.read_sql(query, engine)
    return df.to_dict(orient="records")

@app.get("/machines/top-risk")
def top_risk_machines(limit: int = 20):
    query = f"""
    SELECT *
    FROM machine_health
    ORDER BY risk_score DESC
    LIMIT {limit}
    """

    df = pd.read_sql(query, engine)
    return df.to_dict(orient="records")

@app.get("/machines/{machine_id}")
def get_machine(machine_id: int):
    query = f"""
    SELECT *
    FROM machine_health
    WHERE machine_id = {machine_id}
    LIMIT 1
    """

    df = pd.read_sql(query, engine)

    if df.empty:
        return {"error": "Machine not found"}

    return df.iloc[0].to_dict()

@app.get("/ai/insights")
def ai_insights(limit: int = 10):
    query = f"""
    SELECT
        machine_id,
        risk_score,
        failure_rate,
        health_status,
        anomaly_status,
        anomaly_score,
        root_cause_summary,
        recommendation
    FROM machine_ai_insights
    ORDER BY anomaly_score DESC
    LIMIT {limit}
    """

    df = pd.read_sql(query, engine)
    return df.to_dict(orient="records")