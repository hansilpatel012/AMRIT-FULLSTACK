from datetime import date
from typing import Optional

from pydantic import BaseModel, field_validator


class VaccinationCreate(BaseModel):
    vaccine_name: str
    vaccination_date: date
    status: str
    next_due: Optional[date] = None

    @field_validator("next_due", mode="before")
    @classmethod
    def empty_str_to_none(cls, value):
        if isinstance(value, str) and not value.strip():
            return None
        return value