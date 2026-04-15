"""A tiny in-process loop budget, shared across recovery attempts.

Policy: **3 attempts maximum** on any single hypothesis before the
evaluator terminates the run and emits a failed provenance report.

Other skills consult this helper to decide whether to keep retrying.

Usage:
    python skills/ecological-hypothesis-evaluator/scripts/loop_budget.py --self-test
"""

from __future__ import annotations

import argparse
import json
import sys
from dataclasses import dataclass, field

MAX_ATTEMPTS = 3


@dataclass
class LoopBudget:
    max_attempts: int = MAX_ATTEMPTS
    attempts: int = 0
    history: list[dict] = field(default_factory=list)

    def record(self, skill: str, change: str, outcome: str) -> None:
        self.attempts += 1
        self.history.append({"attempt": self.attempts, "skill": skill, "change": change, "outcome": outcome})

    def can_retry(self) -> bool:
        return self.attempts < self.max_attempts

    def exhausted(self) -> bool:
        return not self.can_retry()

    def summary(self) -> dict:
        return {
            "attempts": self.attempts,
            "max": self.max_attempts,
            "exhausted": self.exhausted(),
            "history": self.history,
        }


def _self_test() -> int:
    b = LoopBudget()
    assert b.can_retry()
    b.record("qa-qc-guardian", "relax flag rule", "ValidationError again")
    b.record("spatiotemporal-join-planner", "widen window to 60d", "poor fit")
    b.record("product-discovery", "add canopy height", "success")
    assert b.exhausted()
    assert not b.can_retry()
    assert len(b.history) == 3
    print("ok: loop_budget enforces 3-attempt cap")
    return 0


def main(argv: list[str] | None = None) -> int:
    p = argparse.ArgumentParser()
    p.add_argument("--self-test", action="store_true")
    args = p.parse_args(argv)

    if args.self_test:
        return _self_test()

    # CLI is not really meaningful — this module is imported.
    json.dump({"max_attempts": MAX_ATTEMPTS}, sys.stdout, indent=2)
    sys.stdout.write("\n")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
