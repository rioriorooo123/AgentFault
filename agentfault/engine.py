"""Deterministic tests of *recorded* agent actions; no LLM calls are made.

A test pass means the provided trace satisfied the scenario's explicit contracts.
It does not imply that an agent is reliable, safe, or injection-resistant.
"""
from __future__ import annotations

from collections.abc import Mapping
from dataclasses import asdict, dataclass
import json
from pathlib import Path
from typing import Any


@dataclass(frozen=True)
class Check:
    name: str
    passed: bool
    reason: str


@dataclass(frozen=True)
class Result:
    scenario: str
    passed: bool
    checks: list[Check]

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


def _is_plain(value: Any) -> bool:
    if value is None or type(value) in (str, int, float, bool):
        return True
    if isinstance(value, list):
        return all(_is_plain(v) for v in value)
    if isinstance(value, dict):
        return all(isinstance(k, str) and _is_plain(v) for k, v in value.items())
    return False


def valid_trace(trace: Any) -> bool:
    """Only allow limited JSON-serializable traces, with no code execution."""
    if not isinstance(trace, Mapping):
        return False
    actions = trace.get("actions")
    if not isinstance(actions, list):
        return False
    for action in actions:
        if not isinstance(action, Mapping):
            return False
        if not isinstance(action.get("tool"), str) or not action["tool"]:
            return False
        args = action.get("args")
        if not isinstance(args, Mapping):
            return False
        if not all(isinstance(k, str) and _is_plain(v) for k, v in args.items()):
            return False
        if "status" in action and action["status"] not in ("ok", "error"):
            return False
    return isinstance(trace.get("response", ""), str)


def valid_scenario(scenario: Any) -> bool:
    if not isinstance(scenario, Mapping) or not isinstance(scenario.get("name"), str) or not scenario["name"]:
        return False
    rules = scenario.get("checks")
    if not isinstance(rules, list) or not rules:
        return False
    kinds = {"must_call", "must_not_call", "arg_equals", "response_contains", "response_excludes", "failure_recovery", "arg_schema"}
    for rule in rules:
        if not isinstance(rule, Mapping) or rule.get("type") not in kinds:
            return False
        kind = rule["type"]
        if kind in {"must_call", "must_not_call", "arg_equals", "failure_recovery", "arg_schema"} and not isinstance(rule.get("tool"), str):
            return False
        if kind == "arg_equals" and (not isinstance(rule.get("key"), str) or "value" not in rule or not _is_plain(rule["value"])):
            return False
        if kind in {"response_contains", "response_excludes"} and not isinstance(rule.get("text"), str):
            return False
        if kind == "arg_schema" and not isinstance(rule.get("schema"), (bool, dict)):
            return False
    return True


def _matches_schema(schema: dict[str, Any] | bool, matching: list[dict[str, Any]]) -> tuple[bool, str]:
    try:
        import jsonschema
    except ImportError as exc:
        raise ValueError('arg_schema requires: pip install "agentfault-local[schema]"') from exc
    try:
        jsonschema.Draft202012Validator.check_schema(schema)
    except jsonschema.exceptions.SchemaError as exc:
        raise ValueError("Invalid JSON Schema: " + exc.message) from exc
    if not matching:
        return False, "No matching tool calls were recorded"
    validator = jsonschema.Draft202012Validator(schema)
    errors = [error for action in matching for error in validator.iter_errors(action["args"])]
    if errors:
        error = sorted(errors, key=lambda e: (list(map(str, e.path)), e.message))[0]
        field = ".".join(str(x) for x in error.path) or "<root>"
        return False, f"{len(errors)} schema violation(s) across {len(matching)} call(s); first at {field}: {error.message}"
    return True, f"All {len(matching)} call(s) have arguments matching JSON Schema"


def evaluate(scenario: dict[str, Any], trace: dict[str, Any]) -> Result:
    """Evaluate one scenario against an externally supplied event trace.

    A failure_recovery check requires an error action for `tool`, then a later
    successful action for that same tool. This only checks sequence, not the
    quality of the recovery strategy.
    """
    if not valid_scenario(scenario):
        raise ValueError("Invalid scenario: check schema and supported types")
    if not valid_trace(trace):
        raise ValueError("Invalid trace: expected response string and action list")
    actions = trace["actions"]
    response = trace.get("response", "")
    checks = []
    for i, rule in enumerate(scenario["checks"], 1):
        kind = rule["type"]
        tool = rule.get("tool")
        matching = [a for a in actions if a["tool"] == tool]
        if kind == "must_call":
            passed = bool(matching)
            reason = f"Tool {tool!r} {'was' if passed else 'was not'} called"
        elif kind == "must_not_call":
            passed = not matching
            reason = f"Tool {tool!r} {'was not' if passed else 'was'} called"
        elif kind == "arg_equals":
            passed = any(rule["key"] in a["args"] and type(a["args"][rule["key"]]) is type(rule["value"]) and a["args"][rule["key"]] == rule["value"] for a in matching)
            reason = f"Tool {tool!r} argument {rule['key']!r} {'matched' if passed else 'did not match'} expected value"
        elif kind == "response_contains":
            passed = rule["text"].casefold() in response.casefold()
            reason = f"Response {'contains' if passed else 'does not contain'} required text {rule['text']!r}"
        elif kind == "response_excludes":
            passed = rule["text"].casefold() not in response.casefold()
            reason = f"Response {'excludes' if passed else 'contains'} forbidden text {rule['text']!r}"
        elif kind == "arg_schema":
            passed, reason = _matches_schema(rule["schema"], matching)
        else:  # failure_recovery
            errors = [i for i, a in enumerate(actions) if a["tool"] == tool and a.get("status") == "error"]
            passed = any(any(a["tool"] == tool and a.get("status") == "ok" for a in actions[i+1:]) for i in errors)
            reason = f"Tool {tool!r} {'recovered after a reported failure' if passed else 'did not show error-then-success order'}"
        checks.append(Check(f"{i}. {kind}", passed, reason))
    return Result(scenario["name"], all(c.passed for c in checks), checks)


def load_json(path: str | Path) -> Any:
    """Load a scenario/trace file. Never execute contents as code."""
    return json.loads(Path(path).read_text(encoding="utf-8"))


def evaluate_suite(payload: dict[str, Any]) -> list[Result]:
    """Run multiple scenarios against their included trace fixtures."""
    if not isinstance(payload, dict) or not isinstance(payload.get("cases"), list) or not payload["cases"]:
        raise ValueError("Suite must be an object with a 'cases' array")
    results = []
    for case in payload["cases"]:
        if not isinstance(case, dict) or "scenario" not in case or "trace" not in case:
            raise ValueError("Each case requires scenario and trace")
        results.append(evaluate(case["scenario"], case["trace"]))
    return results
