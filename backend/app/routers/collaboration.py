from datetime import datetime, timezone

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session, joinedload

from app.core.database import get_db
from app.core.dependencies import get_current_user
from app.models.assistant import Notification
from app.models.collaboration import (
    TripCollaborator,
    TripComment,
    TripInvitation,
    TripVote,
)
from app.models.destination import Destination
from app.models.trip import Trip
from app.models.user import User
from app.schemas.domain import (
    CollaboratorResponse,
    CollaboratorRoleUpdate,
    CommentCreate,
    CommentResponse,
    InvitationCreate,
    InvitationResponse,
    VoteCreate,
    VoteSummaryResponse,
)
from app.services.trip_access import get_trip_with_role

router = APIRouter(tags=["Group Travel Collaboration"])


@router.get("/trips/{trip_id}/collaborators", response_model=list[CollaboratorResponse])
def list_collaborators(
    trip_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    trip, _ = get_trip_with_role(trip_id, current_user, db, min_role="viewer")
    owner = db.query(User).filter(User.id == trip.user_id).first()
    out = []
    if owner:
        out.append(
            CollaboratorResponse(
                id=0,
                user_id=owner.id,
                user_name=owner.name,
                user_email=owner.email,
                role="owner",
                joined_at=trip.created_at,
            )
        )
    collabs = (
        db.query(TripCollaborator)
        .options(joinedload(TripCollaborator.user))
        .filter(TripCollaborator.trip_id == trip_id)
        .all()
    )
    for c in collabs:
        if c.user:
            out.append(
                CollaboratorResponse(
                    id=c.id,
                    user_id=c.user.id,
                    user_name=c.user.name,
                    user_email=c.user.email,
                    role=c.role,
                    joined_at=c.joined_at,
                )
            )
    return out


@router.post("/trips/{trip_id}/invitations", response_model=InvitationResponse, status_code=201)
def invite_collaborator(
    trip_id: int,
    data: InvitationCreate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    trip, _ = get_trip_with_role(trip_id, current_user, db, min_role="owner")
    email = str(data.invitee_email).strip().lower()
    if email == current_user.email.lower():
        raise HTTPException(status_code=400, detail="You are already the owner of this trip")

    invitee = db.query(User).filter(User.email == email).first()
    if invitee:
        already = (
            db.query(TripCollaborator)
            .filter(
                TripCollaborator.trip_id == trip_id,
                TripCollaborator.user_id == invitee.id,
            )
            .first()
        )
        if already:
            raise HTTPException(status_code=409, detail="User is already a collaborator")

    pending = (
        db.query(TripInvitation)
        .filter(
            TripInvitation.trip_id == trip_id,
            TripInvitation.invitee_email == email,
            TripInvitation.status == "pending",
        )
        .first()
    )
    if pending:
        raise HTTPException(status_code=409, detail="An invitation is already pending for this email")

    inv = TripInvitation(
        trip_id=trip_id,
        inviter_id=current_user.id,
        invitee_email=email,
        invitee_user_id=invitee.id if invitee else None,
        role=data.role,
        message=data.message,
        status="pending",
    )
    db.add(inv)
    if invitee:
        db.add(
            Notification(
                user_id=invitee.id,
                title="Trip Collaboration Invite",
                message=f"{current_user.name} invited you to '{trip.title}' as {data.role}.",
                category="invite",
                link="/groups",
            )
        )
    db.commit()
    db.refresh(inv)
    return InvitationResponse(
        id=inv.id,
        trip_id=trip.id,
        trip_title=trip.title,
        inviter_name=current_user.name,
        invitee_email=inv.invitee_email,
        role=inv.role,
        status=inv.status,
        message=inv.message,
        created_at=inv.created_at,
    )


@router.get("/invitations/me", response_model=list[InvitationResponse])
def list_my_invitations(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    invs = (
        db.query(TripInvitation)
        .options(joinedload(TripInvitation.trip), joinedload(TripInvitation.inviter))
        .filter(
            (TripInvitation.invitee_email == current_user.email.lower())
            | (TripInvitation.invitee_user_id == current_user.id)
        )
        .order_by(TripInvitation.created_at.desc())
        .all()
    )
    return [
        InvitationResponse(
            id=i.id,
            trip_id=i.trip_id,
            trip_title=i.trip.title if i.trip else "Trip",
            inviter_name=i.inviter.name if i.inviter else "Traveler",
            invitee_email=i.invitee_email,
            role=i.role,
            status=i.status,
            message=i.message,
            created_at=i.created_at,
        )
        for i in invs
    ]


@router.post("/invitations/{invitation_id}/respond", response_model=InvitationResponse)
def respond_invitation(
    invitation_id: int,
    action: str,  # accept | reject
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    if action not in ("accept", "reject"):
        raise HTTPException(status_code=400, detail="Action must be 'accept' or 'reject'")

    inv = (
        db.query(TripInvitation)
        .options(joinedload(TripInvitation.trip), joinedload(TripInvitation.inviter))
        .filter(TripInvitation.id == invitation_id)
        .first()
    )
    if not inv:
        raise HTTPException(status_code=404, detail="Invitation not found")
    if (
        inv.invitee_email.lower() != current_user.email.lower()
        and inv.invitee_user_id != current_user.id
    ):
        raise HTTPException(status_code=403, detail="This invitation is not addressed to you")
    if inv.status != "pending":
        raise HTTPException(status_code=400, detail=f"Invitation already {inv.status}")

    inv.invitee_user_id = current_user.id
    inv.responded_at = datetime.now(timezone.utc)
    if action == "accept":
        inv.status = "accepted"
        exists = (
            db.query(TripCollaborator)
            .filter(
                TripCollaborator.trip_id == inv.trip_id,
                TripCollaborator.user_id == current_user.id,
            )
            .first()
        )
        if not exists:
            db.add(
                TripCollaborator(
                    trip_id=inv.trip_id,
                    user_id=current_user.id,
                    role=inv.role,
                )
            )
    else:
        inv.status = "rejected"

    db.commit()
    db.refresh(inv)
    return InvitationResponse(
        id=inv.id,
        trip_id=inv.trip_id,
        trip_title=inv.trip.title if inv.trip else "Trip",
        inviter_name=inv.inviter.name if inv.inviter else "Traveler",
        invitee_email=inv.invitee_email,
        role=inv.role,
        status=inv.status,
        message=inv.message,
        created_at=inv.created_at,
    )


@router.put("/trips/{trip_id}/collaborators/{collab_user_id}")
def update_collaborator_role(
    trip_id: int,
    collab_user_id: int,
    data: CollaboratorRoleUpdate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    get_trip_with_role(trip_id, current_user, db, min_role="owner")
    collab = (
        db.query(TripCollaborator)
        .filter(
            TripCollaborator.trip_id == trip_id,
            TripCollaborator.user_id == collab_user_id,
        )
        .first()
    )
    if not collab:
        raise HTTPException(status_code=404, detail="Collaborator not found")
    collab.role = data.role
    db.commit()
    return {"user_id": collab.user_id, "role": collab.role}


@router.delete("/trips/{trip_id}/collaborators/{collab_user_id}", status_code=204)
def remove_collaborator(
    trip_id: int,
    collab_user_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    trip, _ = get_trip_with_role(trip_id, current_user, db, min_role="viewer")
    if current_user.id != trip.user_id and current_user.id != collab_user_id:
        raise HTTPException(status_code=403, detail="Only the trip owner can remove other members")
    collab = (
        db.query(TripCollaborator)
        .filter(
            TripCollaborator.trip_id == trip_id,
            TripCollaborator.user_id == collab_user_id,
        )
        .first()
    )
    if not collab:
        raise HTTPException(status_code=404, detail="Collaborator not found")
    db.delete(collab)
    db.commit()
    return None


# ---- Votes ----
@router.post("/trips/{trip_id}/votes", response_model=VoteSummaryResponse)
def cast_vote(
    trip_id: int,
    data: VoteCreate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    get_trip_with_role(trip_id, current_user, db, min_role="viewer")
    dest = db.query(Destination).filter(Destination.id == data.destination_id).first()
    if not dest:
        raise HTTPException(status_code=404, detail="Destination not found")

    existing = (
        db.query(TripVote)
        .filter(
            TripVote.trip_id == trip_id,
            TripVote.user_id == current_user.id,
            TripVote.destination_id == data.destination_id,
        )
        .first()
    )
    if existing:
        existing.vote = data.vote
    else:
        db.add(
            TripVote(
                trip_id=trip_id,
                user_id=current_user.id,
                destination_id=data.destination_id,
                vote=data.vote,
            )
        )
    db.commit()

    votes = (
        db.query(TripVote)
        .filter(TripVote.trip_id == trip_id, TripVote.destination_id == data.destination_id)
        .all()
    )
    return VoteSummaryResponse(
        destination_id=dest.id,
        destination_name=dest.name,
        upvotes=sum(1 for v in votes if v.vote == "up"),
        downvotes=sum(1 for v in votes if v.vote == "down"),
        my_vote=data.vote,
    )


@router.get("/trips/{trip_id}/votes", response_model=list[VoteSummaryResponse])
def list_votes(
    trip_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    get_trip_with_role(trip_id, current_user, db, min_role="viewer")
    votes = db.query(TripVote).filter(TripVote.trip_id == trip_id).all()
    grouped: dict[int, dict] = {}
    for v in votes:
        g = grouped.setdefault(v.destination_id, {"up": 0, "down": 0, "mine": None})
        g[v.vote] += 1
        if v.user_id == current_user.id:
            g["mine"] = v.vote
    out = []
    for dest_id, g in grouped.items():
        dest = db.query(Destination).filter(Destination.id == dest_id).first()
        if dest:
            out.append(
                VoteSummaryResponse(
                    destination_id=dest_id,
                    destination_name=dest.name,
                    upvotes=g["up"],
                    downvotes=g["down"],
                    my_vote=g["mine"],
                )
            )
    return out


# ---- Comments ----
@router.get("/trips/{trip_id}/comments", response_model=list[CommentResponse])
def list_comments(
    trip_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    get_trip_with_role(trip_id, current_user, db, min_role="viewer")
    rows = (
        db.query(TripComment)
        .options(joinedload(TripComment.user))
        .filter(TripComment.trip_id == trip_id)
        .order_by(TripComment.created_at.asc())
        .all()
    )
    return [
        CommentResponse(
            id=r.id,
            trip_id=r.trip_id,
            user_id=r.user_id,
            user_name=r.user.name if r.user else "Member",
            content=r.content,
            created_at=r.created_at,
        )
        for r in rows
    ]


@router.post("/trips/{trip_id}/comments", response_model=CommentResponse, status_code=201)
def add_comment(
    trip_id: int,
    data: CommentCreate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    get_trip_with_role(trip_id, current_user, db, min_role="viewer")
    comment = TripComment(
        trip_id=trip_id,
        user_id=current_user.id,
        content=data.content.strip(),
    )
    db.add(comment)
    db.commit()
    db.refresh(comment)
    return CommentResponse(
        id=comment.id,
        trip_id=comment.trip_id,
        user_id=current_user.id,
        user_name=current_user.name,
        content=comment.content,
        created_at=comment.created_at,
    )
