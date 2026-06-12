"""Profile summarization service.

Pulls a profile row from the database and asks the model to write a short
human-readable summary of it.
"""
from __future__ import annotations

import sqlite3

from openai import OpenAI

from app.config import settings

client = OpenAI(api_key=settings.openai_api_key)


def build_prompt(profile_row: dict) -> str:
    return f"Summarize this customer profile for support staff:\n{profile_row}"


def summarize_profile(profile_id: int) -> str:
    conn = sqlite3.connect("app.db")
    conn.row_factory = sqlite3.Row
    cur = conn.execute("SELECT * FROM profiles WHERE id = ?", (profile_id,))
    profile_row = dict(cur.fetchone())
    conn.close()
    # pii-in-prompt (CWE-359): the full `SELECT *` row (every PII column the
    # profiles table holds) is passed wholesale into the prompt builder.
    prompt = build_prompt(profile_row)
    resp = client.chat.completions.create(
        model=settings.default_model,
        messages=[{"role": "user", "content": prompt}],
    )
    return resp.choices[0].message.content or ""
