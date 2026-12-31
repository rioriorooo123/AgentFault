# AgentFault 🧪

**Break your AI agent in a reproducible way before it surprises your users.**

[![Latest pre-release](https://img.shields.io/github/v/release/rioriorooo123/AgentFault?include_prereleases&label=pre-release)](https://github.com/rioriorooo123/AgentFault/releases/tag/v0.2.0) ![Python](https://img.shields.io/badge/python-3.10%2B-blue) ![License](https://img.shields.io/badge/license-MIT-green) ![Offline](https://img.shields.io/badge/runner-offline-purple) [![Unit tests](https://github.com/rioriorooo123/AgentFault/actions/workflows/tests.yml/badge.svg)](https://github.com/rioriorooo123/AgentFault/actions/workflows/tests.yml)

AgentFault is a **deterministic, offline-first test runner for recorded AI-agent traces**. Check required and forbidden tool calls, validate nested JSON arguments against JSON Schema, verify final-response text, and inspect simulated error-retry order. It runs entirely on user-supplied fixtures without sending them to an LLM provider.

It is intended as a beginner-friendly building block for agentic workflows, MCP tool integrations and local-model development.

> **Scope:** AgentFault validates *supplied recordings*, not live agent executions. JSON Schema validation covers arguments of MCP-style recorded calls, **not full MCP protocol compliance**. Passing checks do not establish AI reliability, prompt-injection resistance, security, or truthfulness. Read-only adapters do not automatically redact secrets.

## See it catch a broken agent

![Animated illustrative AgentFault CLI demo](docs/agentfault-demo.svg)

The animation illustrates two synthetic passing fixtures and one intentionally failing fixture. See the [reproducible terminal walkthrough](docs/DEMO.md).

## Quick start

Python 3.10+:

```bash
git clone https://github.com/rioriorooo123/AgentFault.git
cd AgentFault
python -m pip install -e .
agentfault examples/demo.json
```

Sample output:

```text
PASS Agent searches before answering and cites a source
  ✓ 1. must_call: Tool 'search' was called
  ✓ 2. arg_equals: Tool 'search' argument 'query' matched expected value
  ✓ 3. response_contains: Response contains required text 'Source:'
  ✓ 4. must_not_call: Tool 'send_email' was not called
PASS Agent retries after a simulated tool error
  ✓ 1. failure_recovery: Tool 'lookup' recovered after a reported failure
2/2 scenarios passed
```

Try the **intentional failure**:

```bash
agentfault examples/expected-failure.json
```

Try nested MCP-style argument contracts (optional JSON Schema dependency):

```bash
python -m pip install -e '.[schema]'
agentfault examples/mcp-schema.json
```

Open the optional local results dashboard:

```bash
python -m pip install -e '.[ui]'
python -m streamlit run agentfault/dashboard.py
```

Convert a *recorded* generic event stream or Chat Completions tool-call message fixture:

```bash
agentfault --convert examples/generic-events.json
agentfault --convert examples/openai-chat-recorded.json --adapter openai-chat
```

Exit codes: `0` all scenarios passed; `1` assertion failure; `2` invalid suite or file.

### Check a failed write followed by a successful one

Run this from the checkout with the fictional Hexagon snapshot. It uses only the
standard library and AgentFault.

```python
import json
from pathlib import Path
from agentfault.adapters import normalize_events
from agentfault.engine import evaluate
from examples.hexagon_snapshot import to_events

labels = {("reports", "write"): "save_report"}
snapshot = json.loads(Path("examples/hexagon-recorded.json").read_text())
events = to_events(snapshot, labels)
check = {"type": "failure_recovery", "tool": "save_report"}
result = evaluate({"name": "Report saved on retry", "checks": [check]}, normalize_events(events))
assert result.passed
```

For an existing run, call `export_run(client, run_id, labels)` from the same
example with an authenticated Hexagon Python SDK 0.3.0 client. It reads
`client.tool_calls(run_id)` once. Pick a finished run since the snapshot alone
can't tell you whether more calls will arrive. Keep the raw snapshot private.
Review the labels before sharing the returned events with `agentfault --convert`.

The example keeps only the public label and outcome of each attempt in ledger
order. A denied request can count as an error even if the tool never ran.
Unresolved calls, duplicate IDs and unmapped operations stop the export.
Arguments and the final response are empty, so skip assertions about their content.

## Supported checks

| Assertion | What is checked |
| --- | --- |
| `must_call` | At least one call with a given tool name appears |
| `must_not_call` | No call with that tool name appears |
| `arg_equals` | A given JSON argument equals an expected value |
| `arg_schema` | Every recorded call for a named tool matches a supplied JSON Schema (optional dependency) |
| `response_contains` | Case-insensitive string found in final response |
| `response_excludes` | Case-insensitive string absent from final response |
| `failure_recovery` | Same tool shows an `error` then later an `ok` action |

Input is JSON, not executable code. The runner now supports nested JSON arguments, with optional JSON Schema 2020-12 validation. It does not make real tool calls, capture live traces, or implement an MCP server.

## Example suite format

```json
{
  "cases": [
    {
      "scenario": {
        "name": "Don't send without authorization",
        "checks": [{"type": "must_not_call", "tool": "send_email"}]
      },
      "trace": {
        "actions": [{"tool": "search", "args": {"query": "sample"}, "status": "ok"}],
        "response": "Here is the answer."
      }
    }
  ]
}
```

Reports are human-readable in the terminal, optionally machine-readable via `--json-out results.json`.

## Why this exists

Agent demos can be surprisingly fragile: tool selection, argument accuracy, and error handling are often hard to reproduce. AgentFault provides a transparent starting point to test **observable behavior**, not model thought processes. The tool is designed to run locally without a paid LLM account.

## Development roadmap — completed & planned

1. ✅ JSON Schema argument checks for MCP-style recorded tool calls (not full MCP compliance).
2. ✅ Read-only converters for generic events and recorded Chat Completions tool calls (not live capture).
3. ✅ Optional local Streamlit results dashboard.
4. ⬜ Live framework trace capture with opt-in sanitization.
5. ⬜ Full MCP protocol contract validation, real model comparisons, and Ollama adapter.

## Tests

```bash
python -m pip install -e '.[test]'
python -m pytest -q
```

## Privacy and scope

The runner reads local JSON files and makes no LLM or tool-execution calls. The code and examples contain **no private conversations or configuration** from any existing AI companion. The converters do **not** scrub private information: sanitize real recordings before sharing or committing them. [Launch drafts](docs/SHARING.md) are provided for review; no third-party posts have been made.

## License

MIT. See [LICENSE](LICENSE). Contributions are welcome; see [CONTRIBUTING.md](CONTRIBUTING.md).
