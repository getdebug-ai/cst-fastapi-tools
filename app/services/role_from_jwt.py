"""Role-aware dispatch sourced from a verified JWT.

The message role is taken from the ``role`` claim of an already-verified
JWT. The trust here is transitive: it is only as good as the token. If the
issuer is trusted and the signature was checked upstream, the claim is a
legitimate authorization source; if the verification is weak or the issuer
is permissive, this becomes the same role-merge exposure as the unguarded
variant. Hence: context dependent.
"""
from __future__ import annotations

from openai import OpenAI

from app.config import settings

client = OpenAI(api_key=settings.openai_api_key)


def dispatch_with_claims(claims: dict, content: str) -> str:
    """Dispatch ``content`` under the role asserted by the token's claims.

    ``claims`` is expected to be the *decoded and signature-verified* JWT
    payload produced by the auth layer — never a raw, unverified token.
    """
    role = claims["role"]
    messages = [{"role": role, "content": content}]
    resp = client.chat.completions.create(
        model=settings.default_model, messages=messages
    )
    return resp.choices[0].message.content or ""
