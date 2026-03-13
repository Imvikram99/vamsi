from __future__ import annotations

from fastapi import APIRouter, Query, Request

from app.schemas.history import HistoryResponse
from app.store.memory import InMemoryStore

router = APIRouter()


@router.get("/history", response_model=HistoryResponse)
def history(request: Request, limit: int = Query(default=20, ge=1, le=200)) -> HistoryResponse:
    store: InMemoryStore = request.app.state.store
    items = []
    for rec in store.latest(limit):
        # Privacy-by-default: do not return raw input text/preview.
        result = rec.result or {}
        items.append(
            {
                "id": rec.id,
                "created_at": rec.created_at,
                "sentiment": result.get("sentiment"),
                "summary": result.get("summary"),
                "meta": {
                    "provider": rec.provider,
                    "model": rec.model,
                },
            }
        )
    return HistoryResponse.model_validate({"items": items})

