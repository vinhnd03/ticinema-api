from fastapi import APIRouter, FastAPI

from app.configs.env import get_settings
from app.controllers.auth_controller import auth_router
from app.controllers.category_controller import category_router
from app.exceptions.app_exception import AppException
from app.exceptions.handler import app_exception_handler, system_exception_handler
from app.exceptions.system_exception import SystemException


def create_app() -> FastAPI:
    settings = get_settings()
    app = FastAPI(title=settings.app_name, version=settings.api_version)

    api_router = APIRouter()
    api_router.include_router(auth_router, prefix="/auth", tags=["auth"])
    api_router.include_router(category_router, prefix="/categories", tags=["categories"])

    app.include_router(api_router, prefix=settings.api_prefix)

    exception_handlers = [
        (AppException, app_exception_handler),
        (SystemException, system_exception_handler),
    ]

    for exc, handler in exception_handlers:
        app.add_exception_handler(exc, handler)

    return app


app = create_app()
