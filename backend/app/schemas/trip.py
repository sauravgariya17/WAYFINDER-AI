from datetime import date, time
from decimal import Decimal
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field, field_validator, model_validator


# ---- Trips ----
class TripCreate(BaseModel):
    title: str = Field(min_length=2, max_length=150)
    description: str | None = Field(default=None, max_length=2000)
    origin_city: str | None = Field(default=None, max_length=100)
    start_date: date
    end_date: date
    travelers_count: int = Field(default=1, ge=1, le=50)
    budget: Decimal = Field(default=Decimal("0.00"), ge=0, max_digits=12, decimal_places=2)
    currency_code: str = Field(default="INR", min_length=3, max_length=3)
    travel_style: str = Field(default="balanced", max_length=50)
    interests: str | None = Field(default=None, max_length=1000)
    transportation_preference: str | None = Field(default=None, max_length=80)
    accommodation_preference: str | None = Field(default=None, max_length=80)
    dietary_preferences: str | None = Field(default=None, max_length=120)
    status: Literal["planning", "confirmed", "ongoing", "completed", "cancelled"] = "planning"
    is_public: bool = False
    is_saved: bool = True

    @field_validator("currency_code")
    @classmethod
    def upper_curr(cls, v: str) -> str:
        return v.strip().upper()

    @model_validator(mode="after")
    def check_dates(self):
        if self.end_date < self.start_date:
            raise ValueError("End date must be on or after start date")
        if (self.end_date - self.start_date).days > 60:
            raise ValueError("Trip duration cannot exceed 60 days")
        return self


class TripUpdate(BaseModel):
    title: str | None = Field(default=None, min_length=2, max_length=150)
    description: str | None = Field(default=None, max_length=2000)
    origin_city: str | None = Field(default=None, max_length=100)
    start_date: date | None = None
    end_date: date | None = None
    travelers_count: int | None = Field(default=None, ge=1, le=50)
    budget: Decimal | None = Field(default=None, ge=0, max_digits=12, decimal_places=2)
    currency_code: str | None = Field(default=None, min_length=3, max_length=3)
    travel_style: str | None = Field(default=None, max_length=50)
    interests: str | None = Field(default=None, max_length=1000)
    transportation_preference: str | None = Field(default=None, max_length=80)
    accommodation_preference: str | None = Field(default=None, max_length=80)
    dietary_preferences: str | None = Field(default=None, max_length=120)
    status: Literal["planning", "confirmed", "ongoing", "completed", "cancelled"] | None = None
    is_public: bool | None = None
    is_saved: bool | None = None


class TripDestinationCreate(BaseModel):
    destination_id: int | None = None
    custom_name: str | None = Field(default=None, max_length=150)
    city_name: str | None = Field(default=None, max_length=100)
    latitude: float | None = Field(default=None, ge=-90, le=90)
    longitude: float | None = Field(default=None, ge=-180, le=180)
    notes: str | None = Field(default=None, max_length=1000)
    order_index: int = Field(default=0, ge=0)

    @model_validator(mode="after")
    def require_dest_or_custom(self):
        if not self.destination_id and not (self.custom_name and self.custom_name.strip()):
            raise ValueError("Provide either destination_id or custom_name")
        return self


class TripDestinationResponse(BaseModel):
    id: int
    trip_id: int
    destination_id: int | None
    name: str
    city_name: str | None = None
    state_name: str | None = None
    category: str | None = None
    latitude: float | None = None
    longitude: float | None = None
    notes: str | None = None
    order_index: int

    model_config = ConfigDict(from_attributes=True)


class TripResponse(BaseModel):
    id: int
    user_id: int
    title: str
    description: str | None
    origin_city: str | None
    start_date: date
    end_date: date
    duration_days: int
    travelers_count: int
    budget: Decimal
    currency_code: str
    travel_style: str
    interests: str | None
    transportation_preference: str | None
    accommodation_preference: str | None
    dietary_preferences: str | None
    status: str
    is_public: bool
    is_saved: bool
    my_role: str = "owner"
    destinations: list[TripDestinationResponse] = []
    total_estimated_cost: Decimal = Decimal("0.00")
    total_spent: Decimal = Decimal("0.00")
    created_at: str | None = None
    updated_at: str | None = None


# ---- Itinerary ----
class ItineraryItemCreate(BaseModel):
    destination_id: int | None = None
    title: str = Field(min_length=2, max_length=180)
    description: str | None = None
    category: str = Field(default="Activity", max_length=50)
    time_slot: Literal["morning", "afternoon", "evening", "night"] = "morning"
    start_time: time | None = None
    duration_minutes: int | None = Field(default=None, gt=0, le=1440)
    location_name: str | None = Field(default=None, max_length=200)
    latitude: float | None = Field(default=None, ge=-90, le=90)
    longitude: float | None = Field(default=None, ge=-180, le=180)
    transportation_details: str | None = Field(default=None, max_length=255)
    estimated_cost: Decimal = Field(default=Decimal("0.00"), ge=0, max_digits=10, decimal_places=2)
    currency_code: str = Field(default="INR", min_length=3, max_length=3)
    notes: str | None = None
    order_index: int | None = Field(default=None, ge=0)


class ItineraryItemUpdate(BaseModel):
    destination_id: int | None = None
    title: str | None = Field(default=None, min_length=2, max_length=180)
    description: str | None = None
    category: str | None = Field(default=None, max_length=50)
    time_slot: Literal["morning", "afternoon", "evening", "night"] | None = None
    start_time: time | None = None
    duration_minutes: int | None = Field(default=None, gt=0, le=1440)
    location_name: str | None = Field(default=None, max_length=200)
    latitude: float | None = Field(default=None, ge=-90, le=90)
    longitude: float | None = Field(default=None, ge=-180, le=180)
    transportation_details: str | None = Field(default=None, max_length=255)
    estimated_cost: Decimal | None = Field(default=None, ge=0, max_digits=10, decimal_places=2)
    notes: str | None = None
    order_index: int | None = Field(default=None, ge=0)


class ItineraryReorderRequest(BaseModel):
    item_ids: list[int] = Field(min_length=1)


class ItineraryItemResponse(BaseModel):
    id: int
    day_id: int
    destination_id: int | None
    title: str
    description: str | None
    category: str
    time_slot: str
    start_time: time | None
    duration_minutes: int | None
    location_name: str | None
    latitude: float | None
    longitude: float | None
    transportation_details: str | None
    estimated_cost: Decimal
    currency_code: str
    notes: str | None
    order_index: int
    is_ai_generated: bool

    model_config = ConfigDict(from_attributes=True)


class ItineraryDayResponse(BaseModel):
    id: int
    trip_id: int
    day_number: int
    date: date
    title: str | None
    summary: str | None
    items: list[ItineraryItemResponse] = []
    day_estimated_cost: Decimal = Decimal("0.00")
    warnings: list[str] = []


class FullItineraryResponse(BaseModel):
    trip_id: int
    days: list[ItineraryDayResponse]
    total_estimated_cost: Decimal
    warnings: list[str] = []


# ---- AI Trip Architect (strict validated JSON schemas) ----
class AIActivityPlan(BaseModel):
    time_slot: Literal["morning", "afternoon", "evening", "night"]
    start_time: str | None = Field(default=None, description="HH:MM 24-hour format")
    title: str = Field(min_length=2, max_length=180)
    description: str = Field(min_length=2, max_length=1000)
    category: str = Field(default="Sightseeing", max_length=50)
    location_name: str | None = None
    duration_minutes: int = Field(default=90, ge=15, le=720)
    travel_time_note: str | None = None
    estimated_cost_inr: Decimal = Field(default=Decimal("0.00"), ge=0)
    latitude: float | None = Field(default=None, ge=-90, le=90)
    longitude: float | None = Field(default=None, ge=-180, le=180)
    destination_id: int | None = None


class AIDayPlan(BaseModel):
    day_number: int = Field(ge=1, le=60)
    title: str = Field(min_length=2, max_length=150)
    summary: str = Field(default="", max_length=600)
    activities: list[AIActivityPlan] = Field(min_length=1)


class AIBudgetBreakdown(BaseModel):
    transportation: Decimal = Field(default=Decimal("0.00"), ge=0)
    accommodation: Decimal = Field(default=Decimal("0.00"), ge=0)
    food: Decimal = Field(default=Decimal("0.00"), ge=0)
    activities: Decimal = Field(default=Decimal("0.00"), ge=0)
    miscellaneous: Decimal = Field(default=Decimal("0.00"), ge=0)
    total_estimated: Decimal = Field(default=Decimal("0.00"), ge=0)
    disclaimer: str = "Estimates only — actual prices vary by season, booking time, and provider."


class GeneratedItineraryPlan(BaseModel):
    title: str
    overview: str
    provider: str
    is_live_llm: bool
    currency_code: str = "INR"
    days: list[AIDayPlan]
    budget_breakdown: AIBudgetBreakdown
    food_recommendations: list[str] = []
    accommodation_suggestions: list[str] = []
    travel_tips: list[str] = []
    alternative_plans: list[str] = []


class AIGenerateRequest(BaseModel):
    origin_city: str = Field(min_length=2, max_length=100)
    destinations: list[str] = Field(min_length=1, max_length=8)
    start_date: date
    end_date: date
    travelers_count: int = Field(default=2, ge=1, le=30)
    budget: Decimal = Field(default=Decimal("25000.00"), gt=0)
    currency_code: str = Field(default="INR", min_length=3, max_length=3)
    travel_style: str = Field(default="balanced", max_length=50)
    interests: list[str] = []
    transportation_preference: str | None = None
    accommodation_preference: str | None = None
    dietary_preferences: str | None = None
    activity_preferences: str | None = None
    apply_to_trip_id: int | None = None
    regenerate_day_number: int | None = Field(default=None, ge=1, le=60)

    @model_validator(mode="after")
    def validate_dates(self):
        if self.end_date < self.start_date:
            raise ValueError("End date must be on or after start date")
        if (self.end_date - self.start_date).days > 14:
            raise ValueError("AI itinerary generation supports up to 15 days at once")
        return self


class SurpriseMeRequest(BaseModel):
    budget: Decimal = Field(default=Decimal("20000.00"), gt=0)
    days: int = Field(default=3, ge=1, le=14)
    travel_style: str | None = None
    interests: list[str] = []
