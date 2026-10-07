from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from database.connection import get_db
from database.models import HealthRecord
from schemas.health import HealthRecordCreate
from auth.dependencies import get_current_user


router = APIRouter(
    prefix="/api/v1/health",
    tags=["Health Records"]
)


@router.post("/records")
def create_record(
    data: HealthRecordCreate,
    db: Session = Depends(get_db),
    current_user: int = Depends(get_current_user)
):

    record = HealthRecord(
        user_id=current_user,
        blood_group=data.blood_group,
        allergies=data.allergies,
        conditions=data.conditions,
        notes=data.notes
    )

    db.add(record)
    db.commit()
    db.refresh(record)

    return record

@router.get("/records")
def get_health_records(
    db: Session = Depends(get_db),
    current_user: int = Depends(get_current_user)
):

    records = (
        db.query(HealthRecord)
        .filter(
            HealthRecord.user_id == current_user
        )
        .all()
    )

    return records