from datetime import datetime

from sqlalchemy import (
    Boolean,
    Column,
    Date,
    DateTime,
    ForeignKey,
    Integer,
    String,
    Text
)

from .connection import Base


class User(Base):

    __tablename__ = "users"

    id = Column(
        Integer,
        primary_key=True,
        index=True
    )

    name = Column(
        String(100),
        nullable=False
    )

    email = Column(
        String(150),
        unique=True,
        index=True,
        nullable=False
    )

    password_hash = Column(
        String(255),
        nullable=False
    )

    age = Column(Integer)

    gender = Column(String(30))

    language = Column(
        String(30),
        default="English"
    )

    location = Column(String(150))


class HealthRecord(Base):

    __tablename__ = "health_records"

    id = Column(
        Integer,
        primary_key=True,
        index=True
    )

    user_id = Column(
        Integer,
        ForeignKey("users.id"),
        nullable=False
    )

    blood_group = Column(String(10))

    allergies = Column(Text)

    conditions = Column(Text)

    notes = Column(Text)


class Vaccination(Base):

    __tablename__ = "vaccinations"

    id = Column(
        Integer,
        primary_key=True,
        index=True
    )

    user_id = Column(
        Integer,
        ForeignKey("users.id"),
        nullable=False
    )

    vaccine_name = Column(
        String(100),
        nullable=False
    )

    vaccination_date = Column(Date)

    status = Column(String(30))

    next_due = Column(Date)


class ChatHistory(Base):

    __tablename__ = "chat_history"

    id = Column(
        Integer,
        primary_key=True,
        index=True
    )

    user_id = Column(
        Integer,
        ForeignKey("users.id"),
        nullable=False
    )

    message = Column(Text)

    response = Column(Text)

    language = Column(String(30))

    risk_level = Column(String(30))

    emergency = Column(
        Boolean,
        default=False
    )

    timestamp = Column(
        DateTime,
        default=datetime.utcnow
    )

class ImageAnalysis(Base):

    __tablename__ = "image_analysis"

    id = Column(
        Integer,
        primary_key=True,
        index=True
    )

    user_id = Column(
        Integer,
        ForeignKey("users.id"),
        nullable=False
    )

    image_filename = Column(
        String(255),
        nullable=False
    )

    question = Column(
        Text
    )

    language = Column(
        String(30)
    )

    observation = Column(
        Text
    )

    possible_concerns = Column(
        Text
    )

    risk_level = Column(
        String(30)
    )

    recommended_next_step = Column(
        Text
    )

    needs_professional_help = Column(
        Boolean,
        default=False
    )

    timestamp = Column(
        DateTime,
        default=datetime.utcnow
    )

