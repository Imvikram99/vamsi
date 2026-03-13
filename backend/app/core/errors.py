from __future__ import annotations

from typing import Literal

from pydantic import BaseModel


ErrorCode = Literal[
    "INVALID_INPUT",
    "INPUT_TOO_LARGE",
    "PROVIDER_MISCONFIGURED",
    "LLM_TIMEOUT",
    "LLM_RATE_LIMITED",
    "LLM_UPSTREAM_ERROR",
    "LLM_OUTPUT_INVALID",
    "DB_UNAVAILABLE",
]


class ApiError(BaseModel):
    code: ErrorCode
    message: str
    request_id: str
    retryable: bool


class ErrorEnvelope(BaseModel):
    error: ApiError

