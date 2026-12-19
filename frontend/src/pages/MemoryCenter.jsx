import { useEffect, useState } from "react";
import { ArrowDownUp, BrainCircuit, Database, Sparkles } from "lucide-react";
import IncidentTimeline from "../components/IncidentTimeline.jsx";
import { Loading, Notice } from "../components/Notice.jsx";
import { api } from "../services/api.js";

function Assessment({ title, result }) {
  if (!result) return <div className="panel"><h3 className="panel-title">{title}</h3><div className="empty-state" style={{ marginTop: 12 }}>Run a comparison to see this assessment.</div></div>;
  return <section className={`verdict-panel ${result.guardian.verdict}`}>
    <div className="panel-heading"><div><h2 className="panel-title">{title}</h2><p className="panel-subtitle">Guardian: {result.guardian.verdict}</p></div><span className="score-number">{result.guardian.risk_score}<small>/100</small></span></div>
    <p className="explanation">{result.guardian.explanation}</p>
    <p className="section-caption">Measured end-to-end: {result.timings_ms.total} ms · {result.cortex.memories.length} memories</p>
  </section>;
}

export default function MemoryCenter() {
  const [data, setData] = useState(null);
  const [events, setEvents] = useState([]);
  const [eventId, setEventId] = useState("");
  const [comparison, setComparison] = useState(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState("");
  useEffect(() => {
    Promise.all([api.memories(), api.events({ limit: 50 })]).then(([memories, loginEvents]) => {
      setData(memories);
      setEvents(loginEvents.items);
      setEventId(loginEvents.items[0]?.event_id || "");
    }).catch((reason) => setError(reason.message));
  }, []);

  async function runComparison() {
    if (!eventId) return;
    setLoading(true);
    setError("");
    setComparison(null);
    try {
      setComparison(await api.compare(eventId));
    } catch (reason) {
      setError(reason.message);
    } finally {
      setLoading(false);
    }
  }

  if (error && !data) return <Notice error>{error}</Notice>;
  if (!data) return <Loading label="Connecting to the Hindsight memory bank…" />;
  return <div className="stack">
    {error && <Notice error>{error}</Notice>}
    <div className="dashboard-grid">
      <section className="panel">
        <div className="panel-heading"><div><h2 className="panel-title"><BrainCircuit size={15} style={{ verticalAlign: "-3px", marginRight: 6, color: "#45d6e8" }} />Shared memory bank</h2><p className="panel-subtitle">Live Hindsight memories from the configured bank</p></div><span className="mono">{data.bank_memories.length} records</span></div>
        {!data.bank_memories.length ? <div className="empty-state">No memories returned. Submit analyst feedback from an investigation to retain verified synthetic evidence.</div> :
          <div className="timeline">{data.bank_memories.map((memory, index) => <div className="timeline-item" key={memory.id || index}>
            <div className="timeline-marker"><Database size={13} /></div><div className="timeline-copy"><strong>{memory.type || "Hindsight memory"}</strong><p>{memory.text}</p><small>{memory.metadata?.action || "Shared bank"}{memory.metadata?.event_id ? ` · ${memory.metadata.event_id}` : ""}</small></div>
          </div>)}</div>}
      </section>
      <section className="panel">
        <div className="panel-heading"><div><h2 className="panel-title">Analyst learning timeline</h2><p className="panel-subtitle">SQLite audit paired with Hindsight retains</p></div></div>
        <IncidentTimeline items={data.analyst_timeline} />
      </section>
    </div>

    <section className="panel">
      <div className="panel-heading"><div><h2 className="panel-title"><ArrowDownUp size={15} style={{ verticalAlign: "-3px", marginRight: 6, color: "#45d6e8" }} />Memory ON / OFF comparison</h2><p className="panel-subtitle">Runs Guardian on the same synthetic login; timing is measured from each actual run.</p></div><Sparkles size={16} color="#f7bd62" /></div>
      <div className="filter-row">
        <select className="select-field" value={eventId} onChange={(event) => setEventId(event.target.value)} aria-label="Select event for comparison">
          {events.map((item) => <option value={item.event_id} key={item.event_id}>{item.event_id} · {item.employee} · {item.city}</option>)}
        </select>
        <button className="button" onClick={runComparison} disabled={loading || !eventId}>{loading ? <><span className="spinner" /> Comparing…</> : "Compare same login"}</button>
      </div>
      {comparison && <div className="comparison-grid">
        <Assessment title="Memory enabled" result={comparison.with_memory} />
        <Assessment title="Memory disabled" result={comparison.without_memory} />
      </div>}
    </section>
  </div>;
}
