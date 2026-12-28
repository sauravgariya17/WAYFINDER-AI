from pydantic import BaseModel, ConfigDict, Field, field_validator


class StateCreate(BaseModel):
    name: str = Field(min_length=2, max_length=100)
    code: str | None = Field(default=None, max_length=10)
    description: str | None = None
    country_id: int

    @field_validator("name")
    @classmethod
    def clean_name(cls, v: str) -> str:
        return v.strip()


class StateUpdate(BaseModel):
    name: str | None = Field(default=None, min_length=2, max_length=100)
    code: str | None = Field(default=None, max_length=10)
    description: str | None = None
    country_id: int | None = None


class StateResponse(BaseModel):
    id: int
    name: str
    code: str | None
    description: str | None = None
    country_id: int

    model_config = ConfigDict(from_attributes=True)
