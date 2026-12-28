from pydantic import BaseModel, ConfigDict, Field, field_validator


class CityCreate(BaseModel):
    name: str = Field(min_length=2, max_length=100)
    description: str | None = None
    latitude: float | None = Field(default=None, ge=-90, le=90)
    longitude: float | None = Field(default=None, ge=-180, le=180)
    image_url: str | None = Field(default=None, max_length=500)
    is_popular: bool = False
    state_id: int

    @field_validator("name")
    @classmethod
    def clean_name(cls, v: str) -> str:
        return v.strip()


class CityUpdate(BaseModel):
    name: str | None = Field(default=None, min_length=2, max_length=100)
    description: str | None = None
    latitude: float | None = Field(default=None, ge=-90, le=90)
    longitude: float | None = Field(default=None, ge=-180, le=180)
    image_url: str | None = Field(default=None, max_length=500)
    is_popular: bool | None = None
    state_id: int | None = None


class CityResponse(BaseModel):
    id: int
    name: str
    description: str | None
    latitude: float | None = None
    longitude: float | None = None
    image_url: str | None = None
    is_popular: bool = False
    state_id: int
    state_name: str | None = None
    country_name: str | None = None

    model_config = ConfigDict(from_attributes=True)
