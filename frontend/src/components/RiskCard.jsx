import { ArrowUpRight, ShieldAlert } from "lucide-react";

export default function RiskCard({ title, value, detail, tone = "cyan", icon: Icon = ShieldAlert }) {
  return (
    <article className={`metric-card tone-${tone}`}>
      <div className="metric-top"><span>{title}</span><span className="metric-icon"><Icon size={18} /></span></div>
      <div className="metric-value">{value}</div>
      <div className="metric-foot"><span>{detail}</span><ArrowUpRight size={14} /></div>
    </article>
  );
}
