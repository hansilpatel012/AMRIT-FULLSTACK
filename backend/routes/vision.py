import os
import uuid
import json
import logging

from fastapi import (
    APIRouter,
    Depends,
    File,
    Form,
    HTTPException,
    UploadFile
)

from sqlalchemy.orm import Session

from database.connection import get_db
from database.models import ImageAnalysis
from auth.dependencies import get_current_user

from services.vision_service import analyze_image


# ==========================================================
# ROUTER
# ==========================================================

router = APIRouter(
    prefix="/api/v1/vision",
    tags=["Vision Analysis"]
)


# ==========================================================
# IMAGE UPLOAD DIRECTORY
# ==========================================================
# NOTE (Production / Render): Render web services use an ephemeral local
# filesystem; files written to UPLOAD_DIR do not persist across deploys or
# restarts. Structured analysis results are persisted in PostgreSQL.

UPLOAD_DIR = "uploads/images"

os.makedirs(
    UPLOAD_DIR,
    exist_ok=True
)


# ==========================================================
# ALLOWED IMAGE TYPES
# ==========================================================

ALLOWED_TYPES = {
    "image/jpeg": "jpg",
    "image/png": "png",
    "image/webp": "webp",
}

logger = logging.getLogger(__name__)


# ==========================================================
# MAXIMUM IMAGE SIZE
# 5 MB
# ==========================================================

MAX_FILE_SIZE = 5 * 1024 * 1024


# ==========================================================
# ANALYZE UPLOADED IMAGE
# ==========================================================

@router.post("/analyze")
async def analyze_uploaded_image(
    image: UploadFile = File(None),
    file: UploadFile = File(None),
    question: str = Form(
        "Please describe what can reasonably be observed in this image."
    ),
    language: str = Form("en"),
    db: Session = Depends(get_db),
    current_user: int = Depends(get_current_user)
):
    upload = image or file
    if not upload:
        raise HTTPException(
            status_code=400,
            detail="An image file is required."
        )

    # ======================================================
    # 1. VALIDATE IMAGE TYPE
    # ======================================================

    if upload.content_type not in ALLOWED_TYPES:
        raise HTTPException(
            status_code=400,
            detail="Only JPG, PNG, and WEBP images are supported."
        )

    image = upload


    # ======================================================
    # 2. READ IMAGE
    # ======================================================

    image_bytes = await image.read()


    # ======================================================
    # 3. VALIDATE IMAGE SIZE
    # ======================================================

    if len(image_bytes) > MAX_FILE_SIZE:

        raise HTTPException(
            status_code=400,
            detail="Image size must be 5 MB or less."
        )


    # ======================================================
    # 4. CHECK EMPTY IMAGE
    # ======================================================

    if len(image_bytes) == 0:

        raise HTTPException(
            status_code=400,
            detail="The uploaded image is empty."
        )


    # ======================================================
    # 5. GENERATE SAFE UNIQUE FILE NAME
    # ======================================================

    extension = ALLOWED_TYPES[upload.content_type]

    unique_filename = (
        f"{uuid.uuid4()}.{extension}"
    )


    # ======================================================
    # 6. CREATE FILE PATH
    # ======================================================

    file_path = os.path.join(
        UPLOAD_DIR,
        unique_filename
    )


    # ======================================================
    # 7. SAVE IMAGE LOCALLY
    # ======================================================

    with open(file_path, "wb") as file:

        file.write(image_bytes)


    # ======================================================
    # 8. SEND IMAGE TO VISION AI
    # ======================================================

    try:

        result = analyze_image(
            image_bytes=image_bytes,
            mime_type=image.content_type,
            user_question=question,
            language=language
        )

    except Exception:

        # --------------------------------------------------
        # If AI analysis fails, remove uploaded image
        # --------------------------------------------------

        logger.exception("Vision analysis failed in /api/v1/vision/analyze")

        if os.path.exists(file_path):

            os.remove(file_path)


        raise HTTPException(
            status_code=500,
            detail="Vision analysis failed."
        )


    # ======================================================
    # 9. SAVE ANALYSIS TO DATABASE
    # ======================================================

    try:

        analysis_record = ImageAnalysis(

            user_id=current_user,

            image_filename=unique_filename,

            question=question,

            language=language,

            observation=result.observation,

            possible_concerns=json.dumps(
                result.possible_concerns
            ),

            risk_level=result.risk_level,

            recommended_next_step=(
                result.recommended_next_step
            ),

            needs_professional_help=(
                result.needs_professional_help
            )

        )


        # Add record to database

        db.add(analysis_record)


        # Save changes

        db.commit()


        # Get generated ID

        db.refresh(analysis_record)


    except Exception:

        # --------------------------------------------------
        # Undo database transaction if something fails
        # --------------------------------------------------

        logger.exception("Failed to save image analysis record")

        db.rollback()


        # Remove image because database save failed

        if os.path.exists(file_path):

            os.remove(file_path)


        raise HTTPException(
            status_code=500,
            detail="Failed to save image analysis."
        )


    # ======================================================
    # 10. RETURN FINAL RESPONSE
    # ======================================================

    return {

        "status": "success",

        "analysis_id": analysis_record.id,

        "filename": unique_filename,

        "question": question,

        "language": language,

        "analysis": result.model_dump()

    }
# ==========================================================
# GET VISION ANALYSIS HISTORY
# ==========================================================

@router.get("/history")
def get_vision_history(

    db: Session = Depends(get_db),

    current_user: int = Depends(get_current_user)

):

    # Get only the analyses belonging to the
    # currently logged-in user

    records = (
        db.query(ImageAnalysis)
        .filter(
            ImageAnalysis.user_id == current_user
        )
        .order_by(
            ImageAnalysis.timestamp.desc()
        )
        .all()
    )


    # Convert database records into API response

    history = []

    for record in records:

        history.append({

            "analysis_id": record.id,

            "filename": record.image_filename,

            "question": record.question,

            "language": record.language,

            "observation": record.observation,

            "possible_concerns": json.loads(
                record.possible_concerns
            )
            if record.possible_concerns
            else [],

            "risk_level": record.risk_level,

            "recommended_next_step": (
                record.recommended_next_step
            ),

            "needs_professional_help": (
                record.needs_professional_help
            ),

            "timestamp": record.timestamp

        })


    return {

        "status": "success",

        "count": len(history),

        "history": history

    }