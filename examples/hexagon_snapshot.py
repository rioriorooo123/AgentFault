"""Convert a recorded Hexagon 0.3.0 tool ledger to AgentFault generic events."""
from __future__ import annotations

from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from hexagon import Hexagon


def export_run(client: Hexagon, run_id: str, labels: dict[tuple[str, str], str]) -> dict:
    """Read an existing run once, outside the offline test runner."""
    return to_events(client.tool_calls(run_id), labels)


def to_events(recording: dict, labels: dict[tuple[str, str], str]) -> dict:
    """Export only public labels and known outcomes. Preserve recorded order."""
    if not isinstance(recording, dict) or not isinstance(recording.get("calls"), list):
        raise ValueError("Expected a Hexagon tool-call snapshot")
    if any(not isinstance(label, str) or not label.strip() for label in labels.values()):
        raise ValueError("Missing public tool label")
    if len(set(labels.values())) != len(labels):
        raise ValueError("Give each operation a distinct public label")

    events = []
    seen = set()
    for call in recording["calls"]:
        if not isinstance(call, dict) or not all(
            isinstance(call.get(k), str) and call[k].strip() for k in ("id", "binding", "operation")
        ):
            raise ValueError("Invalid tool-call record")
        if call["id"] in seen:
            raise ValueError("Duplicate call ID in a single snapshot")
        seen.add(call["id"])
        key = (call["binding"], call["operation"])
        if key not in labels:
            raise ValueError("Unmapped operation in snapshot")
        # A successful result can omit isError. An unresolved write can look identical.
        if call.get("state") != "completed":
            raise ValueError("Unresolved tool call: check the original run before exporting again")
        if "is_error" not in call or (call["is_error"] is not None and type(call["is_error"]) is not bool):
            raise ValueError("Invalid result flag")
        events.append({
            "type": "tool_call",
            "tool": labels[key],
            "arguments": {},
            "status": "error" if call["is_error"] else "ok",
        })
    return {"events": events}
