from fastapi import APIRouter, Depends, HTTPException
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


@router.delete("/records/{record_id}")
def delete_health_record(
    record_id: int,
    db: Session = Depends(get_db),
    current_user: int = Depends(get_current_user)
):
    record = (
        db.query(HealthRecord)
        .filter(
            HealthRecord.id == record_id,
            HealthRecord.user_id == current_user
        )
        .first()
    )

    if not record:
        raise HTTPException(
            status_code=404,
            detail="Health record not found or you do not have permission to delete it"
        )

    db.delete(record)
    db.commit()

    return {"message": "Health record deleted successfully", "id": record_id}