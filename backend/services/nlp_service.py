from nlp.intent import IntentClassifier


def analyze_intent(text: str) -> dict:
    """
    Run Member 2's NLP intent classifier with clinical risk scoring.
    """

    if not text or not text.strip():
        raise ValueError("Text cannot be empty")

    result = IntentClassifier.classify(text)

    return {
        "category": result["category"],
        "confidence": result["confidence"],
        "is_emergency": result["is_emergency"],
        "clinical_risk": result.get("clinical_risk")
    }