import { useEffect, useState } from "react";
import FleetMap from "../components/FleetMap";
import KPICard from "../components/KPICard";
import Layout from "../components/Layout";
import { fetchActiveEvents, fetchAnalyticsOverview, fetchHealth, fetchVehicles } from "../services/api";

export default function Dashboard() {
  const [metrics, setMetrics] = useState(null);
  const [health, setHealth] = useState(null);
  const [vehicles, setVehicles] = useState([]);
  const [alerts, setAlerts] = useState([]);
  const [error, setError] = useState(null);

  useEffect(() => {
    let active = true;
    async function load() {
      try {
        const [ov, hl, vh, ev] = await Promise.all([
          fetchAnalyticsOverview(),
          fetchHealth(),
          fetchVehicles(),
          fetchActiveEvents(),
        ]);
        if (!active) return;
        setMetrics(ov);
        setHealth(hl);
        setVehicles(vh);
        setAlerts(ev);
        setError(null);
      } catch (err) {
        if (active) setError(err.message || "Unable to reach FleetOS API");
      }
    }
    load();
    const timer = setInterval(load, 3000);
    return () => { active = false; clearInterval(timer); };
  }, []);

  return (
    <Layout
      title="FleetOS Control Tower"
      subtitle="Real-time IoT telemetry, health scoring, and fault monitoring"
    >
      {error && <div className="error-banner">API error: {error}</div>}
      <div className="kpi-grid">
        <KPICard title="Fleet Health" value={health ? `${health.fleet_health}%` : "—"} subtitle={health ? `${health.healthy}/${health.total_vehicles} healthy` : ""} color="#10b981" />
        <KPICard title="Vehicles Online" value={metrics?.vehicles} subtitle="Active telemetry" color="#3b82f6" />
        <KPICard title="Trips Tracked" value={metrics?.trips} subtitle="Recorded journeys" color="#06b6d4" />
        <KPICard title="Avg Speed" value={metrics?.avg_speed != null ? `${metrics.avg_speed.toFixed(1)} km/h` : "—"} subtitle="Live average" color="#f59e0b" />
        <KPICard title="Avg Fuel" value={metrics?.fuel_remaining != null ? `${metrics.fuel_remaining.toFixed(1)}%` : "—"} subtitle="Tank average" color="#8b5cf6" />
        <KPICard title="Active Alerts" value={health?.active_faults ?? alerts.length} subtitle="Needs attention" color="#ef4444" />
      </div>
      <div className="grid-2">
        <div className="panel">
          <div className="panel-title">Live Fleet Map (Delhi NCR)</div>
          <div className="panel-subtitle">Markers update every 3 seconds from FastAPI</div>
          <FleetMap vehicles={vehicles} />
        </div>
        <div className="panel">
          <div className="panel-title">Active Incidents ({alerts.length})</div>
          <div className="panel-subtitle">Live alerts from EventEngine</div>
          <div className="alert-list">
            {alerts.slice(0, 8).map((alert, idx) => (
              <div key={`${alert.vehicle}-${alert.title}-${idx}`} className="alert-item">
                <div>
                  <strong>{alert.vehicle}</strong> · {alert.title}
                  <div style={{ fontSize: "0.8rem", color: "var(--text-secondary)" }}>
                    {alert.message} · {alert.time}
                  </div>
                </div>
                <span className={`badge badge-${alert.level}`}>{alert.level}</span>
              </div>
            ))}
          </div>
        </div>
      </div>
    </Layout>
  );
}
