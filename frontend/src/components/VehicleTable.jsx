import { getVehicleStatus } from "../utils/status";

export default function VehicleTable({ vehicles, selectedVehicleId, onSelectVehicle }) {
  return (
    <div className="panel">
      <div className="panel-title">Fleet Telemetry Table ({vehicles.length})</div>
      <div className="panel-subtitle">Click a row to focus on the map and inspect diagnostics</div>
      <div className="table-wrap">
        <table>
          <thead>
            <tr>
              <th>Vehicle</th><th>Driver</th><th>Route</th><th>Speed</th>
              <th>Fuel</th><th>Temp</th><th>OBD</th><th>Status</th>
            </tr>
          </thead>
          <tbody>
            {vehicles.map((v) => {
              const status = getVehicleStatus(v);
              return (
                <tr
                  key={v.vehicle_id}
                  className={`clickable ${v.vehicle_id === selectedVehicleId ? "selected-row" : ""}`}
                  onClick={() => onSelectVehicle(v.vehicle_id)}
                >
                  <td><strong>{v.vehicle_id}</strong></td>
                  <td>{v.driver}</td>
                  <td>{v.route_id}</td>
                  <td>{v.speed} km/h</td>
                  <td>{v.fuel_level}%</td>
                  <td>{v.engine_temp}°C</td>
                  <td>{v.obd_code || "None"}</td>
                  <td><span className={`badge badge-${status.toLowerCase()}`}>{status}</span></td>
                </tr>
              );
            })}
          </tbody>
        </table>
      </div>
    </div>
  );
}
