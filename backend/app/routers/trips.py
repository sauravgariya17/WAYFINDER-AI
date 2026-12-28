from datetime import timedelta
from decimal import Decimal

from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy import func
from sqlalchemy.orm import Session, joinedload

from app.core.database import get_db
from app.core.dependencies import get_current_user
from app.models.city import City
from app.models.destination import Destination
from app.models.expense import Expense
from app.models.itinerary import ItineraryDay, ItineraryItem
from app.models.state import State
from app.models.trip import Trip, TripDestination
from app.models.user import User
from app.schemas.trip import (
    FullItineraryResponse,
    ItineraryDayResponse,
    ItineraryItemCreate,
    ItineraryItemResponse,
    ItineraryItemUpdate,
    ItineraryReorderRequest,
    TripCreate,
    TripDestinationCreate,
    TripDestinationResponse,
    TripResponse,
    TripUpdate,
)
from app.services.trip_access import get_trip_with_role, list_accessible_trip_ids

router = APIRouter(prefix="/trips", tags=["Trips & Itinerary"])


def _sync_itinerary_days(trip: Trip, db: Session) -> list[ItineraryDay]:
    existing_days = {
        d.day_number: d
        for d in db.query(ItineraryDay).filter(ItineraryDay.trip_id == trip.id).all()
    }
    num_days = (trip.end_date - trip.start_date).days + 1
    for i in range(1, num_days + 1):
        day_date = trip.start_date + timedelta(days=i - 1)
        if i in existing_days:
            if existing_days[i].date != day_date:
                existing_days[i].date = day_date
        else:
            db.add(
                ItineraryDay(
                    trip_id=trip.id,
                    day_number=i,
                    date=day_date,
                    title=f"Day {i}",
                )
            )
    db.commit()
    return (
        db.query(ItineraryDay)
        .options(joinedload(ItineraryDay.items))
        .filter(ItineraryDay.trip_id == trip.id, ItineraryDay.day_number <= num_days)
        .order_by(ItineraryDay.day_number)
        .all()
    )


def _serialize_trip_dest(td: TripDestination) -> TripDestinationResponse:
    dest = td.destination
    return TripDestinationResponse(
        id=td.id,
        trip_id=td.trip_id,
        destination_id=td.destination_id,
        name=dest.name if dest else (td.custom_name or "Unnamed Stop"),
        city_name=(dest.city.name if dest and dest.city else td.city_name),
        state_name=(dest.city.state.name if dest and dest.city and dest.city.state else None),
        category=dest.category if dest else None,
        latitude=dest.latitude if dest and dest.latitude is not None else td.latitude,
        longitude=dest.longitude if dest and dest.longitude is not None else td.longitude,
        notes=td.notes,
        order_index=td.order_index,
    )


def _serialize_trip(trip: Trip, role: str, db: Session) -> TripResponse:
    est_sum = (
        db.query(func.coalesce(func.sum(ItineraryItem.estimated_cost), 0))
        .join(ItineraryDay, ItineraryItem.day_id == ItineraryDay.id)
        .filter(ItineraryDay.trip_id == trip.id)
        .scalar()
    )
    spent_sum = (
        db.query(func.coalesce(func.sum(Expense.amount), 0))
        .filter(Expense.trip_id == trip.id)
        .scalar()
    )
    tds = (
        db.query(TripDestination)
        .options(
            joinedload(TripDestination.destination)
            .joinedload(Destination.city)
            .joinedload(City.state)
        )
        .filter(TripDestination.trip_id == trip.id)
        .order_by(TripDestination.order_index)
        .all()
    )
    return TripResponse(
        id=trip.id,
        user_id=trip.user_id,
        title=trip.title,
        description=trip.description,
        origin_city=trip.origin_city,
        start_date=trip.start_date,
        end_date=trip.end_date,
        duration_days=(trip.end_date - trip.start_date).days + 1,
        travelers_count=trip.travelers_count,
        budget=Decimal(str(trip.budget)).quantize(Decimal("0.01")),
        currency_code=trip.currency_code,
        travel_style=trip.travel_style,
        interests=trip.interests,
        transportation_preference=trip.transportation_preference,
        accommodation_preference=trip.accommodation_preference,
        dietary_preferences=trip.dietary_preferences,
        status=trip.status,
        is_public=trip.is_public,
        is_saved=trip.is_saved,
        my_role=role,
        destinations=[_serialize_trip_dest(td) for td in tds],
        total_estimated_cost=Decimal(str(est_sum)).quantize(Decimal("0.01")),
        total_spent=Decimal(str(spent_sum)).quantize(Decimal("0.01")),
        created_at=trip.created_at.isoformat() if trip.created_at else None,
        updated_at=trip.updated_at.isoformat() if trip.updated_at else None,
    )


def _detect_overlaps(items: list[ItineraryItem]) -> list[str]:
    warnings: list[str] = []
    timed = []
    for item in items:
        if item.start_time and item.duration_minutes:
            start_min = item.start_time.hour * 60 + item.start_time.minute
            end_min = start_min + item.duration_minutes
            timed.append((start_min, end_min, item.title))
    timed.sort()
    for i in range(len(timed) - 1):
        s1, e1, t1 = timed[i]
        s2, e2, t2 = timed[i + 1]
        if s2 < e1:
            warnings.append(f"Schedule overlap between '{t1}' and '{t2}'.")
    return warnings


@router.get("/", response_model=list[TripResponse])
def list_my_trips(
    status_filter: str | None = Query(default=None, alias="status"),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    trip_ids = list_accessible_trip_ids(current_user, db)
    if not trip_ids:
        return []
    query = db.query(Trip).filter(Trip.id.in_(trip_ids))
    if status_filter:
        query = query.filter(Trip.status == status_filter)
    trips = query.order_by(Trip.start_date.desc(), Trip.id.desc()).all()
    out = []
    for t in trips:
        _, role = get_trip_with_role(t.id, current_user, db, min_role="viewer")
        out.append(_serialize_trip(t, role, db))
    return out


@router.post("/", response_model=TripResponse, status_code=status.HTTP_201_CREATED)
def create_trip(
    data: TripCreate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    trip = Trip(user_id=current_user.id, **data.model_dump())
    db.add(trip)
    db.commit()
    db.refresh(trip)
    _sync_itinerary_days(trip, db)
    return _serialize_trip(trip, "owner", db)


@router.get("/{trip_id}", response_model=TripResponse)
def get_trip(
    trip_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    trip, role = get_trip_with_role(trip_id, current_user, db, min_role="viewer")
    return _serialize_trip(trip, role, db)


@router.put("/{trip_id}", response_model=TripResponse)
def update_trip(
    trip_id: int,
    updates: TripUpdate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    trip, role = get_trip_with_role(trip_id, current_user, db, min_role="editor")
    payload = updates.model_dump(exclude_unset=True)
    new_start = payload.get("start_date", trip.start_date)
    new_end = payload.get("end_date", trip.end_date)
    if new_end < new_start:
        raise HTTPException(
            status_code=422, detail="End date must be on or after start date"
        )
    if (new_end - new_start).days > 60:
        raise HTTPException(
            status_code=422, detail="Trip duration cannot exceed 60 days"
        )
    for field, value in payload.items():
        setattr(trip, field, value)
    db.commit()
    db.refresh(trip)
    if "start_date" in payload or "end_date" in payload:
        _sync_itinerary_days(trip, db)
    return _serialize_trip(trip, role, db)


@router.delete("/{trip_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_trip(
    trip_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    trip, _ = get_trip_with_role(trip_id, current_user, db, min_role="owner")
    db.delete(trip)
    db.commit()
    return None


@router.post("/{trip_id}/duplicate", response_model=TripResponse, status_code=status.HTTP_201_CREATED)
def duplicate_trip(
    trip_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    source, _ = get_trip_with_role(trip_id, current_user, db, min_role="viewer")
    new_trip = Trip(
        user_id=current_user.id,
        title=f"{source.title} (Copy)"[:150],
        description=source.description,
        origin_city=source.origin_city,
        start_date=source.start_date,
        end_date=source.end_date,
        travelers_count=source.travelers_count,
        budget=source.budget,
        currency_code=source.currency_code,
        travel_style=source.travel_style,
        interests=source.interests,
        transportation_preference=source.transportation_preference,
        accommodation_preference=source.accommodation_preference,
        dietary_preferences=source.dietary_preferences,
        status="planning",
    )
    db.add(new_trip)
    db.flush()

    for td in source.trip_destinations:
        db.add(
            TripDestination(
                trip_id=new_trip.id,
                destination_id=td.destination_id,
                custom_name=td.custom_name,
                city_name=td.city_name,
                latitude=td.latitude,
                longitude=td.longitude,
                notes=td.notes,
                order_index=td.order_index,
            )
        )

    for day in source.itinerary_days:
        new_day = ItineraryDay(
            trip_id=new_trip.id,
            day_number=day.day_number,
            date=day.date,
            title=day.title,
            summary=day.summary,
        )
        db.add(new_day)
        db.flush()
        for item in day.items:
            db.add(
                ItineraryItem(
                    day_id=new_day.id,
                    destination_id=item.destination_id,
                    title=item.title,
                    description=item.description,
                    category=item.category,
                    time_slot=item.time_slot,
                    start_time=item.start_time,
                    duration_minutes=item.duration_minutes,
                    location_name=item.location_name,
                    latitude=item.latitude,
                    longitude=item.longitude,
                    transportation_details=item.transportation_details,
                    estimated_cost=item.estimated_cost,
                    currency_code=item.currency_code,
                    notes=item.notes,
                    order_index=item.order_index,
                    is_ai_generated=item.is_ai_generated,
                )
            )
    db.commit()
    db.refresh(new_trip)
    return _serialize_trip(new_trip, "owner", db)


@router.post("/{trip_id}/destinations", response_model=TripDestinationResponse, status_code=201)
def add_trip_destination(
    trip_id: int,
    data: TripDestinationCreate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    get_trip_with_role(trip_id, current_user, db, min_role="editor")

    if data.destination_id is not None:
        dest = db.query(Destination).filter(Destination.id == data.destination_id).first()
        if not dest:
            raise HTTPException(status_code=404, detail="Destination not found")
        dup = (
            db.query(TripDestination)
            .filter(
                TripDestination.trip_id == trip_id,
                TripDestination.destination_id == data.destination_id,
            )
            .first()
        )
        if dup:
            raise HTTPException(status_code=409, detail="Destination is already in this trip")

    max_order = (
        db.query(func.coalesce(func.max(TripDestination.order_index), -1))
        .filter(TripDestination.trip_id == trip_id)
        .scalar()
    )
    td = TripDestination(
        trip_id=trip_id,
        destination_id=data.destination_id,
        custom_name=data.custom_name,
        city_name=data.city_name,
        latitude=data.latitude,
        longitude=data.longitude,
        notes=data.notes,
        order_index=data.order_index if data.order_index else (max_order + 1),
    )
    db.add(td)
    db.commit()
    td = (
        db.query(TripDestination)
        .options(
            joinedload(TripDestination.destination)
            .joinedload(Destination.city)
            .joinedload(City.state)
        )
        .filter(TripDestination.id == td.id)
        .first()
    )
    return _serialize_trip_dest(td)


@router.delete("/{trip_id}/destinations/{trip_dest_id}", status_code=204)
def remove_trip_destination(
    trip_id: int,
    trip_dest_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    get_trip_with_role(trip_id, current_user, db, min_role="editor")
    td = (
        db.query(TripDestination)
        .filter(TripDestination.id == trip_dest_id, TripDestination.trip_id == trip_id)
        .first()
    )
    if not td:
        raise HTTPException(status_code=404, detail="Trip destination not found")
    db.delete(td)
    db.commit()
    return None


# ---- Manual Itinerary Builder ----
@router.get("/{trip_id}/itinerary", response_model=FullItineraryResponse)
def get_trip_itinerary(
    trip_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    trip, _ = get_trip_with_role(trip_id, current_user, db, min_role="viewer")
    days = _sync_itinerary_days(trip, db)
    day_responses = []
    total_cost = Decimal("0.00")
    all_warnings: list[str] = []

    for day in days:
        items_sorted = sorted(day.items, key=lambda x: (x.order_index, x.id))
        day_cost = sum((Decimal(str(i.estimated_cost)) for i in items_sorted), Decimal("0.00"))
        total_cost += day_cost
        warnings = _detect_overlaps(items_sorted)
        for w in warnings:
            all_warnings.append(f"Day {day.day_number}: {w}")
        day_responses.append(
            ItineraryDayResponse(
                id=day.id,
                trip_id=day.trip_id,
                day_number=day.day_number,
                date=day.date,
                title=day.title,
                summary=day.summary,
                items=[ItineraryItemResponse.model_validate(i) for i in items_sorted],
                day_estimated_cost=day_cost.quantize(Decimal("0.01")),
                warnings=warnings,
            )
        )

    return FullItineraryResponse(
        trip_id=trip.id,
        days=day_responses,
        total_estimated_cost=total_cost.quantize(Decimal("0.01")),
        warnings=all_warnings,
    )


@router.post("/{trip_id}/itinerary/days/{day_number}/items", response_model=ItineraryItemResponse, status_code=201)
def add_itinerary_item(
    trip_id: int,
    day_number: int,
    data: ItineraryItemCreate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    trip, _ = get_trip_with_role(trip_id, current_user, db, min_role="editor")
    days = _sync_itinerary_days(trip, db)
    target_day = next((d for d in days if d.day_number == day_number), None)
    if target_day is None:
        raise HTTPException(
            status_code=400,
            detail=f"Day {day_number} is outside the trip date range (1-{len(days)})",
        )

    lat, lon, loc = data.latitude, data.longitude, data.location_name
    if data.destination_id is not None:
        dest = db.query(Destination).filter(Destination.id == data.destination_id).first()
        if not dest:
            raise HTTPException(status_code=404, detail="Destination not found")
        if lat is None:
            lat = dest.latitude
        if lon is None:
            lon = dest.longitude
        if not loc:
            loc = dest.name

    max_order = (
        db.query(func.coalesce(func.max(ItineraryItem.order_index), -1))
        .filter(ItineraryItem.day_id == target_day.id)
        .scalar()
    )
    payload = data.model_dump()
    payload["latitude"] = lat
    payload["longitude"] = lon
    payload["location_name"] = loc
    payload["order_index"] = (
        data.order_index if data.order_index is not None else (max_order + 1)
    )

    item = ItineraryItem(day_id=target_day.id, **payload)
    db.add(item)
    db.commit()
    db.refresh(item)
    return item


@router.put("/{trip_id}/itinerary/items/{item_id}", response_model=ItineraryItemResponse)
def update_itinerary_item(
    trip_id: int,
    item_id: int,
    updates: ItineraryItemUpdate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    get_trip_with_role(trip_id, current_user, db, min_role="editor")
    item = (
        db.query(ItineraryItem)
        .join(ItineraryDay, ItineraryItem.day_id == ItineraryDay.id)
        .filter(ItineraryItem.id == item_id, ItineraryDay.trip_id == trip_id)
        .first()
    )
    if not item:
        raise HTTPException(status_code=404, detail="Itinerary item not found")
    payload = updates.model_dump(exclude_unset=True)
    if "destination_id" in payload and payload["destination_id"] is not None:
        if not db.query(Destination).filter(Destination.id == payload["destination_id"]).first():
            raise HTTPException(status_code=404, detail="Destination not found")
    for field, value in payload.items():
        setattr(item, field, value)
    db.commit()
    db.refresh(item)
    return item


@router.delete("/{trip_id}/itinerary/items/{item_id}", status_code=204)
def delete_itinerary_item(
    trip_id: int,
    item_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    get_trip_with_role(trip_id, current_user, db, min_role="editor")
    item = (
        db.query(ItineraryItem)
        .join(ItineraryDay, ItineraryItem.day_id == ItineraryDay.id)
        .filter(ItineraryItem.id == item_id, ItineraryDay.trip_id == trip_id)
        .first()
    )
    if not item:
        raise HTTPException(status_code=404, detail="Itinerary item not found")
    db.delete(item)
    db.commit()
    return None


@router.put("/{trip_id}/itinerary/days/{day_number}/reorder", response_model=list[ItineraryItemResponse])
def reorder_day_items(
    trip_id: int,
    day_number: int,
    payload: ItineraryReorderRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    get_trip_with_role(trip_id, current_user, db, min_role="editor")
    day = (
        db.query(ItineraryDay)
        .filter(ItineraryDay.trip_id == trip_id, ItineraryDay.day_number == day_number)
        .first()
    )
    if not day:
        raise HTTPException(status_code=404, detail="Itinerary day not found")
    items_map = {
        i.id: i
        for i in db.query(ItineraryItem).filter(ItineraryItem.day_id == day.id).all()
    }
    for idx, item_id in enumerate(payload.item_ids):
        if item_id in items_map:
            items_map[item_id].order_index = idx
    db.commit()
    return (
        db.query(ItineraryItem)
        .filter(ItineraryItem.day_id == day.id)
        .order_by(ItineraryItem.order_index)
        .all()
    )
