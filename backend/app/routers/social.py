from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy import func
from sqlalchemy.orm import Session, joinedload

from app.core.database import get_db
from app.core.dependencies import get_current_user
from app.models.city import City
from app.models.destination import Destination
from app.models.social import Report, Review, SavedDestination
from app.models.state import State
from app.models.user import User
from app.schemas.domain import (
    ReportCreate,
    ReportResponse,
    ReviewCreate,
    ReviewResponse,
    ReviewSummaryResponse,
    ReviewUpdate,
    SavedDestinationCreate,
    SavedDestinationResponse,
)

router = APIRouter(tags=["Saved, Reviews & Reports"])


# ---- Saved Destinations ----
@router.get("/saved-destinations", response_model=list[SavedDestinationResponse])
def list_saved_destinations(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    rows = (
        db.query(SavedDestination)
        .options(
            joinedload(SavedDestination.destination)
            .joinedload(Destination.city)
            .joinedload(City.state)
        )
        .filter(SavedDestination.user_id == current_user.id)
        .order_by(SavedDestination.created_at.desc())
        .all()
    )
    out = []
    for r in rows:
        d = r.destination
        if not d:
            continue
        out.append(
            SavedDestinationResponse(
                id=r.id,
                destination_id=d.id,
                destination_name=d.name,
                category=d.category,
                city_name=d.city.name if d.city else None,
                state_name=d.city.state.name if d.city and d.city.state else None,
                image_url=d.image_url,
                notes=r.notes,
                created_at=r.created_at,
            )
        )
    return out


@router.post("/saved-destinations", response_model=SavedDestinationResponse, status_code=201)
def save_destination(
    data: SavedDestinationCreate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    dest = (
        db.query(Destination)
        .options(joinedload(Destination.city).joinedload(City.state))
        .filter(Destination.id == data.destination_id)
        .first()
    )
    if not dest:
        raise HTTPException(status_code=404, detail="Destination not found")

    existing = (
        db.query(SavedDestination)
        .filter(
            SavedDestination.user_id == current_user.id,
            SavedDestination.destination_id == data.destination_id,
        )
        .first()
    )
    if existing:
        if data.notes is not None:
            existing.notes = data.notes
            db.commit()
            db.refresh(existing)
        row = existing
    else:
        row = SavedDestination(
            user_id=current_user.id,
            destination_id=data.destination_id,
            notes=data.notes,
        )
        db.add(row)
        db.commit()
        db.refresh(row)

    return SavedDestinationResponse(
        id=row.id,
        destination_id=dest.id,
        destination_name=dest.name,
        category=dest.category,
        city_name=dest.city.name if dest.city else None,
        state_name=dest.city.state.name if dest.city and dest.city.state else None,
        image_url=dest.image_url,
        notes=row.notes,
        created_at=row.created_at,
    )


@router.delete("/saved-destinations/{destination_id}", status_code=204)
def unsave_destination(
    destination_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    row = (
        db.query(SavedDestination)
        .filter(
            SavedDestination.user_id == current_user.id,
            SavedDestination.destination_id == destination_id,
        )
        .first()
    )
    if not row:
        raise HTTPException(status_code=404, detail="Saved destination not found")
    db.delete(row)
    db.commit()
    return None


# ---- Reviews ----
@router.get("/reviews/destination/{destination_id}", response_model=ReviewSummaryResponse)
def get_destination_reviews(destination_id: int, db: Session = Depends(get_db)):
    if not db.query(Destination.id).filter(Destination.id == destination_id).first():
        raise HTTPException(status_code=404, detail="Destination not found")

    rows = (
        db.query(Review)
        .options(joinedload(Review.user))
        .filter(Review.destination_id == destination_id, Review.status == "approved")
        .order_by(Review.created_at.desc())
        .all()
    )
    avg_rating = (
        db.query(func.avg(Review.rating))
        .filter(Review.destination_id == destination_id, Review.status == "approved")
        .scalar()
    )
    return ReviewSummaryResponse(
        destination_id=destination_id,
        average_rating=round(float(avg_rating), 2) if avg_rating is not None else 0.0,
        total_reviews=len(rows),
        reviews=[
            ReviewResponse(
                id=r.id,
                user_id=r.user_id,
                user_name=r.user.name if r.user else "Traveler",
                destination_id=r.destination_id,
                rating=r.rating,
                title=r.title,
                comment=r.comment,
                visit_date=r.visit_date,
                status=r.status,
                created_at=r.created_at,
            )
            for r in rows
        ],
    )


@router.post("/reviews", response_model=ReviewResponse, status_code=201)
def create_review(
    data: ReviewCreate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    if not db.query(Destination.id).filter(Destination.id == data.destination_id).first():
        raise HTTPException(status_code=404, detail="Destination not found")

    review = Review(
        user_id=current_user.id,
        destination_id=data.destination_id,
        rating=data.rating,
        title=data.title.strip() if data.title else None,
        comment=data.comment.strip(),
        visit_date=data.visit_date,
        status="approved",
    )
    db.add(review)
    db.commit()
    db.refresh(review)
    return ReviewResponse(
        id=review.id,
        user_id=current_user.id,
        user_name=current_user.name,
        destination_id=review.destination_id,
        rating=review.rating,
        title=review.title,
        comment=review.comment,
        visit_date=review.visit_date,
        status=review.status,
        created_at=review.created_at,
    )


@router.put("/reviews/{review_id}", response_model=ReviewResponse)
def update_review(
    review_id: int,
    updates: ReviewUpdate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    review = db.query(Review).filter(Review.id == review_id).first()
    if not review:
        raise HTTPException(status_code=404, detail="Review not found")
    if review.user_id != current_user.id and current_user.role != "admin":
        raise HTTPException(status_code=403, detail="Not authorized to edit this review")
    for field, value in updates.model_dump(exclude_unset=True).items():
        setattr(review, field, value)
    db.commit()
    db.refresh(review)
    owner = db.query(User).filter(User.id == review.user_id).first()
    return ReviewResponse(
        id=review.id,
        user_id=review.user_id,
        user_name=owner.name if owner else "Traveler",
        destination_id=review.destination_id,
        rating=review.rating,
        title=review.title,
        comment=review.comment,
        visit_date=review.visit_date,
        status=review.status,
        created_at=review.created_at,
    )


@router.delete("/reviews/{review_id}", status_code=204)
def delete_review(
    review_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    review = db.query(Review).filter(Review.id == review_id).first()
    if not review:
        raise HTTPException(status_code=404, detail="Review not found")
    if review.user_id != current_user.id and current_user.role != "admin":
        raise HTTPException(status_code=403, detail="Not authorized to delete this review")
    db.delete(review)
    db.commit()
    return None


# ---- Reports ----
@router.post("/reports", response_model=ReportResponse, status_code=status.HTTP_201_CREATED)
def submit_report(
    data: ReportCreate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    report = Report(
        reporter_id=current_user.id,
        target_type=data.target_type,
        target_id=data.target_id,
        reason=data.reason.strip(),
        status="open",
    )
    db.add(report)
    db.commit()
    db.refresh(report)
    return report
