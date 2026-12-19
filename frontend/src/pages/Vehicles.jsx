import { useEffect, useState } from "react";
import FleetMap from "../components/FleetMap";
import KPICard from "../components/KPICard";
import Layout from "../components/Layout";
import VehicleDetails from "../components/VehicleDetails";
import VehicleTable from "../components/VehicleTable";
import { fetchVehicles } from "../services/api";
import { getVehicleStatus } from "../utils/status";

export default function Vehicles() {
  const [vehicles, setVehicles] = useState([]);
  const [selectedVehicleId, setSelectedVehicleId] = useState(null);
  const [search, setSearch] = useState("");
  const [routeFilter, setRouteFilter] = useState("All");
  const [statusFilter, setStatusFilter] = useState("All");

  useEffect(() => {
    let active = true;
    async function load() {
      const data = await fetchVehicles();
      if (active) setVehicles(data);
    }
    load();
    const timer = setInterval(load, 3000);
    return () => { active = false; clearInterval(timer); };
  }, []);

  const healthyCount = vehicles.filter((v) => getVehicleStatus(v) === "Healthy").length;
  const warningCount = vehicles.filter((v) => getVehicleStatus(v) === "Warning").length;
  const criticalCount = vehicles.filter((v) => getVehicleStatus(v) === "Critical").length;
  const avgSpeed = vehicles.length
    ? (vehicles.reduce((sum, v) => sum + v.speed, 0) / vehicles.length).toFixed(1)
    : "0.0";

  const filteredVehicles = vehicles.filter((v) => {
    const status = getVehicleStatus(v);
    const term = search.toLowerCase();
    return (
      (v.vehicle_id.toLowerCase().includes(term) || v.driver.toLowerCase().includes(term)) &&
      (routeFilter === "All" || v.route_id === routeFilter) &&
      (statusFilter === "All" || status === statusFilter)
    );
  });

  const selectedVehicle = vehicles.find((v) => v.vehicle_id === selectedVehicleId) || null;

  return (
    <Layout title="Fleet Vehicles" subtitle="Inspect live GPS locations, speed, fuel, and OBD diagnostics">
      <div className="kpi-grid">
        <KPICard title="Total Online" value={vehicles.length} color="#3b82f6" />
        <KPICard title="Healthy" value={healthyCount} color="#10b981" />
        <KPICard title="Warnings" value={warningCount} color="#f59e0b" />
        <KPICard title="Critical" value={criticalCount} color="#ef4444" />
        <KPICard title="Avg Speed" value={`${avgSpeed} km/h`} color="#06b6d4" />
      </div>
      <div className="panel">
        <div className="panel-title">Live GPS Network Map</div>
        <div className="panel-subtitle">Click a marker to inspect vehicle diagnostics</div>
        <FleetMap vehicles={filteredVehicles} selectedVehicleId={selectedVehicleId} onSelectVehicle={setSelectedVehicleId} />
      </div>
      <div className="panel filters-bar">
        <input className="input" placeholder="Search vehicle ID or driver..." value={search} onChange={(e) => setSearch(e.target.value)} />
        <select className="select" value={routeFilter} onChange={(e) => setRouteFilter(e.target.value)}>
          <option value="All">All Routes</option>
          <option value="R01">R01 · Delhi → Gurugram</option>
          <option value="R02">R02 · Delhi → Noida</option>
          <option value="R03">R03 · Delhi → Ghaziabad</option>
          <option value="R04">R04 · Delhi → Faridabad</option>
          <option value="R05">R05 · Delhi → Sonipat</option>
        </select>
        <select className="select" value={statusFilter} onChange={(e) => setStatusFilter(e.target.value)}>
          <option value="All">All Statuses</option>
          <option value="Healthy">Healthy</option>
          <option value="Warning">Warning</option>
          <option value="Critical">Critical</option>
        </select>
      </div>
      <div className="grid-2">
        <VehicleTable vehicles={filteredVehicles} selectedVehicleId={selectedVehicleId} onSelectVehicle={setSelectedVehicleId} />
        <VehicleDetails vehicle={selectedVehicle} />
      </div>
    </Layout>
  );
}
