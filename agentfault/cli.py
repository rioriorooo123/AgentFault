"""CLI for deterministic trace evaluation and read-only trace conversion."""
from __future__ import annotations
import argparse
import json
from pathlib import Path
from .engine import evaluate_suite, load_json
from .adapters import normalize_events

def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Offline checks for recorded AI agent tool-call traces")
    parser.add_argument("suite", type=Path, nargs="?", help="Path to JSON suite")
    parser.add_argument("--json-out", type=Path, help="Write machine-readable JSON results")
    parser.add_argument("--convert", type=Path, help="Read an exported event stream and normalize it")
    parser.add_argument("--adapter", choices=["generic", "openai-chat"], default="generic")
    args = parser.parse_args(argv)
    try:
        if args.convert:
            if args.suite:
                parser.error("Specify --convert OR suite, not both")
            converted = json.dumps(normalize_events(load_json(args.convert), args.adapter), indent=2) + "\n"
            if args.json_out:
                args.json_out.write_text(converted, encoding="utf-8")
            else:
                print(converted, end="")
            return 0
        if not args.suite:
            parser.error("suite is required unless --convert is specified")
        results = evaluate_suite(load_json(args.suite))
    except (ValueError, OSError) as err:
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
