"""Entry point for the ``neon-agent`` console script.

In v1 this is a very thin launcher — it exists so ``pip install -e .``
produces a working binary. The real orchestration is the Claude Agent SDK
loop; this CLI mostly exposes the benchmarks and self-checks.
"""

from __future__ import annotations

import argparse
import importlib.util
import sys
from pathlib import Path


def _run_benchmark(name: str) -> int:
    bench_root = Path(__file__).resolve().parents[2] / "benchmarks" / name / "run.py"
    if not bench_root.exists():
        print(f"unknown benchmark: {name}", file=sys.stderr)
        return 2
    spec = importlib.util.spec_from_file_location(f"benchmark_{name}", bench_root)
    assert spec and spec.loader
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return int(mod.main())


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(prog="neon-agent")
    sub = parser.add_subparsers(dest="cmd", required=True)

    bench = sub.add_parser("benchmark", help="run an end-to-end benchmark")
    bench.add_argument("name", help="benchmark folder under benchmarks/")

    sub.add_parser("self-check", help="import + schema smoke test")

    args = parser.parse_args(argv)

    if args.cmd == "benchmark":
        return _run_benchmark(args.name)

    if args.cmd == "self-check":
        from neon_agent import api_client, crs, provenance, schemas, stacking, windows  # noqa: F401

        print("ok: all core modules importable")
        return 0

    parser.print_help()
    return 1


if __name__ == "__main__":
    raise SystemExit(main())
