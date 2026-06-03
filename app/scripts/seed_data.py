from __future__ import annotations

import sys
from dataclasses import dataclass
from pathlib import Path

from sqlalchemy import select
from sqlalchemy.orm import Session

PROJECT_ROOT = Path(__file__).resolve().parents[2]
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from app.configs.database import SessionLocal
from app.configs.enums import UserStatus
from app.models.cinema_model import Cinema
from app.models.role_model import Role
from app.models.room_model import Room
from app.models.user_model import User
from app.utils.security import hash_password, is_hashed_password


DEFAULT_PASSWORD = "Password@123"


@dataclass(frozen=True)
class RoleSeed:
    name: str
    code: str


@dataclass(frozen=True)
class UserSeed:
    email: str
    name: str
    role_name: str
    phone: str
    gender: bool | None = None
    address: str | None = None


@dataclass(frozen=True)
class RoomSeed:
    name: str


ROLE_SEEDS = (
    RoleSeed(name="admin", code="ADMIN"),
    RoleSeed(name="staff", code="STAFF"),
    RoleSeed(name="customer", code="CUSTOMER"),
)

USER_SEEDS = (
    UserSeed(
        email="admin@example.com",
        name="System Admin",
        role_name="admin",
        phone="0900000001",
        gender=True,
        address="Admin address",
    ),
    UserSeed(
        email="staff@example.com",
        name="Cinema Staff",
        role_name="staff",
        phone="0900000002",
        gender=False,
        address="Staff address",
    ),
    UserSeed(
        email="customer@example.com",
        name="Demo Customer",
        role_name="customer",
        phone="0900000003",
        gender=True,
        address="Customer address",
    ),
)

ROOM_SEEDS = (
    RoomSeed(name="Room 01"),
    RoomSeed(name="Room 02"),
    RoomSeed(name="VIP Room"),
)


def seed_roles(db: Session) -> dict[str, Role]:
    roles_by_name: dict[str, Role] = {}

    for seed in ROLE_SEEDS:
        role = db.scalars(select(Role).where(Role.name == seed.name)).first()
        if role is None:
            role = Role(name=seed.name, code=seed.code)
            db.add(role)
            print(f"Created role: {seed.name}")
        else:
            if role.code != seed.code:
                role.code = seed.code
                print(f"Updated role code: {seed.name}")
            else:
                print(f"Skipped role: {seed.name}")

        roles_by_name[seed.name] = role

    db.flush()
    return roles_by_name


def seed_users(db: Session, roles_by_name: dict[str, Role]) -> None:
    for seed in USER_SEEDS:
        role = roles_by_name[seed.role_name]
        user = db.scalars(select(User).where(User.email == seed.email)).first()

        if user is None:
            db.add(
                User(
                    email=seed.email,
                    password=hash_password(DEFAULT_PASSWORD),
                    name=seed.name,
                    phone=seed.phone,
                    gender=seed.gender,
                    address=seed.address,
                    status=UserStatus.ACTIVE,
                    role_id=role.id,
                    token_version=0,
                )
            )
            print(f"Created user: {seed.email}")
            continue

        user.name = seed.name
        user.phone = seed.phone
        user.gender = seed.gender
        user.address = seed.address
        user.status = UserStatus.ACTIVE
        user.role_id = role.id
        user.token_version = user.token_version or 0

        if not is_hashed_password(user.password):
            user.password = hash_password(DEFAULT_PASSWORD)

        print(f"Updated user: {seed.email}")


def get_or_create_default_cinema(db: Session) -> Cinema:
    cinema = db.scalars(select(Cinema).order_by(Cinema.id)).first()
    if cinema is not None:
        print(f"Using cinema: {cinema.name}")
        return cinema

    cinema = Cinema(
        name="Default Cinema",
        address="123 Seed Street",
        phone="0900000000",
    )
    db.add(cinema)
    db.flush()
    print("Created cinema: Default Cinema")
    return cinema


def seed_rooms(db: Session, cinema: Cinema) -> None:
    for seed in ROOM_SEEDS:
        room = db.scalars(
            select(Room).where(
                Room.cinema_id == cinema.id,
                Room.name == seed.name,
            )
        ).first()

        if room is None:
            db.add(Room(name=seed.name, cinema_id=cinema.id))
            print(f"Created room: {seed.name}")
        else:
            print(f"Skipped room: {seed.name}")


def run() -> None:
    db = SessionLocal()
    try:
        roles_by_name = seed_roles(db)
        seed_users(db, roles_by_name)
        cinema = get_or_create_default_cinema(db)
        seed_rooms(db, cinema)
        db.commit()
        print("Seed data completed.")
    except Exception:
        db.rollback()
        raise
    finally:
        db.close()


if __name__ == "__main__":
    run()
