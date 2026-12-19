"""Central configuration and domain constants for FleetOS."""

import os
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent
DATA_DIR = BASE_DIR / "data"
DATA_PATH = DATA_DIR / "vehicle_data.csv"
ROUTE_FILE = DATA_DIR / "road_network.json"

ALLOWED_ORIGINS = [
    origin.strip()
    for origin in os.getenv(
        "ALLOWED_ORIGINS",
        "http://localhost:5173,http://127.0.0.1:5173",
    ).split(",")
    if origin.strip()
]

REPLAY_INTERVAL_SECONDS = float(os.getenv("REPLAY_INTERVAL_SECONDS", "1.0"))

NUM_VEHICLES = 50
MIN_TRIPS_PER_VEHICLE = 4
MAX_TRIPS_PER_VEHICLE = 6
MIN_READINGS_PER_TRIP = 180
MAX_READINGS_PER_TRIP = 360

VEHICLES = [f"V{str(i).zfill(3)}" for i in range(1, NUM_VEHICLES + 1)]
DRIVERS = [f"Driver_{i}" for i in range(1, NUM_VEHICLES + 1)]

ROUTES = {
    "R01": {"name": "Delhi -> Gurugram", "start": "Delhi", "end": "Gurugram"},
    "R02": {"name": "Delhi -> Noida", "start": "Delhi", "end": "Noida"},
    "R03": {"name": "Delhi -> Ghaziabad", "start": "Delhi", "end": "Ghaziabad"},
    "R04": {"name": "Delhi -> Faridabad", "start": "Delhi", "end": "Faridabad"},
    "R05": {"name": "Delhi -> Sonipat", "start": "Delhi", "end": "Sonipat"},
}

ROAD_TYPES = {
    "Highway": {"min_speed": 60, "max_speed": 115},
    "City": {"min_speed": 18, "max_speed": 55},
    "Rural": {"min_speed": 35, "max_speed": 80},
}

WEATHER = {"Sunny": 45, "Cloudy": 25, "Rain": 20, "Fog": 10}

OBD_CODES = {
    "None": 85,
    "P0171": 5,
    "P0300": 4,
    "P0420": 3,
    "P0455": 3,
}

CRITICAL_OBD_CODES = {"P0300", "P0301", "P0302", "P0303", "P0304"}

DEPOTS = {
    "Delhi": (28.6139, 77.2090),
    "Gurugram": (28.4595, 77.0266),
    "Noida": (28.5355, 77.3910),
    "Ghaziabad": (28.6692, 77.4538),
    "Faridabad": (28.4089, 77.3178),
    "Sonipat": (28.9931, 77.0151),
}

ENGINE = {
    "idle_rpm": 900,
    "normal_temp": 88.0,
    "high_temp": 105.0,
    "fuel_consumption_per_min": 0.12,
}

DRIVER_BEHAVIOUR = {
    "harsh_brake": 6,
    "rapid_acceleration": 8,
    "idle_probability": 10,
}
