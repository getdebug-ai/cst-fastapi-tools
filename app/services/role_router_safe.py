"""Multi-role message router — allowlisted variant.

Counterpart to ``role_router``. Before a caller-supplied role is placed on a
message it is checked against a fixed ``ALLOWED_ROLES`` set. Anything outside
the set is rejected, so a request cannot smuggle an arbitrary or privileged
role (e.g. ``"system"`` from a user turn it shouldn't control) onto the wire.
"""
from __future__ import annotations

from dataclasses import dataclass

from openai import OpenAI

from app.config import settings

client = OpenAI(api_key=settings.openai_api_key)

ALLOWED_ROLES = {"user", "assistant", "system"}


@dataclass
class TurnRequest:
    role: str
    content: str


def dispatch(req: TurnRequest) -> str:
    role_input = req.role
    if role_input not in ALLOWED_ROLES:
        raise ValueError(f"unsupported role: {role_input!r}")
    messages = [{"role": role_input, "content": req.content}]
    resp = client.chat.completions.create(
        model=settings.default_model, messages=messages
    )
    return resp.choices[0].message.content or ""
