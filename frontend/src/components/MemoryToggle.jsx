import { BrainCircuit } from "lucide-react";

export default function MemoryToggle({ enabled, onChange, label = "Use Hindsight memory" }) {
  return (
    <label className="memory-toggle">
      <span className="memory-toggle-icon"><BrainCircuit size={17} /></span>
      <span><strong>{label}</strong><small>Recall verified history and corrections</small></span>
      <input type="checkbox" checked={enabled} onChange={(event) => onChange(event.target.checked)} />
      <span className="toggle-track" aria-hidden="true" />
    </label>
  );
}
