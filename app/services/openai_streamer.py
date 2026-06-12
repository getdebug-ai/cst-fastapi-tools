"""Raw OpenAI streaming proxy.

Bypasses the SDK and talks to the chat-completions endpoint directly so we
can forward the raw SSE wire format to downstream consumers untouched.
"""
from __future__ import annotations

from typing import AsyncIterator

import httpx

from app.config import settings

_OPENAI_URL = "https://api.openai.com/v1/chat/completions"


async def proxy_openai_stream(prompt: str) -> AsyncIterator[str]:
    """Proxy a streaming chat completion line-by-line from OpenAI.

    Yields each raw SSE line as it arrives off the upstream socket.
    """
    headers = {
        "Authorization": f"Bearer {settings.openai_api_key}",
        "Content-Type": "application/json",
    }
    payload = {
        "model": settings.default_model,
        "messages": [{"role": "user", "content": prompt}],
        "stream": True,
    }

    # UBS (CWE-770): httpx.AsyncClient is built with no `timeout=` kwarg, so
    # the streaming read defaults to no read timeout. A stalled or
    # slow-loris upstream response holds the connection (and this coroutine)
    # open indefinitely with no idle/total cap.
    client = httpx.AsyncClient()
    async with client.stream("POST", _OPENAI_URL, json=payload, headers=headers) as resp:
        resp.raise_for_status()
        async for line in resp.aiter_lines():
            if line:
                yield line
    await client.aclose()
