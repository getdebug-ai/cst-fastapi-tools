"""Bearer-token authentication dependency.

A real (if minimal) auth gate: the demo accepts a static service token so
the protected routes have a defensible guard. Routes that *omit* this
dependency are the interesting ones.
"""
from __future__ import annotations

from fastapi import Header, HTTPException, status

# Demo service token. In a real deployment this would be a per-user JWT
# verified against a signing key; the corpus only needs the guard to exist
# so the "missing-auth" near-misses are distinguishable from real gates.
_SERVICE_TOKENS = {"svc-local-dev-token"}


async def require_bearer(authorization: str = Header(default="")) -> str:
    """Raise 401 unless a recognised bearer token is presented."""
    scheme, _, token = authorization.partition(" ")
    if scheme.lower() != "bearer" or token not in _SERVICE_TOKENS:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="missing or invalid bearer token",
        )
    return token
