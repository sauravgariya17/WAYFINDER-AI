from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.core.dependencies import require_admin
from app.models.country import Country
from app.models.state import State
from app.models.user import User
from app.schemas.state import StateCreate, StateResponse, StateUpdate

router = APIRouter(prefix="/states", tags=["States"])


@router.post(
    "/",
    response_model=StateResponse,
    status_code=status.HTTP_201_CREATED,
)
def create_state(
    data: StateCreate,
    db: Session = Depends(get_db),
    _: User = Depends(require_admin),
):
    country = db.query(Country).filter(Country.id == data.country_id).first()
    if not country:
        raise HTTPException(status_code=404, detail="Country not found")

    existing = (
        db.query(State)
        .filter(State.country_id == data.country_id, State.name == data.name)
        .first()
    )
    if existing:
        raise HTTPException(
            status_code=409,
            detail="State already exists in this country",
        )

    state = State(**data.model_dump())
    db.add(state)
    try:
        db.commit()
    except IntegrityError:
        db.rollback()
        raise HTTPException(status_code=409, detail="State already exists")
    db.refresh(state)
    return state


@router.get("/", response_model=list[StateResponse])
def get_states(
    country_id: int | None = Query(default=None),
    q: str | None = Query(default=None),
    db: Session = Depends(get_db),
):
    query = db.query(State)
    if country_id is not None:
        query = query.filter(State.country_id == country_id)
    if q:
        query = query.filter(State.name.ilike(f"%{q.strip()}%"))
    return query.order_by(State.name).all()


@router.get("/{state_id}", response_model=StateResponse)
def get_state(state_id: int, db: Session = Depends(get_db)):
    state = db.query(State).filter(State.id == state_id).first()
    if not state:
        raise HTTPException(status_code=404, detail="State not found")
    return state


@router.put("/{state_id}", response_model=StateResponse)
def update_state(
    state_id: int,
    updates: StateUpdate,
    db: Session = Depends(get_db),
    _: User = Depends(require_admin),
):
    state = db.query(State).filter(State.id == state_id).first()
    if not state:
        raise HTTPException(status_code=404, detail="State not found")
    payload = updates.model_dump(exclude_unset=True)
    if "country_id" in payload:
        country = db.query(Country).filter(Country.id == payload["country_id"]).first()
        if not country:
            raise HTTPException(status_code=404, detail="Country not found")
    for field, value in payload.items():
        setattr(state, field, value)
    try:
        db.commit()
    except IntegrityError:
        db.rollback()
        raise HTTPException(status_code=409, detail="State already exists in this country")
    db.refresh(state)
    return state


@router.delete("/{state_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_state(
    state_id: int,
    db: Session = Depends(get_db),
    _: User = Depends(require_admin),
):
    state = db.query(State).filter(State.id == state_id).first()
    if not state:
        raise HTTPException(status_code=404, detail="State not found")
    db.delete(state)
    db.commit()
    return None
