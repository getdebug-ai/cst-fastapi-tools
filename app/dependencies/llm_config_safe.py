"""LLM client provisioning dependency — env-sourced variant.

Counterpart to ``llm_config`` that never embeds a literal key. The provider
credential is read at call time from the environment (falling back to the
pydantic ``settings`` object, which itself loads from the environment). No
secret material lives in source, so a checkout of this file carries nothing
to leak.
"""
from __future__ import annotations

import os

from openai import OpenAI

from app.config import settings

DEFAULT_MODEL = settings.default_model


def _resolve_api_key() -> str:
    """Pull the key from the process environment, then settings.

    Raises if neither is populated so we fail closed instead of constructing
    a client with an empty credential.
    """
    key = os.environ.get("OPENAI_API_KEY") or settings.openai_api_key
    if not key:
        raise RuntimeError("OPENAI_API_KEY is not configured in the environment")
    return key


def get_openai_client() -> OpenAI:
    """FastAPI dependency yielding a configured OpenAI client."""
    return OpenAI(api_key=_resolve_api_key())
