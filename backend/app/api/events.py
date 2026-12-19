from fastapi import APIRouter
from app.models.schemas import AlertEvent
from app.services.event_engine import event_engine

router = APIRouter(tags=["Events & Alerts"])


@router.get("/events", response_model=list[AlertEvent])
def list_events():
    return event_engine.get_events()


@router.get("/events/active", response_model=list[AlertEvent])
def list_active_events():
    return event_engine.get_active_alerts()
