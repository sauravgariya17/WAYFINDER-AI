from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session, joinedload

from app.core.database import get_db
from app.core.dependencies import require_admin
from app.models.assistant import TravelMemory
from app.models.city import City
from app.models.country import Country
from app.models.destination import Destination
from app.models.social import Report, Review
from app.models.state import State
from app.models.trip import Trip
from app.models.user import User
from app.schemas.domain import (
    AdminStatsResponse,
    AdminUserUpdate,
    ReportResponse,
    ReportUpdate,
    ReviewResponse,
)
from app.schemas.user import UserResponse

router = APIRouter(prefix="/admin", tags=["Admin"], dependencies=[Depends(require_admin)])


@router.get("/stats", response_model=AdminStatsResponse)
def get_admin_stats(db: Session = Depends(get_db)):
    return AdminStatsResponse(
        total_users=db.query(User).count(),
        active_users=db.query(User).filter(User.is_active.is_(True)).count(),
        total_countries=db.query(Country).count(),
        total_states=db.query(State).count(),
        total_cities=db.query(City).count(),
        total_destinations=db.query(Destination).count(),
        featured_destinations=db.query(Destination).filter(Destination.is_featured.is_(True)).count(),
        total_trips=db.query(Trip).count(),
        total_reviews=db.query(Review).count(),
        open_reports=db.query(Report).filter(Report.status == "open").count(),
        total_memories=db.query(TravelMemory).count(),
    )


@router.get("/users", response_model=list[UserResponse])
def list_users(
    q: str | None = Query(default=None),
    db: Session = Depends(get_db),
):
    query = db.query(User)
    if q:
        term = f"%{q.strip()}%"
        query = query.filter((User.name.ilike(term)) | (User.email.ilike(term)))
    return query.order_by(User.created_at.desc()).all()


@router.put("/users/{user_id}", response_model=UserResponse)
def update_user_admin(
    user_id: int,
    updates: AdminUserUpdate,
    db: Session = Depends(get_db),
):
    user = db.query(User).filter(User.id == user_id).first()
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    for field, value in updates.model_dump(exclude_unset=True).items():
        setattr(user, field, value)
    db.commit()
    db.refresh(user)
    return user


@router.get("/reviews", response_model=list[ReviewResponse])
def list_all_reviews(db: Session = Depends(get_db)):
    rows = db.query(Review).options(joinedload(Review.user)).order_by(Review.created_at.desc()).all()
    return [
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
    ]


@router.put("/reviews/{review_id}/status")
def moderate_review(
    review_id: int,
    status: str = Query(..., pattern="^(approved|pending|rejected)$"),
    db: Session = Depends(get_db),
):
    review = db.query(Review).filter(Review.id == review_id).first()
    if not review:
        raise HTTPException(status_code=404, detail="Review not found")
    review.status = status
    db.commit()
    return {"id": review.id, "status": review.status}


@router.get("/reports", response_model=list[ReportResponse])
def list_reports(db: Session = Depends(get_db)):
    return db.query(Report).order_by(Report.created_at.desc()).all()


@router.put("/reports/{report_id}", response_model=ReportResponse)
def update_report(
    report_id: int,
    data: ReportUpdate,
    db: Session = Depends(get_db),
):
    report = db.query(Report).filter(Report.id == report_id).first()
    if not report:
        raise HTTPException(status_code=404, detail="Report not found")
    report.status = data.status
    if data.admin_notes is not None:
        report.admin_notes = data.admin_notes
    db.commit()
    db.refresh(report)
    return report
