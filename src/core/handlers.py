from fastapi import Request
from fastapi.responses import JSONResponse

from src.core.errors import AppException


async def app_exception_handler(request: Request, exception: AppException):
    return JSONResponse(
        status_code=exception.status_code,
        content={"error": exception.__class__.__name__, "detail": exception.detail},
    )
