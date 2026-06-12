"""User-snapshot personalization service.

Builds a personalized reply by handing the model a snapshot of the current
user's account so it can tailor tone and references.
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


def personalize(user_record: UserRecord, question: str) -> str:
    # pii-in-prompt (CWE-359): the entire user record — email, phone, address
    # and session token — is serialized straight into the prompt context.
    context = json.dumps(user_record.dict())
    messages = [
        {"role": "system", "content": f"User profile: {context}"},
        {"role": "user", "content": question},
    ]
    resp = client.chat.completions.create(
        model=settings.default_model, messages=messages
    )
    return resp.choices[0].message.content or ""
