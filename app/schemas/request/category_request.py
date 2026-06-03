from __future__ import annotations

from typing import Annotated

from pydantic import BaseModel, StringConstraints


CategoryName = Annotated[
    str,
    StringConstraints(strip_whitespace=True, min_length=1, max_length=100),
]

CategoryDescription = Annotated[
    str,
    StringConstraints(strip_whitespace=True, max_length=300),
]


class CategoryCreateRequest(BaseModel):
    name: CategoryName
    description: CategoryDescription


class CategoryUpdateRequest(BaseModel):
    name: CategoryName | None = None
    description: CategoryDescription | None = None
