from typing import TypeVar

from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

from app.configs.env import get_settings
from app.models.base import Base

settings = get_settings()

engine = create_engine(settings.database_url, echo=True)
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

ModelType = TypeVar("ModelType", bound=Base)
