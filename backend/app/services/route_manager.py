"""Loads and serves polyline GPS coordinates for each route."""

import json
from functools import lru_cache
from config import ROUTE_FILE


@lru_cache(maxsize=1)
def load_routes() -> dict[str, list[list[float]]]:
    with open(ROUTE_FILE, encoding="utf-8") as f:
        return json.load(f)


def get_route(route_id: str) -> list[list[float]]:
    routes = load_routes()
    if route_id not in routes:
        raise KeyError(f"Unknown route_id: {route_id}")
    return routes[route_id]
