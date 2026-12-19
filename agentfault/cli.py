"""CLI for offline deterministic trace evaluation."""
from __future__ import annotations
import argparse
from dataclasses import asdict
import json
from pathlib import Path
from .engine import evaluate_suite, load_json


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Offline checks for recorded AI agent tool-call traces")
    parser.add_argument("suite", type=Path, help="Path to a JSON suite")
    parser.add_argument("--json-out", type=Path, help="Write machine-readable results")
    args = parser.parse_args(argv)
    try:
        results = evaluate_suite(load_json(args.suite))
    except (ValueError, OSError, json.JSONDecodeError) as err:
        parser.exit(2, f"agentfault: {err}\n")
    for result in results:
        print(f"{'PASS' if result.passed else 'FAIL'} {result.scenario}")
        for check in result.checks:
            print(f"  {'✓' if check.passed else '✗'} {check.name}: {check.reason}")
    if args.json_out:
        args.json_out.write_text(json.dumps({"results": [r.to_dict() for r in results]}, indent=2) + "\n", encoding="utf-8")
    print(f"{sum(r.passed for r in results)}/{len(results)} scenarios passed")
    return 0 if all(r.passed for r in results) else 1


if __name__ == "__main__":
    raise SystemExit(main())
