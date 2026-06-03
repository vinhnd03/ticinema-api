from fastapi import Depends, Request
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from sqlalchemy.orm import Session
from typing import Set, Union, List
from enum import Enum

from app.configs.database import SessionLocal
from app.configs.enums import UserStatus
from app.configs.env import get_settings
from app.exceptions.app_exception import (
    AuthException,
    AuthTokenMissingException,
    RefreshTokenMissingException,
)
from app.models.user_model import User
from app.utils.security import InvalidTokenError, decode_jwt


bearer_scheme = HTTPBearer(auto_error=False)


def get_db() -> Session:
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


def get_authenticated_user(request: Request) -> User:
    return request.state.user


def get_refresh_token(request: Request) -> str | None:
    refresh_token = request.cookies.get("refresh_token", None)

    if not refresh_token:
        raise RefreshTokenMissingException()
    return refresh_token


def get_current_user(
    credentials: HTTPAuthorizationCredentials | None = Depends(bearer_scheme),
    db: Session = Depends(get_db),
) -> User:
    if credentials is None or credentials.scheme.lower() != "bearer":
        raise AuthTokenMissingException()

    settings = get_settings()
    try:
        payload = decode_jwt(
            credentials.credentials,
            settings.access_token_secret,
            expected_type="access",
        )
        user_id = int(payload.get("sub"))
    except (InvalidTokenError, TypeError, ValueError):
        raise AuthException()

    user = db.get(User, user_id)
    if user is None or user.status != UserStatus.ACTIVE:
        raise AuthException()

    if payload.get("token_version") != user.token_version:
        raise AuthException()

    return user


def _normalize_permission(permission: Union[str, Enum]) -> str:
    """
    Convert permission from enum or string to code string.

    :param permission: Permission enum or string code
    :return: Permission code string
    """
    if isinstance(permission, Enum):
        return permission.code if hasattr(permission, "code") else permission.name
    return permission


def get_user_permissions(user: User) -> Set[str]:
    """
    Get all permission codes of user from their roles.

    :param user: User object that has been eager loaded with role and permissions
    :return: Set of permission codes
    """
    if not user or not user.role:
        return set()

    # User can have multiple roles (many-to-many relationship)
    roles = user.role if isinstance(user.role, list) else [user.role]

    # Collect all permission codes from all roles using set comprehension
    return {
        role_permission.permission.code
        for role in roles
        if role and getattr(role, "role_permissions", None)
        for role_permission in role.role_permissions
        if role_permission and role_permission.permission
    }


def require_permissions(required_permissions: List[Union[str, Enum]]):
    """
    Dependency factory to check if user has required permissions.

    :param required_permissions: List of permission codes (enum or string) required
    :return: Dependency function
    """

    def _require_permissions(user: User = Depends(get_current_user)):
        user_permissions = get_user_permissions(user)

        # Convert permissions to code strings
        required_codes = [_normalize_permission(perm) for perm in required_permissions]

        # Check if user has at least one of the required permissions
        if not any(perm in user_permissions for perm in required_codes):
            raise AuthException()

        return user

    return _require_permissions


def require_all_permissions(required_permissions: List[Union[str, Enum]]):
    """
    Dependency factory to check if user has all required permissions.

    :param required_permissions: List of permission codes (enum or string) required
    :return: Dependency function
    """

    def _require_all_permissions(user: User = Depends(get_current_user)):
        user_permissions = get_user_permissions(user)

        # Convert permissions to code strings
        required_codes = [_normalize_permission(perm) for perm in required_permissions]

        # Check if user has all required permissions
        if not all(perm in user_permissions for perm in required_codes):
            raise AuthException()

        return user

    return _require_all_permissions


def require_roles(allowed_roles: list[str]):
    """
    Dependency factory to check if user has appropriate role.
    Kept for backward compatibility with old code.

    :param allowed_roles: List of allowed role names
    :return: Dependency function
    """

    def _require_roles(user: User = Depends(get_current_user)):
        roles = user.role if isinstance(user.role, list) else [user.role] if user.role else []
        user_role_names = [
            role.name for role in roles if role and hasattr(role, "name")
        ]

        if not any(role_name in allowed_roles for role_name in user_role_names):
            raise AuthException()

        return user

    return _require_roles


def require_admin_and_manager():
    """Dependency to require user to have admin or manager role"""
    return require_roles(["admin", "manager"])


def require_customer():
    """Dependency to require user to have customer role"""
    return require_roles(["customer"])
