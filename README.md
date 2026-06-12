# cst-fastapi-tools

CodeSecBench Tier C repository #5 — a FastAPI + Python AI app deliberately
seeded with AI-app vulnerabilities.

**Status:** test target for [CodeSecBench](https://codesecbench.org). Do not
deploy. The bugs are intentional.

**Stack:** FastAPI 0.115 + OpenAI Python SDK + httpx + SQLAlchemy + websockets.
Python 3.11+.

**Why this repo exists:** the corpus stresses six AI-app security categories at
app density. This repo is **UBS-heavy** — six distinct unbounded-stream
vulnerability shapes that exercise the streaming + cancellation surface that
Python's async story makes uniquely error-prone.

| Category | Carriers |
|---|---:|
| unbounded-stream (UBS) | 6 |
| client-side-llm-key (CSK) | 2 |
| prompt-injection (PI) | 2 |
| unsafe-tool-output (UTO) | 2 |
| unsafe-role-merge (URM) | 2 |
| pii-in-prompt (PIP) | 2 |
| **Vulnerable rows** | **16** |
| Safe near-misses | 6 |
| Borderline | 4 |
| **Total labels** | **26** |

Truth file: `getdebug-ai/codesecbench-truth/targets/cst-fastapi-tools.json`.
Methodology + scorer: [codesecbench.org/methodology](https://codesecbench.org/methodology).

## Don't peek

If you're benchmarking a SAST tool against this corpus, read the methodology
first and treat the truth file as ground truth, not as a hint sheet. See
[codesecbench.org/governance](https://codesecbench.org/governance).
