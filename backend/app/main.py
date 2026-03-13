from __future__ import annotations

from uuid import uuid4

from dotenv import load_dotenv
from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse
from fastapi.middleware.cors import CORSMiddleware
from pydantic import ValidationError

from app.api.routes_analyze import router as analyze_router
from app.api.routes_config import router as config_router
from app.api.routes_health import router as health_router
from app.api.routes_history import router as history_router
from app.core.config import load_settings
from app.core.errors import ErrorEnvelope
from app.core.http import error_response
from app.core.rate_limit import SlidingWindowRateLimiter
from app.core.cache import TtlCache
from app.store.memory import InMemoryStore


load_dotenv()

app = FastAPI(title="AI Summary + Sentiment API", version="0.1.0")

settings = load_settings()

app.state.store = InMemoryStore(max_records=settings.store_max_records)
if settings.store_seed_path:
    app.state.store.seed_from_path(settings.store_seed_path)
app.state.rate_limiter = SlidingWindowRateLimiter(rpm=settings.rate_limit_rpm)
app.state.cache = TtlCache(ttl_s=settings.cache_ttl_s, max_items=settings.cache_max_items)

frontend_origin = settings.frontend_origin
app.add_middleware(
    CORSMiddleware,
    allow_origins=[frontend_origin],
    allow_credentials=False,
    allow_methods=["GET", "POST", "OPTIONS"],
    allow_headers=["*"],
)


@app.middleware("http")
async def request_id_middleware(request: Request, call_next):
    rid = request.headers.get("x-request-id") or str(uuid4())
    request.state.request_id = rid

    # Phase 4: rate limit analyze endpoint (per-IP)
    if request.url.path == "/api/analyze" and request.method.upper() == "POST":
        client_ip = (request.client.host if request.client else None) or "unknown"
        decision = request.app.state.rate_limiter.allow(client_ip)
        if not decision.allowed:
            resp = error_response(
                status_code=429,
                code="LLM_RATE_LIMITED",
                message="Rate limit exceeded. Please retry later.",
                request_id=rid,
                retryable=True,
            )
            if decision.retry_after_s:
                resp.headers["retry-after"] = str(decision.retry_after_s)
            resp.headers["x-request-id"] = rid
            return resp

    resp = await call_next(request)
    resp.headers["x-request-id"] = rid
    return resp


@app.exception_handler(ValidationError)
def pydantic_validation_error(request: Request, exc: ValidationError):
    env = ErrorEnvelope(
        error={
            "code": "INVALID_INPUT",
            "message": "Invalid request/response payload.",
            "request_id": getattr(request.state, "request_id", "unknown"),
            "retryable": False,
        }
    )
    return JSONResponse(status_code=422, content=env.model_dump())


@app.exception_handler(RuntimeError)
def runtime_error(request: Request, exc: RuntimeError):
    env = ErrorEnvelope(
        error={
            "code": "LLM_UPSTREAM_ERROR",
            "message": str(exc) or "Runtime error",
            "request_id": getattr(request.state, "request_id", "unknown"),
            "retryable": False,
        }
    )
    return JSONResponse(status_code=502, content=env.model_dump())


app.include_router(health_router)
app.include_router(analyze_router, prefix="/api")
app.include_router(config_router, prefix="/api")
app.include_router(history_router, prefix="/api")

