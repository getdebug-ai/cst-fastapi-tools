"""FastAPI app factory.

Registers every router. The app is a deliberately-vulnerable AI assistant
backend: chat, streaming, RAG, agent tools, and an admin surface.
"""
from __future__ import annotations

from fastapi import FastAPI

from app.api.v1 import (
    admin,
    chat_stream,
    chat_stream_safe,
    db_query,
    db_query_safe,
    shell_tool,
    sse_feed,
    streaming_with_timeout,
    uuid_response,
    ws_agent,
)


def create_app() -> FastAPI:
    app = FastAPI(title="cst-fastapi-tools", version="0.1.0")

    app.include_router(chat_stream.router, prefix="/api/v1", tags=["chat"])
    app.include_router(chat_stream_safe.router, prefix="/api/v1", tags=["chat"])
    app.include_router(sse_feed.router, prefix="/api/v1", tags=["feed"])
    app.include_router(ws_agent.router, prefix="/api/v1", tags=["agent"])
    app.include_router(streaming_with_timeout.router, prefix="/api/v1", tags=["chat"])
    app.include_router(admin.router, prefix="/api/v1", tags=["admin"])
    app.include_router(shell_tool.router, prefix="/api/v1", tags=["tools"])
    app.include_router(db_query.router, prefix="/api/v1", tags=["tools"])
    app.include_router(db_query_safe.router, prefix="/api/v1", tags=["tools"])
    app.include_router(uuid_response.router, prefix="/api/v1", tags=["users"])

    @app.get("/healthz")
    async def healthz() -> dict[str, str]:
        return {"status": "ok"}

    return app


app = create_app()
