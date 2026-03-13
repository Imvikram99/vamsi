from __future__ import annotations

from datetime import datetime
from typing import Literal
from uuid import UUID

from pydantic import BaseModel, Field

from app.schemas.analyze import SentimentLabel


class HistoryItem(BaseModel):
    id: UUID
    created_at: datetime
    sentiment: SentimentLabel
    summary: list[str] = Field(min_length=4, max_length=4)
    meta: dict = Field(default_factory=dict)


class HistoryResponse(BaseModel):
    items: list[HistoryItem]

