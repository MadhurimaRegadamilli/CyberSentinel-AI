import { useEffect, useState } from "react";
import { AlertTriangle, ArrowLeft, BrainCircuit, MapPin, Play, RotateCcw, ShieldCheck } from "lucide-react";
import { Link, useNavigate, useParams } from "react-router-dom";
import AgentWorkflow from "../components/AgentWorkflow.jsx";
import MemoryToggle from "../components/MemoryToggle.jsx";
import { Loading, Notice } from "../components/Notice.jsx";
import { api } from "../services/api.js";

export default function Investigation() {
  const { eventId, investigationId } = useParams();
  const navigate = useNavigate();
  const [event, setEvent] = useState(null);
  const [events, setEvents] = useState([]);
  const [result, setResult] = useState(null);
  const [memoryEnabled, setMemoryEnabled] = useState(true);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState("");
  const [feedbackMessage, setFeedbackMessage] = useState("");
  const [feedbackError, setFeedbackError] = useState("");
  const [action, setAction] = useState("confirmed");
  const [outcome, setOutcome] = useState("");
  const [note, setNote] = useState("");

  useEffect(() => {
    api.events({ limit: 50 }).then((response) => setEvents(response.items)).catch((reason) => setError(reason.message));
  }, []);

  useEffect(() => {
    if (!eventId) {
      setEvent(null);
      return;
    }
    api.event(eventId).then(setEvent).catch((reason) => setError(reason.message));
  }, [eventId]);

  useEffect(() => {
    if (!investigationId) return;
    api.investigation(investigationId).then((response) => {
      setResult(response);
      setEvent(response.event);
      setMemoryEnabled(response.memory_enabled);
    }).catch((reason) => setError(reason.message));
  }, [investigationId]);

  async function runInvestigation() {
    if (!event) return;
    setError("");
    setFeedbackMessage("");
    setLoading(true);
    try {
      const response = await api.investigate(event.event_id, memoryEnabled);
      setResult(response);
      navigate(`/investigation/${event.event_id}/${response.investigation_id}`, { replace: true });
    } catch (reason) {
      setError(reason.message);
    } finally {
      setLoading(false);
    }
  }

  async function submitFeedback(eventObject) {
    eventObject.preventDefault();
    if (!result) return;
    setFeedbackError("");
    setFeedbackMessage("");
    try {
      await api.feedback(result.investigation_id, {
        action,
        verified_outcome: action === "outdated" ? null : outcome || null,
        note,
      });
      setFeedbackMessage("Feedback saved in SQLite and retained in the shared Hindsight bank.");
      setNote("");
    } catch (reason) {
      setFeedbackError(reason.message);
    }
  }

  if (error && !event && !events.length) return <Notice error>{error}</Notice>;
  if (!eventId) {
    if (!events.length) return <Loading label="Loading available events…" />;
    return <div className="stack">
      <div className="page-heading"><div><h2 className="section-title">Choose a synthetic login</h2><p className="section-caption">No employee data or live network events are ingested.</p></div><Link className="button-quiet" to="/monitor"><ArrowLeft size={13} /> Login monitor</Link></div>
      <div className="event-grid">{events.slice(0, 10).map((item) => <article className="event-card" key={item.event_id}>
        <div><h3>{item.employee}</h3><p className="mono">{item.event_id} · {item.city} · {item.device}</p></div>
        <Link className="button" to={`/investigation/${item.event_id}`}>Select</Link>
      </article>)}</div>
    </div>;
  }
  if (!event) return <Loading label="Loading login event…" />;

  return <div className="stack">
    {error && <Notice error>{error}</Notice>}
    {feedbackMessage && <Notice>{feedbackMessage}</Notice>}
    {feedbackError && <Notice error>{feedbackError}</Notice>}
    <section className="panel">
      <div className="panel-heading">
        <div><h2 className="panel-title">{event.employee} <span className="mono">· {event.event_id}</span></h2><p className="panel-subtitle">{new Date(event.timestamp).toLocaleString()} · synthetic login · {event.ip_address}</p></div>
        <span className={`risk-badge ${event.risk_band || "low"}`}>Sentinel signal · {event.sentinel_signal ?? "—"}</span>
      </div>
      <div className="event-meta">
        <span><MapPin size={12} style={{ verticalAlign: "-2px" }} /> {event.city}</span>
        <span><BrainCircuit size={12} style={{ verticalAlign: "-2px" }} /> {event.device}</span>
        <span><ShieldCheck size={12} style={{ verticalAlign: "-2px" }} /> {String(event.hour).padStart(2, "0")}:00 UTC</span>
      </div>
      <div className="subtle-separator" />
      <div className="row-actions" style={{ alignItems: "center", justifyContent: "space-between" }}>
        <MemoryToggle enabled={memoryEnabled} onChange={setMemoryEnabled} />
        <button className="button" onClick={runInvestigation} disabled={loading}>{loading ? <><span className="spinner" /> Investigating…</> : <><Play size={14} /> Run investigation</>}</button>
      </div>
      <p className="section-caption" style={{ marginTop: 10 }}>Recommendations are advisory; all decisions remain with a human analyst.</p>
    </section>

    {result && <>
      <section className="panel">
        <div className="panel-heading"><div><h2 className="panel-title">Agent handoff</h2><p className="panel-subtitle">Sequential output from the actual investigation run</p></div><span className="mono">{result.timings_ms.total} ms total</span></div>
        <AgentWorkflow result={result} />
      </section>
      <div className="investigation-grid">
        <div className="detail-stack">
          <section className={`verdict-panel ${result.guardian.verdict}`}>
            <div className="verdict-top"><div><p className="eyebrow">GUARDIAN · HUMAN-REVIEW ASSESSMENT</p><span className={`risk-badge ${result.guardian.verdict}`}>{result.guardian.verdict} risk</span></div><div className="score-number">{result.guardian.risk_score}<small> / 100</small></div></div>
            <p className="explanation">{result.guardian.explanation}</p>
            <strong className="section-caption">Recommended defensive review</strong>
            <ul className="actions-list">{result.guardian.recommended_actions.map((item, index) => <li key={`${index}-${item}`}>{item}</li>)}</ul>
            <div className="human-review"><AlertTriangle size={14} /> No account action is taken. Verify the evidence and decide next steps manually.</div>
          </section>
          <section className="panel">
            <div className="panel-heading"><div><h2 className="panel-title">Sentinel findings</h2><p className="panel-subtitle">Current login compared with supplied synthetic baseline</p></div><span className="mono">{result.timings_ms.sentinel} ms</span></div>
            {result.sentinel.reasons.length ? <ul className="finding-list">{result.sentinel.reasons.map((item) => <li key={item}>{item}</li>)}</ul> : <p className="section-caption">No deviations from the available synthetic profile.</p>}
          </section>
          <section className="panel">
            <div className="panel-heading"><div><h2 className="panel-title">Cortex historical context</h2><p className="panel-subtitle">Hindsight recall and reflect</p></div><span className="mono">{result.timings_ms.cortex} ms</span></div>
            {!result.cortex.enabled ? <p className="section-caption">Memory was disabled for this run.</p> : <>
              <p className="explanation">{result.cortex.reflection || "Hindsight returned no reflection text."}</p>
              {result.cortex.memories.length ? <ul className="finding-list">{result.cortex.memories.map((item) => <li key={item.id}>{item.text}</li>)}</ul> : <p className="section-caption">No matching historical memories were returned.</p>}
            </>}
          </section>
        </div>
        <div className="detail-stack">
          <section className="panel">
            <div className="panel-heading"><div><h2 className="panel-title">Analyst feedback</h2><p className="panel-subtitle">Verified feedback is persisted and retained for future assessments.</p></div><RotateCcw size={15} color="#f7bd62" /></div>
            <form className="feedback-form" onSubmit={submitFeedback}>
              <select className="select-field" style={{ width: "100%" }} value={action} onChange={(eventObject) => setAction(eventObject.target.value)}>
                <option value="confirmed">Confirm assessment</option><option value="corrected">Correct assessment</option><option value="outdated">Mark prior memory outdated</option>
              </select>
              {action !== "outdated" && <select className="select-field" style={{ width: "100%" }} value={outcome} onChange={(eventObject) => setOutcome(eventObject.target.value)} required>
                <option value="">Select verified outcome…</option><option value="legitimate">Legitimate login</option><option value="attack">Confirmed attack (synthetic label)</option>
              </select>}
              <textarea className="textarea-field" value={note} onChange={(eventObject) => setNote(eventObject.target.value)} placeholder="Add analyst rationale or correction…" minLength={3} maxLength={1000} required />
              <button className="button-secondary" type="submit">Save feedback &amp; retain memory</button>
            </form>
          </section>
          <section className="panel">
            <h2 className="panel-title">Measured phase latency</h2>
            {Object.entries(result.timings_ms).map(([name, value]) => <div className="risk-row" style={{ gridTemplateColumns: "85px 1fr 52px", marginTop: 13 }} key={name}>
              <span style={{ textTransform: "capitalize" }}>{name}</span><div className="risk-track"><div className="risk-fill low" style={{ width: `${result.timings_ms.total ? Math.min(100, (value / result.timings_ms.total) * 100) : 0}%` }} /></div><strong className="risk-count">{value} ms</strong>
            </div>)}
          </section>
        </div>
      </div>
    </>}
  </div>;
}
