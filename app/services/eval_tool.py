"""Arithmetic evaluation tool.

Exposes a tiny calculator the model can call to evaluate a numeric
expression. The expression is allowlisted to arithmetic characters with a
strict ``re.fullmatch`` before evaluation, which removes names, attribute
access, calls and indexing — so the classic ``__import__`` / dunder escapes
are off the table. It is still ``eval`` on a request-derived string, which
remains risky on principle (operator-precedence DoS, huge-power blowups),
hence the conservative bounds below.
"""
from __future__ import annotations

import re

from pydantic import BaseModel

# Digits, the four operators, parentheses, decimal point and spaces only.
_ARITHMETIC = re.compile(r"[0-9+\-*/(). ]+")
_MAX_LEN = 100


class EvalArgs(BaseModel):
    expr: str


def evaluate(args: EvalArgs) -> float:
    expr = args.expr.strip()
    if len(expr) > _MAX_LEN or not re.fullmatch(_ARITHMETIC, expr):
        raise ValueError("expression contains non-arithmetic characters")
    # No names are reachable, so {"__builtins__": {}} blocks attribute tricks.
    return eval(expr, {"__builtins__": {}}, {})
