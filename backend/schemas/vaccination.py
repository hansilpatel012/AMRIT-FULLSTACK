from pydantic import BaseModel
from datetime import date


class VaccinationCreate(BaseModel):
    vaccine_name: str
    vaccination_date: date
    status: str
    next_due: date