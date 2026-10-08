"""
AMRIT NLP Module - Intent Classifier & Emergency Red Flag Detector
Multi-dimensional Clinical Risk & Emergency Integration
"""

import re
from typing import Dict, Any


class IntentClassifier:

    EMERGENCY_KEYWORDS = [
        "chest pain",
        "pain in my chest",
        "pain on my left chest",
        "left chest pain",
        "cannot breathe",
        "can't breathe",
        "shortness of breath",
        "difficulty breathing",
        "stroke",
        "unconscious",
        "heavy bleeding",
        "heart attack",
        "cardiac arrest",
        "myocardial infarction",
        "सीने में दर्द",
        "दिल का दौरा",
        "हार्ट अटैक",
        "सांस नहीं आ रही",
        "बेहोश"
    ]

    @classmethod
    def classify(cls, text: str) -> dict:
        text_lower = (text or "").lower()

        # Run clinical risk calculation
        try:
            from services.risk_engine import calculate_clinical_risk
            risk_info = calculate_clinical_risk(text)
        except Exception:
            risk_info = None

        if risk_info and (risk_info.get("is_emergency") or risk_info.get("risk_level") == "HIGH"):
            return {
                "category": "EMERGENCY_RED_FLAG",
                "confidence": 0.99,
                "is_emergency": True,
                "clinical_risk": risk_info
            }

        # Secondary Emergency Red-Flag keyword check
        for kw in cls.EMERGENCY_KEYWORDS:
            if kw in text_lower:
                return {
                    "category": "EMERGENCY_RED_FLAG",
                    "confidence": 0.99,
                    "is_emergency": True,
                    "clinical_risk": risk_info
                }

        if "vaccine" in text_lower or "teeka" in text_lower or "टीका" in text_lower:
            return {
                "category": "VACCINATION_QUERY",
                "confidence": 0.92,
                "is_emergency": False,
                "clinical_risk": risk_info
            }

        if "hospital" in text_lower or "pharmacy" in text_lower or "अस्पताल" in text_lower or "डॉक्टर" in text_lower:
            return {
                "category": "HEALTHCARE_SERVICE",
                "confidence": 0.95,
                "is_emergency": False,
                "clinical_risk": risk_info
            }

        return {
            "category": "SYMPTOM_QUERY",
            "confidence": 0.90,
            "is_emergency": False,
            "clinical_risk": risk_info
        }