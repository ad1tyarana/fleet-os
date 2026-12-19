"""Data loading utilities for FleetOS telemetry CSV."""

from pathlib import Path
import pandas as pd
from config import DATA_PATH


def load_data(path: Path = DATA_PATH) -> pd.DataFrame:
    if not path.exists():
        raise FileNotFoundError(
            f"Telemetry dataset not found at {path}. Run 'python generate_data.py' first."
        )
    df = pd.read_csv(path, keep_default_na=True)
    if "obd_code" in df.columns:
        df["obd_code"] = df["obd_code"].where(df["obd_code"].notna(), None)
    return df
