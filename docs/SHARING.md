# Sharing AgentFault v0.2.0

**GitHub pre-release published:** https://github.com/rioriorooo123/AgentFault/releases/tag/v0.2.0 (December 19, 2026).

**The drafts below have NOT been posted to Hacker News, Reddit, or any third-party awesome list.** Only publish to communities where self-promotion is permitted. Disclose that the project is your own, and do not imply current users, adoption or security certification.

## Show HN (post manually)

Suggested URL submission: https://github.com/rioriorooo123/AgentFault

**Title:** Show HN: AgentFault – offline contract tests for recorded AI agent tool calls

**Comment:**

I built AgentFault as a small Python CLI for repeatable checks against recorded AI-agent tool-call traces.

You can check required or forbidden tool calls, arguments (including optional JSON Schema validation), response strings, and recorded error-then-success sequences. An optional local Streamlit dashboard shows individual assertions. There are fictional sample traces and an animated demo.

It runs without a paid API key and doesn't execute models or connect to live MCP servers. It's still an early pre-release with limited recorded-format adapters.

I'd appreciate feedback on what other recorded trace formats would be most helpful to support.

Source and demo: https://github.com/rioriorooo123/AgentFault
Release: https://github.com/rioriorooo123/AgentFault/releases/tag/v0.2.0

**Action:** Review the current Show HN guidelines at https://news.ycombinator.com/showhn.html and submit at https://news.ycombinator.com/submit when allowed. The connected GitHub plugin cannot post there.

## Reddit draft (post manually, only when permitted)

**Title:** I released AgentFault v0.2.0: offline tests for recorded AI-agent tool calls (Python, MIT)

I maintain AgentFault, a local deterministic test harness that runs supplied JSON fixtures for required/forbidden tool calls, argument checks and optional JSON Schema, response checks, and recorded tool failures/retries. There's a reproducible animated example and optional Streamlit dashboard.

Repo: https://github.com/rioriorooo123/AgentFault

This is **not** a live agent evaluator or full MCP protocol conformance suite. I'd love feedback on which recorded tool-trace formats developers want next.

**Action:** Pick one relevant subreddit, read its current self-promotion rules, then contribute the post with the author's affiliation disclosed. Do not mass-post.

## Awesome-list research (checked December 19, 2026)

- **Potential best fit:** https://github.com/punkpeye/awesome-mcp-devtools under *Testing Tools*. Their [CONTRIBUTING.md](https://github.com/punkpeye/awesome-mcp-devtools/blob/main/CONTRIBUTING.md) requires a fork, a feature branch, and a PR; format entries consistently. AgentFault is **not a full MCP tester**, so the entry must identify it as a recorded tool-call argument checker, not an MCP conformance checker. Inclusion is entirely the maintainer's decision.
- **Not yet eligible:** https://github.com/benchflow-ai/awesome-evals explicitly says tools require some evidence of **external users**. AgentFault had zero stars and no external adoption at launch, so do **not** submit prematurely.
- **Poor fit:** https://github.com/tugkanboz/awesome-ai-testing requires tools that use AI/LLMs as a *core feature*. AgentFault is a deterministic rule-based tester that does not call an AI model, so don't represent it as an AI-powered testing tool.

Potential entry for *awesome-mcp-devtools*, subject to maintainer review and contribution rules:

```markdown
- [AgentFault](https://github.com/rioriorooo123/AgentFault) 🐍 - Offline Python checks for recorded AI-agent tool calls, including optional JSON Schema validation of MCP-style tool arguments; not a live MCP server or protocol tester.
```

**Action:** Manually fork the list repository, add one honest entry in its Testing Tools section, and submit a pull request if the maintainers deem the scope suitable. The connected GitHub App has no fork operation or write access to that external repository; no PR has been submitted.

## What not to claim

AgentFault is not a live AI-agent benchmark, LLM quality judge, automatic trace recorder, production-security scanner, MCP server, or full MCP compliance tester. Adapters cannot sanitize real traces automatically.

Do not purchase stars, exchange stars, fabricate metrics, or submit the same link repeatedly.
