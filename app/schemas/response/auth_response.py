from __future__ import annotations

from pydantic import BaseModel, ConfigDict

from app.configs.enums import UserStatus


class AuthUserResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    email: str
    name: str
    avatar: str | None = None
    phone: str | None = None
    status: UserStatus
    role: str | None = None


class TokenResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"
    expires_in: int
    user: AuthUserResponse
