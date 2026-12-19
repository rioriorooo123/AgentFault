"""Integration tests for optional JSON Schema assertions and trace adapters."""
from pathlib import Path
import json
import pytest
from agentfault.adapters import normalize_events
from agentfault.engine import evaluate, evaluate_suite, load_json, valid_trace
from agentfault.cli import main

ROOT = Path(__file__).resolve().parents[1]

def test_schema_example_passes():
    assert evaluate_suite(load_json(ROOT / "examples/mcp-schema.json"))[0].passed

def test_schema_nested_type_error():
    suite = load_json(ROOT / "examples/mcp-schema.json")
    suite["cases"][0]["trace"]["actions"][0]["args"]["limit"] = "three"
    result = evaluate_suite(suite)[0]
    assert not result.passed
    assert "schema violation" in result.checks[1].reason

def test_schema_rejects_missing_call():
    suite = load_json(ROOT / "examples/mcp-schema.json")
    suite["cases"][0]["trace"]["actions"] = []
    assert not evaluate_suite(suite)[0].passed

def test_invalid_schema_is_error():
    scenario = {"name": "bad", "checks": [{"type": "arg_schema", "tool": "x", "schema": {"type": "nonexistent"}}]}
    with pytest.raises(ValueError, match="Invalid JSON Schema"):
        evaluate(scenario, {"actions": [{"tool": "x", "args": {}}]})

def test_generic_adapter():
    trace = normalize_events(load_json(ROOT / "examples/generic-events.json"))
    assert trace["actions"][0]["tool"] == "search"
    assert trace["response"].startswith("Source:")

def test_chat_adapter():
    trace = normalize_events(load_json(ROOT / "examples/openai-chat-recorded.json"), "openai-chat")
    assert trace["actions"][0]["args"]["query"] == "birds"
    assert trace["response"] == "Source: fictional demo"

def test_chat_error_marked():
    source = load_json(ROOT / "examples/openai-chat-recorded.json")
    source["messages"][1]["is_error"] = True
    assert normalize_events(source, "openai-chat")["actions"][0]["status"] == "error"

def test_bad_chat_arguments():
    source = load_json(ROOT / "examples/openai-chat-recorded.json")
    source["messages"][0]["tool_calls"][0]["function"]["arguments"] = "NOT JSON"
    with pytest.raises(ValueError, match="not valid JSON"):
        normalize_events(source, "openai-chat")

def test_cli_converter(capsys):
    assert main(["--convert", str(ROOT / "examples/generic-events.json")]) == 0
    assert "bird migrations" in capsys.readouterr().out

def test_arg_equals_strict_boolean():
    scenario = {"name": "strict", "checks": [{"type": "arg_equals", "tool": "test", "key": "value", "value": True}]}
    assert not evaluate(scenario, {"actions": [{"tool": "test", "args": {"value": 1}}]}).passed

def test_nested_json_accepted():
    assert valid_trace({"actions": [{"tool": "x", "args": {"a": {"items": [1,2,3]}}}]})

def test_suite_empty_rejected():
    with pytest.raises(ValueError, match="nonempty"):
        evaluate_suite({"cases": []})
