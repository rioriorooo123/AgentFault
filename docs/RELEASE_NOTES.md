# AgentFault v0.2.0 — release notes draft

**Status: prepared, not published as a GitHub Release.**

## Highlights

- JSON Schema Draft 2020-12 checks for arguments of *recorded* MCP-style tool calls (optional `schema` dependency).
- Read-only converters for a generic event format and recorded Chat Completions tool calls.
- Optional local Streamlit results dashboard.
- Animated fictional-but-reproducible README demo.
- CI matrix for Python 3.10 and 3.12, including the schema example.
- Expanded fixtures and regression tests.

## Installation

```bash
python -m pip install -e '.[test,ui]'
python -m pytest -q
agentfault examples/demo.json
agentfault examples/mcp-schema.json
python -m streamlit run agentfault/dashboard.py
```

## Scope / limitations

This is a deterministic fixture evaluator, **not a live agent benchmark, MCP server, automated agent-trace recorder, or security scanner**. The adapters accept a subset of exported formats and do not sanitize private data. JSON Schema checks validate arguments, **not full protocol conformance**. The dashboard is optional and runs locally.

## GitHub Release steps (manual)

1. Visit https://github.com/rioriorooo123/AgentFault/releases/new
2. Create and select a new tag `v0.2.0` targeting `main` **after** the current CI passes.
3. Use title `AgentFault v0.2.0 — local trace contract testing`.
4. Paste the Highlights and Scope / limitations text above.
5. Keep pre-release unchecked if you're comfortable calling it an early stable prototype; otherwise mark it pre-release to avoid implying maturity.
6. Press **Publish release** after reviewing the preview.

No release was published by the assistant; the connected GitHub actions do not include creating releases or tags.
