from typing import Optional

from pydantic import BaseModel, EmailStr


class UserCreate(BaseModel):

    name: str

    email: EmailStr

    password: str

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