"""Streaming chat endpoint.

Returns a StreamingResponse backed by an async generator that relays the
OpenAI token stream to the client.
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


async def _token_stream(prompt: str):
    """Relay OpenAI tokens to the client.

    UBS (CWE-400): the generator polls the upstream stream forever. There
    is no `await request.is_disconnected()` check, so if the client closes
    the tab the loop keeps consuming (and billing) tokens until the model
    finishes on its own. A slow model + a flood of abandoned connections
    pins every worker.
    """
    stream = await client.chat.completions.create(
        model=settings.default_model,
        messages=[{"role": "user", "content": prompt}],
        stream=True,
    )
    async for chunk in stream:
        delta = chunk.choices[0].delta.content or ""
        if delta:
            yield delta


@router.post("/chat/stream")
async def chat_stream(body: ChatBody, request: Request) -> StreamingResponse:
    return StreamingResponse(_token_stream(body.message), media_type="text/plain")
