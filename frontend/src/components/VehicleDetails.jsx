import { getVehicleStatus } from "../utils/status";

export default function VehicleDetails({ vehicle }) {
  if (!vehicle) {
    return (
      <div className="panel">
        <div className="panel-title">Vehicle Inspector</div>
        <p className="panel-subtitle">
          Select any vehicle row, map marker, or alert to inspect live telemetry.
        </p>
      </div>
    );
  }

  const status = getVehicleStatus(vehicle);
  return (
    <div className="panel">
      <div style={{ display: "flex", justifyContent: "space-between", alignItems: "center", marginBottom: 14 }}>
        <div>
          <div className="panel-title">{vehicle.vehicle_id}</div>
          <div className="panel-subtitle" style={{ marginBottom: 0 }}>
            {vehicle.driver} · {vehicle.start_city} → {vehicle.destination_city} ({vehicle.route_id})
          </div>
        </div>
        <span className={`badge badge-${status.toLowerCase()}`}>{status}</span>
      </div>
      <div className="detail-grid">
        <div className="detail-item"><span>Speed</span><strong>{vehicle.speed} km/h</strong></div>
        <div className="detail-item"><span>Engine RPM</span><strong>{vehicle.rpm} rpm</strong></div>
        <div className="detail-item"><span>Fuel Level</span><strong>{vehicle.fuel_level}%</strong></div>
        <div className="detail-item"><span>Engine Temp</span><strong>{vehicle.engine_temp} °C</strong></div>
        <div className="detail-item"><span>Odometer</span><strong>{vehicle.odometer} km</strong></div>
        <div className="detail-item"><span>OBD Fault Code</span><strong>{vehicle.obd_code || "None"}</strong></div>
        <div className="detail-item"><span>Weather / Road</span><strong>{vehicle.weather} · {vehicle.road_type}</strong></div>
        <div className="detail-item"><span>GPS</span><strong>{vehicle.latitude.toFixed(4)}, {vehicle.longitude.toFixed(4)}</strong></div>
      </div>
    </div>
  );
}
