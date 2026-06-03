from app.configs.logging_conf import logger
from app.exceptions.app_exception import AppException
from app.exceptions.system_exception import SystemException
from app.utils.response import response_fail


async def app_exception_handler(_, exc: AppException):
    logger.exception("")

    return response_fail(exc)


async def system_exception_handler(_, exc: SystemException):
    logger.exception("")

    return response_fail(exc)
