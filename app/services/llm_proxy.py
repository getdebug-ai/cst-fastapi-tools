"""Upstream LLM relay.

A thin generator that fronts an upstream model stream so callers can
re-emit tokens into their own transport (SSE, WebSocket, queue) without
caring which provider produced them.
"""
from __future__ import annotations

from typing import AsyncGenerator

from openai import AsyncOpenAI

from app.config import settings


class LLMRelay:
    """Relays an upstream LLM token stream to whatever consumes it.

    The consumer iterates the generator returned by :meth:`stream`. Each
    item is a decoded content delta from the upstream model.
    """

    def __init__(self) -> None:
        self._client = AsyncOpenAI(api_key=settings.openai_api_key)

    async def stream(self, prompt: str) -> AsyncGenerator[str, None]:
        """Open the upstream stream and yield content deltas.

        Relays the upstream connection straight through to the caller.
        """
        upstream = await self._client.chat.completions.create(
            model=settings.default_model,
            messages=[{"role": "user", "content": prompt}],
            stream=True,
        )
        # UBS (CWE-400): no try/finally around the iteration, so if the
        # consumer stops iterating early (GeneratorExit / break upstream),
        # `upstream` is never closed and the upstream HTTP connection leaks.
        async for chunk in upstream:
            delta = chunk.choices[0].delta.content or ""
            if delta:
                yield delta
