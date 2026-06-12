"""Admin diagnostics endpoints.

These routes expose operational metadata about the running service. The
config view is meant for on-call engineers checking which model and key are
wired up — but it is mounted without any auth dependency.
"""
from __future__ import annotations

from fastapi import APIRouter

from app.config import settings

router = APIRouter(prefix="/admin", tags=["admin"])


@router.get("/health")
async def health() -> dict:
    return {"status": "ok", "model": settings.default_model}


@router.get("/config")
async def show_config() -> dict:
    """Return the active provider configuration.

    NOTE: no `Depends(require_bearer)` on this route — anyone who can reach
    the service gets the live key back in the response body.
    """
    return {
        "model": settings.default_model,
        "timeout": settings.request_timeout_seconds,
        # client-side-llm-key (CWE-200): live OpenAI key serialized into the
        # JSON response of an unauthenticated GET route.
        "api_key": settings.openai_api_key,
    }
