from typing import Optional

from pydantic import BaseModel, EmailStr, Field


class UserCreate(BaseModel):

    name: str = Field(..., min_length=1, max_length=100)

    email: EmailStr

    password: str = Field(..., min_length=6, max_length=128)

    age: Optional[int] = None

    gender: Optional[str] = None

    language: str = "English"

    location: Optional[str] = None


class UserResponse(BaseModel):

    id: int

    name: str

    email: str

    age: Optional[int] = None

    gender: Optional[str] = None

    language: str

    location: Optional[str] = None

    class Config:
        from_attributes = True


class UserUpdate(BaseModel):

    name: Optional[str] = None

    age: Optional[int] = None

    gender: Optional[str] = None

    language: Optional[str] = None

    location: Optional[str] = None