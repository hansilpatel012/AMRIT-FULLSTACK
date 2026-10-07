''' from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from database.connection import get_db
from database.models import ChatHistory

from schemas.chat import ChatRequest

from auth.dependencies import get_current_user

from services.nlp_service import analyze_intent


router = APIRouter(
    prefix="/api/v1/chat",
    tags=["AI Chat"]
)


@router.post("/")
def chat(
    request: ChatRequest,
    db: Session = Depends(get_db),
    current_user: int = Depends(get_current_user)
):

    # ------------------------------------------------
    # 1. Validate message
    # ------------------------------------------------

    if not request.message.strip():

        raise HTTPException(
            status_code=400,
            detail="Message cannot be empty"
        )


    # ------------------------------------------------
    # 2. Run Member 2 NLP
    # ------------------------------------------------

    try:

        intent_result = analyze_intent(
            request.message
        )

    except Exception as e:

        raise HTTPException(
            status_code=500,
            detail=f"NLP processing failed: {str(e)}"
        )


    # ------------------------------------------------
    # 3. Determine risk level
    # ------------------------------------------------

    if intent_result["is_emergency"]:

        risk_level = "HIGH"

    elif intent_result["category"] == "SYMPTOM_QUERY":

        risk_level = "MODERATE"

    else:

        risk_level = "LOW"


    # ------------------------------------------------
    # 4. Create response
    # ------------------------------------------------

    response_data = {

        "intent": intent_result["category"],

        "intent_confidence":
            intent_result["confidence"],

        "is_emergency":
            intent_result["is_emergency"],

        "risk_level": risk_level
    }


    # ------------------------------------------------
    # 5. Save conversation in database
    # ------------------------------------------------

    history = ChatHistory(

        user_id=current_user,

        message=request.message,

        response=str(response_data),

        language=request.language,

        risk_level=risk_level,

        emergency=intent_result["is_emergency"]
    )


    db.add(history)

    db.commit()

    db.refresh(history)


    # ------------------------------------------------
    # 6. Return response
    # ------------------------------------------------

    return {

        "status": "success",

        "message": request.message,

        "language": request.language,

        "intent":
            intent_result["category"],

        "intent_confidence":
            intent_result["confidence"],

        "is_emergency":
            intent_result["is_emergency"],

        "risk_level": risk_level,

        "history_id": history.id
    }

@router.get("/history")
def get_chat_history(
    db: Session = Depends(get_db),
    current_user: int = Depends(get_current_user)
):

    history = (
        db.query(ChatHistory)
        .filter(
            ChatHistory.user_id == current_user
        )
        .order_by(
            ChatHistory.timestamp.desc()
        )
        .all()
    )

    return history '''

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from database.connection import get_db
from database.models import ChatHistory

from schemas.chat import ChatRequest

from auth.dependencies import get_current_user

from services.nlp_service import analyze_intent
from services.member1_client import ask_member1
from services.ai_service import generate_ai_response


router = APIRouter(
    prefix="/api/v1/chat",
    tags=["AI Chat"]
)


@router.post("/")
def chat(
    request: ChatRequest,
    db: Session = Depends(get_db),
    current_user: int = Depends(get_current_user)
):

    # ------------------------------------------------
    # 1. Validate message
    # ------------------------------------------------

    if not request.message.strip():
        raise HTTPException(
            status_code=400,
            detail="Message cannot be empty"
        )

    # ------------------------------------------------
    # 2. Run Member 2 NLP
    # ------------------------------------------------

    try:
        intent_result = analyze_intent(
            request.message
        )

    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"NLP processing failed: {str(e)}"
        )

    # ------------------------------------------------
    # 3. Determine initial risk level
    # ------------------------------------------------

    if intent_result["is_emergency"]:
        risk_level = "HIGH"

    elif intent_result["category"] == "SYMPTOM_QUERY":
        risk_level = "MODERATE"

    else:
        risk_level = "LOW"

    # ------------------------------------------------
    # 4. Call Member 1 AI/RAG service
    # ------------------------------------------------

    try:
        language = request.language.lower()
        if language not in ["en", "hi"]:
            language = "en"

        ai_result = ask_member1(
            question=request.message,
            language=language
        )

    except Exception as e:
        # Fallback to internal AMRIT AI response service if Member 1 microservice is offline
        fallback_resp = generate_ai_response(
            message=request.message,
            language=request.language
        )
        if intent_result["is_emergency"]:
            fallback_resp["summary"] = "Your symptoms indicate a possible medical emergency."
            fallback_resp["emergency"] = True
            fallback_resp["risk_level"] = "HIGH"
            fallback_resp["when_to_seek_care"] = "Seek immediate emergency medical attention (Call 112 or 108)."
            fallback_resp["recommended_next_step"] = "Call emergency services immediately or visit the nearest emergency room."
        elif intent_result["category"] == "VACCINATION_QUERY":
            fallback_resp["summary"] = "Guidance regarding vaccinations and schedule tracking."
            fallback_resp["recommended_next_step"] = "Review your AMRIT vaccination tracker or visit a primary healthcare centre."
        ai_result = {
            "answer": fallback_resp,
            "emergency": intent_result["is_emergency"],
            "safety_level": "critical" if intent_result["is_emergency"] else ("warning" if risk_level == "MODERATE" else "safe")
        }

    # ------------------------------------------------
    # 5. Extract Member 1 response
    # ------------------------------------------------

    answer = ai_result.get("answer", {})

    # Member 1 returns emergency/safety information.
    member1_emergency = ai_result.get(
        "emergency",
        False
    )

    safety_level = ai_result.get(
        "safety_level",
        "safe"
    )

    # ------------------------------------------------
    # 6. Update risk level using Member 1 safety result
    # ------------------------------------------------

    if member1_emergency or safety_level == "critical":

        risk_level = "HIGH"

    elif safety_level == "warning":

        risk_level = "MODERATE"

    # ------------------------------------------------
    # 7. Save complete AI response
    # ------------------------------------------------

    history = ChatHistory(

        user_id=current_user,

        message=request.message,

        response=str(ai_result),

        language=request.language,

        risk_level=risk_level,

        emergency=(
            intent_result["is_emergency"]
            or member1_emergency
        )
    )

    db.add(history)

    db.commit()

    db.refresh(history)

    # ------------------------------------------------
    # 8. Return complete response to frontend
    # ------------------------------------------------

    return {

        "status": "success",

        "message": request.message,

        "language": request.language,

        # Member 2
        "intent": intent_result["category"],

        "intent_confidence":
            intent_result["confidence"],

        # Emergency
        "is_emergency": (
            intent_result["is_emergency"]
            or member1_emergency
        ),

        # Risk
        "risk_level": risk_level,

        # Member 1
        "safety_level": safety_level,

        "answer": answer,

        # Database
        "history_id": history.id
    }


@router.get("/history")
def get_chat_history(
    db: Session = Depends(get_db),
    current_user: int = Depends(get_current_user)
):

    history = (
        db.query(ChatHistory)
        .filter(
            ChatHistory.user_id == current_user
        )
        .order_by(
            ChatHistory.timestamp.desc()
        )
        .all()
    )

    return history