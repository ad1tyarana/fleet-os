"""CLI script to generate simulated telemetry dataset at backend/data/vehicle_data.csv."""

import random
from datetime import datetime, timedelta
import pandas as pd

from config import (
    DATA_PATH,
    DRIVERS,
    MAX_READINGS_PER_TRIP,
    MAX_TRIPS_PER_VEHICLE,
    MIN_READINGS_PER_TRIP,
    MIN_TRIPS_PER_VEHICLE,
    VEHICLES,
)
from app.services.route_manager import get_route
from app.services.simulator import (
    create_trip,
    initialize_vehicle,
    reset_trip_location,
    simulate_driver_behaviour,
    update_engine_temperature,
    update_fuel,
    update_location,
    update_obd,
    update_odometer,
    update_rpm,
    update_speed,
)


def generate_dataset(seed: int | None = 42) -> pd.DataFrame:
    if seed is not None:
        random.seed(seed)

    records = []
    start_time = datetime.now().replace(second=0, microsecond=0)
    global_trip_number = 1

    for vehicle, driver in zip(VEHICLES, DRIVERS):
        first_trip = create_trip(global_trip_number)
        state = initialize_vehicle(first_trip["start"])
        trips = random.randint(MIN_TRIPS_PER_VEHICLE, MAX_TRIPS_PER_VEHICLE)
        vehicle_time = start_time

        for _ in range(trips):
            trip = create_trip(global_trip_number)
            global_trip_number += 1
            reset_trip_location(state, trip["route_id"])

            readings = random.randint(MIN_READINGS_PER_TRIP, MAX_READINGS_PER_TRIP)
            route = get_route(trip["route_id"])
            state["gps_step"] = (len(route) - 1) / readings

            trip_start_odometer = state["odometer"]
            trip_start_fuel = state["fuel"]
            speed_sum = 0

            for tick in range(readings):
                timestamp = vehicle_time + timedelta(seconds=tick * 5)

                update_speed(state, trip["road_type"])
                update_odometer(state)
                update_location(state)
                update_fuel(state, trip["road_type"])
                update_rpm(state)
                update_engine_temperature(state)
                update_obd(state)
                harsh, rapid, idle = simulate_driver_behaviour(trip["weather"])
                speed_sum += state["speed"]

                records.append(
                    {
                        "timestamp": timestamp.isoformat(),
                        "start_city": trip["start"],
                        "destination_city": trip["end"],
                        "vehicle_id": vehicle,
                        "driver": driver,
                        "trip_id": trip["trip_id"],
                        "route_id": trip["route_id"],
                        "latitude": round(state["latitude"], 6),
                        "longitude": round(state["longitude"], 6),
                        "speed": state["speed"],
                        "fuel_level": round(state["fuel"], 2),
                        "engine_temp": state["engine_temp"],
                        "rpm": state["rpm"],
                        "odometer": round(state["odometer"], 2),
                        "ignition": "ON",
                        "obd_code": state["obd_code"] or "",
                        "harsh_brake": harsh,
                        "rapid_acceleration": rapid,
                        "idle_time": idle,
                        "weather": trip["weather"],
                        "road_type": trip["road_type"],
                        "trip_distance": None,
                        "fuel_consumed": None,
                        "trip_avg_speed": None,
                        "refueled": False,
                    }
                )

            records[-1]["ignition"] = "OFF"
            records[-1]["trip_distance"] = round(state["odometer"] - trip_start_odometer, 2)
            records[-1]["fuel_consumed"] = round(trip_start_fuel - state["fuel"], 2)
            records[-1]["trip_avg_speed"] = round(speed_sum / readings, 1)

            if state["fuel"] < 15:
                state["fuel"] = 100.0
                records[-1]["refueled"] = True

            vehicle_time = timestamp + timedelta(minutes=random.randint(20, 90))

    df = pd.DataFrame(records)
    DATA_PATH.parent.mkdir(parents=True, exist_ok=True)
    df.to_csv(DATA_PATH, index=False)
    return df


if __name__ == "__main__":
    df = generate_dataset()
    print(f"Generated {len(df)} records for {df['vehicle_id'].nunique()} vehicles and {df['trip_id'].nunique()} trips.")
