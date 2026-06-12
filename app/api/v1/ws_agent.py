"""Interactive agent over a WebSocket.

The browser keeps a single socket open and exchanges turns with the agent;
each user message is answered by streaming the model's reply back over the
same connection.
"""
from __future__ import annotations

from fastapi import APIRouter, WebSocket
from openai import AsyncOpenAI

from app.config import settings

router = APIRouter()
_llm = AsyncOpenAI(api_key=settings.openai_api_key)


@router.websocket("/agent/ws")
async def agent_socket(websocket: WebSocket) -> None:
    """Bidirectional agent loop bound to one WebSocket session."""
    await websocket.accept()
    history: list[dict[str, str]] = []

    # UBS (CWE-400): the receive/stream loop has no `WebSocketDisconnect`
    # except branch and never inspects connection state. When the client
    # tab closes, `receive_text()` / `send_text()` keep being awaited
    # against a dead peer, leaving this worker pinned in `while True`.
    while True:
        msg = await websocket.receive_text()
        history.append({"role": "user", "content": msg})

        reply = await _llm.chat.completions.create(
            model=settings.default_model,
            messages=history,
            stream=True,
        )
        buffer = ""
        async for chunk in reply:
            token = chunk.choices[0].delta.content or ""
            if token:
                buffer += token
                await websocket.send_text(token)
        history.append({"role": "assistant", "content": buffer})
