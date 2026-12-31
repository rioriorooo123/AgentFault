import json
from pathlib import Path
from types import SimpleNamespace

import pytest

from agentfault.adapters import normalize_events
from agentfault.cli import main
from agentfault.engine import evaluate, valid_trace
from examples.hexagon_snapshot import export_run, to_events

LABELS = {("reports", "write"): "save_report"}
FIXTURE = Path(__file__).resolve().parents[1] / "examples/hexagon-recorded.json"


def test_read_once_and_replay_offline(tmp_path, capsys):
    reads = []

    def read(run_id):
        reads.append(run_id)
        data = json.loads(FIXTURE.read_text())
        data["calls"][0]["resolution"] = {"evidence": "private"}
        return data

    events = export_run(SimpleNamespace(tool_calls=read), "one", LABELS)
    assert reads == ["one"]
    assert events == {"events": [
        {"type": "tool_call", "tool": "save_report", "arguments": {}, "status": status}
        for status in ("error", "ok")
    ]}
    path = tmp_path / "events.json"
    path.write_text(json.dumps(events))
    assert main(["--convert", str(path)]) == 0
    converted = json.loads(capsys.readouterr().out)
    assert valid_trace(converted)
    assert converted == normalize_events(events)
    assert converted["response"] == ""
    check = {"type": "failure_recovery", "tool": "save_report"}
    scenario = {"name": "Report saved on retry", "checks": [check]}
    assert evaluate(scenario, converted).passed
    converted["actions"].reverse()
    assert not evaluate(scenario, converted).passed


@pytest.mark.parametrize("change", [
    {"state": "unknown"}, {"state": "waiting_approval"}, {"state": "running"},
    {"is_error": 0}, {"is_error": "false"}, {"id": ""}, {"operation": "other"},
])
def test_reject_whole_snapshot_without_disclosing_input(change):
    data = json.loads(FIXTURE.read_text())
    data["calls"][1].update(change)
    with pytest.raises(ValueError) as err:
        to_events(data, LABELS)
    assert "fictional order" not in str(err.value)


def test_preserve_distinct_calls_and_reject_bad_evidence():
    data = json.loads(FIXTURE.read_text())
    first, second = data["calls"]
    first["is_error"] = False
    assert [e["status"] for e in to_events(data, LABELS)["events"]] == ["ok", "ok"]
    with pytest.raises(ValueError, match="Duplicate"):
        to_events({"calls": [first, first]}, LABELS)
    del second["is_error"]
    with pytest.raises(ValueError, match="flag"):
        to_events(data, LABELS)
    with pytest.raises(ValueError, match="distinct"):
        to_events(data, {**LABELS, ("other", "write"): "save_report"})
