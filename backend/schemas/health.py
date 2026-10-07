from pydantic import BaseModel


class HealthRecordCreate(BaseModel):
    blood_group: str
    allergies: str
    conditions: str
    notes: str