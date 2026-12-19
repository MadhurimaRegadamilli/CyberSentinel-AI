import { NavLink } from "react-router-dom";
import {
  Activity,
  BrainCircuit,
  ClipboardList,
  LayoutDashboard,
  ScanSearch,
  Shield,
} from "lucide-react";

const links = [
  { to: "/", label: "Command Centre", icon: LayoutDashboard, end: true },
  { to: "/monitor", label: "Login Monitor", icon: Activity },
  { to: "/investigation", label: "Investigation", icon: ScanSearch },
  { to: "/memory", label: "Memory Centre", icon: BrainCircuit },
  { to: "/reports", label: "Incident Reports", icon: ClipboardList },
];

export default function Sidebar() {
  return (
    <aside className="sidebar">
      <div className="brand">
        <div className="brand-mark"><Shield size={21} /></div>
        <div><strong>CyberSentinel</strong><span>AI SECURITY OPERATIONS</span></div>
      </div>
      <div className="sidebar-label">WORKSPACE</div>
      <nav className="nav-list" aria-label="Main navigation">
        {links.map(({ to, label, icon: Icon, end }) => (
          <NavLink key={to} to={to} end={end} className={({ isActive }) => `nav-link ${isActive ? "active" : ""}`}>
            <Icon size={18} strokeWidth={1.8} /><span>{label}</span>
          </NavLink>
        ))}
      </nav>
      <div className="sidebar-foot">
        <span className="pulse-dot" /> Synthetic environment
        <small>Advisory only · no automated actions</small>
      </div>
    </aside>
  );
}
