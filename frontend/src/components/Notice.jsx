export function Notice({ children, error = false }) {
  return <div className={`notice ${error ? "notice-error" : ""}`} role={error ? "alert" : "status"}>{children}</div>;
}

export function Loading({ label = "Loading security data…" }) {
  return <div className="loading"><span className="spinner" />{label}</div>;
}
