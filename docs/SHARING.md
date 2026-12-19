# Sharing AgentFault — draft launch material

**These are drafts, not published posts.** Check current CI results and community rules before sharing. Do not claim AgentFault tests live agents or provides full MCP protocol certification.

## Show HN draft

**Title:** Show HN: AgentFault – offline, deterministic tests for recorded AI agent tool calls

**Body:**

I made AgentFault because agent demos often work once without making tool selection, argument correctness, and unauthorized calls easy to test repeatedly.

AgentFault is a small MIT-licensed Python CLI for explicit checks against recorded JSON tool-call traces. It can assert tool presence or absence, validate arguments against JSON Schema, verify response substrings, and check recorded error-then-success sequences. There's also an optional local dashboard and read-only import examples for generic events and recorded Chat Completions tool calls.

No model keys or paid API access are needed. It does not execute agents or claim to detect every failure.

Repository and reproducible demo: https://github.com/rioriorooo123/AgentFault

I would appreciate feedback on useful adapters and real failure cases that deterministic fixtures should cover.

## Reddit draft

**Title:** I built an offline Python tool to test recorded AI agent calls (MIT, no API keys)

AgentFault is a local CLI that checks supplied JSON traces for required/forbidden tool calls, wrong arguments, JSON Schema violations, and recorded error/retry ordering. It includes synthetic examples and a local Streamlit results view.

Repo: https://github.com/rioriorooo123/AgentFault

It's not a live agent evaluator or security certification. Curious which agent framework trace formats would be most useful to support next.

## Awesome lists

Identify an actively maintained relevant list, read its current contributor rules, then submit **one thoughtful PR** after verifying actual fit and implemented features. No third-party submission has occurred yet.

**Never** buy stars, post deceptive benchmarks, mass-post, or circumvent subreddit/self-promotion rules.
