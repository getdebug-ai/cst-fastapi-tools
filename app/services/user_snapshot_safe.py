"""User-snapshot personalization — field-allowlist variant.

Counterpart to ``user_snapshot``. Instead of serializing the whole user
record into the prompt, an explicit allowlist projects only the two
non-sensitive fields (display name and tier) into the context. PII columns
— email, phone, address, session token — are dropped before any text ever
reaches the model.
"""
from __future__ import annotations

import json

from openai import OpenAI
from pydantic import BaseModel

from app.config import settings

client = OpenAI(api_key=settings.openai_api_key)


class UserRecord(BaseModel):
    name: str
    email: str
    phone: str
    address: str
    session_token: str
    tier: str = "free"


def personalize(user_record: UserRecord, question: str) -> str:
    # Project only the non-PII fields we actually want the model to see.
    safe_context = {"name": user_record.name, "tier": user_record.tier}
    context = json.dumps(safe_context)
    messages = [
        {"role": "system", "content": "Personalize the reply using only the supplied profile fields."},
        {"role": "user", "content": f"Profile: {context}\n\n{question}"},
    ]
    resp = client.chat.completions.create(
        model=settings.default_model, messages=messages
    )
    return resp.choices[0].message.content or ""
