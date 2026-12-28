import httpx
from fastapi import APIRouter, Depends, HTTPException, Query
from pydantic import BaseModel, Field
from sqlalchemy.orm import Session, joinedload

from app.core.config import settings
from app.core.database import get_db
from app.core.dependencies import get_current_user
from app.models.destination import Destination
from app.models.trip import TripDestination
from app.models.user import User
from app.services.routing_service import calculate_route
from app.services.trip_access import get_trip_with_role
from app.services.weather_service import fetch_weather

router = APIRouter(tags=["Weather, Routes & Utilities"])


class Waypoint(BaseModel):
    name: str = "Stop"
    latitude: float = Field(..., ge=-90, le=90)
    longitude: float = Field(..., ge=-180, le=180)


class RouteRequest(BaseModel):
    waypoints: list[Waypoint] = Field(..., min_length=2, max_length=15)
    optimize: bool = False


@router.get("/weather")
async def get_weather(
    latitude: float | None = Query(default=None, ge=-90, le=90),
    longitude: float | None = Query(default=None, ge=-180, le=180),
    destination_id: int | None = Query(default=None),
    location_name: str | None = Query(default=None),
    db: Session = Depends(get_db),
):
    if destination_id is not None:
        dest = db.query(Destination).filter(Destination.id == destination_id).first()
        if not dest:
            raise HTTPException(status_code=404, detail="Destination not found")
        if dest.latitude is None or dest.longitude is None:
            return {
                "available": False,
                "provider": "unavailable",
                "data_type": "missing_coordinates",
                "location": dest.name,
                "message": "Coordinates are missing for this destination.",
            }
        latitude, longitude, location_name = dest.latitude, dest.longitude, dest.name

    if latitude is None or longitude is None:
        raise HTTPException(
            status_code=400,
            detail="Provide either destination_id or both latitude and longitude",
        )
    return await fetch_weather(latitude, longitude, location_name)


@router.post("/routes/calculate")
async def compute_route(req: RouteRequest):
    points = [w.model_dump() for w in req.waypoints]
    return await calculate_route(points, optimize=req.optimize)


@router.get("/routes/trip/{trip_id}")
async def get_trip_route(
    trip_id: int,
    optimize: bool = Query(default=False),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    get_trip_with_role(trip_id, current_user, db, min_role="viewer")
    tds = (
        db.query(TripDestination)
        .options(joinedload(TripDestination.destination))
        .filter(TripDestination.trip_id == trip_id)
        .order_by(TripDestination.order_index)
        .all()
    )
    points = []
    for td in tds:
        d = td.destination
        lat = d.latitude if d and d.latitude is not None else td.latitude
        lon = d.longitude if d and d.longitude is not None else td.longitude
        name = d.name if d else (td.custom_name or "Stop")
        if lat is not None and lon is not None:
            points.append({"name": name, "latitude": lat, "longitude": lon})
    return await calculate_route(points, optimize=optimize)


@router.get("/currency/rates")
async def get_currency_rates(base: str = Query(default="INR", min_length=3, max_length=3)):
    code = base.upper()
    try:
        async with httpx.AsyncClient(timeout=8.0) as client:
            r = await client.get(f"{settings.exchange_rate_api_url}/{code}")
            r.raise_for_status()
            data = r.json()
        rates = data.get("rates", {})
        common = ["INR", "USD", "EUR", "GBP", "AED", "SGD", "THB", "JPY", "AUD"]
        filtered = {k: rates[k] for k in common if k in rates}
        return {
            "available": True,
            "base": code,
            "rates": filtered,
            "updated_at": data.get("time_last_update_utc"),
        }
    except Exception:
        return {
            "available": False,
            "base": code,
            "rates": {},
            "message": "Live currency exchange rates are temporarily unavailable.",
        }
