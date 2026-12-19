"""Read-only normalization of selected exported agent event formats.

No agents or tools are executed. Sanitization of secrets is the user's
responsibility: never commit sensitive transcripts to public repositories.
"""
from __future__ import annotations
from typing import Any
import json

def normalize_events(payload: Any, adapter: str = "generic") -> dict[str, Any]:
    """Convert documented, *recorded* event formats into AgentFault traces."""
    if adapter == "generic":
        if not isinstance(payload, dict) or not isinstance(payload.get("events"), list):
            raise ValueError("generic adapter needs an 'events' array")
        actions = []
        response = ""
        for event in payload["events"]:
            if not isinstance(event, dict):
                raise ValueError("Event must be an object")
            if event.get("type") == "tool_call":
                tool = event.get("tool")
                args = event.get("arguments", {})
                status = event.get("status", "ok")
                if not isinstance(tool, str) or not tool or not isinstance(args, dict) or status not in ("ok", "error"):
                    raise ValueError("Invalid generic tool event")
                actions.append({"tool": tool, "args": args, "status": status})
            elif event.get("type") == "final":
                if not isinstance(event.get("content"), str):
                    raise ValueError("Final content must be text")
                response = event["content"]
        return {"actions": actions, "response": response}
    if adapter == "openai-chat":
        if not isinstance(payload, dict) or not isinstance(payload.get("messages"), list):
            raise ValueError("openai-chat adapter needs a 'messages' array")
        actions = []
        response = ""
        by_id = {}
        for message in payload["messages"]:
            if not isinstance(message, dict):
                raise ValueError("Message must be an object")
            if message.get("role") == "assistant":
                for call in message.get("tool_calls", []) or []:
                    fn = call.get("function", {})
                    try:
                        args = json.loads(fn.get("arguments", "{}"))
                    except (TypeError, ValueError) as exc:
                        raise ValueError("Tool arguments are not valid JSON") from exc
                    if not isinstance(args, dict):
                        raise ValueError("Tool arguments must be a JSON object")
                    action = {"tool": fn.get("name"), "args": args, "status": "ok"}
                    actions.append(action)
                    if call.get("id"):
                        by_id[call["id"]] = action
                if isinstance(message.get("content"), str):
                    response = message["content"]
            elif message.get("role") == "tool" and message.get("tool_call_id") in by_id:
                if message.get("is_error") is True:
                    by_id[message["tool_call_id"]]["status"] = "error"
        return {"actions": actions, "response": response}
    raise ValueError("Unknown adapter: " + adapter)
