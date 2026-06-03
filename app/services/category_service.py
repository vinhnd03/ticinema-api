from __future__ import annotations

from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.exceptions.app_exception import ObjectAlreadyExistsException
from app.models.category_model import Category
from app.repositories.category_repository import CategoryRepository
from app.schemas.request.category_request import (
    CategoryCreateRequest,
    CategoryUpdateRequest,
)


class CategoryService:
    def __init__(self, db: Session) -> None:
        self.category_repository = CategoryRepository(db)

    def add(self, data: CategoryCreateRequest) -> Category:
        if self.category_repository.get_by_name(data.name) is not None:
            raise ObjectAlreadyExistsException("Category")

        try:
            return self.category_repository.create(data)
        except IntegrityError as exc:
            self.category_repository.db.rollback()
            raise ObjectAlreadyExistsException("Category") from exc

    def get_all(self, skip: int = 0, limit: int = 100) -> list[Category]:
        return self.category_repository.get_all(skip=skip, limit=limit)

    def get_one(self, category_id: int) -> Category | None:
        return self.category_repository.get_one(category_id)

    def update(
        self, category_id: int, data: CategoryUpdateRequest
    ) -> Category | None:
        return self.category_repository.update(category_id, data)
