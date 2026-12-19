from typing import Optional
from fastapi import APIRouter, HTTPException, Query
import numpy as np
from app.models.schemas import VehicleDetail, VehicleTelemetry
from app.services.event_engine import event_engine
from app.services.replay_engine import get_replay_engine

router = APIRouter(tags=["Vehicles"])


@router.get("/vehicles", response_model=list[VehicleTelemetry])
def get_vehicles(
    route_id: Optional[str] = Query(default=None),
    search: Optional[str] = Query(default=None),
):
    engine = get_replay_engine()
    latest = engine.get_current_frame().copy()
    event_engine.evaluate_frame(latest)

    if route_id and route_id != "All":
        latest = latest[latest["route_id"] == route_id]
    if search:
        term = search.lower()
        mask = (
            latest["vehicle_id"].astype(str).str.lower().str.contains(term, na=False)
            | latest["driver"].astype(str).str.lower().str.contains(term, na=False)
        )
        latest = latest[mask]

    latest = latest.drop(columns=["trip_distance", "fuel_consumed", "trip_avg_speed"], errors="ignore")
    latest["timestamp"] = latest["timestamp"].astype(str)
    latest["harsh_brake"] = latest["harsh_brake"].astype(bool)
    latest["rapid_acceleration"] = latest["rapid_acceleration"].astype(bool)
    latest["refueled"] = latest["refueled"].astype(bool)
    latest["idle_time"] = latest["idle_time"].astype(int)
    latest["rpm"] = latest["rpm"].astype(int)

    records = latest.to_dict(orient="records")
    for rec in records:
        obd = rec.get("obd_code")
        if obd is None or (isinstance(obd, float) and np.isnan(obd)) or str(obd).strip() in {"", "None", "nan"}:
            rec["obd_code"] = None
        else:
            rec["obd_code"] = str(obd).strip()
    return records


@router.get("/vehicles/{vehicle_id}", response_model=VehicleDetail)
def get_vehicle(vehicle_id: str):
    engine = get_replay_engine()
    current = engine.get_current_frame().copy().replace({np.nan: None})
    matched = current[current["vehicle_id"] == vehicle_id]
    if matched.empty:
        raise HTTPException(status_code=404, detail=f"Vehicle '{vehicle_id}' not found")

    row = matched.iloc[0]
    obd = row["obd_code"]
    obd_clean = None if obd is None or str(obd).strip() in {"", "None", "nan"} else str(obd)
    return {
        "vehicle": str(row["vehicle_id"]),
        "driver": str(row["driver"]),
        "route": str(row["route_id"]),
        "speed": int(row["speed"]),
        "fuel": float(row["fuel_level"]),
        "engine_temp": float(row["engine_temp"]),
        "rpm": int(row["rpm"]),
        "obd_code": obd_clean,
        "latitude": float(row["latitude"]),
        "longitude": float(row["longitude"]),
        "timestamp": str(row["timestamp"]),
    }
