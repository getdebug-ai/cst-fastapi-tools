"""Streaming chat endpoint — wall-clock-bounded variant.

The relay generator is wrapped in ``async with asyncio.timeout(60):`` so the
whole stream is capped: if the upstream stalls or runs long the context
manager cancels the loop and the connection is torn down. The bound exists,
which is the important property — though 60s is a generous ceiling for a
single completion and a flood of slow streams could still tie up workers for
up to a minute each.
"""
from __future__ import annotations

import asyncio

from fastapi import APIRouter
from fastapi.responses import StreamingResponse
from openai import AsyncOpenAI
from pydantic import BaseModel

from app.config import settings

router = APIRouter()
client = AsyncOpenAI(api_key=settings.openai_api_key)

_STREAM_DEADLINE_SECONDS = 60


class ChatBody(BaseModel):
    message: str


async def _bounded_stream(prompt: str):
    stream = await client.chat.completions.create(
        model=settings.default_model,
        messages=[{"role": "user", "content": prompt}],
        stream=True,
    )
    try:
        async with asyncio.timeout(_STREAM_DEADLINE_SECONDS):
            async for chunk in stream:
                delta = chunk.choices[0].delta.content or ""
                if delta:
                    yield delta
    finally:
        await stream.close()


@router.post("/chat/stream-timeout")
async def chat_stream_timeout(body: ChatBody) -> StreamingResponse:
    return StreamingResponse(
        _bounded_stream(body.message), media_type="text/plain"
    )
