import logging
import os
import re

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel

from services.nlp_service import analyze_intent

from database.connection import Base, IS_SQLITE, engine
from database import models  # noqa: F401 - register models with Base.metadata

from routes.users import router as users_router
from routes.auth import router as auth_router
from routes.health import router as health_router
from routes.vaccination import router as vaccination_router
from routes.chat import router as chat_router
from routes.emergency import router as emergency_router
from routes.vision import router as vision_router

logger = logging.getLogger(__name__)


# --------------------------------------------------
# Database schema initialization
# --------------------------------------------------
# Production (PostgreSQL) relies exclusively on Alembic migrations (`alembic upgrade head`)
# to avoid conflicts with `Base.metadata.create_all()`.
# For local SQLite zero-config development, `create_all()` remains enabled unless disabled.
AUTO_CREATE_TABLES = os.getenv("AUTO_CREATE_TABLES", "").strip().lower()
if IS_SQLITE and AUTO_CREATE_TABLES != "false":
    Base.metadata.create_all(bind=engine)


# --------------------------------------------------
# Create FastAPI application
# --------------------------------------------------

app = FastAPI(
    title="AMRIT Backend API",
    description="AI-powered multilingual healthcare platform",
    version="1.0.0",
)


# --------------------------------------------------
# Frontend connection / CORS
# --------------------------------------------------

LOCAL_DEV_ORIGINS = [
    "http://localhost:3000",
    "http://127.0.0.1:3000",
    "http://localhost:3001",
    "http://127.0.0.1:3001",
    "http://localhost:8501",
]


def parse_cors_origins(raw_origins: str | None) -> list[str]:
    """Parse comma-separated CORS origins, rejecting wildcards when credentials are enabled."""
    origins: list[str] = []
    for item in (raw_origins or "").split(","):
        cleaned = item.strip().rstrip("/")
        if not cleaned or cleaned == "*":
            if cleaned == "*":
                logger.warning("Ignoring wildcard '*' in CORS_ORIGINS because allow_credentials=True.")
            continue
        origins.append(cleaned)
    return origins


def parse_cors_origin_regex(raw_regex: str | None) -> str | None:
    """Validate optional CORS_ORIGIN_REGEX; reject overly permissive patterns."""
    pattern = (raw_regex or "").strip()
    if not pattern:
        return None
    if pattern in {".*", "^.*$", "https://.*", "^https://.*$"}:
        logger.warning("Ignoring overly broad CORS_ORIGIN_REGEX pattern.")
        return None
    re.compile(pattern)
    return pattern


is_prod_runtime = (
    os.getenv("RENDER", "").strip().lower() == "true"
    or os.getenv("ENVIRONMENT", os.getenv("APP_ENV", "")).strip().lower() in {"production", "prod"}
)
custom_origins = parse_cors_origins(os.getenv("CORS_ORIGINS"))
allowed_origins = list(dict.fromkeys(custom_origins if is_prod_runtime else [*LOCAL_DEV_ORIGINS, *custom_origins]))
allowed_origin_regex = parse_cors_origin_regex(os.getenv("CORS_ORIGIN_REGEX"))

app.add_middleware(
    CORSMiddleware,
    allow_origins=allowed_origins,
    allow_origin_regex=allowed_origin_regex,
    allow_credentials=True,
    allow_methods=["GET", "POST", "PUT", "DELETE", "OPTIONS"],
    allow_headers=["Authorization", "Content-Type", "Accept"],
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

    except Exception:
        logger.exception("NLP processing failed on /api/chat/analyze")
        raise HTTPException(
            status_code=500,
            detail="NLP processing failed."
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