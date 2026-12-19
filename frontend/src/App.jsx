import { lazy, Suspense, useEffect, useState } from "react";
import { Navigate, Outlet, Route, Routes, useLocation } from "react-router-dom";
import Sidebar from "./components/Sidebar.jsx";
import Navbar from "./components/Navbar.jsx";
import { api } from "./services/api.js";
import { Loading } from "./components/Notice.jsx";
import { useAuth } from "./auth/AuthContext.jsx";
import Login from "./pages/Login.jsx";

const Dashboard = lazy(() => import("./pages/Dashboard.jsx"));
const LoginMonitor = lazy(() => import("./pages/LoginMonitor.jsx"));
const Investigation = lazy(() => import("./pages/Investigation.jsx"));
const MemoryCenter = lazy(() => import("./pages/MemoryCenter.jsx"));
const IncidentReports = lazy(() => import("./pages/IncidentReports.jsx"));

const pageMeta = {
  "/": ["Security Command Centre", "Live overview of synthetic login activity and analyst investigations."],
  "/monitor": ["Login Monitor", "Review synthetic login events and launch a human-reviewed investigation."],
  "/investigation": ["Agent Investigation", "Trace the evidence handoff from Sentinel through Cortex to Guardian."],
  "/memory": ["Memory Centre", "Review Hindsight evidence, analyst learning, and memory-on/off comparisons."],
  "/reports": ["Incident Reports", "Audit investigation explanations and analyst-verified outcomes."],
};

function Shell() {
  const location = useLocation();
  const [health, setHealth] = useState(null);
  const [healthError, setHealthError] = useState("");
  const page = location.pathname.startsWith("/investigation")
    ? "/investigation"
    : location.pathname;
  const meta = pageMeta[page] || pageMeta["/"];
  useEffect(() => {
    api.health().then(setHealth).catch((error) => setHealthError(error.message));
  }, []);

  return (
    <div className="app-shell">
      <Sidebar />
      <div className="main-column">
        <Navbar title={meta[0]} subtitle={meta[1]} health={health} />
        {healthError && <div className="shell-error">{healthError}</div>}
        <main className="page-content"><Suspense fallback={<Loading />}><Outlet /></Suspense></main>
      </div>
    </div>
  );
}

export default function App() {
  const { user, checking } = useAuth();
  if (checking) return <Loading />;
  if (!user) return <Login />;
  return (
    <Routes>
      <Route element={<Shell />}>
        <Route index element={<Dashboard />} />
        <Route path="monitor" element={<LoginMonitor />} />
        <Route path="investigation" element={<Investigation />} />
        <Route path="investigation/:eventId" element={<Investigation />} />
        <Route path="investigation/:eventId/:investigationId" element={<Investigation />} />
        <Route path="memory" element={<MemoryCenter />} />
        <Route path="reports" element={<IncidentReports />} />
        <Route path="*" element={<Navigate to="/" replace />} />
      </Route>
    </Routes>
  );
}