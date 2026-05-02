"""HTTP 예외·검증 오류를 OpenAI error 객체 형식으로 직렬화."""

from __future__ import annotations

from fastapi import FastAPI, Request, status
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from starlette.exceptions import HTTPException as StarletteHTTPException


def _http_to_openai_error(
    status_code: int,
    message: str,
    *,
    param: str | None = None,
) -> dict:
    if status_code == status.HTTP_400_BAD_REQUEST:
        err_type, code = "invalid_request_error", None
    elif status_code == status.HTTP_401_UNAUTHORIZED:
        err_type, code = "invalid_request_error", "invalid_api_key"
    elif status_code == status.HTTP_404_NOT_FOUND:
        err_type, code = "invalid_request_error", None
    elif status_code == status.HTTP_503_SERVICE_UNAVAILABLE:
        err_type, code = "server_error", "model_unavailable"
    elif status_code >= 500:
        err_type, code = "server_error", "internal_error"
    else:
        err_type, code = "api_error", None
    return {
        "error": {
            "message": message,
            "type": err_type,
            "param": param,
            "code": code,
        }
    }


def register_openai_exception_handlers(app: FastAPI) -> None:
    @app.exception_handler(RequestValidationError)
    async def validation_openai_handler(
        request: Request,
        exc: RequestValidationError,
    ) -> JSONResponse:
        errs = exc.errors()
        first = errs[0] if errs else {}
        loc = first.get("loc") or ()
        param = ".".join(str(x) for x in loc[1:]) if len(loc) > 1 else (
            ".".join(str(x) for x in loc) if loc else None
        )
        msg = first.get("msg", "Invalid request")
        body = _http_to_openai_error(
            status.HTTP_400_BAD_REQUEST,
            msg,
            param=param or None,
        )
        return JSONResponse(
            status_code=status.HTTP_400_BAD_REQUEST,
            content=body,
        )

    @app.exception_handler(StarletteHTTPException)
    async def http_openai_handler(
        request: Request,
        exc: StarletteHTTPException,
    ) -> JSONResponse:
        detail = exc.detail
        if isinstance(detail, list):
            message = "; ".join(str(x) for x in detail)
        else:
            message = str(detail)
        body = _http_to_openai_error(exc.status_code, message)
        return JSONResponse(status_code=exc.status_code, content=body)
