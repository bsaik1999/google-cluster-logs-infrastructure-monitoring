import { useEffect, useState } from "react";
import axios from "axios";
import {
  BarChart,
  Bar,
  XAxis,
  YAxis,
  Tooltip,
  ResponsiveContainer,
  AreaChart,
  Area,
} from "recharts";

const API_BASE = "http://127.0.0.1:8000";

function App() {
  const [health, setHealth] = useState(null);
  const [summary, setSummary] = useState(null);
  const [machines, setMachines] = useState([]);
  const [aiInsights, setAiInsights] = useState([]);

  useEffect(() => {
    axios.get(`${API_BASE}/health`).then((res) => setHealth(res.data));
    axios.get(`${API_BASE}/summary`).then((res) => setSummary(res.data));
    axios
      .get(`${API_BASE}/machines/top-risk?limit=10`)
      .then((res) => setMachines(res.data));

    axios
      .get(`${API_BASE}/ai/insights?limit=10`)
      .then((res) => setAiInsights(res.data))
      .catch(() => setAiInsights([]));
  }, []);

  return (
    <div style={styles.page}>
      <header style={styles.hero}>
        <div>
          <p style={styles.eyebrow}>AI Infrastructure Observability</p>
          <h1 style={styles.title}>Distributed Infrastructure Monitoring Dashboard</h1>
          <p style={styles.subtitle}>
            Real Google cluster telemetry transformed into machine health scores,
            anomaly detection, and AI root-cause recommendations.
          </p>
        </div>

        <div style={styles.statusPill}>System Online</div>
      </header>

      <section style={styles.cardGrid}>
        <MetricCard title="Total Machines" value={health?.total_machines ?? "-"} />
        <MetricCard title="Average Risk Score" value={summary?.avg_risk_score ?? "-"} />
        <MetricCard title="Maximum Risk Score" value={summary?.max_risk_score ?? "-"} />
        <MetricCard title="Average Failure Rate" value={summary?.avg_failure_rate ?? "-"} />
      </section>

      <section style={styles.twoColumn}>
        <Panel title="Health Distribution">
          <div style={{ width: "100%", height: "300px" }}>
            <ResponsiveContainer>
              <BarChart data={summary?.health_distribution || []}>
                <XAxis dataKey="health_status" />
                <YAxis />
                <Tooltip />
                <Bar dataKey="count" fill="#2563eb" radius={[8, 8, 0, 0]} />
              </BarChart>
            </ResponsiveContainer>
          </div>
        </Panel>

        <Panel title="Top Risk Trend">
          <div style={{ width: "100%", height: "300px" }}>
            <ResponsiveContainer>
              <AreaChart data={machines}>
                <XAxis dataKey="machine_id" hide />
                <YAxis />
                <Tooltip />
                <Area
                  type="monotone"
                  dataKey="risk_score"
                  stroke="#dc2626"
                  fill="#fecaca"
                />
              </AreaChart>
            </ResponsiveContainer>
          </div>
        </Panel>
      </section>

      <Panel title="Top Risk Machines">
        <table style={styles.table}>
          <thead>
            <tr>
              <th>Machine ID</th>
              <th>Risk Score</th>
              <th>Failure Rate</th>
              <th>Status</th>
            </tr>
          </thead>

          <tbody>
            {machines.map((m) => (
              <tr key={m.machine_id}>
                <td>{m.machine_id}</td>
                <td>{m.risk_score}</td>
                <td>{Number(m.failure_rate).toFixed(4)}</td>
                <td>
                  <span style={getStatusStyle(m.health_status)}>
                    {m.health_status}
                  </span>
                </td>
              </tr>
            ))}
          </tbody>
        </table>
      </Panel>

      <Panel title="AI Root-Cause Insights">
        <table style={styles.table}>
          <thead>
            <tr>
              <th>Machine ID</th>
              <th>Risk Score</th>
              <th>Anomaly</th>
              <th>Root Cause</th>
              <th>Recommendation</th>
            </tr>
          </thead>

          <tbody>
            {aiInsights.map((m) => (
              <tr key={m.machine_id}>
                <td>{m.machine_id}</td>
                <td>{m.risk_score}</td>
                <td>
                  <span style={getAnomalyStyle(m.anomaly_status)}>
                    {m.anomaly_status}
                  </span>
                </td>
                <td>{m.root_cause_summary}</td>
                <td>{m.recommendation}</td>
              </tr>
            ))}
          </tbody>
        </table>

        {aiInsights.length === 0 && (
          <p style={styles.emptyText}>
            AI insights endpoint not connected yet. Load `machine_ai_insights`
            into PostgreSQL and add `/ai/insights` in FastAPI.
          </p>
        )}
      </Panel>
    </div>
  );
}

function MetricCard({ title, value }) {
  return (
    <div style={styles.metricCard}>
      <p style={styles.metricTitle}>{title}</p>
      <h2 style={styles.metricValue}>{value}</h2>
    </div>
  );
}

function Panel({ title, children }) {
  return (
    <section style={styles.panel}>
      <h2 style={styles.panelTitle}>{title}</h2>
      {children}
    </section>
  );
}

function getStatusStyle(status) {
  return {
    padding: "6px 10px",
    borderRadius: "999px",
    fontWeight: "bold",
    fontSize: "12px",
    backgroundColor: status === "WARNING" ? "#fef3c7" : "#dcfce7",
    color: status === "WARNING" ? "#92400e" : "#166534",
  };
}

function getAnomalyStyle(status) {
  return {
    padding: "6px 10px",
    borderRadius: "999px",
    fontWeight: "bold",
    fontSize: "12px",
    backgroundColor: status === "ANOMALY" ? "#fee2e2" : "#dbeafe",
    color: status === "ANOMALY" ? "#991b1b" : "#1e40af",
  };
}

const styles = {
  page: {
    minHeight: "100vh",
    padding: "32px",
    fontFamily: "Inter, Arial, sans-serif",
    background:
      "linear-gradient(135deg, #0f172a 0%, #1e293b 35%, #f8fafc 35%, #f8fafc 100%)",
    color: "#0f172a",
  },

  hero: {
    display: "flex",
    justifyContent: "space-between",
    gap: "20px",
    alignItems: "flex-start",
    color: "white",
    marginBottom: "32px",
  },

  eyebrow: {
    letterSpacing: "2px",
    textTransform: "uppercase",
    color: "#93c5fd",
    fontSize: "13px",
    fontWeight: "bold",
  },

  title: {
    fontSize: "42px",
    margin: "8px 0",
    maxWidth: "900px",
  },

  subtitle: {
    fontSize: "16px",
    color: "#cbd5e1",
    maxWidth: "780px",
    lineHeight: 1.6,
  },

  statusPill: {
    background: "rgba(34,197,94,0.18)",
    color: "#bbf7d0",
    padding: "10px 16px",
    borderRadius: "999px",
    border: "1px solid rgba(187,247,208,0.35)",
    fontWeight: "bold",
    whiteSpace: "nowrap",
  },

  cardGrid: {
    display: "grid",
    gridTemplateColumns: "repeat(auto-fit, minmax(220px, 1fr))",
    gap: "20px",
    marginBottom: "24px",
  },

  metricCard: {
    background: "white",
    padding: "24px",
    borderRadius: "18px",
    boxShadow: "0 18px 40px rgba(15,23,42,0.12)",
    border: "1px solid #e2e8f0",
  },

  metricTitle: {
    color: "#64748b",
    fontSize: "14px",
    fontWeight: "bold",
    margin: 0,
  },

  metricValue: {
    fontSize: "34px",
    margin: "12px 0 0",
  },

  twoColumn: {
    display: "grid",
    gridTemplateColumns: "repeat(auto-fit, minmax(420px, 1fr))",
    gap: "24px",
  },

  panel: {
    background: "white",
    padding: "24px",
    borderRadius: "18px",
    marginBottom: "24px",
    boxShadow: "0 18px 40px rgba(15,23,42,0.10)",
    border: "1px solid #e2e8f0",
    overflowX: "auto",
  },

  panelTitle: {
    marginTop: 0,
    marginBottom: "18px",
  },

  table: {
    width: "100%",
    borderCollapse: "collapse",
    fontSize: "14px",
  },

  emptyText: {
    color: "#64748b",
    marginTop: "16px",
  },
};

export default App;
