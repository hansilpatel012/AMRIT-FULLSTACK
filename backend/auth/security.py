from datetime import datetime, timedelta, timezone
import logging
import os
import secrets
import jwt

from dotenv import load_dotenv
from pwdlib import PasswordHash

from database.connection import IS_SQLITE

load_dotenv()

logger = logging.getLogger(__name__)

password_hash = PasswordHash.recommended()

ALLOWED_JWT_ALGORITHMS = {"HS256", "HS384", "HS512"}
INSECURE_SECRET_PLACEHOLDERS = {
    "your-secure-jwt-secret-key-change-in-production",
    "amrit-healthcare-platform-secret-key-2026",
    "changeme",
    "secret",
}


def is_production_environment() -> bool:
    env_name = os.getenv("ENVIRONMENT", os.getenv("APP_ENV", "")).strip().lower()
    is_render = os.getenv("RENDER", "").strip().lower() == "true"
    return is_render or env_name in {"production", "prod"} or not IS_SQLITE


def resolve_secret_key(
    raw_secret: str | None = None,
    *,
    production: bool | None = None,
) -> str:
    """Resolve JWT signing key; enforce strong secret in production, ephemeral key in local dev if unset."""
    prod = is_production_environment() if production is None else production
    secret = (os.getenv("SECRET_KEY") if raw_secret is None else raw_secret) or ""
    secret = secret.strip()

    if prod:
        if not secret or secret in INSECURE_SECRET_PLACEHOLDERS or len(secret) < 32:
            raise RuntimeError(
                "SECRET_KEY must be set to a non-placeholder secret of at least 32 characters in production."
            )
        return secret

    if not secret or secret in INSECURE_SECRET_PLACEHOLDERS:
        logger.warning(
            "SECRET_KEY is not configured for local development; generating an ephemeral per-process key."
        )
        return secrets.token_urlsafe(32)

    return secret


def resolve_jwt_algorithm(raw_algorithm: str | None = None) -> str:
    alg = ((os.getenv("ALGORITHM") if raw_algorithm is None else raw_algorithm) or "HS256").strip().upper()
    if alg not in ALLOWED_JWT_ALGORITHMS:
        raise RuntimeError(f"Unsupported JWT algorithm '{alg}'. Allowed: {sorted(ALLOWED_JWT_ALGORITHMS)}")
    return alg


SECRET_KEY = resolve_secret_key()
ALGORITHM = resolve_jwt_algorithm()
raw_expire = os.getenv("ACCESS_TOKEN_EXPIRE_MINUTES")
ACCESS_TOKEN_EXPIRE_MINUTES = int(raw_expire) if raw_expire and raw_expire.isdigit() else 1440


def hash_password(password: str):
    return password_hash.hash(password)


def verify_password(password: str, hashed: str):
    return password_hash.verify(password, hashed)


def create_access_token(user_id: int):
    expire = datetime.now(timezone.utc) + timedelta(
        minutes=ACCESS_TOKEN_EXPIRE_MINUTES
    )

    payload = {
        "sub": str(user_id),
        "exp": expire,
    }

    token = jwt.encode(
        payload,
        SECRET_KEY,
        algorithm=ALGORITHM,
    )

    return token