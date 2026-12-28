"""Routing & distance explorer service (OSRM open routing + honest Haversine fallback)."""

import logging
import math

import httpx

from app.core.config import settings

logger = logging.getLogger("wayfinder.routing")


def haversine_km(lat1: float, lon1: float, lat2: float, lon2: float) -> float:
    r = 6371.0
    p1, p2 = math.radians(lat1), math.radians(lat2)
    dp = math.radians(lat2 - lat1)
    dl = math.radians(lon2 - lon1)
    a = math.sin(dp / 2) ** 2 + math.cos(p1) * math.cos(p2) * math.sin(dl / 2) ** 2
    return round(2 * r * math.asin(math.sqrt(a)), 2)


def optimize_waypoint_order(points: list[dict]) -> list[dict]:
    """Nearest-neighbor heuristic keeping the first waypoint fixed."""
    if len(points) <= 2:
        return points
    ordered = [points[0]]
    remaining = points[1:]
    while remaining:
        last = ordered[-1]
        nearest_idx = min(
            range(len(remaining)),
            key=lambda i: haversine_km(
                last["latitude"],
                last["longitude"],
                remaining[i]["latitude"],
                remaining[i]["longitude"],
            ),
        )
        ordered.append(remaining.pop(nearest_idx))
    return ordered


async def calculate_route(points: list[dict], optimize: bool = False) -> dict:
    if len(points) < 2:
        return {
            "provider": "none",
            "is_estimated": True,
            "waypoints": points,
            "total_distance_km": 0.0,
            "total_duration_minutes": 0,
            "legs": [],
            "geometry": [],
            "message": "Provide at least 2 waypoints with coordinates to calculate a route.",
        }

    ordered = optimize_waypoint_order(points) if optimize else points
    coords_str = ";".join(f"{p['longitude']},{p['latitude']}" for p in ordered)

    if settings.maps_provider == "mapbox" and settings.mapbox_access_token:
        try:
            url = f"https://api.mapbox.com/directions/v5/mapbox/driving/{coords_str}"
            async with httpx.AsyncClient(timeout=12.0) as client:
                r = await client.get(
                    url,
                    params={
                        "access_token": settings.mapbox_access_token,
                        "geometries": "geojson",
                        "overview": "full",
                    },
                )
                r.raise_for_status()
                route = r.json()["routes"][0]
            return _format_geojson_route("mapbox", ordered, route, optimize)
        except Exception as exc:
            logger.warning("Mapbox routing failed (%s); trying OSRM.", exc)

    # Free OSRM public routing server
    try:
        url = f"https://router.project-osrm.org/route/v1/driving/{coords_str}"
        async with httpx.AsyncClient(timeout=12.0) as client:
            r = await client.get(
                url,
                params={"overview": "full", "geometries": "geojson"},
            )
            r.raise_for_status()
            data = r.json()
        if data.get("code") == "Ok" and data.get("routes"):
            return _format_geojson_route("osrm", ordered, data["routes"][0], optimize)
    except Exception as exc:
        logger.warning("OSRM routing unavailable (%s); using straight-line estimate.", exc)

    # Honest straight-line Haversine estimate fallback
    legs = []
    total_km = 0.0
    total_min = 0
    for i in range(len(ordered) - 1):
        a, b = ordered[i], ordered[i + 1]
        dist = haversine_km(a["latitude"], a["longitude"], b["latitude"], b["longitude"])
        est_road_km = round(dist * 1.28, 2)
        est_min = round((est_road_km / 48.0) * 60)  # rough 48 km/h India road average
        total_km += est_road_km
        total_min += est_min
        legs.append(
            {
                "from": a.get("name", f"Stop {i + 1}"),
                "to": b.get("name", f"Stop {i + 2}"),
                "distance_km": est_road_km,
                "duration_minutes": est_min,
            }
        )

    return {
        "provider": "haversine_estimate",
        "is_estimated": True,
        "optimized": optimize,
        "waypoints": ordered,
        "total_distance_km": round(total_km, 2),
        "total_duration_minutes": total_min,
        "legs": legs,
        "geometry": [[p["latitude"], p["longitude"]] for p in ordered],
        "message": "Live routing API unavailable — showing approximate straight-line road estimates (×1.28 factor).",
    }


def _format_geojson_route(provider: str, ordered: list[dict], route: dict, optimize: bool) -> dict:
    legs = []
    for i, leg in enumerate(route.get("legs", [])):
        legs.append(
            {
                "from": ordered[i].get("name", f"Stop {i + 1}"),
                "to": ordered[i + 1].get("name", f"Stop {i + 2}"),
                "distance_km": round(leg.get("distance", 0) / 1000.0, 2),
                "duration_minutes": round(leg.get("duration", 0) / 60.0),
            }
        )
    # GeoJSON is [lon, lat]; Leaflet expects [lat, lon]
    geom = [[coord[1], coord[0]] for coord in route.get("geometry", {}).get("coordinates", [])]
    return {
        "provider": provider,
        "is_estimated": False,
        "optimized": optimize,
        "waypoints": ordered,
        "total_distance_km": round(route.get("distance", 0) / 1000.0, 2),
        "total_duration_minutes": round(route.get("duration", 0) / 60.0),
        "legs": legs,
        "geometry": geom,
    }
