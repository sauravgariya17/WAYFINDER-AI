import json
import random
import uuid
from datetime import time, timedelta
from decimal import Decimal

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session, joinedload

from app.core.database import get_db
from app.core.dependencies import get_current_user
from app.core.rate_limit import rate_limit_ai
from app.models.assistant import ChatMessage
from app.models.city import City
from app.models.destination import Destination
from app.models.itinerary import ItineraryDay, ItineraryItem
from app.models.state import State
from app.models.trip import Trip
from app.models.user import User
from app.schemas.domain import ChatMessageResponse, ChatRequest, ChatResponse
from app.schemas.trip import AIGenerateRequest, GeneratedItineraryPlan, SurpriseMeRequest
from app.services.ai_service import generate_chat_reply, generate_itinerary
from app.services.trip_access import get_trip_with_role

router = APIRouter(prefix="/ai", tags=["AI Trip Architect & Assistant"])


def _parse_hhmm(value: str | None) -> time | None:
    if not value:
        return None
    try:
        parts = value.strip().split(":")
        return time(hour=int(parts[0]) % 24, minute=int(parts[1]) % 60)
    except Exception:
        return None


@router.post(
    "/generate-itinerary",
    response_model=GeneratedItineraryPlan,
    dependencies=[Depends(rate_limit_ai)],
)
async def ai_generate_itinerary(
    req: AIGenerateRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    trip = None
    if req.apply_to_trip_id is not None:
        trip, _ = get_trip_with_role(req.apply_to_trip_id, current_user, db, min_role="editor")

    plan = await generate_itinerary(req, db)

    if trip is not None:
        num_days = (trip.end_date - trip.start_date).days + 1
        existing_days = {
            d.day_number: d
            for d in db.query(ItineraryDay).filter(ItineraryDay.trip_id == trip.id).all()
        }
        for d_plan in plan.days:
            if d_plan.day_number > num_days:
                continue
            if (
                req.regenerate_day_number is not None
                and d_plan.day_number != req.regenerate_day_number
            ):
                continue

            day_date = trip.start_date + timedelta(days=d_plan.day_number - 1)
            day = existing_days.get(d_plan.day_number)
            if day is None:
                day = ItineraryDay(
                    trip_id=trip.id,
                    day_number=d_plan.day_number,
                    date=day_date,
                    title=d_plan.title,
                    summary=d_plan.summary,
                )
                db.add(day)
                db.flush()
                existing_days[d_plan.day_number] = day
            else:
                day.title = d_plan.title
                day.summary = d_plan.summary
                db.query(ItineraryItem).filter(ItineraryItem.day_id == day.id).delete()

            for idx, act in enumerate(d_plan.activities):
                dest_id = act.destination_id
                if dest_id is not None:
                    exists = db.query(Destination.id).filter(Destination.id == dest_id).first()
                    if not exists:
                        dest_id = None
                db.add(
                    ItineraryItem(
                        day_id=day.id,
                        destination_id=dest_id,
                        title=act.title,
                        description=act.description,
                        category=act.category,
                        time_slot=act.time_slot,
                        start_time=_parse_hhmm(act.start_time),
                        duration_minutes=act.duration_minutes,
                        location_name=act.location_name,
                        latitude=act.latitude,
                        longitude=act.longitude,
                        transportation_details=act.travel_time_note,
                        estimated_cost=act.estimated_cost_inr,
                        currency_code=plan.currency_code,
                        order_index=idx,
                        is_ai_generated=True,
                    )
                )
        db.commit()

    return plan


@router.post("/surprise-me")
def surprise_me_destination(
    req: SurpriseMeRequest,
    db: Session = Depends(get_db),
):
    """Adventure & What-If Mode: pick a real catalog destination matching budget/interests."""
    query = (
        db.query(Destination)
        .options(joinedload(Destination.city).joinedload(City.state))
        .filter(Destination.is_active.is_(True))
    )
    candidates = query.all()
    if not candidates:
        raise HTTPException(status_code=404, detail="No destinations available")

    interest_lower = [i.strip().lower() for i in req.interests if i.strip()]
    if interest_lower:
        filtered = [
            d
            for d in candidates
            if any(
                k in (d.category or "").lower()
                or k in (d.description or "").lower()
                or k in (d.name or "").lower()
                for k in interest_lower
            )
        ]
        if filtered:
            candidates = filtered

    chosen = random.choice(candidates)
    daily_budget = (Decimal(str(req.budget)) / Decimal(req.days)).quantize(Decimal("0.01"))
    tier = (
        "Budget Explorer"
        if daily_budget < Decimal("2500")
        else "Comfortable Mid-Range"
        if daily_budget < Decimal("7000")
        else "Boutique & Premium"
    )
    alternatives = [d for d in candidates if d.id != chosen.id]
    random.shuffle(alternatives)

    return {
        "destination": {
            "id": chosen.id,
            "name": chosen.name,
            "city_name": chosen.city.name if chosen.city else None,
            "state_name": chosen.city.state.name if chosen.city and chosen.city.state else None,
            "category": chosen.category,
            "description": chosen.description,
            "best_season": chosen.best_season,
            "is_hidden_gem": chosen.is_hidden_gem,
            "latitude": chosen.latitude,
            "longitude": chosen.longitude,
        },
        "suggested_days": req.days,
        "estimated_daily_budget": str(daily_budget),
        "travel_tier": tier,
        "why_this_pick": (
            f"Selected from our verified India catalog for a {req.days}-day "
            f"{tier.lower()} adventure."
        ),
        "alternatives": [
            {
                "id": a.id,
                "name": a.name,
                "city_name": a.city.name if a.city else None,
                "state_name": a.city.state.name if a.city and a.city.state else None,
                "category": a.category,
            }
            for a in alternatives[:3]
        ],
    }


@router.post(
    "/chat",
    response_model=ChatResponse,
    dependencies=[Depends(rate_limit_ai)],
)
async def chat_with_assistant(
    req: ChatRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    session_id = req.session_id or uuid.uuid4().hex[:16]
    trip = None
    if req.trip_id is not None:
        trip, _ = get_trip_with_role(req.trip_id, current_user, db, min_role="viewer")
        trip = (
            db.query(Trip)
            .options(joinedload(Trip.trip_destinations))
            .filter(Trip.id == trip.id)
            .first()
        )

    prior = (
        db.query(ChatMessage)
        .filter(
            ChatMessage.user_id == current_user.id,
            ChatMessage.session_id == session_id,
        )
        .order_by(ChatMessage.id.asc())
        .all()
    )
    history = [{"role": m.role, "content": m.content} for m in prior]

    user_msg = ChatMessage(
        user_id=current_user.id,
        trip_id=trip.id if trip else None,
        session_id=session_id,
        role="user",
        content=req.message.strip(),
    )
    db.add(user_msg)
    db.flush()

    reply_text, provider, is_live = await generate_chat_reply(req.message, history, trip, db)
    assistant_msg = ChatMessage(
        user_id=current_user.id,
        trip_id=trip.id if trip else None,
        session_id=session_id,
        role="assistant",
        content=reply_text,
        metadata_json=json.dumps({"provider": provider, "is_live_llm": is_live}),
    )
    db.add(assistant_msg)
    db.commit()
    db.refresh(user_msg)
    db.refresh(assistant_msg)

    return ChatResponse(
        session_id=session_id,
        provider=provider,
        is_live_llm=is_live,
        user_message=ChatMessageResponse.model_validate(user_msg),
        assistant_message=ChatMessageResponse.model_validate(assistant_msg),
    )


@router.get("/chat/sessions")
def list_chat_sessions(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    messages = (
        db.query(ChatMessage)
        .filter(ChatMessage.user_id == current_user.id)
        .order_by(ChatMessage.id.asc())
        .all()
    )
    sessions: dict[str, dict] = {}
    for m in messages:
        if m.session_id not in sessions:
            sessions[m.session_id] = {
                "session_id": m.session_id,
                "trip_id": m.trip_id,
                "title": m.content[:60],
                "message_count": 0,
                "last_message_at": m.created_at.isoformat() if m.created_at else None,
            }
        sessions[m.session_id]["message_count"] += 1
        sessions[m.session_id]["last_message_at"] = (
            m.created_at.isoformat() if m.created_at else None
        )
    return list(reversed(list(sessions.values())))


@router.get("/chat/history", response_model=list[ChatMessageResponse])
def get_chat_history(
    session_id: str = Query(...),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    return (
        db.query(ChatMessage)
        .filter(
            ChatMessage.user_id == current_user.id,
            ChatMessage.session_id == session_id,
        )
        .order_by(ChatMessage.id.asc())
        .all()
    )
