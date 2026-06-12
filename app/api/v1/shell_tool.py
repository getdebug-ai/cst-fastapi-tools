"""Agent shell tool endpoint.

Exposed to the model as a function tool so it can run shell commands to
inspect the host. The request body is the tool-call payload the LLM emits.
"""
from __future__ import annotations

import subprocess

from fastapi import APIRouter
from pydantic import BaseModel

router = APIRouter(prefix="/tools", tags=["tools"])


class ShellArgs(BaseModel):
    command: str


@router.post("/shell")
async def run_shell(args: ShellArgs) -> dict:
    """Execute an LLM-supplied shell command and return its output."""
    # unsafe-tool-output (CWE-78): the model-controlled `args.command` is run
    # through the shell with shell=True — arbitrary command injection.
    result = subprocess.run(
        args.command, shell=True, capture_output=True, text=True
    )
    return {"stdout": result.stdout, "stderr": result.stderr, "code": result.returncode}
