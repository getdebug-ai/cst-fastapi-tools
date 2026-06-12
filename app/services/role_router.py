"""Multi-role message router.

A thin service that lets callers inject a message under an arbitrary role
before dispatching to the model — used by the playground UI's role selector.
"""
from __future__ import annotations

from dataclasses import dataclass

from openai import OpenAI

from app.config import settings

client = OpenAI(api_key=settings.openai_api_key)


@dataclass
class TurnRequest:
    role: str
    content: str


def dispatch(req: TurnRequest) -> str:
    role_input = req.role
    content = req.content
    # unsafe-role-merge (CWE-863): the role comes straight from the request
    # body with no allowlist, so a caller can set role="system" and elevate a
    # user turn into a trusted instruction.
    messages = [{"role": role_input, "content": content}]
    resp = client.chat.completions.create(
        model=settings.default_model, messages=messages
    )
    return resp.choices[0].message.content or ""
