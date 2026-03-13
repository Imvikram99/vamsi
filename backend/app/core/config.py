from __future__ import annotations

import os
from dataclasses import dataclass
from typing import Literal


Provider = Literal["openai", "azure"]


@dataclass(frozen=True)
class Settings:
    # App
    frontend_origin: str
    max_input_chars: int

    # Store (in-memory)
    store_max_records: int
    store_seed_path: str | None
    store_raw_input: bool

    # Phase 4: rate limiting + caching
    rate_limit_rpm: int
    cache_ttl_s: int
    cache_max_items: int

    # LLM
    provider: Provider
    temperature: float
    request_timeout_s: float

    # OpenAI
    openai_api_key: str | None
    openai_model: str

    # Azure OpenAI
    azure_api_key: str | None
    azure_endpoint: str | None
    azure_api_version: str
    azure_deployment_name: str | None
    azure_model_name: str


def _getenv(name: str, default: str | None = None) -> str | None:
    v = os.getenv(name)
    if v is None:
        return default
    v = v.strip()
    return v if v else default


def load_settings() -> Settings:
    provider = (_getenv("PROVIDER", "openai") or "openai").lower()
    if provider not in ("openai", "azure"):
        provider = "openai"

    return Settings(
        frontend_origin=_getenv("FRONTEND_ORIGIN", "http://localhost:5173") or "http://localhost:5173",
        max_input_chars=int(_getenv("MAX_INPUT_CHARS", "20000") or "20000"),
        store_max_records=int(_getenv("STORE_MAX_RECORDS", "200") or "200"),
        store_seed_path=_getenv("STORE_SEED_PATH"),
        store_raw_input=(_getenv("STORE_RAW_INPUT", "false") or "false").lower() in ("1", "true", "yes"),
        rate_limit_rpm=int(_getenv("RATE_LIMIT_RPM", "30") or "30"),
        cache_ttl_s=int(_getenv("CACHE_TTL_S", "0") or "0"),
        cache_max_items=int(_getenv("CACHE_MAX_ITEMS", "512") or "512"),
        provider=provider,  # type: ignore[assignment]
        temperature=float(_getenv("TEMPERATURE", "0.3") or "0.3"),
        request_timeout_s=float(_getenv("LLM_TIMEOUT_S", "45") or "45"),
        openai_api_key=_getenv("OPENAI_API_KEY"),
        openai_model=_getenv("OPENAI_MODEL", "gpt-4o-mini") or "gpt-4o-mini",
        azure_api_key=_getenv("AZURE_OPENAI_API_KEY"),
        azure_endpoint=_getenv("AZURE_OPENAI_ENDPOINT"),
        azure_api_version=_getenv("AZURE_OPENAI_API_VERSION", "2024-12-01-preview") or "2024-12-01-preview",
        azure_deployment_name=_getenv("AZURE_OPENAI_DEPLOYMENT_NAME"),
        azure_model_name=_getenv("AZURE_OPENAI_MODEL_NAME", "gpt-4o-mini") or "gpt-4o-mini",
    )

