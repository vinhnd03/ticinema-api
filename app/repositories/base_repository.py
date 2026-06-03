from __future__ import annotations

from typing import Any, Generic, TypeVar

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models.base import Base


ModelType = TypeVar("ModelType", bound=Base)


class BaseRepository(Generic[ModelType]):
    model: type[ModelType]

    def __init__(self, db: Session) -> None:
        self.db = db

    def get_all(self, skip: int = 0, limit: int = 100) -> list[ModelType]:
        stmt = select(self.model).offset(skip).limit(limit)
        return list(self.db.scalars(stmt).all())

    def get_one(self, entity_id: int) -> ModelType | None:
        return self.db.get(self.model, entity_id)

    def create(self, data: dict[str, Any] | Any) -> ModelType:
        obj = self.model(**self._to_dict(data))
        self.db.add(obj)
        self.db.commit()
        self.db.refresh(obj)
        return obj

    def update(self, entity_id: int, data: dict[str, Any] | Any) -> ModelType | None:
        obj = self.get_one(entity_id)
        if obj is None:
            return None

        for field, value in self._to_dict(data, exclude_unset=True).items():
            setattr(obj, field, value)

        self.db.commit()
        self.db.refresh(obj)
        return obj

    @staticmethod
    def _to_dict(
        data: dict[str, Any] | Any, exclude_unset: bool = False
    ) -> dict[str, Any]:
        if isinstance(data, dict):
            return data

        if hasattr(data, "model_dump"):
            return data.model_dump(exclude_unset=exclude_unset)

        if hasattr(data, "dict"):
            return data.dict(exclude_unset=exclude_unset)

        raise TypeError("Repository data must be a dict or a Pydantic schema.")
