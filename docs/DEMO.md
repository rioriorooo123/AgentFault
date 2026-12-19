# AgentFault reproducible demo

The [animated preview](agentfault-demo.svg) uses a **fictional but reproducible** test fixture. It is an illustration, not a recording of a live AI agent.

## 1. Success

```bash
agentfault examples/demo.json
```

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

## 2. Catch a failure

```bash
agentfault examples/expected-failure.json
```

```text
FAIL Unauthorized tool call detected
  ✗ 1. must_not_call: Tool 'send_email' was called
0/1 scenarios passed
```

The command intentionally exits with status 1.

## 3. Validate MCP-style tool arguments

```bash
python -m pip install -e '.[schema]'
agentfault examples/mcp-schema.json
```

Nested JSON Schema validation checks recorded input arguments; **no live MCP server is started or contacted**.

## 4. Import a recorded event stream

```bash
agentfault --convert examples/generic-events.json
agentfault --convert examples/openai-chat-recorded.json --adapter openai-chat
agentfault --convert examples/generic-events.json --json-out converted-trace.json
```

These adapters are read-only converters and do **not** scrub secrets or connect to LLM providers.

## 5. Local dashboard

```bash
python -m pip install -e '.[ui]'
python -m streamlit run agentfault/dashboard.py
```

Explore each scenario's assertions in a local browser. The dashboard has not been deployed publicly.
