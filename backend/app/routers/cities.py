from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session, joinedload

from app.core.database import get_db
from app.core.dependencies import require_admin
from app.models.city import City
from app.models.state import State
from app.models.user import User
from app.schemas.city import CityCreate, CityResponse, CityUpdate

router = APIRouter(prefix="/cities", tags=["Cities"])


def _serialize_city(city: City) -> CityResponse:
    return CityResponse(
        id=city.id,
        name=city.name,
        description=city.description,
        latitude=city.latitude,
        longitude=city.longitude,
        image_url=city.image_url,
        is_popular=city.is_popular,
        state_id=city.state_id,
        state_name=city.state.name if city.state else None,
        country_name=city.state.country.name if city.state and city.state.country else None,
    )


@router.post(
    "/",
    response_model=CityResponse,
    status_code=status.HTTP_201_CREATED,
)
def create_city(
    data: CityCreate,
    db: Session = Depends(get_db),
    _: User = Depends(require_admin),
):
    state = db.query(State).filter(State.id == data.state_id).first()
    if not state:
        raise HTTPException(status_code=404, detail="State not found")

    existing = (
        db.query(City)
        .filter(City.state_id == data.state_id, City.name == data.name)
        .first()
    )
    if existing:
        raise HTTPException(status_code=409, detail="City already exists in this state")

    city = City(**data.model_dump())
    db.add(city)
    try:
        db.commit()
    except IntegrityError:
        db.rollback()
        raise HTTPException(status_code=409, detail="City already exists")
    city = (
        db.query(City)
        .options(joinedload(City.state).joinedload(State.country))
        .filter(City.id == city.id)
        .first()
    )
    return _serialize_city(city)


@router.get("/", response_model=list[CityResponse])
def get_cities(
    state_id: int | None = Query(default=None),
    country_id: int | None = Query(default=None),
    popular: bool | None = Query(default=None),
    q: str | None = Query(default=None),
    db: Session = Depends(get_db),
):
    query = db.query(City).options(joinedload(City.state).joinedload(State.country))
    if state_id is not None:
        query = query.filter(City.state_id == state_id)
    if country_id is not None:
        query = query.join(State).filter(State.country_id == country_id)
    if popular is not None:
        query = query.filter(City.is_popular.is_(popular))
    if q:
        query = query.filter(City.name.ilike(f"%{q.strip()}%"))
    return [_serialize_city(c) for c in query.order_by(City.name).all()]


@router.get("/{city_id}", response_model=CityResponse)
def get_city(city_id: int, db: Session = Depends(get_db)):
    city = (
        db.query(City)
        .options(joinedload(City.state).joinedload(State.country))
        .filter(City.id == city_id)
        .first()
    )
    if not city:
        raise HTTPException(status_code=404, detail="City not found")
    return _serialize_city(city)


@router.put("/{city_id}", response_model=CityResponse)
def update_city(
    city_id: int,
    updates: CityUpdate,
    db: Session = Depends(get_db),
    _: User = Depends(require_admin),
):
    city = db.query(City).filter(City.id == city_id).first()
    if not city:
        raise HTTPException(status_code=404, detail="City not found")
    payload = updates.model_dump(exclude_unset=True)
    if "state_id" in payload:
        state = db.query(State).filter(State.id == payload["state_id"]).first()
        if not state:
            raise HTTPException(status_code=404, detail="State not found")
    for field, value in payload.items():
        setattr(city, field, value)
    try:
        db.commit()
    except IntegrityError:
        db.rollback()
        raise HTTPException(status_code=409, detail="City already exists in this state")
    city = (
        db.query(City)
        .options(joinedload(City.state).joinedload(State.country))
        .filter(City.id == city.id)
        .first()
    )
    return _serialize_city(city)


@router.delete("/{city_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_city(
    city_id: int,
    db: Session = Depends(get_db),
    _: User = Depends(require_admin),
):
    city = db.query(City).filter(City.id == city_id).first()
    if not city:
        raise HTTPException(status_code=404, detail="City not found")
    db.delete(city)
    db.commit()
    return None
