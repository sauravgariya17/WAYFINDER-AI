from pydantic import BaseModel, ConfigDict, Field, field_validator


class CountryCreate(BaseModel):
    name: str = Field(min_length=2, max_length=100)
    code: str = Field(min_length=2, max_length=2)
    description: str | None = None
    currency_code: str = Field(default="INR", min_length=3, max_length=3)
    continent: str | None = Field(default=None, max_length=50)
    is_active: bool = True

    @field_validator("name")
    @classmethod
    def clean_name(cls, v: str) -> str:
        return v.strip()

    @field_validator("code", "currency_code")
    @classmethod
    def upper_code(cls, v: str) -> str:
        return v.strip().upper()


class CountryUpdate(BaseModel):
    name: str | None = Field(default=None, min_length=2, max_length=100)
    code: str | None = Field(default=None, min_length=2, max_length=2)
    description: str | None = None
    currency_code: str | None = Field(default=None, min_length=3, max_length=3)
    continent: str | None = Field(default=None, max_length=50)
    is_active: bool | None = None

    @field_validator("code", "currency_code")
    @classmethod
    def upper_code(cls, v: str | None) -> str | None:
        return v.strip().upper() if v else v


class CountryResponse(BaseModel):
    id: int
    name: str
    code: str
    description: str | None = None
    currency_code: str = "INR"
    continent: str | None = None
    is_active: bool = True

    model_config = ConfigDict(from_attributes=True)
