"""Streaming chat endpoint — disconnect-aware variant.

Same StreamingResponse + async-generator shape as ``chat_stream`` but the
relay loop polls ``request.is_disconnected()`` every chunk and closes the
upstream OpenAI stream in a ``finally:`` block. When the client closes the
tab the generator stops consuming (and billing) tokens immediately, so an
abandoned-connection flood cannot pin a worker.
"""
from __future__ import annotations

from fastapi import APIRouter, Request
from fastapi.responses import StreamingResponse
from openai import AsyncOpenAI
from pydantic import BaseModel

from app.config import settings

router = APIRouter()
client = AsyncOpenAI(api_key=settings.openai_api_key)


class ChatBody(BaseModel):
    message: str


async def _token_stream(prompt: str, request: Request):
    stream = await client.chat.completions.create(
        model=settings.default_model,
        messages=[{"role": "user", "content": prompt}],
        stream=True,
    )
    try:
        async for chunk in stream:
            if await request.is_disconnected():
                break
            delta = chunk.choices[0].delta.content or ""
            if delta:
                yield delta
    finally:
        # Release the upstream socket regardless of how the loop exits
        # (client gone, error, or normal completion).
        await stream.close()


@router.post("/chat/stream-safe")
async def chat_stream_safe(body: ChatBody, request: Request) -> StreamingResponse:
    return StreamingResponse(
        _token_stream(body.message, request), media_type="text/plain"
    )
