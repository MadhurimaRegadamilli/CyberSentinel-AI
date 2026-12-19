import { useEffect, useState } from "react";
import { ArrowUpRight, FileText } from "lucide-react";
import { Link } from "react-router-dom";
import IncidentTimeline from "../components/IncidentTimeline.jsx";
import { Loading, Notice } from "../components/Notice.jsx";
import { api } from "../services/api.js";

export default function IncidentReports() {
  const [items, setItems] = useState(null);
  const [error, setError] = useState("");
  useEffect(() => {
    api.investigations().then((response) => setItems(response.items)).catch((reason) => setError(reason.message));
  }, []);

  if (error) return <Notice error>{error}</Notice>;
  if (!items) return <Loading label="Loading investigation reports…" />;
  return <div className="stack">
    <div className="page-heading"><div><h2 className="section-title">Investigation audit trail</h2><p className="section-caption">{items.length} saved investigations · synthetic-only events</p></div><span className="status-badge legitimate">Human review</span></div>
    {!items.length ? <div className="empty-state">No reports yet. Investigate an event from Login Monitor.</div> :
      items.map((item) => <section className="panel" key={item.investigation_id}>
        <div className="panel-heading">
          <div><h2 className="panel-title">{item.event.employee} <span className="mono">· {item.event.event_id}</span></h2><p className="panel-subtitle">{item.event.city} · {item.event.device} · {new Date(item.created_at).toLocaleString()}</p></div>
          <div className="row-actions"><span className={`risk-badge ${item.guardian.verdict}`}>{item.guardian.verdict} · {item.guardian.risk_score}</span><Link className="button-quiet" to={`/investigation/${item.event.event_id}/${item.investigation_id}`}>Open <ArrowUpRight size={13} /></Link></div>
        </div>
        <p className="explanation">{item.guardian.explanation}</p>
        <div className="event-meta"><span><FileText size={12} style={{ verticalAlign: "-2px" }} /> {item.guardian.recommended_actions.length} advisory action(s)</span><span>{item.memory_enabled ? "Hindsight memory enabled" : "Hindsight memory disabled"}</span><span>{item.timings_ms.total} ms measured</span></div>
        <div className="subtle-separator" />
        <strong className="section-caption">Analyst feedback</strong>
        <IncidentTimeline items={item.feedback || []} />
      </section>)}
  </div>;
}
