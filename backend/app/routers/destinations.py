import math
from decimal import Decimal

from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy import or_
from sqlalchemy.orm import Session, joinedload

from app.core.database import get_db
from app.core.dependencies import require_admin
from app.models.city import City
from app.models.destination import Destination, DestinationImage
from app.models.state import State
from app.models.user import User
from app.schemas.destination import (
    DestinationCreate,
    DestinationImageCreate,
    DestinationImageResponse,
    DestinationListResponse,
    DestinationResponse,
    DestinationUpdate,
)

router = APIRouter(prefix="/destinations", tags=["Destinations"])


def haversine_km(lat1: float, lon1: float, lat2: float, lon2: float) -> float:
    r = 6371.0
    p1, p2 = math.radians(lat1), math.radians(lat2)
    dp = math.radians(lat2 - lat1)
    dl = math.radians(lon2 - lon1)
    a = math.sin(dp / 2) ** 2 + math.cos(p1) * math.cos(p2) * math.sin(dl / 2) ** 2
    return round(2 * r * math.asin(math.sqrt(a)), 2)


def serialize_destination(
    dest: Destination,
    distance_km: float | None = None,
) -> DestinationResponse:
    city = dest.city
    state = city.state if city else None
    country = state.country if state else None
    return DestinationResponse(
        id=dest.id,
        name=dest.name,
        description=dest.description,
        category=dest.category,
        address=dest.address,
        latitude=dest.latitude,
        longitude=dest.longitude,
        entry_fee=dest.entry_fee,
        currency_code=dest.currency_code,
        estimated_duration_minutes=dest.estimated_duration_minutes,
        best_season=dest.best_season,
        opening_hours=dest.opening_hours,
        image_url=dest.image_url,
        is_featured=dest.is_featured,
        is_hidden_gem=dest.is_hidden_gem,
        is_active=dest.is_active,
        city_id=dest.city_id,
        city_name=city.name if city else None,
        state_name=state.name if state else None,
        country_name=country.name if country else None,
        distance_km=distance_km,
        images=[DestinationImageResponse.model_validate(img) for img in (dest.images or [])],
        created_at=dest.created_at,
        updated_at=dest.updated_at,
    )


def _base_query(db: Session):
    return db.query(Destination).options(
        joinedload(Destination.city).joinedload(City.state).joinedload(State.country),
        joinedload(Destination.images),
    )


@router.get("/categories", response_model=list[str])
def get_categories(db: Session = Depends(get_db)):
    rows = (
        db.query(Destination.category)
        .filter(Destination.is_active.is_(True))
        .distinct()
        .order_by(Destination.category)
        .all()
    )
    return [r[0] for r in rows]


@router.get("/featured", response_model=list[DestinationResponse])
def get_featured_destinations(
    limit: int = Query(default=8, ge=1, le=50),
    db: Session = Depends(get_db),
):
    dests = (
        _base_query(db)
        .filter(Destination.is_active.is_(True), Destination.is_featured.is_(True))
        .order_by(Destination.name)
        .limit(limit)
        .all()
    )
    return [serialize_destination(d) for d in dests]


@router.get("/hidden-gems", response_model=list[DestinationResponse])
def get_hidden_gems(
    state_id: int | None = Query(default=None),
    city_id: int | None = Query(default=None),
    limit: int = Query(default=20, ge=1, le=100),
    db: Session = Depends(get_db),
):
    query = _base_query(db).filter(
        Destination.is_active.is_(True),
        Destination.is_hidden_gem.is_(True),
    )
    if city_id is not None:
        query = query.filter(Destination.city_id == city_id)
    if state_id is not None:
        query = query.join(City).filter(City.state_id == state_id)
    return [serialize_destination(d) for d in query.order_by(Destination.name).limit(limit).all()]


@router.get("/nearby", response_model=list[DestinationResponse])
def get_nearby_destinations(
    latitude: float = Query(..., ge=-90, le=90),
    longitude: float = Query(..., ge=-180, le=180),
    radius_km: float = Query(default=100.0, gt=0, le=5000),
    exclude_id: int | None = Query(default=None),
    limit: int = Query(default=10, ge=1, le=50),
    db: Session = Depends(get_db),
):
    query = _base_query(db).filter(
        Destination.is_active.is_(True),
        Destination.latitude.is_not(None),
        Destination.longitude.is_not(None),
    )
    if exclude_id is not None:
        query = query.filter(Destination.id != exclude_id)

    results = []
    for dest in query.all():
        dist = haversine_km(latitude, longitude, dest.latitude, dest.longitude)
        if dist <= radius_km:
            results.append((dist, dest))

    results.sort(key=lambda item: item[0])
    return [serialize_destination(d, distance_km=dist) for dist, d in results[:limit]]


@router.get("/", response_model=DestinationListResponse)
def list_destinations(
    q: str | None = Query(default=None),
    country_id: int | None = Query(default=None),
    state_id: int | None = Query(default=None),
    city_id: int | None = Query(default=None),
    category: str | None = Query(default=None),
    featured: bool | None = Query(default=None),
    hidden_gem: bool | None = Query(default=None),
    max_fee: Decimal | None = Query(default=None, ge=0),
    include_inactive: bool = Query(default=False),
    sort_by: str = Query(default="name", pattern="^(name|entry_fee|created_at|category)$"),
    sort_order: str = Query(default="asc", pattern="^(asc|desc)$"),
    page: int = Query(default=1, ge=1),
    page_size: int = Query(default=12, ge=1, le=100),
    db: Session = Depends(get_db),
):
    query = _base_query(db)
    joined_city = False
    joined_state = False

    if not include_inactive:
        query = query.filter(Destination.is_active.is_(True))

    if city_id is not None:
        query = query.filter(Destination.city_id == city_id)

    if state_id is not None or country_id is not None:
        query = query.join(City, Destination.city_id == City.id)
        joined_city = True
        if state_id is not None:
            query = query.filter(City.state_id == state_id)
        if country_id is not None:
            query = query.join(State, City.state_id == State.id)
            joined_state = True
            query = query.filter(State.country_id == country_id)

    if category:
        query = query.filter(Destination.category.ilike(category.strip()))

    if featured is not None:
        query = query.filter(Destination.is_featured.is_(featured))

    if hidden_gem is not None:
        query = query.filter(Destination.is_hidden_gem.is_(hidden_gem))

    if max_fee is not None:
        query = query.filter(
            or_(Destination.entry_fee.is_(None), Destination.entry_fee <= max_fee)
        )

    if q:
        term = f"%{q.strip()}%"
        if not joined_city:
            query = query.join(City, Destination.city_id == City.id)
            joined_city = True
        if not joined_state:
            query = query.join(State, City.state_id == State.id)
        query = query.filter(
            or_(
                Destination.name.ilike(term),
                Destination.description.ilike(term),
                Destination.category.ilike(term),
                City.name.ilike(term),
                State.name.ilike(term),
            )
        )

    total = query.distinct().count()

    sort_col_map = {
        "name": Destination.name,
        "entry_fee": Destination.entry_fee,
        "created_at": Destination.created_at,
        "category": Destination.category,
    }
    col = sort_col_map[sort_by]
    order_expr = col.desc() if sort_order == "desc" else col.asc()

    items = (
        query.order_by(order_expr)
        .offset((page - 1) * page_size)
        .limit(page_size)
        .all()
    )
    total_pages = max(1, math.ceil(total / page_size))

    return DestinationListResponse(
        items=[serialize_destination(d) for d in items],
        total=total,
        page=page,
        page_size=page_size,
        total_pages=total_pages,
    )


@router.get("/{destination_id}", response_model=DestinationResponse)
def get_destination(destination_id: int, db: Session = Depends(get_db)):
    dest = _base_query(db).filter(Destination.id == destination_id).first()
    if not dest:
        raise HTTPException(status_code=404, detail="Destination not found")
    return serialize_destination(dest)


@router.get("/{destination_id}/nearby", response_model=list[DestinationResponse])
def get_nearby_to_destination(
    destination_id: int,
    radius_km: float = Query(default=150.0, gt=0, le=5000),
    limit: int = Query(default=6, ge=1, le=30),
    db: Session = Depends(get_db),
):
    dest = db.query(Destination).filter(Destination.id == destination_id).first()
    if not dest:
        raise HTTPException(status_code=404, detail="Destination not found")
    if dest.latitude is None or dest.longitude is None:
        return []
    return get_nearby_destinations(
        latitude=dest.latitude,
        longitude=dest.longitude,
        radius_km=radius_km,
        exclude_id=dest.id,
        limit=limit,
        db=db,
    )


@router.post(
    "/",
    response_model=DestinationResponse,
    status_code=status.HTTP_201_CREATED,
)
def create_destination(
    data: DestinationCreate,
    db: Session = Depends(get_db),
    _: User = Depends(require_admin),
):
    city = db.query(City).filter(City.id == data.city_id).first()
    if not city:
        raise HTTPException(status_code=404, detail="City not found")

    dest = Destination(**data.model_dump())
    db.add(dest)
    db.commit()
    dest = _base_query(db).filter(Destination.id == dest.id).first()
    return serialize_destination(dest)


@router.put("/{destination_id}", response_model=DestinationResponse)
def update_destination(
    destination_id: int,
    updates: DestinationUpdate,
    db: Session = Depends(get_db),
    _: User = Depends(require_admin),
):
    dest = db.query(Destination).filter(Destination.id == destination_id).first()
    if not dest:
        raise HTTPException(status_code=404, detail="Destination not found")
    payload = updates.model_dump(exclude_unset=True)
    if "city_id" in payload:
        city = db.query(City).filter(City.id == payload["city_id"]).first()
        if not city:
            raise HTTPException(status_code=404, detail="City not found")
    for field, value in payload.items():
        setattr(dest, field, value)
    db.commit()
    dest = _base_query(db).filter(Destination.id == destination_id).first()
    return serialize_destination(dest)


@router.delete("/{destination_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_destination(
    destination_id: int,
    db: Session = Depends(get_db),
    _: User = Depends(require_admin),
):
    dest = db.query(Destination).filter(Destination.id == destination_id).first()
    if not dest:
        raise HTTPException(status_code=404, detail="Destination not found")
    db.delete(dest)
    db.commit()
    return None


@router.post(
    "/{destination_id}/images",
    response_model=DestinationImageResponse,
    status_code=status.HTTP_201_CREATED,
)
def add_destination_image(
    destination_id: int,
    data: DestinationImageCreate,
    db: Session = Depends(get_db),
    _: User = Depends(require_admin),
):
    dest = db.query(Destination).filter(Destination.id == destination_id).first()
    if not dest:
        raise HTTPException(status_code=404, detail="Destination not found")
    image = DestinationImage(destination_id=destination_id, **data.model_dump())
    db.add(image)
    if data.is_primary and not dest.image_url:
        dest.image_url = data.image_url
    db.commit()
    db.refresh(image)
    return image
