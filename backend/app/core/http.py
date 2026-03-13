from __future__ import annotations

from fastapi.responses import JSONResponse

from app.core.errors import ErrorEnvelope


def error_response(
    *,
    status_code: int,
    code: str,
    message: str,
    request_id: str,
    retryable: bool,
):
    env = ErrorEnvelope(
        error={
            "code": code,
            "message": message,
            "request_id": request_id,
            "retryable": retryable,
        }
    )
    return JSONResponse(status_code=status_code, content=env.model_dump())

