import { CircleMarker, MapContainer, Popup, TileLayer } from "react-leaflet";
import { getStatusColor, getVehicleStatus } from "../utils/status";

const DELHI_NCR_CENTER = [28.6139, 77.209];

export default function FleetMap({ vehicles, selectedVehicleId, onSelectVehicle }) {
  return (
    <div className="map-container">
      <MapContainer center={DELHI_NCR_CENTER} zoom={10} style={{ height: "100%", width: "100%" }}>
        <TileLayer
          attribution="&copy; OpenStreetMap contributors"
          url="https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png"
        />
        {vehicles.map((vehicle) => {
          const status = getVehicleStatus(vehicle);
          const color = getStatusColor(status);
          const isSelected = vehicle.vehicle_id === selectedVehicleId;
          return (
            <CircleMarker
              key={vehicle.vehicle_id}
              center={[vehicle.latitude, vehicle.longitude]}
              radius={isSelected ? 10 : 6}
              pathOptions={{
                color: isSelected ? "#ffffff" : color,
                fillColor: color,
                fillOpacity: 0.9,
                weight: isSelected ? 3 : 1.5,
              }}
              eventHandlers={{ click: () => onSelectVehicle?.(vehicle.vehicle_id) }}
            >
              <Popup>
                <div style={{ color: "#0f172a", minWidth: 160 }}>
                  <strong>{vehicle.vehicle_id}</strong> ({status})<br />
                  Driver: {vehicle.driver}<br />
                  Route: {vehicle.route_id}<br />
                  Speed: {vehicle.speed} km/h | Fuel: {vehicle.fuel_level}%
                </div>
              </Popup>
            </CircleMarker>
          );
        })}
      </MapContainer>
    </div>
  );
}
