import { useEffect, useState } from "react";
import KPICard from "../components/KPICard";
import Layout from "../components/Layout";
import VehicleDetails from "../components/VehicleDetails";
import { fetchActiveEvents, fetchEvents, fetchHealth, fetchVehicles } from "../services/api";

const CATEGORIES = ["All", "Overspeed", "Low Fuel", "Engine Temperature", "OBD Fault"];

export default function Alerts() {
  const [health, setHealth] = useState(null);
  const [activeAlerts, setActiveAlerts] = useState([]);
  const [history, setHistory] = useState([]);
  const [vehicles, setVehicles] = useState([]);
  const [category, setCategory] = useState("All");
  const [selectedVehicleId, setSelectedVehicleId] = useState(null);

  useEffect(() => {
    let mounted = true;
    async function load() {
      const [hl, act, hist, veh] = await Promise.all([
        fetchHealth(), fetchActiveEvents(), fetchEvents(), fetchVehicles(),
      ]);
      if (!mounted) return;
      setHealth(hl); setActiveAlerts(act); setHistory(hist); setVehicles(veh);
    }
    load();
    const timer = setInterval(load, 2000);
    return () => { mounted = false; clearInterval(timer); };
  }, []);

  const visibleAlerts = category === "All" ? activeAlerts : activeAlerts.filter((a) => a.title === category);
  const selectedVehicle = vehicles.find((v) => v.vehicle_id === selectedVehicleId) || null;

  return (
    <Layout title="Alerts & Fault Management" subtitle="Real-time fault detection, hysteresis clearing, and event history">
      <div className="kpi-grid">
        <KPICard title="Fleet Health" value={health ? `${health.fleet_health}%` : "—"} color="#10b981" />
        <KPICard title="Healthy" value={health?.healthy} color="#3b82f6" />
        <KPICard title="Warning" value={health?.warning} color="#f59e0b" />
        <KPICard title="Critical" value={health?.critical} color="#ef4444" />
        <KPICard title="Active Alerts" value={activeAlerts.length} color="#8b5cf6" />
      </div>
      <div className="panel" style={{ display: "flex", flexWrap: "wrap", gap: 10 }}>
        {CATEGORIES.map((cat) => (
          <button key={cat} type="button" className={`pill-btn ${category === cat ? "active" : ""}`} onClick={() => setCategory(cat)}>
            {cat}
          </button>
        ))}
      </div>
      <div className="grid-2">
        <div className="panel">
          <div className="panel-title">Active Alerts ({visibleAlerts.length})</div>
          <div className="panel-subtitle">Click an alert to inspect the affected vehicle</div>
          <div className="alert-list">
            {visibleAlerts.map((alert, idx) => (
              <div key={`${alert.vehicle}-${alert.title}-${idx}`} className="alert-item" onClick={() => setSelectedVehicleId(alert.vehicle)}>
                <div>
                  <strong>{alert.vehicle}</strong> — {alert.title}
                  <div style={{ fontSize: "0.82rem", color: "var(--text-secondary)" }}>
                    {alert.message} · Priority: {alert.priority || "medium"} · {alert.time}
                  </div>
                </div>
                <span className={`badge badge-${alert.level}`}>{alert.level}</span>
              </div>
            ))}
          </div>
        </div>
        <VehicleDetails vehicle={selectedVehicle} />
      </div>
      <div className="panel">
        <div className="panel-title">Chronological Event Log ({history.length})</div>
        <div className="panel-subtitle">Raised incidents and automatic recovery events</div>
        <div className="table-wrap">
          <table>
            <thead><tr><th>Time</th><th>Vehicle</th><th>Event</th><th>Details</th><th>Level</th></tr></thead>
            <tbody>
              {history.slice(0, 30).map((ev, idx) => (
                <tr key={`${ev.vehicle}-${ev.time}-${idx}`} className="clickable" onClick={() => setSelectedVehicleId(ev.vehicle)}>
                  <td>{ev.time}</td><td><strong>{ev.vehicle}</strong></td><td>{ev.title}</td><td>{ev.message}</td>
                  <td><span className={`badge badge-${ev.level}`}>{ev.level}</span></td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      </div>
    </Layout>
  );
}
