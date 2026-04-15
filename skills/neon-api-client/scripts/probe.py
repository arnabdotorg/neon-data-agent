"""Probe the NEON API client configuration.

Usage:
    python skills/neon-api-client/scripts/probe.py --self-test
    python skills/neon-api-client/scripts/probe.py --live
"""

from __future__ import annotations

import argparse
import sys


def _self_test() -> int:
    from neon_agent.api_client import ATTRIBUTION, NeonApiClient

    client = NeonApiClient(token=None, cache_dir=None)
    headers = client._headers()
    assert headers["X-Attribution"] == ATTRIBUTION
    assert "User-Agent" in headers
    assert "X-API-Token" not in headers, "anonymous client should omit the token header"

    client_with_token = NeonApiClient(token="fake", cache_dir=None)
    assert client_with_token._headers()["X-API-Token"] == "fake"
    print("ok: headers shape is correct in both modes")
    return 0


def _live() -> int:
    from neon_agent.api_client import NeonApiClient

    client = NeonApiClient.from_env()
    sites = client.list_sites()
    print(f"ok: live /sites returned {len(sites)} site records")
    return 0


def main(argv: list[str] | None = None) -> int:
    p = argparse.ArgumentParser()
    p.add_argument("--self-test", action="store_true")
    p.add_argument("--live", action="store_true")
    args = p.parse_args(argv)
    if args.self_test:
        return _self_test()
    if args.live:
        return _live()
    p.print_help()
    return 1


if __name__ == "__main__":
    raise SystemExit(main())
