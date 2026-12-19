from functools import lru_cache
from fastapi import APIRouter
from app.models.schemas import DashboardSummary, FleetAnalyticsOverview
from app.services.replay_engine import get_replay_engine
from app.utils.metrics import fleet_metrics

router = APIRouter(prefix="/analytics", tags=["Analytics"])


@lru_cache(maxsize=1)
def _get_stable_metrics() -> dict:
    return fleet_metrics(get_replay_engine().df)


@router.get("/overview", response_model=FleetAnalyticsOverview)
def overview():
    current = get_replay_engine().get_current_frame()
    live = fleet_metrics(current)
    stable = _get_stable_metrics()
    live["driver_ratings"] = stable["driver_ratings"]
    live["vehicle_health"] = stable["vehicle_health"]
    live["top_fuel_consumers"] = stable["top_fuel_consumers"]
    live["fault_prone_vehicles"] = stable["fault_prone_vehicles"]
    live["trips"] = stable["trips"]
    return live


@router.get("/dashboard", response_model=DashboardSummary)
def dashboard():
    current = get_replay_engine().get_current_frame()
    stable = _get_stable_metrics()
    active_faults = int(
        current["obd_code"].fillna("").astype(str).str.strip()
        .loc[lambda s: ~s.isin(["", "None", "nan"])].shape[0]
    )
    return {
        "vehicles": int(len(current)),
        "trips": stable["trips"],
        "avg_speed": round(float(current["speed"].mean()), 2),
        "active_faults": active_faults,
        "fuel_remaining": round(float(current["fuel_level"].mean()), 2),
        "avg_engine_temp": round(float(current["engine_temp"].mean()), 2),
    }
