import { ArrowUpRight, CheckCircle2, Clock3, RotateCcw } from "lucide-react";

export default function IncidentTimeline({ items = [] }) {
  if (!items.length) return <div className="empty-state">No analyst learning events yet. Submit feedback on an investigation to build the memory timeline.</div>;
  return (
    <div className="timeline">
      {items.map((item, index) => (
        <div className="timeline-item" key={item.feedback_id || `${item.event_id}-${index}`}>
          <div className={`timeline-marker ${item.action === "corrected" ? "corrected" : ""}`}>
            {item.action === "corrected" ? <RotateCcw size={14} /> : <CheckCircle2 size={14} />}
          </div>
          <div className="timeline-copy">
            <strong>{item.action === "outdated" ? "Memory marked outdated" : `Outcome ${item.action}`}</strong>
            <p>{item.event_id} {item.verified_outcome ? `· ${item.verified_outcome}` : ""}{item.note ? ` · ${item.note}` : ""}</p>
            <small><Clock3 size={12} /> {new Date(item.created_at).toLocaleString()}</small>
          </div>
          <ArrowUpRight size={15} className="timeline-arrow" />
        </div>
      ))}
    </div>
  );
}
