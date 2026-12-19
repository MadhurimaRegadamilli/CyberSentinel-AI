import { useEffect, useState } from "react";
import { Activity, BrainCircuit, FileCheck2, Fingerprint, ShieldAlert } from "lucide-react";
import {
  Area,
  AreaChart,
  CartesianGrid,
  ResponsiveContainer,
  Tooltip,
  XAxis,
  YAxis,
} from "recharts";
import RiskCard from "../components/RiskCard.jsx";
import { Loading, Notice } from "../components/Notice.jsx";
import { api } from "../services/api.js";
import { Link } from "react-router-dom";

const riskColors = { low: "#64e0b0", medium: "#f7bd62", high: "#ff6e7c" };

export default function Dashboard() {
  const [data, setData] = useState(null);
  const [error, setError] = useState("");
  useEffect(() => {
    api.analytics().then(setData).catch((reason) => setError(reason.message));
  }, []);

  if (error) return <Notice error>{error}</Notice>;
  if (!data) return <Loading label="Loading command centre…" />;
  const { totals, risk_distribution: risks, activity, recent_investigations: recent } = data;
  const flagged = risks.filter((row) => row.risk !== "low").reduce((sum, row) => sum + row.count, 0);

  return (
    <div className="stack">
      <div className="metrics-grid">
        <RiskCard title="Synthetic logins" value={totals.synthetic_events} detail="Verified synthetic dataset" icon={Fingerprint} />
        <RiskCard title="Profile deviations" value={flagged} detail="Sentinel baseline signals" tone="amber" icon={ShieldAlert} />
        <RiskCard title="Investigations" value={totals.investigations} detail="Persisted in local SQLite" tone="green" icon={Activity} />
        <RiskCard title="Analyst learnings" value={totals.analyst_feedback} detail="Retained after review" icon={BrainCircuit} />
      </div>

      <div className="dashboard-grid">
        <section className="panel">
          <div className="panel-heading">
            <div><h2 className="panel-title">Synthetic login activity</h2><p className="panel-subtitle">Event counts and profile deviations by UTC date</p></div>
            <div className="chart-legend"><span><i className="legend-dot cyan" />Logins</span><span><i className="legend-dot amber" />Flagged</span></div>
          </div>
          <div className="chart-wrap">
            <ResponsiveContainer width="100%" height="100%">
              <AreaChart data={activity} margin={{ top: 5, right: 6, left: -20, bottom: 0 }}>
                <defs>
                  <linearGradient id="loginFill" x1="0" x2="0" y1="0" y2="1"><stop offset="0%" stopColor="#45d6e8" stopOpacity={0.25} /><stop offset="100%" stopColor="#45d6e8" stopOpacity={0} /></linearGradient>
                  <linearGradient id="flagFill" x1="0" x2="0" y1="0" y2="1"><stop offset="0%" stopColor="#f7bd62" stopOpacity={0.18} /><stop offset="100%" stopColor="#f7bd62" stopOpacity={0} /></linearGradient>
                </defs>
                <CartesianGrid stroke="rgba(149,179,210,.09)" vertical={false} />
                <XAxis dataKey="date" tick={{ fill: "#8293a9", fontSize: 9 }} axisLine={false} tickLine={false} />
                <YAxis allowDecimals={false} tick={{ fill: "#8293a9", fontSize: 9 }} axisLine={false} tickLine={false} />
                <Tooltip contentStyle={{ background: "#102135", border: "1px solid rgba(149,179,210,.2)", borderRadius: 8, color: "#e7eef9", fontSize: 10 }} />
                <Area type="monotone" dataKey="logins" name="Logins" stroke="#45d6e8" fill="url(#loginFill)" strokeWidth={2} />
                <Area type="monotone" dataKey="flagged" name="Flagged" stroke="#f7bd62" fill="url(#flagFill)" strokeWidth={2} />
              </AreaChart>
            </ResponsiveContainer>
          </div>
        </section>

        <section className="panel">
          <div className="panel-heading"><div><h2 className="panel-title">Risk signal distribution</h2><p className="panel-subtitle">Sentinel baseline scores across the synthetic dataset</p></div></div>
          <div className="risk-list">
            {risks.map((row) => {
              const share = totals.synthetic_events ? (row.count / totals.synthetic_events) * 100 : 0;
              return <div className="risk-row" key={row.risk}>
                <span style={{ color: riskColors[row.risk], textTransform: "capitalize" }}>{row.risk} risk</span>
                <div className="risk-track"><div className={`risk-fill ${row.risk}`} style={{ width: `${share}%` }} /></div>
                <strong className="risk-count">{row.count}</strong>
              </div>;
            })}
          </div>
          <div className="subtle-separator" />
          <p className="section-caption">Median investigation duration is not shown; current average: {totals.average_investigation_ms == null ? "—" : `${totals.average_investigation_ms} ms`} from saved runs.</p>
        </section>
      </div>

      <section className="panel">
        <div className="panel-heading">
          <div><h2 className="panel-title">Recent investigations</h2><p className="panel-subtitle">Latest persisted agent handoffs</p></div>
          <Link className="button-quiet" to="/reports">All reports <FileCheck2 size={13} /></Link>
        </div>
        {!recent.length ? <div className="empty-state">No investigations yet. Select a synthetic login from the monitor to start.</div> :
          <div className="table-wrap"><table className="data-table">
            <thead><tr><th>EMPLOYEE / EVENT</th><th>LOCATION</th><th>RISK</th><th>MEMORY</th><th>TIME</th></tr></thead>
            <tbody>{recent.map((item) => <tr key={item.investigation_id}>
              <td><span className="table-primary">{item.event.employee}</span><span className="table-secondary mono">{item.event.event_id}</span></td>
              <td>{item.event.city}<span className="table-secondary">{item.event.device}</span></td>
              <td><span className={`risk-badge ${item.guardian.verdict}`}>{item.guardian.verdict} · {item.guardian.risk_score}</span></td>
              <td>{item.memory_enabled ? "On" : "Off"}</td>
              <td>{new Date(item.created_at).toLocaleString()}</td>
            </tr>)}</tbody>
          </table></div>}
      </section>
    </div>
  );
}
