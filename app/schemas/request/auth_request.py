from __future__ import annotations

from pydantic import BaseModel, StringConstraints
from typing import Annotated


Email = Annotated[str, StringConstraints(strip_whitespace=True, min_length=3, max_length=150)]
Password = Annotated[str, StringConstraints(min_length=1, max_length=255)]
Name = Annotated[str, StringConstraints(strip_whitespace=True, min_length=1, max_length=150)]
Phone = Annotated[str, StringConstraints(strip_whitespace=True, max_length=20)]


class LoginRequest(BaseModel):
    email: Email
    password: Password


class RegisterRequest(BaseModel):
    email: Email
    password: Password
    name: Name
    phone: Phone | None = None
