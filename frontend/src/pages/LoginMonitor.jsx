import { useEffect, useState } from "react";
import { MapPin, Search, ShieldCheck, Smartphone } from "lucide-react";
import { Link } from "react-router-dom";
import { Loading, Notice } from "../components/Notice.jsx";
import { api } from "../services/api.js";

export default function LoginMonitor() {
  const [query, setQuery] = useState("");
  const [risk, setRisk] = useState("all");
  const [data, setData] = useState(null);
  const [error, setError] = useState("");

  useEffect(() => {
    const timer = setTimeout(() => {
      api.events({ query, risk, limit: 50 }).then(setData).catch((reason) => setError(reason.message));
    }, 180);
    return () => clearTimeout(timer);
  }, [query, risk]);

  if (error) return <Notice error>{error}</Notice>;
  if (!data) return <Loading label="Loading synthetic login events…" />;
  return (
    <div className="stack">
      <div className="page-heading">
        <div><h2 className="section-title">Synthetic event stream</h2><p className="section-caption">{data.total} events · benchmark truth is withheld until analyst review</p></div>
        <span className="status-badge legitimate">Synthetic only</span>
      </div>
      <div className="filter-row">
        <div style={{ position: "relative", flex: 1 }}>
          <Search size={14} style={{ position: "absolute", left: 10, top: 10, color: "#71879b" }} />
          <input className="field" style={{ paddingLeft: 31 }} value={query} onChange={(event) => setQuery(event.target.value)} placeholder="Search employee, event, city or device…" />
        </div>
        <select className="select-field" value={risk} onChange={(event) => setRisk(event.target.value)} aria-label="Filter by risk">
          <option value="all">All signals</option><option value="low">Low signal</option><option value="medium">Medium signal</option><option value="high">High signal</option>
        </select>
      </div>
      {!data.items.length ? <div className="empty-state">No synthetic events match these filters.</div> :
        <div className="event-grid">{data.items.map((item) => (
          <article className="event-card" key={item.event_id}>
            <div>
              <div className="row-actions" style={{ justifyContent: "space-between", alignItems: "center" }}>
                <h3>{item.employee}</h3><span className={`risk-badge ${item.risk_band}`}>{item.risk_band} signal · {item.sentinel_signal}</span>
              </div>
              <p className="mono">{item.event_id} · {new Date(item.timestamp).toLocaleString()}</p>
              <div className="event-meta">
                <span><MapPin size={12} style={{ verticalAlign: "-2px" }} /> {item.city}</span>
                <span><Smartphone size={12} style={{ verticalAlign: "-2px" }} /> {item.device}</span>
                <span><ShieldCheck size={12} style={{ verticalAlign: "-2px" }} /> {String(item.hour).padStart(2, "0")}:00 UTC</span>
              </div>
            </div>
            <Link className="button event-card-action" to={`/investigation/${item.event_id}`}>Investigate</Link>
          </article>
        ))}</div>}
    </div>
  );
}
