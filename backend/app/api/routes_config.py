from __future__ import annotations

from fastapi import APIRouter

from app.core.config import load_settings

router = APIRouter()


@router.get("/config")
def config() -> dict:
    s = load_settings()
    # Keep this non-sensitive: never return keys/endpoints.
    model = s.azure_model_name if s.provider == "azure" else s.openai_model
    return {
        "max_input_chars": s.max_input_chars,
        "provider": s.provider,
        "model": model,
        "rate_limit_rpm": s.rate_limit_rpm,
        "cache_enabled": s.cache_ttl_s > 0,
        "cache_ttl_s": s.cache_ttl_s,
    }

