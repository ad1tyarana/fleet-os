"""Physics and IoT telemetry simulator for connected fleet vehicles."""

import random
from config import DEPOTS, DRIVER_BEHAVIOUR, ENGINE, OBD_CODES, ROAD_TYPES, ROUTES, WEATHER
from app.services.route_manager import get_route


def create_trip(trip_number: int) -> dict:
    route_id = random.choice(list(ROUTES.keys()))
    road_type = random.choice(list(ROAD_TYPES.keys()))
    weather = random.choices(list(WEATHER.keys()), weights=list(WEATHER.values()))[0]
    route = ROUTES[route_id]
    return {
        "trip_id": f"T{trip_number:05d}",
        "route_id": route_id,
        "road_type": road_type,
        "weather": weather,
        "start": route["start"],
        "end": route["end"],
    }


def initialize_vehicle(depot: str) -> dict:
    lat, lon = DEPOTS[depot]
    return {
        "latitude": lat,
        "longitude": lon,
        "speed": random.randint(25, 45),
        "fuel": float(random.randint(75, 100)),
        "odometer": float(random.randint(10000, 80000)),
        "rpm": ENGINE["idle_rpm"],
        "engine_temp": ENGINE["normal_temp"],
        "obd_code": None,
        "fault_timer": 0,
        "current_route": None,
        "route_progress": 0.0,
        "gps_step": 1.0,
    }


def reset_trip_location(state: dict, route_id: str) -> None:
    route = get_route(route_id)
    state["current_route"] = route_id
    state["route_progress"] = 0.0
    state["latitude"] = route[0][0]
    state["longitude"] = route[0][1]


def update_speed(state: dict, road_type: str) -> None:
    limits = ROAD_TYPES[road_type]
    state["speed"] += random.randint(-6, 6)
    state["speed"] = max(limits["min_speed"], min(state["speed"], limits["max_speed"]))


def update_location(state: dict) -> None:
    route = get_route(state["current_route"])
    state["route_progress"] += state["gps_step"]
    idx = min(int(state["route_progress"]), len(route) - 1)
    state["latitude"] = route[idx][0]
    state["longitude"] = route[idx][1]


def update_fuel(state: dict, road_type: str) -> None:
    rate = ENGINE["fuel_consumption_per_min"]
    if road_type == "City":
        rate *= 1.25
    elif road_type == "Highway":
        rate *= 0.9
    fuel_used = random.uniform(rate * 0.8, rate * 1.2) / 12.0
    state["fuel"] = max(0.0, state["fuel"] - fuel_used)


def update_rpm(state: dict) -> None:
    state["rpm"] = int(ENGINE["idle_rpm"] + state["speed"] * 25)


def update_engine_temperature(state: dict) -> None:
    base_temp = 80.0 + state["speed"] * 0.28
    spike = random.uniform(4.0, 10.0) if random.random() < 0.015 else 0.0
    state["engine_temp"] = round(base_temp + random.uniform(-2.0, 2.0) + spike, 1)


def simulate_driver_behaviour(weather: str) -> tuple[bool, bool, int]:
    harsh = random.random() < (DRIVER_BEHAVIOUR["harsh_brake"] / 100.0)
    rapid = random.random() < (DRIVER_BEHAVIOUR["rapid_acceleration"] / 100.0)
    idle = (
        random.randint(30, 180)
        if random.random() < (DRIVER_BEHAVIOUR["idle_probability"] / 100.0)
        else 0
    )
    if weather == "Rain":
        harsh = harsh or (random.random() < 0.15)
    return harsh, rapid, idle


def update_obd(state: dict) -> None:
    if state["fault_timer"] > 0:
        state["fault_timer"] -= 1
        return
    fault_codes = list(OBD_CODES.keys())[1:]
    fault_weights = list(OBD_CODES.values())[1:]
    if random.random() < 0.03:
        state["obd_code"] = random.choices(fault_codes, weights=fault_weights)[0]
        state["fault_timer"] = random.randint(5, 15)
    else:
        state["obd_code"] = None


def update_odometer(state: dict) -> None:
    distance_km = state["speed"] * (5.0 / 3600.0)
    state["odometer"] += distance_km
