"""Suggest candidate covariates for a target variable phrase.

A cheap lookup, not an ontology. Its job is to prompt the LLM's
ecological reasoning when a model returns a weak or implausible effect,
not to dictate the answer.

Usage:
    python skills/ecological-hypothesis-evaluator/scripts/covariate_suggester.py "ground beetle abundance"
    python skills/ecological-hypothesis-evaluator/scripts/covariate_suggester.py --self-test
"""

from __future__ import annotations

import argparse
import json
import re
import sys


# target phrase keyword → suggested covariates. Keep this list short;
# the evaluator uses it as a prompt, not an answer.
_SUGGESTIONS: dict[str, list[dict[str, str]]] = {
    "beetle": [
        {"covariate": "precipitation (lead-up)", "source": "Daymet via cross-repo-federation"},
        {"covariate": "soil moisture", "source": "DP1.00094.001 (TIS)"},
        {"covariate": "litter depth", "source": "DP1.10033.001 (TOS litterfall)"},
        {"covariate": "canopy height", "source": "DP3.30015.001 (AOP CHM)"},
        {"covariate": "elevation", "source": "DP3.30024.001 (AOP DEM)"},
    ],
    "tick": [
        {"covariate": "temperature lead-up", "source": "Daymet"},
        {"covariate": "humidity / VPD", "source": "DP1.00098.001 or Daymet"},
        {"covariate": "leaf area index / canopy", "source": "AOP CHM or MODIS"},
    ],
    "small mammal": [
        {"covariate": "NDVI lead-up", "source": "MODIS via cross-repo-federation"},
        {"covariate": "canopy height", "source": "DP3.30015.001"},
        {"covariate": "precipitation lead-up", "source": "Daymet"},
    ],
    "bird": [
        {"covariate": "canopy height", "source": "DP3.30015.001"},
        {"covariate": "land cover", "source": "MODIS / NLCD via GEE"},
        {"covariate": "disturbance history", "source": "MTBS fire perimeters"},
    ],
    "plant phenology": [
        {"covariate": "accumulated GDD", "source": "Daymet"},
        {"covariate": "photoperiod", "source": "derive from lat/lon"},
    ],
    "dissolved oxygen": [
        {"covariate": "stream temperature lead-up", "source": "DP1.20053.001"},
        {"covariate": "discharge", "source": "DP4.00130.001 or USGS NWIS"},
    ],
    "discharge": [
        {"covariate": "precipitation lead-up", "source": "Daymet"},
        {"covariate": "antecedent soil moisture", "source": "DP1.00094.001"},
    ],
    "canopy height": [
        {"covariate": "topographic wetness index", "source": "derive from DP3.30024.001"},
        {"covariate": "fire disturbance", "source": "MTBS"},
    ],
    "nee": [
        {"covariate": "air temperature", "source": "DP1.00002.001 or Daymet"},
        {"covariate": "soil moisture", "source": "DP1.00094.001"},
        {"covariate": "VPD", "source": "derive from air temp + humidity"},
    ],
    "carbon flux": [
        {"covariate": "air temperature", "source": "DP1.00002.001"},
        {"covariate": "PAR", "source": "DP1.00014.001"},
    ],
}


def suggest(phrase: str) -> list[dict[str, str]]:
    phrase = phrase.lower()
    hits: list[dict[str, str]] = []
    seen: set[tuple[str, str]] = set()
    for key, covs in _SUGGESTIONS.items():
        if re.search(rf"\b{re.escape(key)}\b", phrase):
            for cov in covs:
                tag = (cov["covariate"], cov["source"])
                if tag not in seen:
                    seen.add(tag)
                    hits.append(cov)
    return hits


def _self_test() -> int:
    s = suggest("ground beetle abundance at HARV")
    assert any("precipitation" in c["covariate"] for c in s)
    assert any("canopy height" in c["covariate"] for c in s)

    s2 = suggest("dissolved oxygen in a montane stream")
    assert any("discharge" in c["covariate"] for c in s2)

    s3 = suggest("mystery process")
    assert s3 == []
    print("ok: covariate_suggester self-test passed")
    return 0


def main(argv: list[str] | None = None) -> int:
    p = argparse.ArgumentParser()
    p.add_argument("phrase", nargs="?")
    p.add_argument("--self-test", action="store_true")
    args = p.parse_args(argv)

    if args.self_test:
        return _self_test()

    if not args.phrase:
        p.error("phrase is required unless --self-test")

    json.dump(suggest(args.phrase), sys.stdout, indent=2)
    sys.stdout.write("\n")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
