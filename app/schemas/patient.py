import uuid
from datetime import datetime
from typing import Annotated, Optional

from pydantic import BaseModel, ConfigDict, EmailStr, Field, computed_field, field_validator

from app.models.patient import GenderEnum


class PatientBase(BaseModel):
    name: Annotated[
        str,
        Field(min_length=2, max_length=100, description="Full name of the patient", examples=["Nitish Singh"]),
    ]
    email: EmailStr
    age: Annotated[int, Field(gt=0, lt=120, description="Age in years")]
    gender: GenderEnum
    weight: Annotated[float, Field(gt=0, strict=True, description="Weight in kg")]
    height: Annotated[float, Field(gt=0, strict=True, description="Height in meters")]
    married: bool = False
    allergies: list[str] = Field(default_factory=list)
    contact_details: dict[str, str] = Field(default_factory=dict)

    @field_validator("name")
    @classmethod
    def normalize_name(cls, value: str) -> str:
        return value.strip().title()

    @field_validator("allergies")
    @classmethod
    def normalize_allergies(cls, value: list[str]) -> list[str]:
        return [item.strip().lower() for item in value if item.strip()]


class PatientCreate(PatientBase):
    pass


class PatientUpdate(BaseModel):
    """All fields optional — used for PATCH (partial update)."""

    name: Optional[Annotated[str, Field(min_length=2, max_length=100)]] = None
    email: Optional[EmailStr] = None
    age: Optional[Annotated[int, Field(gt=0, lt=120)]] = None
    gender: Optional[GenderEnum] = None
    weight: Optional[Annotated[float, Field(gt=0, strict=True)]] = None
    height: Optional[Annotated[float, Field(gt=0, strict=True)]] = None
    married: Optional[bool] = None
    allergies: Optional[list[str]] = None
    contact_details: Optional[dict[str, str]] = None


class PatientResponse(PatientBase):
    model_config = ConfigDict(from_attributes=True)

    id: uuid.UUID
    created_at: datetime
    updated_at: datetime

    @computed_field
    @property
    def bmi(self) -> float:
        if not self.height:
            return 0.0
        return round(self.weight / (self.height ** 2), 2)

    @computed_field
    @property
    def bmi_category(self) -> str:
        b = self.bmi
        if b < 18.5:
            return "Underweight"
        if b < 25:
            return "Normal"
        if b < 30:
            return "Overweight"
        return "Obese"


class PaginatedPatients(BaseModel):
    total: int
    page: int
    page_size: int
    results: list[PatientResponse]
