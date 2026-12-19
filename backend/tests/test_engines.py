"""Unit tests for EventEngine alert rules and hysteresis."""

import pandas as pd
from app.services.event_engine import EventEngine


def _make_frame(**overrides) -> pd.DataFrame:
    base = {
        "vehicle_id": "V001",
        "speed": 60.0,
        "fuel_level": 80.0,
        "engine_temp": 90.0,
        "obd_code": None,
    }
    base.update(overrides)
    return pd.DataFrame([base])


def test_overspeed_triggers_and_clears():
    engine = EventEngine()
    engine.evaluate_frame(_make_frame(speed=115.0))
    active = engine.get_active_alerts()
    assert len(active) == 1
    assert active[0]["title"] == "Overspeed"
    assert active[0]["level"] == "danger"

    engine.evaluate_frame(_make_frame(speed=65.0))
    assert engine.get_active_alerts() == []
    assert engine.get_events()[0]["title"] == "Overspeed Cleared"


def test_engine_temp_hysteresis_requires_five_normal_ticks():
    engine = EventEngine()
    engine.evaluate_frame(_make_frame(engine_temp=112.0))
    assert len(engine.get_active_alerts()) == 1

    # 4 normal readings must NOT clear yet
    for _ in range(4):
        engine.evaluate_frame(_make_frame(engine_temp=88.0))
        assert len(engine.get_active_alerts()) == 1

    # 5th consecutive normal reading clears it
    engine.evaluate_frame(_make_frame(engine_temp=88.0))
    assert engine.get_active_alerts() == []


def test_obd_critical_vs_warning():
    engine = EventEngine()
    engine.evaluate_frame(_make_frame(obd_code="P0300"))
    assert engine.get_active_alerts()[0]["level"] == "danger"

    engine.reset()
    engine.evaluate_frame(_make_frame(obd_code="P0420"))
    assert engine.get_active_alerts()[0]["level"] == "warning"
