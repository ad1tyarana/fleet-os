import { NavLink } from "react-router-dom";
import { Activity, AlertTriangle, BarChart3, LayoutDashboard, Truck } from "lucide-react";

const NAV_ITEMS = [
  { to: "/", label: "Overview", icon: LayoutDashboard },
  { to: "/vehicles", label: "Live Vehicles", icon: Truck },
  { to: "/alerts", label: "Alerts & Faults", icon: AlertTriangle },
  { to: "/analytics", label: "Analytics", icon: BarChart3 },
];

export default function Layout({ title, subtitle, children }) {
  return (
    <div className="app-shell">
      <aside className="sidebar">
        <div className="brand">
          <div className="brand-badge">FO</div>
          <div>
            <div className="brand-title">FleetOS</div>
            <div className="brand-sub">Connected Telematics</div>
          </div>
        </div>
        <nav className="nav-links">
          {NAV_ITEMS.map(({ to, label, icon: Icon }) => (
            <NavLink
              key={to}
              to={to}
              end={to === "/"}
              className={({ isActive }) => `nav-link ${isActive ? "active" : ""}`}
            >
              <Icon size={18} />
              <span>{label}</span>
            </NavLink>
          ))}
        </nav>
        <div className="sidebar-footer">
          <div style={{ display: "flex", alignItems: "center", gap: 6, marginBottom: 4 }}>
            <Activity size={14} color="#34d399" />
            <strong style={{ color: "#e2e8f0" }}>Telemetry Stream</strong>
          </div>
          Polling FastAPI REST endpoints live.
        </div>
      </aside>
      <div className="main-area">
        <header className="topbar">
          <strong>{title}</strong>
          <div className="live-pill">
            <span className="live-dot" />
            Live Simulation Active
          </div>
        </header>
        <main className="page-content">
          {(title || subtitle) && (
            <div className="page-header">
              {title && <h1>{title}</h1>}
              {subtitle && <p>{subtitle}</p>}
            </div>
          )}
          {children}
        </main>
      </div>
    </div>
  );
}
