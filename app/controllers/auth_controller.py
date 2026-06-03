from __future__ import annotations

from fastapi import APIRouter, Depends, Request
from fastapi.responses import JSONResponse
from sqlalchemy.orm import Session

from app.configs.env import get_settings
from app.models.user_model import User
from app.schemas.request.auth_request import LoginRequest, RegisterRequest
from app.services.auth_service import AuthService
from app.utils.dependencies import get_current_user, get_db, get_refresh_token
from app.utils.response import response_success


auth_router = APIRouter()


def _set_refresh_cookie(
    response: JSONResponse, refresh_token: str, max_age: int
) -> JSONResponse:
    settings = get_settings()
    response.set_cookie(
        key="refresh_token",
        value=refresh_token,
        max_age=max_age,
        httponly=True,
        secure=settings.environment == "PRODUCTION",
        samesite="lax",
    )
    return response


@auth_router.post("/register")
def register(data: RegisterRequest, request: Request, db: Session = Depends(get_db)):
    token_response, refresh_token, refresh_max_age = AuthService(db).register(
        data, request
    )
    response = response_success(token_response)
    return _set_refresh_cookie(response, refresh_token, refresh_max_age)


@auth_router.post("/login")
def login(data: LoginRequest, request: Request, db: Session = Depends(get_db)):
    token_response, refresh_token, refresh_max_age = AuthService(db).login(data, request)
    response = response_success(token_response)
    return _set_refresh_cookie(response, refresh_token, refresh_max_age)


@auth_router.post("/refresh")
def refresh_access_token(
    request: Request,
    refresh_token: str = Depends(get_refresh_token),
    db: Session = Depends(get_db),
):
    token_response, new_refresh_token, refresh_max_age = AuthService(db).refresh(
        refresh_token, request
    )
    response = response_success(token_response)
    return _set_refresh_cookie(response, new_refresh_token, refresh_max_age)


@auth_router.post("/logout")
def logout(refresh_token: str = Depends(get_refresh_token), db: Session = Depends(get_db)):
    AuthService(db).logout(refresh_token)
    response = response_success(True)
    response.delete_cookie("refresh_token")
    return response


@auth_router.get("/me")
def me(current_user: User = Depends(get_current_user)):
    return response_success(
        {
            "id": current_user.id,
            "email": current_user.email,
            "name": current_user.name,
            "avatar": current_user.avatar,
            "phone": current_user.phone,
            "status": current_user.status,
            "role": current_user.role.name if current_user.role else None,
        }
    )
