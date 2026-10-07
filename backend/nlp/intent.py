"""
AMRIT NLP Module - Intent Classifier & Emergency Red Flag Detector
Member 2 Owner
"""

class IntentClassifier:

    EMERGENCY_KEYWORDS = [
        "chest pain",
        "cannot breathe",
        "stroke",
        "unconscious",
        "heavy bleeding",
        "heart attack"
    ]

    @classmethod
    def classify(cls, text: str) -> dict:

        text_lower = text.lower()

        # Emergency Red-Flag check
        for kw in cls.EMERGENCY_KEYWORDS:
            if kw in text_lower:
                return {
                    "category": "EMERGENCY_RED_FLAG",
                    "confidence": 0.99,
                    "is_emergency": True
                }

        if "vaccine" in text_lower or "teeka" in text_lower:
            return {
                "category": "VACCINATION_QUERY",
                "confidence": 0.92,
                "is_emergency": False
            }

        if "hospital" in text_lower or "pharmacy" in text_lower:
            return {
                "category": "HEALTHCARE_SERVICE",
                "confidence": 0.95,
                "is_emergency": False
            }

        return {
            "category": "SYMPTOM_QUERY",
            "confidence": 0.90,
            "is_emergency": False
        }