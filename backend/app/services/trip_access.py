from fastapi import HTTPException, status
from sqlalchemy.orm import Session

from app.models.collaboration import TripCollaborator
from app.models.trip import Trip
from app.models.user import User

ROLE_RANK = {
    "viewer": 1,
    "editor": 2,
    "owner": 3,
}


def get_trip_with_role(
    trip_id: int,
    user: User,
    db: Session,
    min_role: str = "viewer",
) -> tuple[Trip, str]:
    """Fetch a trip and verify the user's effective role.

    Enforces strict IDOR protection: unauthorized users receive 404 or 403.
    """
    trip = db.query(Trip).filter(Trip.id == trip_id).first()
    if trip is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Trip not found",
        )

    role: str | None = None
    if trip.user_id == user.id:
        role = "owner"
    else:
        collab = (
            db.query(TripCollaborator)
            .filter(
                TripCollaborator.trip_id == trip_id,
                TripCollaborator.user_id == user.id,
            )
            .first()
        )
        if collab:
            role = collab.role

    if role is None:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="You do not have access to this trip",
        )

    if ROLE_RANK.get(role, 0) < ROLE_RANK.get(min_role, 1):
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail=f"This action requires {min_role} permission on the trip",
        )

    return trip, role


def list_accessible_trip_ids(user: User, db: Session) -> list[int]:
    owned = [r[0] for r in db.query(Trip.id).filter(Trip.user_id == user.id).all()]
    shared = [
        r[0]
        for r in db.query(TripCollaborator.trip_id)
        .filter(TripCollaborator.user_id == user.id)
        .all()
    ]
    return list(set(owned + shared))
