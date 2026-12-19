from contextlib import asynccontextmanager
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from config import ALLOWED_ORIGINS
from app.api.analytics import router as analytics_router
from app.api.events import router as events_router
from app.api.health import router as health_router
from app.api.vehicles import router as vehicles_router
from app.services.replay_engine import get_replay_engine


@asynccontextmanager
async def lifespan(_app: FastAPI):
    engine = get_replay_engine()
    engine.start()
    try:
        yield
    finally:
        engine.stop()


app = FastAPI(
    title="FleetOS API",
    description="Connected Vehicle Fleet Tracking, Telemetry Simulation & Alerting REST API",
    version="2.0.0",
    lifespan=lifespan,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=ALLOWED_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(vehicles_router)
app.include_router(events_router)
app.include_router(health_router)
app.include_router(analytics_router)


@app.get("/", tags=["Status"])
def home():
    return {"status": "Backend Running", "service": "FleetOS API", "version": "2.0.0"}
