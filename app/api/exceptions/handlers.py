import logging
from datetime import datetime

from api.schemas.common import ErrorResponse
from fastapi import Request, HTTPException
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from starlette.exceptions import HTTPException as StarletteHTTPException

logger = logging.getLogger(__name__)


async def http_exception_handler(request: Request, exc: HTTPException) -> JSONResponse:
    error_response = ErrorResponse(
        detail=str(exc.detail),
        error_code=f"HTTP_{exc.status_code}",
        timestamp=datetime.utcnow().isoformat()
    )

    logger.warning(f"HTTP Exception: {exc.status_code} - {exc.detail} - Path: {request.url.path}")

    return JSONResponse(
        status_code=exc.status_code,
        content=error_response.model_dump()
    )


async def validation_exception_handler(request: Request, exc: RequestValidationError) -> JSONResponse:
    error_details = []
    for error in exc.errors():
        error_details.append({
            "field": " -> ".join(str(loc) for loc in error["loc"]),
            "message": error["msg"],
            "type": error["type"]
        })

    error_response = ErrorResponse(
        detail="Validation error",
        error_code="VALIDATION_ERROR",
        timestamp=datetime.utcnow().isoformat()
    )

    logger.warning(f"Validation Error: {error_details} - Path: {request.url.path}")

    return JSONResponse(
        status_code=422,
        content={
            **error_response.model_dump(),
            "validation_errors": error_details
        }
    )


async def general_exception_handler(request: Request, exc: Exception) -> JSONResponse:
    error_response = ErrorResponse(
        detail="Internal server error",
        error_code="INTERNAL_ERROR",
        timestamp=datetime.utcnow().isoformat()
    )

    logger.error(f"Unhandled Exception: {str(exc)} - Path: {request.url.path}", exc_info=True)

    return JSONResponse(
        status_code=500,
        content=error_response.model_dump()
    )


def register_exception_handlers(app):
    app.add_exception_handler(HTTPException, http_exception_handler)
    app.add_exception_handler(StarletteHTTPException, http_exception_handler)
    app.add_exception_handler(RequestValidationError, validation_exception_handler)
    app.add_exception_handler(Exception, general_exception_handler)
