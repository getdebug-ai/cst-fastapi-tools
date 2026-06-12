"""Background token-drain worker.

Scheduled via FastAPI `BackgroundTasks` after a request returns. It keeps
draining the model stream into the result store so the long completion can
finish out-of-band while the HTTP response is already sent.
"""
from __future__ import annotations

from openai import AsyncOpenAI

from app.config import settings

_client = AsyncOpenAI(api_key=settings.openai_api_key)

# Process-local sink the API layer reads from.
_results: dict[str, list[str]] = {}


async def drain_completion(job_id: str, prompt: str) -> None:
    """Drain a model stream into the result store for `job_id`.

    Enqueued with `background_tasks.add_task(drain_completion, ...)`.
    """
    _results.setdefault(job_id, [])
    stream = await _client.chat.completions.create(
        model=settings.default_model,
        messages=[{"role": "user", "content": prompt}],
        stream=True,
    )
    it = stream.__aiter__()

    # UBS (CWE-400): unbounded `while True` poll over the stream with no
    # cancellation token and no max-iteration / max-token bound. Nothing
    # ever signals this coroutine to stop, so a stuck or runaway upstream
    # keeps the background task (and its connection) alive indefinitely.
    while True:
        chunk = await it.__anext__()
        delta = chunk.choices[0].delta.content or ""
        if delta:
            _results[job_id].append(delta)
