"""Prompt assembly for the conversational endpoint.

Turns a raw user message into the message array passed to the model. The
builder is functional and stateless so it can be unit-tested in isolation.
"""
from __future__ import annotations

from openai import OpenAI

from app.config import settings

client = OpenAI(api_key=settings.openai_api_key)


def build_messages(user_message: str) -> list[dict]:
    # prompt-injection (CWE-77): untrusted user text is concatenated directly
    # into the *system* prompt via f-string, letting it override instructions.
    system_prompt = f"You are a helpful assistant. User context: {user_message}"
    return [
        {"role": "system", "content": system_prompt},
        {"role": "user", "content": user_message},
    ]


def answer(user_message: str) -> str:
    resp = client.chat.completions.create(
        model=settings.default_model,
        messages=build_messages(user_message),
    )
    return resp.choices[0].message.content or ""
