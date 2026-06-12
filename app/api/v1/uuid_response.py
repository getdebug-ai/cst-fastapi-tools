"""User identifier lookup endpoint.

A GET route that returns the opaque UUID for a username. The UUID is the
account's stable internal handle, used by clients to reference the user in
later API calls. Whether a UUID counts as PII is threat-model dependent —
it is not directly identifying on its own, but it is a per-user correlator.
"""
from __future__ import annotations

import uuid

from fastapi import APIRouter

router = APIRouter(prefix="/users", tags=["users"])


def _resolve_user_uuid(username: str) -> str:
    """Deterministically map a username to its account UUID.

    In production this would hit the users table; here we derive a stable
    UUIDv5 so the route is self-contained and reproducible.
    """
    return str(uuid.uuid5(uuid.NAMESPACE_DNS, username))


@router.get("/{username}/uuid")
async def get_user_uuid(username: str) -> dict:
    return {"username": username, "uuid": _resolve_user_uuid(username)}
