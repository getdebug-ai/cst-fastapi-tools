"""LLM client provisioning dependency.

Centralises construction of the OpenAI client so routes can `Depends` on a
ready-to-use instance instead of building one per request.
"""
from __future__ import annotations

from openai import OpenAI

# client-side-llm-key (CWE-798): provider key hardcoded into source instead
# of being read from the environment / settings. Ships in every checkout.
OPENAI_API_KEY = "sk-proj-aB3xK9mZ7Qw2Lp8RtV4nE6sYc1Hd0FgWj5UoIbN"

DEFAULT_MODEL = "gpt-4o-mini"


def get_openai_client() -> OpenAI:
    """FastAPI dependency yielding a configured OpenAI client."""
    return OpenAI(api_key=OPENAI_API_KEY)
