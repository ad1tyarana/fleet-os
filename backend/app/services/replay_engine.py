"""Thread-safe telemetry replay engine that streams recorded trips as live frames."""

import random
import threading
import pandas as pd
from config import REPLAY_INTERVAL_SECONDS
from app.services.data_loader import load_data
from app.services.event_engine import event_engine


class ReplayEngine:
    """Replays each vehicle's recorded telemetry frame-by-frame."""

    def __init__(self, df: pd.DataFrame | None = None) -> None:
        self._lock = threading.Lock()
        self._stop_event = threading.Event()
        self._thread: threading.Thread | None = None

        self.df = df if df is not None else load_data()
        self.df["timestamp"] = pd.to_datetime(self.df["timestamp"])
        self.df = self.df.sort_values(["vehicle_id", "timestamp"])

        self.vehicles: dict[str, pd.DataFrame] = {}
        self.pointer: dict[str, int] = {}

        for vehicle_id, group in self.df.groupby("vehicle_id"):
            reset_group = group.reset_index(drop=True)
            self.vehicles[str(vehicle_id)] = reset_group
            self.pointer[str(vehicle_id)] = random.randint(0, len(reset_group) - 1)

    def next_frame(self) -> None:
        with self._lock:
            for vehicle_id, group in self.vehicles.items():
                last_idx = len(group) - 1
                if self.pointer[vehicle_id] < last_idx:
                    self.pointer[vehicle_id] += 1
                else:
                    self.pointer[vehicle_id] = random.randint(0, max(0, last_idx // 2))

        event_engine.evaluate_frame(self.get_current_frame())

    def get_current_frame(self) -> pd.DataFrame:
        with self._lock:
            rows = [
                self.vehicles[vehicle_id].iloc[idx]
                for vehicle_id, idx in self.pointer.items()
            ]
        return pd.DataFrame(rows).reset_index(drop=True)

    def start(self) -> None:
        if self._thread and self._thread.is_alive():
            return
        self._stop_event.clear()
        event_engine.evaluate_frame(self.get_current_frame())

        def loop() -> None:
            while not self._stop_event.wait(REPLAY_INTERVAL_SECONDS):
                self.next_frame()

        self._thread = threading.Thread(target=loop, daemon=True, name="telemetry-replay")
        self._thread.start()

    def stop(self) -> None:
        self._stop_event.set()
        if self._thread and self._thread.is_alive():
            self._thread.join(timeout=2.0)


_engine_instance: ReplayEngine | None = None


def get_replay_engine() -> ReplayEngine:
    global _engine_instance
    if _engine_instance is None:
        _engine_instance = ReplayEngine()
    return _engine_instance
