def generate_ai_response(
    message: str,
    language: str
):

    return {

        "summary":
            "The reported symptoms may have several possible causes.",

        "risk_level":
            "moderate",

        "emergency":
            False,

        "possible_conditions": [
            {
                "name": "Possible viral infection",
                "confidence": 0.60
            },
            {
                "name": "Other causes",
                "confidence": 0.40
            }
        ],

        "explanation":
            "Symptoms can occur with several conditions, "
            "so further evaluation may be appropriate.",

        "self_care": [
            "Rest",
            "Stay hydrated",
            "Monitor symptoms"
        ],

        "when_to_seek_care":
            "Seek professional medical advice if symptoms "
            "persist or worsen.",

        "recommended_next_step":
            "Consider consulting a qualified healthcare professional.",

        "sources": []
    }