from services.nlp_service import analyze_intent


messages = [
    "I have chest pain",
    "I need a vaccine",
    "Find a hospital",
    "I have fever and cough"
]


for message in messages:

    result = analyze_intent(message)

    print("\nUSER:", message)
    print("NLP:", result)