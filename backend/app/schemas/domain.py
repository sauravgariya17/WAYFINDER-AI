from datetime import date, datetime
from decimal import Decimal
from typing import Literal

from pydantic import BaseModel, ConfigDict, EmailStr, Field


EXPENSE_CATEGORIES = Literal[
    "Transportation",
    "Accommodation",
    "Food",
    "Activities",
    "Shopping",
    "Miscellaneous",
]


# ---- Budget & Expenses ----
class ExpenseCreate(BaseModel):
    title: str = Field(min_length=2, max_length=150)
    category: EXPENSE_CATEGORIES
    amount: Decimal = Field(gt=0, max_digits=12, decimal_places=2)
    currency_code: str = Field(default="INR", min_length=3, max_length=3)
    expense_date: date
    notes: str | None = Field(default=None, max_length=1000)
    split_equally: bool = False


class ExpenseUpdate(BaseModel):
    title: str | None = Field(default=None, min_length=2, max_length=150)
    category: EXPENSE_CATEGORIES | None = None
    amount: Decimal | None = Field(default=None, gt=0, max_digits=12, decimal_places=2)
    expense_date: date | None = None
    notes: str | None = Field(default=None, max_length=1000)
    split_equally: bool | None = None


class ExpenseSplitResponse(BaseModel):
    id: int
    user_id: int
    user_name: str
    share_amount: Decimal
    is_settled: bool


class ExpenseResponse(BaseModel):
    id: int
    trip_id: int
    paid_by_user_id: int
    paid_by_name: str
    title: str
    category: str
    amount: Decimal
    currency_code: str
    expense_date: date
    notes: str | None
    split_equally: bool
    splits: list[ExpenseSplitResponse] = []
    created_at: datetime


class BudgetCategorySummary(BaseModel):
    category: str
    actual: Decimal
    percentage: float


class BudgetSummaryResponse(BaseModel):
    trip_id: int
    currency_code: str
    trip_budget: Decimal
    estimated_itinerary_cost: Decimal
    total_actual_spent: Decimal
    remaining_budget: Decimal
    budget_used_percent: float
    is_over_budget: bool
    by_category: list[BudgetCategorySummary]
    expenses_count: int


# ---- Social: Saved, Reviews, Reports ----
class SavedDestinationCreate(BaseModel):
    destination_id: int
    notes: str | None = Field(default=None, max_length=255)


class SavedDestinationResponse(BaseModel):
    id: int
    destination_id: int
    destination_name: str
    category: str
    city_name: str | None
    state_name: str | None
    image_url: str | None
    notes: str | None
    created_at: datetime


class ReviewCreate(BaseModel):
    destination_id: int
    rating: int = Field(ge=1, le=5)
    title: str | None = Field(default=None, max_length=150)
    comment: str = Field(min_length=5, max_length=2000)
    visit_date: date | None = None


class ReviewUpdate(BaseModel):
    rating: int | None = Field(default=None, ge=1, le=5)
    title: str | None = Field(default=None, max_length=150)
    comment: str | None = Field(default=None, min_length=5, max_length=2000)
    visit_date: date | None = None


class ReviewResponse(BaseModel):
    id: int
    user_id: int
    user_name: str
    destination_id: int
    rating: int
    title: str | None
    comment: str
    visit_date: date | None
    status: str
    created_at: datetime


class ReviewSummaryResponse(BaseModel):
    destination_id: int
    average_rating: float
    total_reviews: int
    reviews: list[ReviewResponse]


class ReportCreate(BaseModel):
    target_type: Literal["review", "destination", "comment"]
    target_id: int
    reason: str = Field(min_length=5, max_length=1000)


class ReportUpdate(BaseModel):
    status: Literal["open", "reviewed", "dismissed", "resolved"]
    admin_notes: str | None = Field(default=None, max_length=1000)


class ReportResponse(BaseModel):
    id: int
    reporter_id: int
    target_type: str
    target_id: int
    reason: str
    status: str
    admin_notes: str | None
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)


# ---- Collaboration ----
class InvitationCreate(BaseModel):
    invitee_email: EmailStr
    role: Literal["editor", "viewer"] = "viewer"
    message: str | None = Field(default=None, max_length=500)


class InvitationResponse(BaseModel):
    id: int
    trip_id: int
    trip_title: str
    inviter_name: str
    invitee_email: str
    role: str
    status: str
    message: str | None
    created_at: datetime


class CollaboratorResponse(BaseModel):
    id: int
    user_id: int
    user_name: str
    user_email: str
    role: str
    joined_at: datetime


class CollaboratorRoleUpdate(BaseModel):
    role: Literal["editor", "viewer"]


class VoteCreate(BaseModel):
    destination_id: int
    vote: Literal["up", "down"]


class VoteSummaryResponse(BaseModel):
    destination_id: int
    destination_name: str
    upvotes: int
    downvotes: int
    my_vote: str | None = None


class CommentCreate(BaseModel):
    content: str = Field(min_length=1, max_length=1500)


class CommentResponse(BaseModel):
    id: int
    trip_id: int
    user_id: int
    user_name: str
    content: str
    created_at: datetime


# ---- AI Assistant ----
class ChatRequest(BaseModel):
    message: str = Field(min_length=1, max_length=2000)
    session_id: str | None = Field(default=None, max_length=80)
    trip_id: int | None = None


class ChatMessageResponse(BaseModel):
    id: int
    session_id: str
    trip_id: int | None
    role: str
    content: str
    metadata_json: str | None = None
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)


class ChatResponse(BaseModel):
    session_id: str
    provider: str
    is_live_llm: bool
    user_message: ChatMessageResponse
    assistant_message: ChatMessageResponse


# ---- Travel Journal ----
class MemoryResponse(BaseModel):
    id: int
    user_id: int
    trip_id: int | None
    trip_title: str | None = None
    destination_id: int | None
    destination_name: str | None = None
    title: str
    story: str
    memory_date: date
    location_name: str | None
    has_image: bool
    image_url: str | None = None
    mood: str | None
    created_at: datetime
    updated_at: datetime


# ---- Admin ----
class AdminUserUpdate(BaseModel):
    role: Literal["user", "admin"] | None = None
    is_active: bool | None = None


class AdminStatsResponse(BaseModel):
    total_users: int
    active_users: int
    total_countries: int
    total_states: int
    total_cities: int
    total_destinations: int
    featured_destinations: int
    total_trips: int
    total_reviews: int
    open_reports: int
    total_memories: int
