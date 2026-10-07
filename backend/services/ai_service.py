def generate_ai_response(
    message: str,
    language: str = "en"
):
    is_hi = str(language).lower().startswith("hi")

    if is_hi:
        return {
            "summary": "बताए गए लक्षणों के आधार पर यह मौसमी संक्रमण या सामान्य अस्वस्थता हो सकती है।",
            "risk_level": "moderate",
            "emergency": False,
            "possible_conditions": [
                {
                    "name": "संभावित वायरल संक्रमण (Viral Infection)",
                    "confidence": 0.60
                },
                {
                    "name": "मौसम परिवर्तन या थकान",
                    "confidence": 0.40
                }
            ],
            "explanation": "ये लक्षण सामान्य मौसमी बदलाव, सर्दी-जुकाम या थकान के कारण हो सकते हैं। कृपया पर्याप्त आराम लें।",
            "self_care": [
                "पर्याप्त आराम करें और तनाव से बचें",
                "गुनगुना पानी और तरल पदार्थ पिएं",
                "तापमान और लक्षणों पर नज़र रखें"
            ],
            "when_to_seek_care": "यदि तेज बुखार, सांस लेने में तकलीफ या लक्षण 2-3 दिन से अधिक रहें तो तुरंत डॉक्टर को दिखाएं।",
            "recommended_next_step": "प्राथमिक स्वास्थ्य केंद्र या नजदीकी चिकित्सक से परामर्श लें।",
            "sources": []
        }

    return {
        "summary": "The reported symptoms may have several possible causes.",
        "risk_level": "moderate",
        "emergency": False,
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
        "explanation": "Symptoms can occur with several conditions, so further evaluation may be appropriate.",
        "self_care": [
            "Rest and avoid strenuous activity",
            "Stay well hydrated with clean fluids",
            "Monitor body temperature and symptoms"
        ],
        "when_to_seek_care": "Seek professional medical advice if symptoms persist or worsen.",
        "recommended_next_step": "Consider consulting a qualified healthcare professional.",
        "sources": []
    }