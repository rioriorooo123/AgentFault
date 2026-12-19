# AgentFault v0.2.0 — local trace contract testing

AgentFault is a small, MIT-licensed, **offline-first Python test toolkit for supplied, recorded AI-agent traces**. It does not run an agent or contact LLM providers.

## What's new

- **Nested JSON Schema checks:** Validate the arguments of recorded MCP-style tool calls against JSON Schema Draft 2020-12, with the optional `schema` dependency.
- **Read-only trace converters:** Import a supported generic event format or recorded OpenAI Chat Completions tool-call messages into AgentFault's deterministic test format.
- **Optional local dashboard:** Inspect pass/fail assertions and examples in Streamlit on your own computer.
- **Reproducible synthetic demo:** Follow the animated README preview with a passing suite and a deliberately failing unauthorized tool-call example.
- **Tested on Python 3.10 and 3.12:** GitHub Actions runs the suite and example CLI flows.

## Install and try it

```bash
git clone https://github.com/rioriorooo123/AgentFault.git
cd AgentFault
python -m pip install -e '.[test,schema,ui]'
python -m pytest -q
agentfault examples/demo.json
agentfault examples/expected-failure.json   # expected to exit 1
agentfault examples/mcp-schema.json
python -m streamlit run agentfault/dashboard.py
```

## Important limitations

- **Recorded traces only:** No live agent execution, benchmarking, or autonomous trace capture.
- **MCP-style arguments, not full MCP compliance:** JSON Schema validation is not a protocol certification.
- **No security guarantee:** A passing fixture does not establish that an agent is safe, truthful, or prompt-injection resistant.
- **Privacy:** Trace converters do not automatically remove secrets. Sanitize real traces before sharing them or committing them to Git.
- **Early prototype:** This is a pre-release; APIs and fixture formats may evolve.

See the [reproducible demo](https://github.com/rioriorooo123/AgentFault/blob/main/docs/DEMO.md) and [README](https://github.com/rioriorooo123/AgentFault#readme).
