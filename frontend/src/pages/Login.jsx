import { useState } from "react";
import { useAuth } from "../auth/AuthContext.jsx";

export default function Login() {
  const { signIn, register } = useAuth();
  const [mode, setMode] = useState("login");
  const [name, setName] = useState("");
  const [email, setEmail] = useState("");
  const [password, setPassword] = useState("");
  const [show, setShow] = useState(false);
  const [error, setError] = useState("");
  const [busy, setBusy] = useState(false);
  const creating = mode === "register";

  async function submit(event) {
    event.preventDefault();
    setError("");
    setBusy(true);
    try {
      if (creating) await register(name, email, password);
      else await signIn(email, password);
    } catch (err) {
      setError(err.message);
    } finally {
      setBusy(false);
    }
  }

  return (
    <div className="login-page">
      <section className="login-hero">
        <div className="login-brand"><span className="login-mark">CS</span><div><strong>CyberSentinel</strong><small>SECURITY OPERATIONS</small></div></div>
        <p className="login-eyebrow">TEAM ACCESS</p>
        <h1>Security activity,<br />in context.</h1>
        <p className="login-copy">Sign in to review synthetic login activity, investigate signals, and record analyst feedback.</p>
        <ol className="login-steps"><li>Review login activity</li><li>Trace agent findings</li><li>Inspect Hindsight memories</li></ol>
        <p className="login-note"><b>SYNTHETIC ENVIRONMENT</b><br />Agent findings are advisory and require human review.</p>
      </section>
      <section className="login-panel">
        <form className="login-card" onSubmit={submit} noValidate>
          <h2>{creating ? "Create account" : "Sign in"}</h2>
          <p className="muted">{creating ? "Set up your CyberSentinel analyst account." : "Use your assigned CyberSentinel account."}</p>
          {creating && (<><label htmlFor="name">FULL NAME</label>
            <input id="name" value={name} onChange={(e) => setName(e.target.value)} autoComplete="name" required /></>)}
          <label htmlFor="email">WORK EMAIL</label>
          <input id="email" type="email" value={email} onChange={(e) => setEmail(e.target.value)} placeholder="analyst@company.com" autoComplete="email" required />
          <label htmlFor="password">PASSWORD</label>
          <div className="login-password">
            <input id="password" type={show ? "text" : "password"} value={password} onChange={(e) => setPassword(e.target.value)}
              autoComplete={creating ? "new-password" : "current-password"} minLength={creating ? 8 : undefined} required />
            <button type="button" onClick={() => setShow(!show)}>{show ? "Hide" : "Show"}</button>
          </div>
          {creating && <small className="muted">At least 8 characters.</small>}
          {error && <div className="login-error" role="alert">{error}</div>}
          <button className="login-submit" disabled={busy || !email || !password || (creating && !name)}>
            {busy ? "Please wait…" : creating ? "Create account" : "Sign in"}
          </button>
          <div className="login-switch">
            {creating ? "Already have an account?" : "New to this workspace?"}{" "}
            <button type="button" onClick={() => { setMode(creating ? "login" : "register"); setError(""); }}>
              {creating ? "Sign in" : "Create an account"}
            </button>
          </div>
          <small className="muted">Passwords are stored as one-way hashes.</small>
        </form>
      </section>
    </div>
  );
}