from __future__ import annotations

from sqlalchemy import ForeignKey, UniqueConstraint
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.models.base import Base, TimestampMixin


class MovieCategory(Base, TimestampMixin):
    __tablename__ = "movie_categories"
    __table_args__ = (
        UniqueConstraint("movie_id", "category_id", name="uq_movie_categories_movie_category"),
    )

    id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)
    movie_id: Mapped[int] = mapped_column(ForeignKey("movies.id"), nullable=False)
    category_id: Mapped[int] = mapped_column(ForeignKey("categories.id"), nullable=False)

    movie: Mapped["Movie"] = relationship(back_populates="movie_categories")
    category: Mapped["Category"] = relationship(back_populates="movie_categories")
