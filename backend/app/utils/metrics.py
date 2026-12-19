"""Pandas analytics and fleet health scoring utilities."""

import pandas as pd


def safe_float(value) -> float | None:
    if pd.isna(value):
        return None
    return round(float(value), 2)


def _has_obd_fault(obd_value) -> bool:
    if pd.isna(obd_value) or obd_value is None:
        return False
    cleaned = str(obd_value).strip()
    return cleaned != "" and cleaned.lower() not in {"none", "nan"}


def classify_status(row: pd.Series) -> str:
    if float(row["engine_temp"]) > 102 or _has_obd_fault(row["obd_code"]):
        return "Critical"
    if float(row["speed"]) > 90 or float(row["fuel_level"]) < 15:
        return "Warning"
    return "Healthy"


def get_status_distribution(df: pd.DataFrame) -> list[dict]:
    return df["status"].value_counts().rename_axis("status").reset_index(name="count").to_dict("records")


def get_route_distribution(df: pd.DataFrame) -> list[dict]:
    return df["route_id"].value_counts().rename_axis("route").reset_index(name="count").to_dict("records")


def get_fault_distribution(df: pd.DataFrame) -> list[dict]:
    normalized = df["obd_code"].fillna("None").astype(str).replace({"": "None", "nan": "None", "NaN": "None"})
    return normalized.value_counts().rename_axis("fault").reset_index(name="count").to_dict("records")


def get_top_speed(df: pd.DataFrame) -> list[dict]:
    return df.nlargest(5, "speed")[["vehicle_id", "speed", "route_id"]].to_dict("records")


def get_highest_temperature(df: pd.DataFrame) -> list[dict]:
    return df.nlargest(5, "engine_temp")[["vehicle_id", "engine_temp", "driver"]].to_dict("records")


def get_vehicle_health(df: pd.DataFrame) -> list[dict]:
    latest = df.sort_values("timestamp").groupby("vehicle_id").tail(1).copy()
    vehicle_health = []
    for _, row in latest.iterrows():
        score = 100.0
        score -= abs(float(row["engine_temp"]) - 90.0) * 0.8
        score -= abs(float(row["fuel_level"]) - 75.0) * 0.25
        score -= abs(float(row["speed"]) - 60.0) * 0.3
        if _has_obd_fault(row["obd_code"]):
            score -= 25.0

        rounded_score = max(0, min(100, round(score)))
        label = (
            "Excellent" if rounded_score >= 90
            else "Good" if rounded_score >= 80
            else "Needs Service" if rounded_score >= 65
            else "Critical"
        )
        vehicle_health.append({
            "vehicle_id": str(row["vehicle_id"]),
            "driver": str(row["driver"]),
            "route": str(row["route_id"]),
            "score": rounded_score,
            "status": label,
            "engine_temp": round(float(row["engine_temp"]), 1),
            "fuel_level": round(float(row["fuel_level"]), 1),
            "speed": round(float(row["speed"]), 1),
            "obd_code": str(row["obd_code"]) if _has_obd_fault(row["obd_code"]) else "None",
        })
    vehicle_health.sort(key=lambda item: item["score"], reverse=True)
    return vehicle_health


def get_driver_ratings(df: pd.DataFrame) -> list[dict]:
    ratings = []
    for driver, group in df.groupby("driver"):
        trips = int(group["trip_id"].nunique())
        harsh_rate = float(group["harsh_brake"].mean()) if len(group) else 0.0
        rapid_rate = float(group["rapid_acceleration"].mean()) if len(group) else 0.0
        rating = max(60, min(99, round(98 - (harsh_rate * 80) - (rapid_rate * 60))))
        stars = (
            "★★★★★" if rating >= 95
            else "★★★★☆" if rating >= 90
            else "★★★☆☆" if rating >= 85
            else "★★☆☆☆" if rating >= 80
            else "★☆☆☆☆"
        )
        ratings.append({"driver": str(driver), "rating": rating, "stars": stars, "trips": trips})
    ratings.sort(key=lambda item: item["rating"], reverse=True)
    return ratings[:10]


def get_top_fuel_consumers(df: pd.DataFrame) -> list[dict]:
    fuel = (
        df.groupby("vehicle_id")
        .agg(
            fuel_used=("fuel_level", lambda x: abs(float(x.max()) - float(x.min()))),
            driver=("driver", "first"),
            route=("route_id", "first"),
        )
        .sort_values("fuel_used", ascending=False)
        .head(10)
        .reset_index()
    )
    fuel["fuel_used"] = fuel["fuel_used"].round(2)
    return fuel.to_dict("records")


def get_fault_prone_vehicles(df: pd.DataFrame) -> list[dict]:
    fault_rows = df[df["obd_code"].apply(_has_obd_fault)]
    if fault_rows.empty:
        return []
    faults = (
        fault_rows.groupby("vehicle_id")
        .agg(
            fault_count=("obd_code", "count"),
            latest_fault=("obd_code", "last"),
            driver=("driver", "first"),
            route=("route_id", "first"),
        )
        .reset_index()
    )
    faults["severity"] = faults["fault_count"].apply(
        lambda c: "High" if c >= 10 else "Medium" if c >= 5 else "Low"
    )
    return faults.sort_values("fault_count", ascending=False).head(10).to_dict("records")


def fleet_metrics(df: pd.DataFrame) -> dict:
    working = df.copy()
    working["status"] = working.apply(classify_status, axis=1)
    return {
        "vehicles": int(working["vehicle_id"].nunique()),
        "trips": int(working["trip_id"].nunique()),
        "records": int(len(working)),
        "avg_speed": safe_float(working["speed"].mean()),
        "max_speed": safe_float(working["speed"].max()),
        "avg_engine_temp": safe_float(working["engine_temp"].mean()),
        "fuel_remaining": safe_float(working["fuel_level"].mean()),
        "active_faults": int(working["obd_code"].apply(_has_obd_fault).sum()),
        "status_distribution": get_status_distribution(working),
        "route_distribution": get_route_distribution(working),
        "fault_distribution": get_fault_distribution(working),
        "top_speed": get_top_speed(working),
        "highest_temp": get_highest_temperature(working),
        "vehicle_health": get_vehicle_health(working),
        "driver_ratings": get_driver_ratings(working),
        "top_fuel_consumers": get_top_fuel_consumers(working),
        "fault_prone_vehicles": get_fault_prone_vehicles(working),
    }
