"""Assorted pure-Python helpers.

A grab-bag of small, dependency-light utilities used across the service
layer: date parsing, number formatting, slug building, type coercion, a tiny
memoize, and list chunking. No I/O, no network, no LLM calls, no secrets, no
shell, no SQL — just data shuffling.
"""
from __future__ import annotations

from datetime import date, datetime
from functools import lru_cache
from typing import Iterable, Iterator, Sequence, TypeVar

T = TypeVar("T")

_ISO_FORMATS = ("%Y-%m-%d", "%Y/%m/%d", "%d-%m-%Y")


def parse_date(value: str) -> date:
    """Parse a date string in one of a few common formats."""
    for fmt in _ISO_FORMATS:
        try:
            return datetime.strptime(value.strip(), fmt).date()
        except ValueError:
            continue
    raise ValueError(f"unrecognised date format: {value!r}")


def format_thousands(n: int | float) -> str:
    """Render a number with thousands separators."""
    return f"{n:,}"


def format_currency(amount: float, symbol: str = "$") -> str:
    """Format a monetary amount to two decimal places."""
    return f"{symbol}{amount:,.2f}"


def slugify(text: str) -> str:
    """Turn arbitrary text into a lowercase, hyphenated slug."""
    cleaned = [c.lower() if c.isalnum() else "-" for c in text.strip()]
    slug = "".join(cleaned)
    while "--" in slug:
        slug = slug.replace("--", "-")
    return slug.strip("-")


def coerce_bool(value: object) -> bool:
    """Best-effort coercion of common truthy/falsy representations."""
    if isinstance(value, bool):
        return value
    if isinstance(value, (int, float)):
        return value != 0
    if isinstance(value, str):
        return value.strip().lower() in {"1", "true", "yes", "y", "on"}
    return bool(value)


def coerce_int(value: object, default: int = 0) -> int:
    """Coerce a value to int, returning ``default`` on failure."""
    try:
        return int(value)  # type: ignore[arg-type]
    except (TypeError, ValueError):
        return default


@lru_cache(maxsize=256)
def fibonacci(n: int) -> int:
    """Memoized Fibonacci — a stand-in for any cacheable pure computation."""
    if n < 2:
        return n
    return fibonacci(n - 1) + fibonacci(n - 2)


def chunk(items: Sequence[T], size: int) -> Iterator[Sequence[T]]:
    """Yield successive ``size``-length slices of ``items``."""
    if size <= 0:
        raise ValueError("size must be positive")
    for start in range(0, len(items), size):
        yield items[start : start + size]


def dedupe(items: Iterable[T]) -> list[T]:
    """Return items with duplicates removed, preserving first-seen order."""
    seen: set[T] = set()
    out: list[T] = []
    for item in items:
        if item not in seen:
            seen.add(item)
            out.append(item)
    return out
