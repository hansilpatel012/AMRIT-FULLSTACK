from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from database.connection import get_db
from database.models import Vaccination
from schemas.vaccination import VaccinationCreate
from auth.dependencies import get_current_user


router = APIRouter(
    prefix="/api/v1/vaccinations",
    tags=["Vaccinations"]
)


@router.post("/")
def create_vaccination(
    data: VaccinationCreate,
    db: Session = Depends(get_db),
    current_user: int = Depends(get_current_user)
):

    vaccine = Vaccination(
        user_id=current_user,
        vaccine_name=data.vaccine_name,
        vaccination_date=data.vaccination_date,
        status=data.status,
        next_due=data.next_due
    )

    db.add(vaccine)
    db.commit()
    db.refresh(vaccine)

    return vaccine

@router.get("/")
def get_vaccinations(
    db: Session = Depends(get_db),
    current_user: int = Depends(get_current_user)
):

    vaccinations = (
        db.query(Vaccination)
        .filter(Vaccination.user_id == current_user)
        .all()
    )

    return vaccinations