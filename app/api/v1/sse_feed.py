"""Server-Sent-Events feed.

Exposes a `text/event-stream` endpoint that fans an OpenAI completion out
to the browser as SSE `data:` frames. Consumed by the dashboard live-feed
widget over a plain `EventSource`.
"""
from __future__ import annotations

from fastapi import APIRouter, Request
from fastapi.responses import StreamingResponse
from openai import AsyncOpenAI
from pydantic import BaseModel

from app.config import settings

router = APIRouter(prefix="/feed", tags=["feed"])
_client = AsyncOpenAI(api_key=settings.openai_api_key)


class FeedRequest(BaseModel):
    topic: str


async def _event_source(topic: str):
    # UBS (CWE-400): SSE generator with no `finally:` and no
    # `await request.is_disconnected()` poll. When the EventSource is
    # closed by the client, the upstream OpenAI stream is never closed and
    # keeps producing chunks server-side until the model completes.
    completion = await _client.chat.completions.create(
        model=settings.default_model,
        messages=[
            {"role": "system", "content": "Emit a live commentary feed."},
            {"role": "user", "content": topic},
        ],
        stream=True,
    )
    async for chunk in completion:
        piece = chunk.choices[0].delta.content or ""
        if piece:
            yield f"data: {piece}\n\n"
    yield "data: [DONE]\n\n"


@router.post("/sse")
async def sse_feed(body: FeedRequest, request: Request) -> StreamingResponse:
    """Open an SSE channel for the given topic."""
    return StreamingResponse(
        _event_source(body.topic),
        media_type="text/event-stream",
        headers={"Cache-Control": "no-cache", "X-Accel-Buffering": "no"},
    )
