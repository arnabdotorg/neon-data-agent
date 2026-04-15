"""Emit a structured Cartography Card from free-form hints.

The card is the Librarian's output: a dict with candidate sites, domains,
systems, release, and open questions. Downstream skills consume it as
input.
"""

from __future__ import annotations

import argparse
import json
import re
import sys
from dataclasses import asdict, dataclass, field
from pathlib import Path

SITES_MD = Path(__file__).resolve().parent.parent / "references" / "sites.md"
DOMAINS_MD = Path(__file__).resolve().parent.parent / "references" / "domains.md"

DOMAIN_HINTS = {
    "tundra": ["D18"],
    "arctic": ["D18"],
    "boreal": ["D19"],
    "taiga": ["D19"],
    "tropical": ["D04", "D20"],
    "rainforest": ["D04", "D16", "D20"],
    "desert": ["D14"],
    "sagebrush": ["D15"],
    "great basin": ["D15"],
    "prairie": ["D06", "D09", "D10", "D11"],
    "plains": ["D09", "D10", "D11"],
    "grassland": ["D06", "D09", "D10"],
    "rockies": ["D12", "D13"],
    "pacific northwest": ["D16"],
    "pnw": ["D16"],
    "sierra": ["D17"],
    "chaparral": ["D17"],
    "northeast": ["D01"],
    "new england": ["D01"],
    "southeast": ["D03"],
    "longleaf": ["D03"],
    "appalachian": ["D07"],
}

SYSTEM_HINTS = {
    "TIS": ["flux", "eddy", "tower", "soil moisture", "precipitation", "radiation"],
    "TOS": ["beetle", "tick", "mammal", "bird", "mosquito", "phenology", "plant", "foliar"],
    "AIS": ["discharge", "stream temperature", "dissolved oxygen", "turbidity", "conductance"],
    "AOS": ["macroinvertebrate", "fish", "periphyton", "zooplankton", "water chemistry"],
    "AOP": ["canopy", "lidar", "hyperspectral", "chm", "dem", "imagery", "airborne"],
}


@dataclass
class CartographyCard:
    question: str
    candidate_domains: list[str] = field(default_factory=list)
    candidate_sites: list[str] = field(default_factory=list)
    candidate_systems: list[str] = field(default_factory=list)
    release: str = "RELEASE-2026"
    open_questions: list[str] = field(default_factory=list)


def _load_sites() -> list[dict[str, str]]:
    rows: list[dict[str, str]] = []
    in_table = False
    for line in SITES_MD.read_text().splitlines():
        if line.startswith("| Code"):
            in_table = True
            continue
        if in_table and line.startswith("|---"):
            continue
        if in_table and line.startswith("|"):
            cells = [c.strip() for c in line.strip("|").split("|")]
            if len(cells) >= 4 and cells[0]:
                rows.append({
                    "code": cells[0],
                    "name": cells[1],
                    "domain": cells[2],
                    "type": cells[3],
                })
        elif in_table and not line.strip():
            in_table = False
    return rows


def build_card(question: str) -> CartographyCard:
    q = question.lower()
    card = CartographyCard(question=question)

    # Domains
    matched_domains: list[str] = []
    for hint, domains in DOMAIN_HINTS.items():
        if hint in q:
            for d in domains:
                if d not in matched_domains:
                    matched_domains.append(d)
    # Explicit domain IDs
    for m in re.finditer(r"\b[Dd](\d{2})\b", question):
        d = f"D{m.group(1)}"
        if d not in matched_domains:
            matched_domains.append(d)
    card.candidate_domains = matched_domains

    # Sites
    explicit_sites = re.findall(r"\b([A-Z]{4})\b", question)
    sites = _load_sites()
    known_codes = {s["code"] for s in sites}
    by_code = {s["code"]: s for s in sites}
    candidate_sites = [s for s in explicit_sites if s in known_codes]
    if not candidate_sites and matched_domains:
        candidate_sites = [s["code"] for s in sites if s["domain"] in matched_domains]
    card.candidate_sites = candidate_sites

    # Derive domains from explicit sites when hints didn't match anything.
    for code in candidate_sites:
        dom = by_code.get(code, {}).get("domain")
        if dom and dom not in card.candidate_domains:
            card.candidate_domains.append(dom)

    # Systems
    for system, keywords in SYSTEM_HINTS.items():
        if any(k in q for k in keywords):
            card.candidate_systems.append(system)

    # Open questions
    if not card.candidate_sites:
        card.open_questions.append("No candidate sites matched — user must clarify geography.")
    if not card.candidate_systems:
        card.open_questions.append("No collection system hint found — ask user which measurement family.")

    return card


def main(argv: list[str] | None = None) -> int:
    p = argparse.ArgumentParser()
    p.add_argument("question", nargs="?", help="free-form user question")
    p.add_argument("--self-test", action="store_true")
    args = p.parse_args(argv)

    if args.self_test:
        card = build_card("Ground beetle abundance at HARV vs precipitation 2018-2022")
        assert "HARV" in card.candidate_sites
        assert "TOS" in card.candidate_systems
        assert "D01" in card.candidate_domains
        print("ok: cartography self-test passed")
        return 0

    if not args.question:
        p.error("question is required unless --self-test")

    card = build_card(args.question)
    json.dump(asdict(card), sys.stdout, indent=2)
    sys.stdout.write("\n")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
