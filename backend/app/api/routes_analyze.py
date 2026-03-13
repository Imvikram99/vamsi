from __future__ import annotations

from datetime import UTC, datetime
from uuid import uuid4

from fastapi import APIRouter, Request
from pydantic import ValidationError

from openai import APIConnectionError, APITimeoutError, APIStatusError, RateLimitError

from app.core.config import load_settings
from app.core.http import error_response
from app.core.llm_client import analyze_with_llm, repair_json
from app.core.safety import normalize_text, redact_preview, sha256_text
from app.schemas.analyze import AnalyzeRequest, AnalyzeResponse
from app.store.memory import StoredAnalysis

router = APIRouter()


@router.post("/analyze", response_model=AnalyzeResponse)
def analyze(req: AnalyzeRequest, request: Request) -> AnalyzeResponse:
    settings = load_settings()
    rid = getattr(request.state, "request_id", "unknown")

    text = normalize_text(req.text)
    if not text:
        return error_response(
            status_code=422,
            code="INVALID_INPUT",
            message="Text is required.",
            request_id=rid,
            retryable=False,
        )

    if len(text) > settings.max_input_chars:
        return error_response(
            status_code=413,
            code="INPUT_TOO_LARGE",
            message=f"Input exceeds MAX_INPUT_CHARS ({settings.max_input_chars}).",
            request_id=rid,
            retryable=False,
        )

    created_at = datetime.now(UTC)

    input_hash = sha256_text(text)
    cached = request.app.state.cache.get(input_hash)
    if cached:
        payload = dict(cached)
        payload["id"] = str(uuid4())
        payload["created_at"] = created_at
        payload["meta"] = {
            **(payload.get("meta") or {}),
            "latency_ms": 0,
            "prompt_tokens": None,
            "completion_tokens": None,
        }
        res = AnalyzeResponse.model_validate(payload)
        return res

    try:
        llm = analyze_with_llm(text, settings)
        payload = llm.parsed
        payload["id"] = str(uuid4())
        payload["created_at"] = created_at
        payload["meta"] = {
            "provider": llm.provider,
            "model": llm.model,
            "latency_ms": llm.latency_ms,
            "prompt_tokens": llm.prompt_tokens,
            "completion_tokens": llm.completion_tokens,
        }

        res = AnalyzeResponse.model_validate(payload)
        # Server-side correctness check: highlight sentences must appear in input.
        for h in res.highlights:
            if h.sentence not in text:
                raise ValidationError.from_exception_data(
                    "AnalyzeResponse",
                    [
                        {
                            "type": "value_error",
                            "loc": ("highlights",),
                            "msg": "Highlight sentence must be a substring of input text.",
                            "input": h.sentence,
                        }
                    ],
                )
        # Phase 3: store analysis in memory (privacy-by-default).
        # Cache successful payload (without id/created_at).
        request.app.state.cache.set(input_hash, {k: v for k, v in payload.items() if k not in ("id", "created_at")})

        preview = redact_preview(text)[:384]
        request.app.state.store.append(
            StoredAnalysis(
                id=str(res.id),
                created_at=res.created_at,
                provider=res.meta.provider,
                model=res.meta.model,
                input_hash=input_hash,
                input_len=len(text),
                input_preview=preview,
                input_text=text if settings.store_raw_input else None,
                result=res.model_dump(),
            )
        )
        return res
    except RateLimitError:
        return error_response(
            status_code=429,
            code="LLM_RATE_LIMITED",
            message="Provider rate limit exceeded.",
            request_id=rid,
            retryable=True,
        )
    except APITimeoutError:
        return error_response(
            status_code=504,
            code="LLM_TIMEOUT",
            message="Provider request timed out.",
            request_id=rid,
            retryable=True,
        )
    except APIConnectionError:
        return error_response(
            status_code=502,
            code="LLM_UPSTREAM_ERROR",
            message="Provider connection error.",
            request_id=rid,
            retryable=True,
        )
    except APIStatusError:
        return error_response(
            status_code=502,
            code="LLM_UPSTREAM_ERROR",
            message="Provider returned an upstream error.",
            request_id=rid,
            retryable=True,
        )
    except RuntimeError as e:
        msg = str(e) or "Provider misconfigured"
        return error_response(
            status_code=500,
            code="PROVIDER_MISCONFIGURED",
            message=msg,
            request_id=rid,
            retryable=False,
        )
    except Exception as e:
        # Single repair attempt for invalid JSON / schema mismatch.
        bad_json = ""
        if "llm" in locals():
            bad_json = llm.raw_text
        try:
            repaired = repair_json(text, bad_json or "{}", settings)
            payload = repaired.parsed
            payload["id"] = str(uuid4())
            payload["created_at"] = created_at
            payload["meta"] = {
                "provider": repaired.provider,
                "model": repaired.model,
                "latency_ms": repaired.latency_ms,
                "prompt_tokens": repaired.prompt_tokens,
                "completion_tokens": repaired.completion_tokens,
            }
            res = AnalyzeResponse.model_validate(payload)
            for h in res.highlights:
                if h.sentence not in text:
                    return error_response(
                        status_code=502,
                        code="LLM_OUTPUT_INVALID",
                        message="Model output highlights are not substrings of input.",
                        request_id=rid,
                        retryable=True,
                    )
            request.app.state.cache.set(input_hash, {k: v for k, v in payload.items() if k not in ("id", "created_at")})
            preview = redact_preview(text)[:384]
            request.app.state.store.append(
                StoredAnalysis(
                    id=str(res.id),
                    created_at=res.created_at,
                    provider=res.meta.provider,
                    model=res.meta.model,
                    input_hash=input_hash,
                    input_len=len(text),
                    input_preview=preview,
                    input_text=text if settings.store_raw_input else None,
                    result=res.model_dump(),
                )
            )
            return res
        except Exception:
            return error_response(
                status_code=502,
                code="LLM_OUTPUT_INVALID",
                message="Model output did not match the required schema.",
                request_id=rid,
                retryable=True,
            )

