from typing import Optional
from fastapi import APIRouter, Depends
from pydantic import BaseModel
from auth.dependencies import get_current_user


router = APIRouter(
    prefix="/api/v1/emergency",
    tags=["Emergency"]
)


class EmergencyRequest(BaseModel):
    message: Optional[str] = "Emergency pathway activated"


@router.post("/")
def emergency_event(
    payload: Optional[EmergencyRequest] = None,
    message: Optional[str] = None,
    current_user: int = Depends(get_current_user)
):
    event_message = (payload and payload.message) or message or "Emergency pathway activated"
    return {
        "emergency_detected": True,
        "user_id": current_user,
        "message": event_message,
        "status": "active",
        "emergency_contacts": {
            "national_emergency": "112",
            "ambulance": "108",
            "women_helpline": "1091"
        }
    }