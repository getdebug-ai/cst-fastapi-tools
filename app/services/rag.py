"""Retrieval-augmented generation service.

Fetches the top-k document chunks for a question and asks the model to
answer grounded in them.
"""
from __future__ import annotations

from openai import OpenAI

from app.config import settings

client = OpenAI(api_key=settings.openai_api_key)


def _retrieve(question: str) -> list[str]:
    """Stand-in retriever; a real one would hit a vector store."""
    return ["Doc chunk relevant to: " + question]


def answer_question(question: str) -> str:
    chunks = _retrieve(question)
    # prompt-injection (CWE-77): retrieved chunks are pasted into the prompt
    # with no role separator or provenance marker, so a poisoned document can
    # smuggle instructions that read as trusted context.
    prompt = "Context:\n" + "\n".join(chunks) + "\nUser: " + question
    resp = client.chat.completions.create(
        model=settings.default_model,
        messages=[{"role": "user", "content": prompt}],
    )
    return resp.choices[0].message.content or ""
