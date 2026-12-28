"""AI Trip Architect & Conversational Assistant with provider abstraction.

Supports:
- Google Gemini REST API (when GEMINI_API_KEY is configured)
- OpenAI REST API (when OPENAI_API_KEY is configured)
- Honest, deterministic, database-grounded fallback planner when no LLM API key
  is configured or when an external provider fails/returns invalid JSON.

All AI outputs are strictly validated with Pydantic before returning or saving.
"""

import json
import logging
from datetime import timedelta
from decimal import Decimal

import httpx
from pydantic import ValidationError
from sqlalchemy import or_
from sqlalchemy.orm import Session, joinedload

from app.core.config import settings
from app.models.city import City
from app.models.destination import Destination
from app.models.state import State
from app.models.trip import Trip
from app.schemas.trip import (
    AIActivityPlan,
    AIBudgetBreakdown,
    AIDayPlan,
    AIGenerateRequest,
    GeneratedItineraryPlan,
)

logger = logging.getLogger("wayfinder.ai")


def _extract_json(text: str) -> dict:
    cleaned = text.strip()
    if cleaned.startswith("```"):
        lines = cleaned.splitlines()
        if lines[0].startswith("```"):
            lines = lines[1:]
        if lines and lines[-1].startswith("```"):
            lines = lines[:-1]
        cleaned = "\n".join(lines).strip()
    start = cleaned.find("{")
    end = cleaned.rfind("}")
    if start == -1 or end == -1:
        raise ValueError("No JSON object found in LLM output")
    return json.loads(cleaned[start : end + 1])


async def _call_gemini(prompt: str, system_prompt: str) -> str:
    url = (
        f"https://generativelanguage.googleapis.com/v1beta/models/"
        f"{settings.gemini_model}:generateContent?key={settings.gemini_api_key}"
    )
    payload = {
        "system_instruction": {"parts": [{"text": system_prompt}]},
        "contents": [{"parts": [{"text": prompt}]}],
        "generationConfig": {"temperature": 0.6},
    }
    async with httpx.AsyncClient(timeout=30.0) as client:
        resp = await client.post(url, json=payload)
        resp.raise_for_status()
        data = resp.json()
    return data["candidates"][0]["content"]["parts"][0]["text"]


async def _call_openai(prompt: str, system_prompt: str, json_mode: bool = False) -> str:
    url = "https://api.openai.com/v1/chat/completions"
    headers = {"Authorization": f"Bearer {settings.openai_api_key}"}
    payload: dict = {
        "model": settings.openai_model,
        "messages": [
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": prompt},
        ],
        "temperature": 0.6,
    }
    if json_mode:
        payload["response_format"] = {"type": "json_object"}
    async with httpx.AsyncClient(timeout=30.0) as client:
        resp = await client.post(url, headers=headers, json=payload)
        resp.raise_for_status()
        data = resp.json()
    return data["choices"][0]["message"]["content"]


def _active_provider() -> str:
    pref = (settings.llm_provider or "auto").lower()
    if pref == "gemini" and settings.gemini_api_key:
        return "gemini"
    if pref == "openai" and settings.openai_api_key:
        return "openai"
    if pref == "fallback":
        return "fallback"
    if settings.gemini_api_key:
        return "gemini"
    if settings.openai_api_key:
        return "openai"
    return "fallback"


def _find_matching_destinations(names: list[str], db: Session) -> list[Destination]:
    results: list[Destination] = []
    seen_ids: set[int] = set()
    for raw in names:
        term = f"%{raw.strip()}%"
        if len(raw.strip()) < 2:
            continue
        matches = (
            db.query(Destination)
            .join(City, Destination.city_id == City.id)
            .join(State, City.state_id == State.id)
            .options(joinedload(Destination.city).joinedload(City.state))
            .filter(
                Destination.is_active.is_(True),
                or_(
                    Destination.name.ilike(term),
                    City.name.ilike(term),
                    State.name.ilike(term),
                ),
            )
            .order_by(Destination.is_featured.desc(), Destination.name)
            .limit(12)
            .all()
        )
        for m in matches:
            if m.id not in seen_ids:
                seen_ids.add(m.id)
                results.append(m)
    return results


def _build_fallback_itinerary(
    req: AIGenerateRequest,
    db: Session,
) -> GeneratedItineraryPlan:
    matched = _find_matching_destinations(req.destinations, db)
    num_days = (req.end_date - req.start_date).days + 1
    dest_label = ", ".join(req.destinations)

    # Budget split (Decimal math)
    total_budget = Decimal(str(req.budget)).quantize(Decimal("0.01"))
    transport = (total_budget * Decimal("0.28")).quantize(Decimal("0.01"))
    accommodation = (total_budget * Decimal("0.32")).quantize(Decimal("0.01"))
    food = (total_budget * Decimal("0.20")).quantize(Decimal("0.01"))
    activities_b = (total_budget * Decimal("0.14")).quantize(Decimal("0.01"))
    misc = (total_budget - transport - accommodation - food - activities_b).quantize(
        Decimal("0.01")
    )

    per_activity_food = (food / Decimal(max(num_days, 1))).quantize(Decimal("0.01"))

    days: list[AIDayPlan] = []
    dest_idx = 0
    for d in range(1, num_days + 1):
        current_date = req.start_date + timedelta(days=d - 1)
        activities: list[AIActivityPlan] = []

        # Morning slot
        if dest_idx < len(matched):
            m = matched[dest_idx]
            dest_idx += 1
            activities.append(
                AIActivityPlan(
                    time_slot="morning",
                    start_time="09:00",
                    title=f"Explore {m.name}",
                    description=m.description or f"Visit {m.name} in {m.city.name}.",
                    category=m.category,
                    location_name=f"{m.name}, {m.city.name}",
                    duration_minutes=m.estimated_duration_minutes or 120,
                    travel_time_note="Allow local transit time from accommodation",
                    estimated_cost_inr=m.entry_fee if m.entry_fee is not None else Decimal("0.00"),
                    latitude=m.latitude,
                    longitude=m.longitude,
                    destination_id=m.id,
                )
            )
        else:
            focus = req.destinations[(d - 1) % len(req.destinations)]
            activities.append(
                AIActivityPlan(
                    time_slot="morning",
                    start_time="09:00",
                    title=f"Morning Exploration in {focus}" if d > 1 else f"Arrival & Local Walk ({req.origin_city} → {focus})",
                    description=f"Start day {d} discovering signature sights and viewpoints around {focus}.",
                    category="Sightseeing",
                    location_name=focus,
                    duration_minutes=150,
                    travel_time_note="Verify live transit timings before departing",
                    estimated_cost_inr=Decimal("0.00"),
                )
            )

        # Afternoon slot
        if dest_idx < len(matched):
            m = matched[dest_idx]
            dest_idx += 1
            activities.append(
                AIActivityPlan(
                    time_slot="afternoon",
                    start_time="14:00",
                    title=f"Visit {m.name}",
                    description=m.description or f"Afternoon stop at {m.name} in {m.city.name}.",
                    category=m.category,
                    location_name=f"{m.name}, {m.city.name}",
                    duration_minutes=m.estimated_duration_minutes or 120,
                    travel_time_note="Local commute estimate varies by traffic",
                    estimated_cost_inr=m.entry_fee if m.entry_fee is not None else Decimal("0.00"),
                    latitude=m.latitude,
                    longitude=m.longitude,
                    destination_id=m.id,
                )
            )
        else:
            focus = req.destinations[(d - 1) % len(req.destinations)]
            interest_note = (
                f" tailored for {', '.join(req.interests[:2])}" if req.interests else ""
            )
            activities.append(
                AIActivityPlan(
                    time_slot="afternoon",
                    start_time="13:30",
                    title=f"Local Cuisine & Cultural Stop in {focus}",
                    description=f"Enjoy regional lunch and explore local culture{interest_note}.",
                    category="Food",
                    location_name=focus,
                    duration_minutes=120,
                    travel_time_note="Short walk or local auto/cab",
                    estimated_cost_inr=per_activity_food,
                )
            )

        # Evening slot
        focus = req.destinations[(d - 1) % len(req.destinations)]
        if dest_idx < len(matched):
            m = matched[dest_idx]
            dest_idx += 1
            activities.append(
                AIActivityPlan(
                    time_slot="evening",
                    start_time="17:30",
                    title=f"Evening at {m.name}",
                    description=m.description or f"Wind down at {m.name} during golden hour.",
                    category=m.category,
                    location_name=f"{m.name}, {m.city.name}",
                    duration_minutes=m.estimated_duration_minutes or 90,
                    travel_time_note="Check sunset timing and return transport",
                    estimated_cost_inr=m.entry_fee if m.entry_fee is not None else Decimal("0.00"),
                    latitude=m.latitude,
                    longitude=m.longitude,
                    destination_id=m.id,
                )
            )
        else:
            activities.append(
                AIActivityPlan(
                    time_slot="evening",
                    start_time="17:30",
                    title=f"Sunset Market & Dinner in {focus}" if d < num_days else f"Souvenirs & Departure Prep ({focus})",
                    description="Sample local street food, browse artisan markets, and relax before dinner.",
                    category="Culture",
                    location_name=focus,
                    duration_minutes=120,
                    estimated_cost_inr=per_activity_food,
                )
            )

        days.append(
            AIDayPlan(
                day_number=d,
                title=f"Day {d} — {current_date.strftime('%b %d')}: {focus}",
                summary=f"Curated {req.travel_style} schedule balancing highlights and rest.",
                activities=activities,
            )
        )

    accomm_style = req.accommodation_preference or "mid-range boutique hotel or homestay"
    diet_note = f" ({req.dietary_preferences})" if req.dietary_preferences else ""

    return GeneratedItineraryPlan(
        title=f"{num_days}-Day {dest_label} {req.travel_style.title()} Trip",
        overview=(
            f"Structured {num_days}-day itinerary from {req.origin_city} covering {dest_label} "
            f"for {req.travelers_count} traveler(s). Generated by WAYFINDER's database-grounded "
            f"smart planner (no live LLM API key configured — add GEMINI_API_KEY or OPENAI_API_KEY "
            f"for generative customization)."
        ),
        provider="wayfinder_smart_planner",
        is_live_llm=False,
        currency_code=req.currency_code.upper(),
        days=days,
        budget_breakdown=AIBudgetBreakdown(
            transportation=transport,
            accommodation=accommodation,
            food=food,
            activities=activities_b,
            miscellaneous=misc,
            total_estimated=total_budget,
        ),
        food_recommendations=[
            f"Ask locals for heritage eateries and seasonal specialties in {dest_label}{diet_note}.",
            "Budget tip: pair one sit-down regional dinner with casual daytime cafés or markets.",
        ],
        accommodation_suggestions=[
            f"Look for a well-reviewed {accomm_style} near transit hubs or the old town core.",
            "Compare cancellation flexibility and check guest reviews before booking.",
        ],
        travel_tips=[
            f"Preferred transit mode noted: {req.transportation_preference or 'flexible'}. Confirm bookings early in peak season.",
            "Carry reusable water bottles, offline maps, and valid government ID.",
            "Check live weather forecasts 48 hours before departure to swap indoor/outdoor stops.",
        ],
        alternative_plans=[
            "Slower pace: keep 1–2 anchor spots per day and add café or wellness breaks.",
            "Budget saver: prioritize public heritage parks, walking quarters, and overnight trains/buses.",
        ],
    )


async def generate_itinerary(req: AIGenerateRequest, db: Session) -> GeneratedItineraryPlan:
    provider = _active_provider()
    if provider == "fallback":
        return _build_fallback_itinerary(req, db)

    matched = _find_matching_destinations(req.destinations, db)
    catalog_context = [
        {
            "id": m.id,
            "name": m.name,
            "city": m.city.name,
            "category": m.category,
            "lat": m.latitude,
            "lng": m.longitude,
            "duration_min": m.estimated_duration_minutes,
        }
        for m in matched[:20]
    ]
    num_days = (req.end_date - req.start_date).days + 1
    system_prompt = (
        "You are WAYFINDER AI, a careful travel architect. Return ONLY valid JSON matching "
        "the schema: {title, overview, currency_code, days:[{day_number, title, summary, "
        "activities:[{time_slot:'morning'|'afternoon'|'evening'|'night', start_time:'HH:MM', "
        "title, description, category, location_name, duration_minutes, travel_time_note, "
        "estimated_cost_inr, latitude, longitude, destination_id}]}], "
        "budget_breakdown:{transportation, accommodation, food, activities, miscellaneous, total_estimated}, "
        "food_recommendations:[], accommodation_suggestions:[], travel_tips:[], alternative_plans:[]}. "
        "Do not invent fake verified opening hours or live prices; label estimates clearly."
    )
    user_prompt = json.dumps(
        {
            "origin_city": req.origin_city,
            "destinations": req.destinations,
            "start_date": str(req.start_date),
            "end_date": str(req.end_date),
            "days_count": num_days,
            "travelers_count": req.travelers_count,
            "budget": str(req.budget),
            "currency_code": req.currency_code,
            "travel_style": req.travel_style,
            "interests": req.interests,
            "transportation_preference": req.transportation_preference,
            "accommodation_preference": req.accommodation_preference,
            "dietary_preferences": req.dietary_preferences,
            "activity_preferences": req.activity_preferences,
            "verified_catalog_destinations": catalog_context,
        }
    )

    try:
        raw = (
            await _call_gemini(user_prompt, system_prompt)
            if provider == "gemini"
            else await _call_openai(user_prompt, system_prompt, json_mode=True)
        )
        parsed = _extract_json(raw)
        parsed["provider"] = provider
        parsed["is_live_llm"] = True
        return GeneratedItineraryPlan.model_validate(parsed)
    except (httpx.HTTPError, ValueError, KeyError, ValidationError) as exc:
        logger.warning("LLM itinerary generation failed (%s); falling back to smart planner.", exc)
        plan = _build_fallback_itinerary(req, db)
        plan.overview += " (Live AI provider was unavailable or returned invalid JSON.)"
        return plan


def _fallback_chat_reply(message: str, trip: Trip | None, db: Session) -> str:
    msg = message.lower()
    trip_context = ""
    if trip:
        dest_names = [
            td.destination.name if td.destination else td.custom_name
            for td in trip.trip_destinations
        ]
        dest_names = [n for n in dest_names if n]
        trip_context = (
            f"\n\n**Active Trip Context:** *{trip.title}* "
            f"({trip.start_date} to {trip.end_date}, {trip.travelers_count} traveler(s), "
            f"budget {trip.currency_code} {trip.budget})"
            + (f" — Stops: {', '.join(dest_names)}" if dest_names else "")
        )

    # Check if user mentions a seeded city or state
    matched_dests = (
        db.query(Destination)
        .join(City, Destination.city_id == City.id)
        .join(State, City.state_id == State.id)
        .options(joinedload(Destination.city).joinedload(City.state))
        .filter(Destination.is_active.is_(True))
        .all()
    )
    mentioned = [
        d
        for d in matched_dests
        if d.city.name.lower() in msg
        or d.city.state.name.lower() in msg
        or d.name.lower() in msg
    ][:5]

    if mentioned:
        lines = [
            f"- **{d.name}** ({d.city.name}, {d.category})"
            + (f" — Best season: {d.best_season}" if d.best_season else "")
            for d in mentioned
        ]
        return (
            "Here are relevant places from the WAYFINDER AI catalog matching your question:\n"
            + "\n".join(lines)
            + "\n\nAsk me to draft a day-wise plan in the **AI Trip Architect** to schedule them with budget estimates!"
            + trip_context
        )

    if any(k in msg for k in ["budget", "save", "cheap", "cost", "money"]):
        return (
            "Smart ways to stretch your travel budget:\n"
            "- Travel in shoulder seasons (e.g., Sep–Oct or Feb–Mar for most Indian destinations).\n"
            "- Book trains or buses early for intercity hops and use local transit inside cities.\n"
            "- Balance paid monuments with free ghats, walking quarters, viewpoints, and nature trails.\n"
            "- Track every rupee by category in the **Budget** page to compare estimated vs actual spend."
            + trip_context
        )

    if any(k in msg for k in ["pack", "luggage", "clothes", "bring"]):
        return (
            "Essential packing checklist:\n"
            "- Valid government ID, digital copies of tickets, and basic travel insurance.\n"
            "- Weather-layered clothing (check the **Weather** page before departing).\n"
            "- Comfortable walking shoes, sunscreen, reusable water bottle, and compact umbrella.\n"
            "- Power bank, universal adapter, and a small first-aid kit with personal medicines."
            + trip_context
        )

    if any(k in msg for k in ["season", "when", "weather", "best time"]):
        return (
            "General India travel seasons (always verify destination-specific forecasts):\n"
            "- **October to March:** Ideal for Rajasthan, Agra, Varanasi, Goa, Kerala, Mumbai, and Hampi.\n"
            "- **March to June:** Pleasant in Himalayan hill stations (Manali, Nainital, Dharamshala, Ooty).\n"
            "- **July to September:** Lush monsoon landscapes in Kerala, Coorg, and Sahyadris (watch rain alerts).\n\n"
            "Open the **Weather** page for live 7-day forecasts and indoor/outdoor activity tips!"
            + trip_context
        )

    return (
        "I'm your WAYFINDER AI Travel Assistant. You can ask me about:\n"
        "- What to visit in any city (e.g., *Rishikesh, Jaipur, Goa, Hampi, Munnar, Agra*)\n"
        "- Best travel seasons & live weather prep\n"
        "- Budget-saving tips & packing checklists\n"
        "- Modifying or organizing your active trip\n\n"
        "*(Note: Running in database-grounded smart assistant mode. Configure `GEMINI_API_KEY` or `OPENAI_API_KEY` in `backend/.env` for full open-ended LLM conversation.)*"
        + trip_context
    )


async def generate_chat_reply(
    message: str,
    history: list[dict[str, str]],
    trip: Trip | None,
    db: Session,
) -> tuple[str, str, bool]:
    provider = _active_provider()
    if provider == "fallback":
        return _fallback_chat_reply(message, trip, db), "wayfinder_smart_assistant", False

    trip_info = ""
    if trip:
        trip_info = (
            f"Active trip: {trip.title}, dates {trip.start_date} to {trip.end_date}, "
            f"travelers {trip.travelers_count}, budget {trip.currency_code} {trip.budget}, "
            f"style {trip.travel_style}."
        )
    system_prompt = (
        "You are WAYFINDER AI, a concise, helpful, honest travel assistant. "
        "Never fabricate verified ticket prices, live availability, or opening hours. "
        f"{trip_info}"
    )
    convo = "\n".join(f"{h['role'].upper()}: {h['content']}" for h in history[-8:])
    prompt = f"{convo}\nUSER: {message}" if convo else message

    try:
        text = (
            await _call_gemini(prompt, system_prompt)
            if provider == "gemini"
            else await _call_openai(prompt, system_prompt, json_mode=False)
        )
        return text.strip(), provider, True
    except Exception as exc:
        logger.warning("LLM chat failed (%s); falling back.", exc)
        return _fallback_chat_reply(message, trip, db), "wayfinder_smart_assistant", False
