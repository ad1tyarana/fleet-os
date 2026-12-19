from fastapi import APIRouter
from config import NUM_VEHICLES
from app.models.schemas import FleetHealthResponse
from app.services.event_engine import event_engine
from app.services.replay_engine import get_replay_engine

router = APIRouter(tags=["Health"])


@router.get("/health", response_model=FleetHealthResponse)
def fleet_health():
    engine = get_replay_engine()
    total_vehicles = len(engine.vehicles) or NUM_VEHICLES
    alerts = event_engine.get_active_alerts()

    warning_vehicles: set[str] = set()
    critical_vehicles: set[str] = set()
    for alert in alerts:
        if alert["level"] == "danger":
            critical_vehicles.add(alert["vehicle"])
        else:
            warning_vehicles.add(alert["vehicle"])

    warning_only = warning_vehicles - critical_vehicles
    healthy = max(0, total_vehicles - len(warning_only | critical_vehicles))
    score = round((healthy / total_vehicles) * 100, 1) if total_vehicles else 100.0

    return {
        "fleet_health": score,
        "healthy": healthy,
        "warning": len(warning_only),
        "critical": len(critical_vehicles),
        "active_faults": len(alerts),
        "total_vehicles": total_vehicles,
    }
