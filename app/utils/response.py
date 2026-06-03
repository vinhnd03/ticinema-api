from datetime import datetime
from http import HTTPStatus
from typing import Any

from fastapi.encoders import jsonable_encoder
from fastapi.responses import JSONResponse

from app.exceptions.cfs_exception import CFSException


def serialize_data(data: Any) -> Any:
    """
    Serialize different types of data to JSON-compatible format.

    Args:
        data (Any): The data to be serialized.

    Returns:
        Any: Serialized data.
    """
    if hasattr(data, "model_dump"):
        return jsonable_encoder(data)
    if hasattr(data, "__table__"):
        return jsonable_encoder(data)
    if hasattr(data, "__dict__"):
        data_dict: dict[str, Any] = data.__dict__
        return serialize_data({k: v for k, v in data_dict.items() if not k.startswith("_")})
    elif isinstance(data, dict):
        return {key: serialize_data(value) for key, value in data.items()}
    elif isinstance(data, (list, tuple)):
        return [serialize_data(item) for item in data]
    elif isinstance(data, datetime):
        return data.strftime("%Y-%m-%d %H:%M:%S")
    elif isinstance(data, (str, int, float, bool, type(None))):
        return data
    else:
        return str(data)


def response_success(data: Any):
    return JSONResponse(
        content={"success": True, "data": serialize_data(data), "error": None},
        status_code=HTTPStatus.OK,
    )


def response_fail(exc: CFSException):
    return JSONResponse(
        content={
            "success": False,
            "data": None,
            "error": {"code": exc.error_code, "message": exc.message},
        },
        status_code=exc.http_code,
    )
