import { Bell, LogOut, ShieldCheck } from "lucide-react";
import { useAuth } from "../auth/AuthContext.jsx";

export default function Navbar({ title, subtitle, health }) {
  const { user, signOut } = useAuth();
  const providersReady = health?.providers?.groq_configured && health?.providers?.hindsight_configured;
  return (
    <header className="topbar">
      <div className="topbar-heading">
        <p className="eyebrow">SECURITY OPERATIONS / {title.toUpperCase()}</p>
        <h1>{title}</h1>
        <p className="muted">{subtitle}</p>
      </div>
      <div className="topbar-actions">
        <div className={`service-status ${providersReady ? "ready" : "pending"}`}>
          <span className="pulse-dot" /> {providersReady ? "Providers configured" : "Provider setup needed"}
        </div>
        <button className="icon-button" aria-label="Notifications"><Bell size={18} /></button>
        <div className="operator-pill"><div className="operator-avatar">{(user?.name || "A")[0].toUpperCase()}</div><span>{user?.name || "Analyst"}</span>
          <button className="icon-button" onClick={signOut} aria-label="Sign out" title="Sign out"><LogOut size={14} /></button></div>
      </div>
      {health?.status === "ok" && !providersReady && (
        <div className="provider-note"><ShieldCheck size={14} /> Configure Groq and Hindsight credentials in backend environment variables.</div>
      )}
    </header>
  );
}