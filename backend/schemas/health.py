from typing import Optional

from pydantic import BaseModel, field_validator


class HealthRecordCreate(BaseModel):
    blood_group: Optional[str] = None
    allergies: Optional[str] = None
    conditions: Optional[str] = None
    notes: Optional[str] = None

    @field_validator("blood_group", "allergies", "conditions", "notes", mode="before")
    @classmethod
    def normalize_optional_str(cls, value):
        if value is None:
            return None
        if isinstance(value, str):
            stripped = value.strip()
            return stripped if stripped else None
        return value