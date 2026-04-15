"""The reflection-loop budget — 3 attempts, no more."""

from __future__ import annotations

import importlib.util
from pathlib import Path


def _load_budget():
    path = (
        Path(__file__).resolve().parents[2]
        / "skills"
        / "ecological-hypothesis-evaluator"
        / "scripts"
        / "loop_budget.py"
    )
    spec = importlib.util.spec_from_file_location("loop_budget", path)
    assert spec and spec.loader
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def test_budget_exhausts_at_three():
    mod = _load_budget()
    b = mod.LoopBudget()
    assert b.can_retry()
    b.record("qa-qc-guardian", "relax rule", "retry")
    b.record("spatiotemporal-join-planner", "widen window", "retry")
    assert b.can_retry()
    b.record("product-discovery", "add canopy height", "retry")
    assert b.exhausted()
    assert not b.can_retry()
    assert b.summary()["attempts"] == 3


def test_budget_history_is_ordered():
    mod = _load_budget()
    b = mod.LoopBudget()
    b.record("a", "x", "o1")
    b.record("b", "y", "o2")
    summary = b.summary()
    assert [h["skill"] for h in summary["history"]] == ["a", "b"]
    assert summary["history"][0]["attempt"] == 1
