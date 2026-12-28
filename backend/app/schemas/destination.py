from datetime import datetime
from decimal import Decimal

from pydantic import BaseModel, ConfigDict, Field, field_validator


class DestinationImageCreate(BaseModel):
    image_url: str = Field(min_length=5, max_length=500)
    caption: str | None = Field(default=None, max_length=255)
    is_primary: bool = False
    display_order: int = 0


class DestinationImageResponse(BaseModel):
    id: int
    destination_id: int
    image_url: str
    caption: str | None
    is_primary: bool
    display_order: int
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)


class DestinationCreate(BaseModel):
    name: str = Field(min_length=2, max_length=150)
    description: str | None = None
    category: str = Field(min_length=2, max_length=50)
    address: str | None = Field(default=None, max_length=255)
    latitude: float | None = Field(default=None, ge=-90, le=90)
    longitude: float | None = Field(default=None, ge=-180, le=180)
    entry_fee: Decimal | None = Field(default=None, ge=0, max_digits=10, decimal_places=2)
    currency_code: str = Field(default="INR", min_length=3, max_length=3)
    estimated_duration_minutes: int | None = Field(default=None, gt=0, le=1440)
    best_season: str | None = Field(default=None, max_length=100)
    opening_hours: str | None = Field(default=None, max_length=150)
    image_url: str | None = Field(default=None, max_length=500)
    is_featured: bool = False
    is_hidden_gem: bool = False
    is_active: bool = True
    city_id: int

    @field_validator("name", "category")
    @classmethod
    def clean_str(cls, v: str) -> str:
        return v.strip()

    @field_validator("currency_code")
    @classmethod
    def upper_currency(cls, v: str) -> str:
        return v.strip().upper()


class DestinationUpdate(BaseModel):
    name: str | None = Field(default=None, min_length=2, max_length=150)
    description: str | None = None
    category: str | None = Field(default=None, min_length=2, max_length=50)
    address: str | None = Field(default=None, max_length=255)
    latitude: float | None = Field(default=None, ge=-90, le=90)
    longitude: float | None = Field(default=None, ge=-180, le=180)
    entry_fee: Decimal | None = Field(default=None, ge=0, max_digits=10, decimal_places=2)
    currency_code: str | None = Field(default=None, min_length=3, max_length=3)
    estimated_duration_minutes: int | None = Field(default=None, gt=0, le=1440)
    best_season: str | None = Field(default=None, max_length=100)
    opening_hours: str | None = Field(default=None, max_length=150)
    image_url: str | None = Field(default=None, max_length=500)
    is_featured: bool | None = None
    is_hidden_gem: bool | None = None
    is_active: bool | None = None
    city_id: int | None = None


class DestinationResponse(BaseModel):
    id: int
    name: str
    description: str | None
    category: str
    address: str | None
    latitude: float | None
    longitude: float | None
    entry_fee: Decimal | None
    currency_code: str = "INR"
    estimated_duration_minutes: int | None = None
    best_season: str | None = None
    opening_hours: str | None = None
    image_url: str | None = None
    is_featured: bool = False
    is_hidden_gem: bool = False
    is_active: bool
    city_id: int
    city_name: str | None = None
    state_name: str | None = None
    country_name: str | None = None
    distance_km: float | None = None
    images: list[DestinationImageResponse] = []
    created_at: datetime | None = None
    updated_at: datetime | None = None

    model_config = ConfigDict(from_attributes=True)


class DestinationListResponse(BaseModel):
    items: list[DestinationResponse]
    total: int
    page: int
    page_size: int
    total_pages: int
