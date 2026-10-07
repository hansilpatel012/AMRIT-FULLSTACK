from nlp.intent import IntentClassifier


test_messages = [
    "I have chest pain",
    "I need a vaccine",
    "Where is the nearest hospital?",
    "I have fever and cough",
]


for message in test_messages:

    result = IntentClassifier.classify(message)

    print("\nMessage:", message)
    print("Result:", result)