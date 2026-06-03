from __future__ import annotations

import base64
import hashlib
import hmac
import json
import secrets
from datetime import datetime, timedelta, timezone
from typing import Any


JWT_ALGORITHM = "HS256"
PASSWORD_SCHEME = "pbkdf2_sha256"
PASSWORD_ITERATIONS = 260_000


class InvalidTokenError(Exception):
    pass


def _base64url_encode(data: bytes) -> str:
    return base64.urlsafe_b64encode(data).rstrip(b"=").decode("ascii")


def _base64url_decode(data: str) -> bytes:
    padding = "=" * (-len(data) % 4)
    return base64.urlsafe_b64decode(data + padding)


def utc_now() -> datetime:
    return datetime.now(timezone.utc)


def create_jwt(
    payload: dict[str, Any],
    secret: str,
    expires_delta: timedelta,
) -> str:
    header = {"alg": JWT_ALGORITHM, "typ": "JWT"}
    now = utc_now()
    claims = {
        **payload,
        "iat": int(now.timestamp()),
        "exp": int((now + expires_delta).timestamp()),
    }

    encoded_header = _base64url_encode(
        json.dumps(header, separators=(",", ":")).encode("utf-8")
    )
    encoded_payload = _base64url_encode(
        json.dumps(claims, separators=(",", ":"), default=str).encode("utf-8")
    )
    signing_input = f"{encoded_header}.{encoded_payload}".encode("ascii")
    signature = hmac.new(secret.encode("utf-8"), signing_input, hashlib.sha256).digest()

    return f"{encoded_header}.{encoded_payload}.{_base64url_encode(signature)}"


def decode_jwt(token: str, secret: str, expected_type: str | None = None) -> dict[str, Any]:
    try:
        encoded_header, encoded_payload, encoded_signature = token.split(".")
        header = json.loads(_base64url_decode(encoded_header))
        payload = json.loads(_base64url_decode(encoded_payload))
    except (ValueError, json.JSONDecodeError, UnicodeDecodeError) as exc:
        raise InvalidTokenError("Invalid token format") from exc

    if header.get("alg") != JWT_ALGORITHM:
        raise InvalidTokenError("Invalid token algorithm")

    signing_input = f"{encoded_header}.{encoded_payload}".encode("ascii")
    expected_signature = hmac.new(
        secret.encode("utf-8"), signing_input, hashlib.sha256
    ).digest()
    actual_signature = _base64url_decode(encoded_signature)

    if not hmac.compare_digest(actual_signature, expected_signature):
        raise InvalidTokenError("Invalid token signature")

    exp = payload.get("exp")
    if not isinstance(exp, int) or exp < int(utc_now().timestamp()):
        raise InvalidTokenError("Token expired")

    if expected_type is not None and payload.get("type") != expected_type:
        raise InvalidTokenError("Invalid token type")

    return payload


def generate_refresh_token() -> str:
    return secrets.token_urlsafe(64)


def hash_refresh_token(token: str, secret: str) -> str:
    return hmac.new(secret.encode("utf-8"), token.encode("utf-8"), hashlib.sha256).hexdigest()


def hash_password(password: str) -> str:
    salt = secrets.token_hex(16)
    password_hash = hashlib.pbkdf2_hmac(
        "sha256", password.encode("utf-8"), salt.encode("utf-8"), PASSWORD_ITERATIONS
    )
    return f"{PASSWORD_SCHEME}${PASSWORD_ITERATIONS}${salt}${password_hash.hex()}"


def verify_password(password: str, stored_password: str | None) -> bool:
    if not stored_password:
        return False

    if not stored_password.startswith(f"{PASSWORD_SCHEME}$"):
        return hmac.compare_digest(password, stored_password)

    try:
        _, iterations, salt, expected_hash = stored_password.split("$", 3)
        password_hash = hashlib.pbkdf2_hmac(
            "sha256", password.encode("utf-8"), salt.encode("utf-8"), int(iterations)
        )
    except ValueError:
        return False

    return hmac.compare_digest(password_hash.hex(), expected_hash)


def is_hashed_password(stored_password: str | None) -> bool:
    return bool(stored_password and stored_password.startswith(f"{PASSWORD_SCHEME}$"))
