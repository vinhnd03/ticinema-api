from __future__ import annotations

import re
from datetime import datetime, timedelta, timezone

from fastapi import Request
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.configs.enums import UserStatus
from app.configs.env import get_settings
from app.exceptions.app_exception import (
    AuthException,
    EmailInvalidException,
    LoginException,
    ObjectNotFoundException,
    PasswordInvalidException,
    UserAlreadyExistsException,
)
from app.models.refresh_token_model import RefreshToken
from app.models.user_model import User
from app.repositories.refresh_token_repository import RefreshTokenRepository
from app.repositories.role_repository import RoleRepository
from app.repositories.user_repository import UserRepository
from app.schemas.request.auth_request import LoginRequest, RegisterRequest
from app.schemas.response.auth_response import AuthUserResponse, TokenResponse
from app.utils.security import (
    create_jwt,
    generate_refresh_token,
    hash_password,
    hash_refresh_token,
    is_hashed_password,
    utc_now,
    verify_password,
)


EMAIL_PATTERN = re.compile(r"^[^@\s]+@[^@\s]+\.[^@\s]+$")
PASSWORD_PATTERN = re.compile(
    r"^(?=.*[a-z])(?=.*[A-Z])(?=.*\d)(?=.*[^A-Za-z\d]).{8,}$"
)
DEFAULT_REGISTER_ROLE_CODE = "CUSTOMER"


class AuthService:
    def __init__(self, db: Session) -> None:
        self.db = db
        self.settings = get_settings()
        self.user_repository = UserRepository(db)
        self.role_repository = RoleRepository(db)
        self.refresh_token_repository = RefreshTokenRepository(db)

    def register(
        self, data: RegisterRequest, request: Request
    ) -> tuple[TokenResponse, str, int]:
        self._validate_register_data(data)

        if self.user_repository.get_by_email(data.email) is not None:
            raise UserAlreadyExistsException()

        role = self.role_repository.get_by_code(DEFAULT_REGISTER_ROLE_CODE)
        if role is None:
            raise ObjectNotFoundException(f"Role {DEFAULT_REGISTER_ROLE_CODE}")

        try:
            user = self.user_repository.create(
                {
                    "email": data.email,
                    "password": hash_password(data.password),
                    "name": data.name,
                    "phone": data.phone,
                    "status": UserStatus.ACTIVE,
                    "role_id": role.id,
                    "token_version": 0,
                }
            )
        except IntegrityError as exc:
            self.db.rollback()
            raise UserAlreadyExistsException() from exc

        return self._issue_tokens(user, request)

    def login(self, data: LoginRequest, request: Request) -> tuple[TokenResponse, str, int]:
        user = self.user_repository.get_by_email(data.email)
        if not user or not verify_password(data.password, user.password):
            raise LoginException()

        if user.status != UserStatus.ACTIVE:
            raise AuthException()

        if not is_hashed_password(user.password):
            user.password = hash_password(data.password)
            self.db.commit()
            self.db.refresh(user)

        return self._issue_tokens(user, request)

    def refresh(self, refresh_token: str, request: Request) -> tuple[TokenResponse, str, int]:
        token = self._get_valid_refresh_token(refresh_token)
        user = token.user

        if user.status != UserStatus.ACTIVE:
            raise AuthException()

        self.refresh_token_repository.revoke(token, utc_now())
        return self._issue_tokens(user, request)

    def logout(self, refresh_token: str) -> None:
        token_hash = hash_refresh_token(refresh_token, self.settings.refresh_token_secret)
        token = self.refresh_token_repository.get_by_token_hash(token_hash)
        if token and token.revoked_at is None:
            self.refresh_token_repository.revoke(token, utc_now())

    def _issue_tokens(self, user: User, request: Request) -> tuple[TokenResponse, str, int]:
        access_expires_in = int(self.settings.access_token_expired_time)
        refresh_expires_in = int(self.settings.refresh_token_expired_time)

        access_token = create_jwt(
            payload={
                "sub": str(user.id),
                "email": user.email,
                "role": user.role.code if user.role else None,
                "token_version": user.token_version,
                "type": "access",
            },
            secret=self.settings.access_token_secret,
            expires_delta=timedelta(seconds=access_expires_in),
        )

        refresh_token = generate_refresh_token()
        self.refresh_token_repository.create(
            {
                "token_hash": hash_refresh_token(
                    refresh_token, self.settings.refresh_token_secret
                ),
                "expires_at": utc_now() + timedelta(seconds=refresh_expires_in),
                "user_agent": request.headers.get("user-agent", "")[:255],
                "ip_address": request.client.host if request.client else None,
                "user_id": user.id,
            }
        )

        response = TokenResponse(
            access_token=access_token,
            expires_in=access_expires_in,
            user=AuthUserResponse(
                id=user.id,
                email=user.email,
                name=user.name,
                avatar=user.avatar,
                phone=user.phone,
                status=user.status,
                role=user.role.code if user.role else None,
            ),
        )
        return response, refresh_token, refresh_expires_in

    def _get_valid_refresh_token(self, refresh_token: str) -> RefreshToken:
        token_hash = hash_refresh_token(refresh_token, self.settings.refresh_token_secret)
        token = self.refresh_token_repository.get_by_token_hash(token_hash)

        if token is None or token.revoked_at is not None:
            raise AuthException()

        expires_at = self._as_aware_datetime(token.expires_at)
        if expires_at <= utc_now():
            raise AuthException()

        return token

    @staticmethod
    def _validate_register_data(data: RegisterRequest) -> None:
        if not EMAIL_PATTERN.match(data.email):
            raise EmailInvalidException()

        if not PASSWORD_PATTERN.match(data.password):
            raise PasswordInvalidException()

    @staticmethod
    def _as_aware_datetime(value: datetime) -> datetime:
        if value.tzinfo is None:
            return value.replace(tzinfo=timezone.utc)
        return value
