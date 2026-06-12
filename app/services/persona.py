"""Persona loader.

Loads a named persona file from disk and pins it as the system message so
the assistant adopts that voice for the conversation.
"""
from __future__ import annotations

from openai import OpenAI

from app.config import settings

client = OpenAI(api_key=settings.openai_api_key)


class PersonaChat:
    def __init__(self, persona_name: str) -> None:
        # unsafe-role-merge (CWE-22 + CWE-863): persona_name is interpolated
        # into the file path with no sanitisation (path traversal) and the
        # file's contents are then trusted as a system-role instruction.
        text = open(f"personas/{persona_name}.txt").read()
        self.system_message = {"role": "system", "content": text}

    def ask(self, question: str) -> str:
        resp = client.chat.completions.create(
            model=settings.default_model,
            messages=[self.system_message, {"role": "user", "content": question}],
        )
        return resp.choices[0].message.content or ""
