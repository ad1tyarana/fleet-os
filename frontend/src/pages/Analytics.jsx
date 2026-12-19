import { useEffect, useState } from "react";
import { Bar, BarChart, CartesianGrid, Cell, Pie, PieChart, ResponsiveContainer, Tooltip, XAxis, YAxis } from "recharts";
import KPICard from "../components/KPICard";
import Layout from "../components/Layout";
import { fetchAnalyticsOverview } from "../services/api";

const STATUS_COLORS = { Healthy: "#10b981", Warning: "#f59e0b", Critical: "#ef4444" };

export default function Analytics() {
  const [data, setData] = useState(null);

  useEffect(() => {
    let active = true;
    async function load() {
      const res = await fetchAnalyticsOverview();
      if (active) setData(res);
    }
    load();
    const timer = setInterval(load, 5000);
    return () => { active = false; clearInterval(timer); };
  }, []);

  return (
    <Layout title="Fleet Analytics" subtitle="Route utilization, OBD fault distributions, driver scorecards, and health">
      {!data ? (
        <div className="panel">Loading fleet analytics...</div>
      ) : (
        <>
          <div className="kpi-grid">
            <KPICard title="Vehicles" value={data.vehicles} color="#3b82f6" />
            <KPICard title="Total Trips" value={data.trips} color="#10b981" />
            <KPICard title="Max Speed" value={`${data.max_speed} km/h`} color="#f59e0b" />
            <KPICard title="Avg Temp" value={`${data.avg_engine_temp} °C`} color="#06b6d4" />
            <KPICard title="Active OBD Faults" value={data.active_faults} color="#ef4444" />
          </div>
          <div className="grid-equal">
            <div className="panel">
              <div className="panel-title">Status Distribution</div>
              <div style={{ height: 260 }}>
                <ResponsiveContainer width="100%" height="100%">
                  <PieChart>
                    <Pie data={data.status_distribution} dataKey="count" nameKey="status" cx="50%" cy="50%" outerRadius={88} label>
                      {data.status_distribution.map((e) => (
                        <Cell key={e.status} fill={STATUS_COLORS[e.status] || "#3b82f6"} />
                      ))}
                    </Pie>
                    <Tooltip />
                  </PieChart>
                </ResponsiveContainer>
              </div>
            </div>
            <div className="panel">
              <div className="panel-title">Route Utilization</div>
              <div style={{ height: 260 }}>
                <ResponsiveContainer width="100%" height="100%">
                  <BarChart data={data.route_distribution}>
                    <CartesianGrid strokeDasharray="3 3" stroke="rgba(148,163,184,0.15)" />
                    <XAxis dataKey="route" stroke="#94a3b8" /><YAxis stroke="#94a3b8" /><Tooltip />
                    <Bar dataKey="count" fill="#3b82f6" radius={[6, 6, 0, 0]} />
                  </BarChart>
                </ResponsiveContainer>
              </div>
            </div>
          </div>
          <div className="grid-equal">
            <div className="panel">
              <div className="panel-title">Top Driver Scorecards</div>
              <div className="table-wrap">
                <table>
                  <thead><tr><th>Driver</th><th>Trips</th><th>Score</th><th>Rating</th></tr></thead>
                  <tbody>
                    {data.driver_ratings.map((d) => (
                      <tr key={d.driver}><td><strong>{d.driver}</strong></td><td>{d.trips}</td><td>{d.rating}/100</td><td style={{ color: "#fbbf24" }}>{d.stars}</td></tr>
                    ))}
                  </tbody>
                </table>
              </div>
            </div>
            <div className="panel">
              <div className="panel-title">Most Fault-Prone Vehicles</div>
              <div className="table-wrap">
                <table>
                  <thead><tr><th>Vehicle</th><th>Driver</th><th>Faults</th><th>Latest</th><th>Severity</th></tr></thead>
                  <tbody>
                    {data.fault_prone_vehicles.map((f) => (
                      <tr key={f.vehicle_id}>
                        <td><strong>{f.vehicle_id}</strong></td><td>{f.driver}</td><td>{f.fault_count}</td><td>{f.latest_fault}</td>
                        <td><span className={`badge ${f.severity === "High" ? "badge-critical" : f.severity === "Medium" ? "badge-warning" : "badge-healthy"}`}>{f.severity}</span></td>
                      </tr>
                    ))}
                  </tbody>
                </table>
              </div>
            </div>
          </div>
        </>
      )}
    </Layout>
  );
}
