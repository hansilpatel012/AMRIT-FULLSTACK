from fastapi import APIRouter, Depends, HTTPException

from sqlalchemy.orm import Session

from database.connection import get_db
from database.models import User

from schemas.user import UserCreate, UserResponse

from auth.security import hash_password
from auth.dependencies import get_current_user

router = APIRouter(
    prefix="/api/v1/users",
    tags=["Users"]
)


@router.post(
    "/register",
    response_model=UserResponse
)
def register_user(
    user_data: UserCreate,
    db: Session = Depends(get_db)
):

    existing_user = (
        db.query(User)
        .filter(
            User.email == user_data.email
        )
        .first()
    )

    if existing_user:

        raise HTTPException(
            status_code=400,
            detail="Email already registered"
        )

    new_user = User(

        name=user_data.name,

        email=user_data.email,

        password_hash=hash_password(
            user_data.password
        ),

        age=user_data.age,

        gender=user_data.gender,

        language=user_data.language,

        location=user_data.location
    )

    db.add(new_user)

    db.commit()

    db.refresh(new_user)

    return new_user

@router.get("/me")
def get_current_user_profile(
    db: Session = Depends(get_db),
    current_user: int = Depends(get_current_user)
):
    user = (
        db.query(User)
        .filter(User.id == current_user)
        .first()
    )

    if not user:
        raise HTTPException(
            status_code=404,
            detail="User not found"
        )

    return {
        "id": user.id,
        "name": user.name,
        "email": user.email
    }