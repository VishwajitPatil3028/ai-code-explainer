import logging

from fastapi import HTTPException, Request
from fastapi.responses import JSONResponse
from pydantic import ValidationError
from starlette.exceptions import HTTPException as StarletteHTTPException
from fastapi.exceptions import RequestValidationError

logger = logging.getLogger(__name__)


def create_error_response(
    status_code: int,
    error_code: str,
    message: str,
) -> JSONResponse:
    return JSONResponse(
        status_code=status_code,
        content={
            "error": {
                "code": error_code,
                "message": message,
            }
        },
    )


async def validation_exception_handler(
    request: Request,
    exc: RequestValidationError,
) -> JSONResponse:
    errors = exc.errors()

    # Detect unsupported language
    language_error = any(
        error.get("loc", ())[-1:] == ("language",)
        for error in errors
    )

    if language_error:
        return create_error_response(
            status_code=422,
            error_code="INVALID_LANGUAGE",
            message="Unsupported language. Use Python or JavaScript.",
        )

    # Detect code exceeding the configured character limit
    code_too_large = any(
        error.get("type") == "string_too_long"
        and error.get("loc", ())[-1:] == ("code",)
        for error in errors
    )

    if code_too_large:
        return create_error_response(
            status_code=413,
            error_code="CODE_TOO_LARGE",
            message="Code exceeds the maximum allowed length of 10,000 characters.",
        )

    logger.warning(
        "Request validation failed for %s: %s",
        request.url.path,
        errors,
    )

    return create_error_response(
        status_code=422,
        error_code="VALIDATION_ERROR",
        message="The request contains invalid data.",
    )


async def http_exception_handler(
    request: Request,
    exc: StarletteHTTPException,
) -> JSONResponse:
    error_code = "HTTP_ERROR"

    if exc.status_code == 404:
        error_code = "NOT_FOUND"
        message = "The requested endpoint was not found."

    elif exc.status_code == 501:
        error_code = "NOT_IMPLEMENTED"
        message = str(exc.detail)

    elif exc.status_code == 503:
        error_code = "LLM_ERROR"
        message = str(exc.detail)

    else:
        message = str(exc.detail)

    return create_error_response(
        status_code=exc.status_code,
        error_code=error_code,
        message=message,
    )


async def unexpected_exception_handler(
    request: Request,
    exc: Exception,
) -> JSONResponse:
    logger.exception(
        "Unexpected error occurred while processing %s",
        request.url.path,
    )

    return create_error_response(
        status_code=500,
        error_code="INTERNAL_ERROR",
        message="An unexpected internal server error occurred.",
    )