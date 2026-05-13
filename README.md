# Google Cluster Logs Infrastructure Monitoring

A full-stack infrastructure observability project built on Google cluster telemetry. The project processes machine and instance events, computes machine-level health and failure-risk scores, detects anomalies, loads analytics into PostgreSQL, exposes them through FastAPI, and visualizes system health in a React dashboard.

## Highlights

- Processes Google cluster event parquet data into machine-level health features.
- Scores infrastructure failure risk using event volume, failure rate, scheduling pressure, priority, and workload diversity.
- Trains a Random Forest classifier for risky-machine prediction.
- Uses Isolation Forest anomaly detection for unusual machine behavior.
- Generates AI-style root-cause summaries and operational recommendations.
- Serves live analytics through a FastAPI backend backed by PostgreSQL.
- Displays health metrics, top-risk machines, charts, and root-cause insights in a React + Vite dashboard.

## Project Structure

```text
backend/      FastAPI app and database connection
code/         Data processing, risk scoring, ML, and anomaly scripts
database/     PostgreSQL loading scripts
frontend/     React dashboard
ml/models/    Trained model artifacts
data/         Raw and processed parquet data
```

## Backend Setup

Create a virtual environment and install dependencies:

```bash
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
```

Create a `.env` file from `.env.example` and set your local PostgreSQL credentials:

```bash
copy .env.example .env
```

Run the API:

```bash
uvicorn backend.main:app --reload
```

The API runs at `http://127.0.0.1:8000`.

## Data and ML Pipeline

Run the scripts in this order:

```bash
python code/phase1_dataingestion.py
python code/Machine_Health.py
python code/ML_Phase1.py
python code/ML_Phase2.py
python code/ML_Phase3.py
python database/load_machine_health.py
python database/load_ai_insights.py
```

## Frontend Setup

```bash
cd frontend
npm install
npm run dev
```

The dashboard runs at `http://localhost:5173` and expects the FastAPI backend at `http://127.0.0.1:8000`.

## API Endpoints

- `GET /health` - service status and machine count
- `GET /summary` - health distribution and aggregate risk metrics
- `GET /machines` - machine health records
- `GET /machines/critical` - critical machines
- `GET /machines/warning` - warning machines
- `GET /machines/top-risk` - highest-risk machines
- `GET /machines/{machine_id}` - one machine record
- `GET /ai/insights` - root-cause summaries and recommendations
