from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.core.dependencies import require_admin
from app.models.country import Country
from app.models.user import User
from app.schemas.country import CountryCreate, CountryResponse, CountryUpdate

router = APIRouter(prefix="/countries", tags=["Countries"])


@router.post(
    "/",
    response_model=CountryResponse,
    status_code=status.HTTP_201_CREATED,
)
def create_country(
    country_data: CountryCreate,
    db: Session = Depends(get_db),
    _: User = Depends(require_admin),
):
    existing_country = (
        db.query(Country)
        .filter(
            (Country.name == country_data.name)
            | (Country.code == country_data.code.upper())
        )
        .first()
    )
    if existing_country:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Country already exists",
        )

    new_country = Country(**country_data.model_dump())
    db.add(new_country)
    try:
        db.commit()
    except IntegrityError:
        db.rollback()
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Country already exists",
        )
    db.refresh(new_country)
    return new_country


@router.get("/", response_model=list[CountryResponse])
def get_countries(
    include_inactive: bool = False,
    db: Session = Depends(get_db),
):
    query = db.query(Country)
    if not include_inactive:
        query = query.filter(Country.is_active.is_(True))
    return query.order_by(Country.name).all()


@router.get("/{country_id}", response_model=CountryResponse)
def get_country(country_id: int, db: Session = Depends(get_db)):
    country = db.query(Country).filter(Country.id == country_id).first()
    if not country:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Country not found",
        )
    return country


@router.put("/{country_id}", response_model=CountryResponse)
def update_country(
    country_id: int,
    updates: CountryUpdate,
    db: Session = Depends(get_db),
    _: User = Depends(require_admin),
):
    country = db.query(Country).filter(Country.id == country_id).first()
    if not country:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Country not found",
        )
    for field, value in updates.model_dump(exclude_unset=True).items():
        setattr(country, field, value)
    try:
        db.commit()
    except IntegrityError:
        db.rollback()
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Country name or code already exists",
        )
    db.refresh(country)
    return country


@router.delete("/{country_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_country(
    country_id: int,
    db: Session = Depends(get_db),
    _: User = Depends(require_admin),
):
    country = db.query(Country).filter(Country.id == country_id).first()
    if not country:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Country not found",
        )
    db.delete(country)
    db.commit()
    return None
