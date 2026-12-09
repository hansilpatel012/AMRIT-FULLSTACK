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

import json
import logging

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from database.connection import get_db
from database.models import ChatHistory

from schemas.chat import ChatRequest

from auth.dependencies import get_current_user

from services.nlp_service import analyze_intent
from services.member1_client import ask_member1
from services.ai_service import generate_ai_response
from services.risk_engine import calculate_clinical_risk

logger = logging.getLogger(__name__)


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
    # 2. Run Clinical Risk Engine & Member 2 NLP
    # ------------------------------------------------

    try:
        clinical_risk = calculate_clinical_risk(request.message)
    except Exception:
        clinical_risk = {
            "risk_score": 0,
            "risk_level": "LOW",
            "is_emergency": False,
            "cardiac_score": 0,
            "clinical_rationale": ""
        }

    try:
        intent_result = analyze_intent(
            request.message
        )
    except Exception:
        logger.exception("NLP processing failed in /api/v1/chat/")
        raise HTTPException(
            status_code=500,
            detail="NLP processing failed."
        )

    # If clinical risk engine identifies emergency / high risk (e.g. cardiac ischemia / heart attack)
    if clinical_risk.get("is_emergency") or clinical_risk.get("risk_level") == "HIGH":
        intent_result["is_emergency"] = True
        intent_result["category"] = "EMERGENCY_RED_FLAG"

    # ------------------------------------------------
    # 3. Determine initial risk level with compounding calculation
    # ------------------------------------------------

    if clinical_risk.get("is_emergency") or intent_result["is_emergency"] or clinical_risk.get("risk_level") == "HIGH":
        risk_level = "HIGH"
    elif clinical_risk.get("risk_level") == "MODERATE" or intent_result["category"] == "SYMPTOM_QUERY":
        risk_level = "MODERATE"
    else:
        risk_level = "LOW"

    # ------------------------------------------------
    # 4. Generate AI response (Member 1 microservice or AMRIT Clinical Intelligence Engine)
    # ------------------------------------------------

    language = request.language.lower()
    if language not in ["en", "hi"]:
        language = "en"

    ai_result = None
    try:
        raw_m1 = ask_member1(
            question=request.message,
            language=language
        )
        if isinstance(raw_m1, dict) and raw_m1.get("answer"):
            m1_ans = raw_m1["answer"]
            m1_summary = str(m1_ans.get("summary", "") if isinstance(m1_ans, dict) else "")
            if "several possible causes" not in m1_summary.lower() and (isinstance(m1_ans, dict) and m1_ans.get("self_care")):
                ai_result = raw_m1
    except Exception:
        pass

    if not ai_result:
        clinical_resp = generate_ai_response(
            message=request.message,
            language=request.language
        )
        if intent_result["is_emergency"]:
            clinical_resp["emergency"] = True
            clinical_resp["risk_level"] = "high"
            if not clinical_resp.get("summary"):
                clinical_resp["summary"] = "Your symptoms indicate a possible medical emergency." if language == "en" else "आपके लक्षण एक संभावित मेडिकल इमरजेंसी का संकेत देते हैं।"
            if not clinical_resp.get("when_to_seek_care"):
                clinical_resp["when_to_seek_care"] = "Seek immediate emergency medical attention (Call 112 or 108)." if language == "en" else "तुरंत आपातकालीन चिकित्सा सहायता लें (112 या 108 पर कॉल करें)।"
            if not clinical_resp.get("recommended_next_step"):
                clinical_resp["recommended_next_step"] = "Call emergency services immediately or visit the nearest emergency room." if language == "en" else "तुरंत आपातकालीन सेवाओं को कॉल करें या निकटतम आपातकालीन अस्पताल जाएं।"
        elif intent_result["category"] == "VACCINATION_QUERY":
            if not clinical_resp.get("summary"):
                clinical_resp["summary"] = "Guidance regarding vaccinations and schedule tracking." if language == "en" else "टीकाकरण और टीकाकरण अनुसूची से संबंधित मार्गदर्शन।"
            if not clinical_resp.get("recommended_next_step"):
                clinical_resp["recommended_next_step"] = "Review your AMRIT vaccination tracker or visit a primary healthcare centre." if language == "en" else "अपने AMRIT टीकाकरण ट्रैकर की समीक्षा करें या प्राथमिक स्वास्थ्य केंद्र जाएं।"

        c_risk = str(clinical_resp.get("risk_level", "moderate")).lower()
        ai_result = {
            "answer": clinical_resp,
            "emergency": clinical_resp.get("emergency", False) or intent_result["is_emergency"],
            "safety_level": "critical" if (clinical_resp.get("emergency") or intent_result["is_emergency"] or c_risk == "high") else ("warning" if c_risk == "moderate" else "safe")
        }

    # ------------------------------------------------
    # 5. Extract AI response
    # ------------------------------------------------

    answer = ai_result.get("answer", {})
    member1_emergency = ai_result.get("emergency", False)
    safety_level = ai_result.get("safety_level", "safe")

    # ------------------------------------------------
    # 6. Update risk level using clinical intelligence result
    # ------------------------------------------------

    if isinstance(answer, dict) and answer.get("risk_level"):
        ans_risk = str(answer.get("risk_level")).upper()
        if ans_risk in ["LOW", "MODERATE", "HIGH"]:
            risk_level = ans_risk

    # Clinical risk engine override: Cardiac/emergency signs MUST remain HIGH
    if clinical_risk.get("is_emergency") or clinical_risk.get("risk_level") == "HIGH":
        risk_level = "HIGH"
        safety_level = "critical"
        if isinstance(answer, dict):
            answer["emergency"] = True
            answer["risk_level"] = "high"
    elif intent_result["is_emergency"] or member1_emergency or (isinstance(answer, dict) and answer.get("emergency")):
        risk_level = "HIGH"
    elif safety_level == "critical":
        risk_level = "HIGH"

    # ------------------------------------------------
    # 7. Save complete AI response
    # ------------------------------------------------

    history = ChatHistory(

        user_id=current_user,

        message=request.message,

        response=json.dumps(ai_result, ensure_ascii=False),

        language=request.language,

        risk_level=risk_level,

        emergency=(
            intent_result["is_emergency"]
            or member1_emergency
            or clinical_risk.get("is_emergency", False)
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
            or clinical_risk.get("is_emergency", False)
        ),

        # Risk Analysis & Score Metrics
        "risk_level": risk_level,
        "risk_score": clinical_risk.get("risk_score", 0),
        "cardiac_score": clinical_risk.get("cardiac_score", 0),
        "clinical_risk": clinical_risk,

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