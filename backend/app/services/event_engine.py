"""Real-time fault detection, active alert state, and event history engine."""

from collections import deque
from datetime import datetime
import threading
import pandas as pd
from config import CRITICAL_OBD_CODES

PRIORITY_MAP = {
    "Engine Temperature": "critical",
    "OBD Fault": "high",
    "Low Fuel": "medium",
    "Overspeed": "medium",
}


class EventEngine:
    """Thread-safe manager for active vehicle alerts and chronological event logs."""

    def __init__(self, maxlen: int = 100) -> None:
        self._lock = threading.Lock()
        self._events: deque[dict] = deque(maxlen=maxlen)
        self._active_alerts: dict[tuple[str, str], dict] = {}
        self._temp_recovery_streak: dict[str, int] = {}

    def push(self, vehicle: str, level: str, title: str, message: str) -> None:
        key = (vehicle, title)
        with self._lock:
            if key in self._active_alerts:
                self._active_alerts[key]["message"] = message
                self._active_alerts[key]["level"] = level
                return

            now = datetime.now()
            alert = {
                "vehicle": vehicle,
                "level": level,
                "priority": PRIORITY_MAP.get(title, "low"),
                "title": title,
                "message": message,
                "time": now.strftime("%H:%M:%S"),
                "started_at": now.timestamp(),
            }
            self._active_alerts[key] = alert
            self._events.appendleft(alert)

    def clear(self, vehicle: str, title: str, message: str = "Vehicle returned to normal") -> None:
        key = (vehicle, title)
        with self._lock:
            if key in self._active_alerts:
                self._active_alerts.pop(key, None)
                self._events.appendleft(
                    {
                        "vehicle": vehicle,
                        "level": "success",
                        "priority": "low",
                        "title": f"{title} Cleared",
                        "message": message,
                        "time": datetime.now().strftime("%H:%M:%S"),
                        "started_at": datetime.now().timestamp(),
                    }
                )

    def evaluate_frame(self, frame: pd.DataFrame) -> None:
        for _, row in frame.iterrows():
            vehicle_id = str(row["vehicle_id"])
            speed = float(row["speed"])
            fuel = float(row["fuel_level"])
            temp = float(row["engine_temp"])
            obd = row["obd_code"]

            # 1. Overspeed
            if speed > 90:
                level = "danger" if speed > 110 else "warning"
                self.push(vehicle_id, level, "Overspeed", f"{speed:.1f} km/h")
            else:
                self.clear(vehicle_id, "Overspeed", f"Speed normalized ({speed:.1f} km/h)")

            # 2. Low fuel
            if fuel < 15:
                level = "danger" if fuel < 5 else "warning"
                self.push(vehicle_id, level, "Low Fuel", f"{fuel:.1f}%")
            else:
                self.clear(vehicle_id, "Low Fuel", f"Fuel restored ({fuel:.1f}%)")

            # 3. Engine temperature with 5-reading hysteresis
            if temp > 110:
                self._temp_recovery_streak[vehicle_id] = 0
                self.push(vehicle_id, "danger", "Engine Temperature", f"{temp:.1f} °C")
            elif temp > 102:
                self._temp_recovery_streak[vehicle_id] = 0
                self.push(vehicle_id, "warning", "Engine Temperature", f"{temp:.1f} °C")
            else:
                streak = self._temp_recovery_streak.get(vehicle_id, 0) + 1
                self._temp_recovery_streak[vehicle_id] = streak
                if streak >= 5:
                    self.clear(vehicle_id, "Engine Temperature", f"Temperature back to {temp:.1f} °C")

            # 4. OBD-II fault code
            obd_str = "" if obd is None or pd.isna(obd) else str(obd).strip()
            if obd_str and obd_str.lower() not in {"nan", "none"}:
                level = "danger" if obd_str in CRITICAL_OBD_CODES else "warning"
                self.push(vehicle_id, level, "OBD Fault", obd_str)
            else:
                self.clear(vehicle_id, "OBD Fault", "Diagnostic fault cleared")

    def get_active_alerts(self) -> list[dict]:
        with self._lock:
            return list(self._active_alerts.values())

    def get_events(self) -> list[dict]:
        with self._lock:
            return list(self._events)

    def reset(self) -> None:
        with self._lock:
            self._events.clear()
            self._active_alerts.clear()
            self._temp_recovery_streak.clear()


event_engine = EventEngine()
