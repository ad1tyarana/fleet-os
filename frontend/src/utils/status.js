export function getVehicleStatus(vehicle) {
  if (!vehicle) return "Healthy";
  const hasObd =
    vehicle.obd_code &&
    String(vehicle.obd_code).trim() !== "" &&
    String(vehicle.obd_code).toLowerCase() !== "none";

  if (vehicle.engine_temp > 102 || hasObd) return "Critical";
  if (vehicle.speed > 90 || vehicle.fuel_level < 15) return "Warning";
  return "Healthy";
}

export function getStatusColor(status) {
  if (status === "Critical") return "#ef4444";
  if (status === "Warning") return "#f59e0b";
  return "#10b981";
}
