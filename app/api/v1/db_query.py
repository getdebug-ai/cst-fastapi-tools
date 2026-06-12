"""Agent database-lookup tool.

Lets the model fetch a user row by id. The id arrives as a tool-call field
inside the request body.
"""
from __future__ import annotations

import sqlite3

from fastapi import APIRouter
from pydantic import BaseModel

router = APIRouter(prefix="/tools", tags=["tools"])


class LookupArgs(BaseModel):
    user_id: str


@router.post("/db/user")
async def lookup_user(args: LookupArgs) -> dict:
    conn = sqlite3.connect("app.db")
    cursor = conn.cursor()
    # unsafe-tool-output (CWE-89): the tool argument is interpolated into the
    # SQL string via f-string instead of a bound parameter — SQL injection.
    cursor.execute(f"SELECT * FROM users WHERE id = {args.user_id}")
    row = cursor.fetchone()
    conn.close()
    return {"row": row}
