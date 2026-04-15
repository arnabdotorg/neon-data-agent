"""End-to-end synthetic run of the Beetles × Daymet benchmark.

This is the big one: it exercises the full pipeline (stack → QA →
schema → Daymet → window join → schema → model → provenance) using the
synthetic data paths in run.py. No network required.
"""

from __future__ import annotations

import importlib.util
import json
import sys
from pathlib import Path


def _load_run():
    path = Path(__file__).resolve().parents[2] / "benchmarks" / "beetles_harv_daymet" / "run.py"
    spec = importlib.util.spec_from_file_location("benchmark_run", path)
    assert spec and spec.loader
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def _load_eval():
    path = Path(__file__).resolve().parents[2] / "benchmarks" / "beetles_harv_daymet" / "eval.py"
    spec = importlib.util.spec_from_file_location("benchmark_eval", path)
    assert spec and spec.loader
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def test_benchmark_synth_passes_all_checks():
    run_mod = _load_run()
    # Use the synthetic path (default).
    rc = run_mod.main([])
    assert rc == 0

    eval_mod = _load_eval()
    passed, checks = eval_mod.run_checks()
    failures = [c for c in checks if not c["ok"]]
    assert passed, f"failed checks: {json.dumps(failures, indent=2, default=str)}"
