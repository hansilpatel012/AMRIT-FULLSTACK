import os
from urllib.parse import urlparse

import requests
from dotenv import load_dotenv

load_dotenv()


def _resolve_member1_url() -> str | None:
    """Return a valid http(s) MEMBER1_API_URL if explicitly configured, else None."""
    raw = os.getenv("MEMBER1_API_URL", "").strip().rstrip("/")
    if not raw:
        return None
    parsed = urlparse(raw)
    if parsed.scheme not in {"http", "https"} or not parsed.netloc:
        return None
    is_prod = (
        os.getenv("RENDER", "").strip().lower() == "true"
        or os.getenv("ENVIRONMENT", os.getenv("APP_ENV", "")).strip().lower() in {"production", "prod"}
    )
    if is_prod and parsed.hostname in {"127.0.0.1", "localhost", "::1"}:
        return None
    return raw


def ask_member1(question: str, language: str = "en") -> dict:
    if not question or not question.strip():
        raise ValueError("Question cannot be empty")

    member1_url = _resolve_member1_url()
    if not member1_url:
        return {}

    try:
        response = requests.post(
            f"{member1_url}/ask",
            json={
                "question": question,
                "language": language,
            },
            timeout=1.5,
        )
        response.raise_for_status()
        return response.json()
    except Exception:
        return {}