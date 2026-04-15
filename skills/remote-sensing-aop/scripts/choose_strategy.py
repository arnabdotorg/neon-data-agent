"""Choose a local-vs-GEE AOP strategy from AOI characteristics.

Usage:
    python skills/remote-sensing-aop/scripts/choose_strategy.py \
        --sites HARV --years 2019 --plots 4
    python skills/remote-sensing-aop/scripts/choose_strategy.py --self-test
"""

from __future__ import annotations

import argparse
import json
import sys
from dataclasses import asdict, dataclass


@dataclass
class Strategy:
    choice: str            # "local" | "gee" | "undecided"
    reason: str
    estimated_tiles: int


def decide(sites: list[str], years: list[int], plots: int) -> Strategy:
    tiles = len(sites) * len(years) * max(1, (plots + 3) // 4)
    if len(sites) > 1 or len(years) > 1 or tiles > 25:
        return Strategy(choice="gee", reason="wide AOI: multi-site/multi-year or many tiles", estimated_tiles=tiles)
    if plots <= 8 and tiles <= 8:
        return Strategy(choice="local", reason="small AOI: single site, single year, few plots", estimated_tiles=tiles)
    return Strategy(choice="undecided", reason="borderline; benchmark both", estimated_tiles=tiles)


def _self_test() -> int:
    assert decide(["HARV"], [2019], 2).choice == "local"
    assert decide(["HARV", "BART"], [2019], 4).choice == "gee"
    assert decide(["HARV"], [2019, 2020, 2021], 4).choice == "gee"
    print("ok: choose_strategy self-test passed")
    return 0


def main(argv: list[str] | None = None) -> int:
    p = argparse.ArgumentParser()
    p.add_argument("--sites", nargs="+")
    p.add_argument("--years", nargs="+", type=int)
    p.add_argument("--plots", type=int, default=1)
    p.add_argument("--self-test", action="store_true")
    args = p.parse_args(argv)

    if args.self_test:
        return _self_test()

    if not (args.sites and args.years):
        p.error("--sites and --years are required unless --self-test")

    s = decide(args.sites, args.years, args.plots)
    json.dump(asdict(s), sys.stdout, indent=2)
    sys.stdout.write("\n")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
