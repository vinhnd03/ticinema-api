from __future__ import annotations

from datetime import date

from sqlalchemy import Enum as SAEnum, String, Text
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.models.base import Base, TimestampMixin
from app.configs.enums import AgeRating, MovieStatus


class Movie(Base, TimestampMixin):
    __tablename__ = "movies"

    id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)
    name: Mapped[str] = mapped_column(String(200), nullable=False, index=True)
    poster: Mapped[str | None] = mapped_column(String(500))
    release_date: Mapped[date | None]
    description: Mapped[str | None] = mapped_column(Text)
    duration: Mapped[int] = mapped_column(nullable=False)
    trailer: Mapped[str | None] = mapped_column(String(500))
    language: Mapped[str | None] = mapped_column(String(80))
    subtitle: Mapped[str | None] = mapped_column(String(80))
    movie_status: Mapped[MovieStatus] = mapped_column(
        SAEnum(MovieStatus, name="movie_status"),
        nullable=False,
        default=MovieStatus.INCOMING,
    )
    director: Mapped[str | None] = mapped_column(String(150))
    actors: Mapped[str | None] = mapped_column(Text)
    age_rating: Mapped[AgeRating] = mapped_column(
        SAEnum(AgeRating, name="age_rating"),
        nullable=False,
    )

    movie_categories: Mapped[list["MovieCategory"]] = relationship(back_populates="movie")
    showtimes: Mapped[list["Showtime"]] = relationship(back_populates="movie")
