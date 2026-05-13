import os
from pathlib import Path

import pandas as pd
from dotenv import load_dotenv
from sqlalchemy import create_engine
from sqlalchemy.engine import URL

load_dotenv()

PROJECT_ROOT = Path(__file__).resolve().parents[1]
PARQUET_PATH = PROJECT_ROOT / "data" / "processed" / "machine_health_scored.parquet"

connection_url = URL.create(
    drivername="postgresql+psycopg2",
    username=os.getenv("DB_USERNAME", "postgres"),
    password=os.getenv("DB_PASSWORD", ""),
    host=os.getenv("DB_HOST", "localhost"),
    port=int(os.getenv("DB_PORT", "5432")),
    database=os.getenv("DB_NAME", "google_logs_monitoring"),
)

engine = create_engine(connection_url)

df = pd.read_parquet(PARQUET_PATH)

print("Loaded rows:", len(df))

df.to_sql(
    "machine_health",
    engine,
    if_exists="replace",
    index=False,
)

print("machine_health table loaded successfully.")
