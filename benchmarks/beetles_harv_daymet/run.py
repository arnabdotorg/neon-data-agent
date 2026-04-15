"""End-to-end run of the Beetles × Daymet benchmark.

This script is the deterministic harness the ``neon-agent benchmark``
CLI invokes. It does not call the Claude Agent SDK directly — it runs
the same skill scripts the agent would invoke, so it exercises the
shared library and the skill bundles end-to-end.

For CI and the ``--self-test`` path we use the synthetic Daymet adapter
and a synthetic beetle frame so the test is network-free and fast.
Production runs (``--live``) call the real NEON API and the real Daymet
web service.

Usage:
    python benchmarks/beetles_harv_daymet/run.py                 # synthetic
    python benchmarks/beetles_harv_daymet/run.py --live          # network
    python benchmarks/beetles_harv_daymet/run.py --self-test     # import/smoke
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path


BENCH_DIR = Path(__file__).resolve().parent
OUT_DIR = BENCH_DIR / "out"

PRODUCT_ID = "DP1.10022.001"
PRODUCT_NAME = "Ground beetles sampled from pitfall traps"
RELEASE = "RELEASE-2026"
SITE = "HARV"
HARV_LAT = 42.5369
HARV_LON = -72.1727
START = "2018-01-01"
END = "2022-12-31"
WINDOW_DAYS = 30
SENSITIVITY_WINDOW_DAYS = 60


def _synth_beetles():
    """Build a tiny synthetic beetle bout frame that the real pipeline can chew on."""
    import numpy as np
    import pandas as pd

    rng = np.random.default_rng(0)
    bouts = []
    for year in range(2018, 2023):
        for month in (6, 7, 8):
            bout = f"HARV.{year}.{month:02d}.bout01"
            for plot in ("HARV_013", "HARV_014", "HARV_015"):
                bouts.append(
                    {
                        "siteID": "HARV",
                        "domainID": "D01",
                        "plotID": plot,
                        "boutID": bout,
                        "collectDate": pd.Timestamp(f"{year}-{month:02d}-15"),
                        "taxonID": "CARAUR",
                        "scientificName": "Carabus auratus",
                        "individualCount": int(max(0, rng.poisson(6))),
                        "decimalLatitude": HARV_LAT,
                        "decimalLongitude": HARV_LON,
                        "finalQF": 0,
                        "sampleCondition": rng.choice(["OK", "OK", "OK", "notOK"]),
                        "identificationQualifier": "",
                    }
                )
    return pd.DataFrame(bouts)


def _apply_qa(df):
    """Beetle product uses sampleCondition instead of finalQF as the primary gate."""
    import pandas as pd  # noqa: F401

    excluded_mask = df["sampleCondition"] != "OK"
    return df[~excluded_mask].copy(), df[excluded_mask].copy()


def _fit_negbin(fused):
    """Fit individualCount ~ precip_mm_sum with a negative-binomial GLM if available.

    Falls back to OLS on log(1+count) if statsmodels is not installed. Returns
    (effect, ci_low, ci_high, model_family).
    """
    import numpy as np

    y = fused["individualCount"].astype(float).to_numpy()
    x = fused["precip_mm_sum"].astype(float).to_numpy()
    try:
        import statsmodels.api as sm

        design = sm.add_constant(x)
        glm = sm.GLM(y, design, family=sm.families.NegativeBinomial()).fit()
        beta = glm.params[1]
        ci_low, ci_high = glm.conf_int()[1]
        return float(beta), float(ci_low), float(ci_high), "negbin_glm"
    except ImportError:
        # Simple least-squares on log(1+y).
        xm = x.mean()
        ym = np.log1p(y).mean()
        sxx = float(((x - xm) ** 2).sum())
        if sxx == 0:
            return 0.0, 0.0, 0.0, "degenerate"
        beta = float(((x - xm) * (np.log1p(y) - ym)).sum() / sxx)
        resid = np.log1p(y) - (ym + beta * (x - xm))
        dof = max(1, len(y) - 2)
        se = float((resid.var() / sxx) ** 0.5) / max(1.0, dof**0.5)
        return beta, beta - 1.96 * se, beta + 1.96 * se, "ols_log1p"


def main(argv: list[str] | None = None) -> int:
    p = argparse.ArgumentParser()
    p.add_argument("--live", action="store_true", help="hit the real NEON + Daymet APIs")
    p.add_argument("--self-test", action="store_true")
    args = p.parse_args(argv)

    if args.self_test:
        # Import smoke: make sure the benchmark module loads.
        _ = _synth_beetles()
        print("ok: benchmark imports + synth data constructed")
        return 0

    import pandas as pd

    from neon_agent.crs import to_geodataframe, WGS84  # noqa: F401
    from neon_agent.provenance import (
        ExternalSourceRef,
        ProductRef,
        ProvenanceLogger,
        QCExclusion,
    )
    from neon_agent.schemas import (
        BeetleBoutClean,
        DaymetLeadUpWindow,
        NeonObservationBase,
        enforce,
    )
    from neon_agent.windows import LeadUpSpec, build_lead_up_windows

    # Resolve the scripts directory for the synthetic Daymet adapter.
    daymet_script = BENCH_DIR.parent.parent / "skills" / "cross-repo-federation" / "scripts" / "daymet_adapter.py"
    sys.path.insert(0, str(daymet_script.parent))
    from daymet_adapter import synth as daymet_synth, fetch as daymet_fetch  # type: ignore

    OUT_DIR.mkdir(parents=True, exist_ok=True)

    logger = ProvenanceLogger()
    logger.record_product(
        ProductRef(
            product_id=PRODUCT_ID,
            doi="10.48443/ANTHROPIC-PLACEHOLDER",
            release=RELEASE,
            attribution=(
                f"NEON (National Ecological Observatory Network). {PRODUCT_NAME} "
                f"({PRODUCT_ID}), {RELEASE}. Dataset accessed from "
                f"https://data.neonscience.org and used under CC BY 4.0."
            ),
        )
    )
    logger.record_sites([SITE])
    logger.record_time_range(START, END)

    # ---------------- Librarian + Engineer: fetch beetles ----------------
    if args.live:
        from neon_agent.stacking import load_by_product

        stack = load_by_product(
            product_id=PRODUCT_ID,
            sites=[SITE],
            start_date=START[:7],
            end_date=END[:7],
            release=RELEASE,
        )
        beetles = stack.tables.get("bet_fielddata") or next(iter(stack.tables.values()))
    else:
        beetles = _synth_beetles()

    # ---------------- Engineer: first schema gate -----------------
    beetles = enforce(NeonObservationBase, beetles, label="NeonObservationBase")
    logger.record_schema("NeonObservationBase")

    # ---------------- Skeptic: QA/QC -----------------
    clean, excluded = _apply_qa(beetles)
    logger.record_exclusion(
        QCExclusion(
            product_id=PRODUCT_ID,
            flag_column="sampleCondition",
            reason="sampleCondition != OK",
            excluded_count=int(len(excluded)),
            total_count=int(len(beetles)),
        )
    )

    # ---------------- Engineer: product-specific gate -----------------
    clean = enforce(BeetleBoutClean, clean, label="BeetleBoutClean")
    logger.record_schema("BeetleBoutClean")
    clean.to_parquet(OUT_DIR / "beetles.parquet")
    excluded.to_parquet(OUT_DIR / "beetles.excluded.parquet")

    # ---------------- Engineer: Daymet fetch -----------------
    if args.live:
        daymet = daymet_fetch(SITE, HARV_LAT, HARV_LON, 2018, 2022)
    else:
        daymet = daymet_synth(SITE, HARV_LAT, HARV_LON, 2018, 2022)
    daymet.to_parquet(OUT_DIR / "daymet.parquet")
    logger.record_external(
        ExternalSourceRef(
            name="Daymet v4",
            url="https://daymet.ornl.gov/",
            citation=(
                "Thornton, M.M. et al. (2022). Daymet: Daily Surface Weather Data on a 1-km "
                "Grid for North America, Version 4 R1. ORNL DAAC."
            ),
            version="v4",
        )
    )

    # ---------------- Ecologist: lead-up windows -----------------
    bouts_for_join = clean[["siteID", "boutID", "collectDate"]].drop_duplicates()
    windows = build_lead_up_windows(
        bouts_for_join,
        daymet,
        spec=LeadUpSpec(window_days=WINDOW_DAYS),
        value_cols={"precip_mm": "sum", "tmin_c": "mean", "tmax_c": "mean"},
    )
    windows = enforce(DaymetLeadUpWindow, windows, label="DaymetLeadUpWindow")
    logger.record_schema("DaymetLeadUpWindow")
    windows.to_parquet(OUT_DIR / "daymet_windows.parquet")

    # ---------------- Ecologist: fuse + model -----------------
    fused = clean.merge(windows, on=["siteID", "boutID"], how="inner")
    fused.to_parquet(OUT_DIR / "fused.parquet")

    effect, lo, hi, model_family = _fit_negbin(fused)

    # Sensitivity: 60-day window
    windows_alt = build_lead_up_windows(
        bouts_for_join,
        daymet,
        spec=LeadUpSpec(window_days=SENSITIVITY_WINDOW_DAYS),
        value_cols={"precip_mm": "sum"},
    )
    fused_alt = clean.merge(windows_alt, on=["siteID", "boutID"], how="inner")
    effect_alt, _, _, _ = _fit_negbin(fused_alt.rename(columns={"precip_mm_sum": "precip_mm_sum"}))
    sensitivity_survives = (effect > 0) == (effect_alt > 0)

    logger.note(
        f"Window = {WINDOW_DAYS}d lead-up to bout collectDate. "
        f"Sensitivity run at {SENSITIVITY_WINDOW_DAYS}d {'survives' if sensitivity_survives else 'flips'}."
    )

    # ---------------- Reporter: emit provenance -----------------
    code_hash = logger.hash_code(
        [
            Path(__file__),
            Path(__file__).parents[2] / "src" / "neon_agent" / "provenance.py",
            Path(__file__).parents[2] / "src" / "neon_agent" / "schemas.py",
            Path(__file__).parents[2] / "src" / "neon_agent" / "windows.py",
        ]
    )
    footer = logger.emit(code_hash=f"sha256:{code_hash}")
    (OUT_DIR / "provenance.json").write_text(json.dumps(footer, indent=2, default=str))
    (OUT_DIR / "audit.json").write_text(
        json.dumps(
            {
                "excluded_count": int(len(excluded)),
                "per_flag_counts": {"sampleCondition": int(len(excluded))},
                "total_rows": int(len(beetles)),
            },
            indent=2,
        )
    )

    # ---------------- Final answer -----------------
    direction = "positive" if effect > 0 else "negative" if effect < 0 else "no effect"
    answer = (
        f"At HARV from 2018 to 2022, ground beetle counts show a {direction} association "
        f"with 30-day cumulative precipitation (model={model_family}, "
        f"beta={effect:.4f}, 95% CI [{lo:.4f}, {hi:.4f}]). "
        f"Sensitivity analysis at a 60-day window {'confirms' if sensitivity_survives else 'does not confirm'} the direction."
    )
    (OUT_DIR / "answer.md").write_text(
        f"<answer>\n{answer}\n</answer>\n\n"
        f"<provenance>\n{json.dumps(footer, indent=2, default=str)}\n</provenance>\n"
    )
    print(answer)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
