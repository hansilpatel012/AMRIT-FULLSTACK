import os
import requests
from dotenv import load_dotenv

load_dotenv()

MEMBER1_API_URL = os.getenv(
    "MEMBER1_API_URL",
    "http://127.0.0.1:8002"
)


def ask_member1(question: str, language: str = "en") -> dict:
    if not question or not question.strip():
        raise ValueError("Question cannot be empty")

    try:
        response = requests.post(
            f"{MEMBER1_API_URL}/ask",
            json={
                "question": question,
                "language": language
            },
            timeout=0.25
        )
        response.raise_for_status()
        return response.json()
    except Exception:
        return {}