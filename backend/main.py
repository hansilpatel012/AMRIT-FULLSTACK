from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel

from services.nlp_service import analyze_intent

from database.connection import Base, engine
from database import models

from routes.users import router as users_router
from routes.auth import router as auth_router
from routes.health import router as health_router
from routes.vaccination import router as vaccination_router
from routes.chat import router as chat_router
from routes.emergency import router as emergency_router
from routes.vision import router as vision_router


# --------------------------------------------------
# Create database tables
# --------------------------------------------------

Base.metadata.create_all(bind=engine)


# --------------------------------------------------
# Create FastAPI application
# --------------------------------------------------

app = FastAPI(
    title="AMRIT Backend API",
    description="AI-powered multilingual healthcare platform",
    version="1.0.0"
)


# --------------------------------------------------
# Frontend connection / CORS
# --------------------------------------------------

import os

cors_origins_env = os.getenv("CORS_ORIGINS", "")
custom_origins = [o.strip() for o in cors_origins_env.split(",") if o.strip()]

app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:3000",
        "http://127.0.0.1:3000",
        "http://localhost:3001",
        "http://127.0.0.1:3001",
        "http://localhost:8501",
        *custom_origins
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"]
)


# --------------------------------------------------
# Include existing routes
# --------------------------------------------------

app.include_router(users_router)
app.include_router(auth_router)
app.include_router(health_router)
app.include_router(vaccination_router)
app.include_router(chat_router)
app.include_router(emergency_router)
app.include_router(vision_router)

# --------------------------------------------------
# Root endpoint
# --------------------------------------------------

@app.get("/")
def root():

    return {
        "project": "AMRIT",
        "status": "Backend running"
    }


# --------------------------------------------------
# Backend health check
# --------------------------------------------------

@app.get("/health")
def health_check():

    return {
        "status": "healthy"
    }


# --------------------------------------------------
# NLP Request Model
# --------------------------------------------------

class UserInput(BaseModel):

    user_id: str = "usr_104"

    raw_query: str

    language: str = "en"


# --------------------------------------------------
# NLP + Intent Analysis Endpoint
# --------------------------------------------------

@app.post("/api/chat/analyze")
def analyze_symptoms(payload: UserInput):

    # ----------------------------------------------
    # 1. Check for empty query
    # ----------------------------------------------

    if not payload.raw_query.strip():

        raise HTTPException(
            status_code=400,
            detail="Query cannot be empty"
        )


    # ----------------------------------------------
    # 2. Run Member 2 NLP classifier
    # ----------------------------------------------

    try:

        intent_result = analyze_intent(
            payload.raw_query
        )

    except Exception as e:

        raise HTTPException(
            status_code=500,
            detail=f"NLP processing failed: {str(e)}"
        )


    # ----------------------------------------------
    # 3. Return NLP result
    # ----------------------------------------------

    return {

        "status": "success",

        "user_id": payload.user_id,

        "language": payload.language,

        "intent": intent_result["category"],

        "intent_confidence":
            intent_result["confidence"],

        "is_emergency":
            intent_result["is_emergency"]
    }