"""Agent database-lookup tool — parameterized variant.

Counterpart to ``db_query``. The model-supplied ``user_id`` is passed as a
bound parameter (``?`` placeholder + value tuple) rather than interpolated
into the SQL text, so the value is treated strictly as data and cannot
alter the query structure.
"""
from __future__ import annotations

import sqlite3

from fastapi import APIRouter
from pydantic import BaseModel

router = APIRouter(prefix="/tools", tags=["tools"])


class LookupArgs(BaseModel):
    user_id: str


@router.post("/db/user-safe")
async def lookup_user(args: LookupArgs) -> dict:
    conn = sqlite3.connect("app.db")
    try:
        cursor = conn.cursor()
        cursor.execute("SELECT * FROM users WHERE id = ?", (args.user_id,))
        row = cursor.fetchone()
    finally:
        conn.close()
    return {"row": row}
