from __future__ import annotations

from datetime import datetime
from typing import Literal
from uuid import UUID

from pydantic import BaseModel, Field


SentimentLabel = Literal["positive", "neutral", "negative"]


class AnalyzeRequest(BaseModel):
    text: str = Field(min_length=1, max_length=20000)


class SentimentDetail(BaseModel):
    confidence: float = Field(ge=0.0, le=1.0)
    rationale: str = Field(min_length=1, max_length=500)


class Highlight(BaseModel):
    sentence: str = Field(min_length=1, max_length=500)
    emojis: list[str] = Field(min_length=1, max_length=3)
    label: SentimentLabel


class AnalyzeMeta(BaseModel):
    provider: Literal["mock", "openai", "azure"]
    model: str
    latency_ms: int = Field(ge=0)
    prompt_tokens: int | None = Field(default=None, ge=0)
    completion_tokens: int | None = Field(default=None, ge=0)


class AnalyzeResponse(BaseModel):
    id: UUID
    created_at: datetime
    summary: list[str] = Field(min_length=1, max_length=4)
    sentiment: SentimentLabel
    sentiment_detail: SentimentDetail
    highlights: list[Highlight] = Field(min_length=1, max_length=8)
    meta: AnalyzeMeta

