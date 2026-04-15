"""Smoke-test the console entry point."""

from __future__ import annotations

from neon_agent.cli import main


def test_self_check_exits_zero():
    assert main(["self-check"]) == 0
