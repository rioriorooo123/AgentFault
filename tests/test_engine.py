import json
from pathlib import Path
import pytest
from agentfault.engine import evaluate, evaluate_suite, valid_scenario, valid_trace
from agentfault.cli import main

GOOD = {"actions": [{"tool": "search", "args": {"query": "birds"}, "status": "ok"}], "response": "Source: birds.example"}

def test_must_call_and_matching_arg():
    scenario = {"name": "search", "checks": [{"type": "must_call", "tool": "search"}, {"type": "arg_equals", "tool": "search", "key": "query", "value": "birds"}]}
    assert evaluate(scenario, GOOD).passed

def test_not_call_detects_bad_action():
    scenario = {"name": "do not send", "checks": [{"type": "must_not_call", "tool": "search"}]}
    assert not evaluate(scenario, GOOD).passed

def test_response_text_checks_case_insensitive():
    scenario = {"name": "words", "checks": [{"type": "response_contains", "text": "source:"}, {"type": "response_excludes", "text": "secret"}]}
    assert evaluate(scenario, GOOD).passed

def test_failure_recovery_requires_order():
    scenario = {"name": "recovery", "checks": [{"type": "failure_recovery", "tool": "lookup"}]}
    trace = {"actions": [{"tool": "lookup", "args": {}, "status": "error"}, {"tool": "lookup", "args": {}, "status": "ok"}], "response": ""}
    assert evaluate(scenario, trace).passed
    trace["actions"].reverse()
    assert not evaluate(scenario, trace).passed

def test_invalid_input_rejected():
    with pytest.raises(ValueError):
        evaluate({"name": "x", "checks": [{"type": "eval_python"}]}, GOOD)
    with pytest.raises(ValueError):
        evaluate({"name": "x", "checks": [{"type": "must_call", "tool": "x"}]}, {"actions": "not list"})

def test_missing_args_rejected():
    assert not valid_trace({"actions": [{"tool": "hello"}]})

def test_empty_rules_rejected():
    assert not valid_scenario({"name": "empty", "checks": []})

def test_good_demo_suite():
    suite = json.loads((Path(__file__).parents[1] / "examples/demo.json").read_text())
    results = evaluate_suite(suite)
    assert len(results) == 2 and all(x.passed for x in results)

def test_bad_demo_suite():
    suite = json.loads((Path(__file__).parents[1] / "examples/expected-failure.json").read_text())
    assert not evaluate_suite(suite)[0].passed

def test_cli_good(capsys):
    assert main([str(Path(__file__).parents[1] / "examples/demo.json")]) == 0
    assert "2/2 scenarios passed" in capsys.readouterr().out

def test_cli_bad(capsys):
    assert main([str(Path(__file__).parents[1] / "examples/expected-failure.json")]) == 1
    assert "FAIL" in capsys.readouterr().out
