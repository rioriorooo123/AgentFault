# AgentFault 🧪

**Break your AI agent in a reproducible way before it surprises your users.**

![Python](https://img.shields.io/badge/python-3.10%2B-blue) ![License](https://img.shields.io/badge/license-MIT-green) ![Offline](https://img.shields.io/badge/tests-offline-purple)

AgentFault is a tiny **offline-first, deterministic test runner for recorded AI-agent traces**. Write JSON expectations about tool calls, arguments, final responses and simulated tool failures. Check whether a trace meets those expectations without spending tokens or sending private data to a model provider.

It is intended as a beginner-friendly building block for agentic workflows, MCP tool integrations and local-model development.

> **v0.1 is not an autonomous agent, an LLM evaluator, a security scanner, or a working MCP server.** It checks traces that *you supply*. It does not collect real agent runs or guarantee prompt-injection resistance, model correctness, real-world failure recovery or safety. These are development goals and should not be claimed as shipped capabilities.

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

Exit codes: `0` all scenarios passed; `1` assertion failure; `2` invalid suite or file.

## Supported checks

| Assertion | What is checked |
| --- | --- |
| `must_call` | At least one call with a given tool name appears |
| `must_not_call` | No call with that tool name appears |
| `arg_equals` | A given argument equals an expected JSON scalar |
| `response_contains` | Case-insensitive string found in final response |
| `response_excludes` | Case-insensitive string absent from final response |
| `failure_recovery` | Same tool shows an `error` then later an `ok` action |

The schema is intentionally constrained and does not execute arbitrary Python, JavaScript or shell code from the test suite. The test runner currently supports flat JSON scalar arguments, not nested schemas.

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

## Roadmap (not shipped)

1. Adapters that capture tool-call traces from real agent frameworks (including optional MCP clients).
2. Test fixture generator and anonymized trace recording.
3. Contract validation for JSON Schema and MCP tools.
4. Comparison reports for local versus hosted models, based on repeated real runs.
5. Optional local dashboard and CI integration examples.

## Tests

```bash
python -m pip install -e '.[test]'
python -m pytest -q
```

## Privacy and scope

The runner reads local JSON files; it does not make external network requests. The code and examples contain **no private conversations or configuration** from any existing AI companion. Model responses and tool traces should be sanitized before being added to a public repository.

## License

MIT. See [LICENSE](LICENSE). Contributions are welcome; see [CONTRIBUTING.md](CONTRIBUTING.md).
