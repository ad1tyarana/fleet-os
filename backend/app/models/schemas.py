"""Pydantic response models defining FleetOS REST API contracts."""

from typing import Optional
from pydantic import BaseModel, Field


class VehicleTelemetry(BaseModel):
    timestamp: str
    start_city: str
    destination_city: str
    vehicle_id: str
    driver: str
    trip_id: str
    route_id: str
    latitude: float
    longitude: float
    speed: float
    fuel_level: float
    engine_temp: float
    rpm: int
    odometer: float
    ignition: str
    obd_code: Optional[str] = None
    harsh_brake: bool
    rapid_acceleration: bool
    idle_time: int
    weather: str
    road_type: str
    refueled: bool = False


class VehicleDetail(BaseModel):
    vehicle: str
    driver: str
    route: str
    speed: int
    fuel: float
    engine_temp: float
    rpm: int
    obd_code: Optional[str] = None
    latitude: float
    longitude: float
    timestamp: str


class AlertEvent(BaseModel):
    vehicle: str
    level: str = Field(description="warning | danger | success")
    priority: Optional[str] = None
    title: str
    message: str
    time: str
    started_at: Optional[float] = None


class FleetHealthResponse(BaseModel):
    fleet_health: float
    healthy: int
    warning: int
    critical: int
    active_faults: int
    total_vehicles: int


class StatusCount(BaseModel):
    status: str
    count: int


class RouteCount(BaseModel):
    route: str
    count: int


class FaultCount(BaseModel):
    fault: str
    count: int


class TopSpeedEntry(BaseModel):
    vehicle_id: str
    speed: float
    route_id: str


class HighestTempEntry(BaseModel):
    vehicle_id: str
    engine_temp: float
    driver: str


class VehicleHealthItem(BaseModel):
    vehicle_id: str
    driver: str
    route: str
    score: int
    status: str
    engine_temp: float
    fuel_level: float
    speed: float
    obd_code: str


class DriverRatingItem(BaseModel):
    driver: str
    rating: int
    stars: str
    trips: int


class FuelConsumerItem(BaseModel):
    vehicle_id: str
    fuel_used: float
    driver: str
    route: str


class FaultProneItem(BaseModel):
    vehicle_id: str
    fault_count: int
    latest_fault: str
    driver: str
    route: str
    severity: str


class FleetAnalyticsOverview(BaseModel):
    vehicles: int
    trips: int
    records: int
    avg_speed: Optional[float]
    max_speed: Optional[float]
    avg_engine_temp: Optional[float]
    fuel_remaining: Optional[float]
    active_faults: int
    status_distribution: list[StatusCount]
    route_distribution: list[RouteCount]
    fault_distribution: list[FaultCount]
    top_speed: list[TopSpeedEntry]
    highest_temp: list[HighestTempEntry]
    vehicle_health: list[VehicleHealthItem]
    driver_ratings: list[DriverRatingItem]
    top_fuel_consumers: list[FuelConsumerItem]
    fault_prone_vehicles: list[FaultProneItem]


class DashboardSummary(BaseModel):
    vehicles: int
    trips: int
    avg_speed: Optional[float]
    active_faults: int
    fuel_remaining: Optional[float]
    avg_engine_temp: Optional[float]
