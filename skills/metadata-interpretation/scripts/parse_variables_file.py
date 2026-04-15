"""Parse a NEON variables file into a structured column catalog.

The variables file is distributed alongside every tabular product. It has
columns ``table``, ``fieldName``, ``description``, ``dataType``, ``units``,
``downloadPkg``, ``pubFormat``, and a handful of lineage fields.

Usage:
    python skills/metadata-interpretation/scripts/parse_variables_file.py path/to/variables.csv
    python skills/metadata-interpretation/scripts/parse_variables_file.py --self-test
"""

from __future__ import annotations

import argparse
import json
import sys
from dataclasses import asdict, dataclass
from pathlib import Path


@dataclass
class ColumnDescriptor:
    table: str
    fieldName: str
    description: str
    dataType: str
    units: str
    downloadPkg: str
    pubFormat: str


def parse(path: Path) -> list[ColumnDescriptor]:
    import pandas as pd

    df = pd.read_csv(path, dtype=str).fillna("")
    cols: list[ColumnDescriptor] = []
    for _, row in df.iterrows():
        cols.append(
            ColumnDescriptor(
                table=row.get("table", ""),
                fieldName=row.get("fieldName", ""),
                description=row.get("description", ""),
                dataType=row.get("dataType", ""),
                units=row.get("units", ""),
                downloadPkg=row.get("downloadPkg", ""),
                pubFormat=row.get("pubFormat", ""),
            )
        )
    return cols


def _self_test() -> int:
    # Build a synthetic variables file and parse it.
    import tempfile

    import pandas as pd

    synthetic = pd.DataFrame(
        [
            {
                "table": "bet_fielddata",
                "fieldName": "boutID",
                "description": "Identifier for a trapping bout",
                "dataType": "string",
                "units": "",
                "downloadPkg": "basic",
                "pubFormat": "*.####",
            },
            {
                "table": "bet_fielddata",
                "fieldName": "individualCount",
                "description": "Number of individuals observed",
                "dataType": "unsigned integer",
                "units": "number",
                "downloadPkg": "basic",
                "pubFormat": "*.####",
            },
        ]
    )
    with tempfile.NamedTemporaryFile("w", suffix=".csv", delete=False) as fh:
        synthetic.to_csv(fh.name, index=False)
        rows = parse(Path(fh.name))
    assert len(rows) == 2
    assert rows[0].fieldName == "boutID"
    print("ok: parse_variables_file self-test passed")
    return 0


def main(argv: list[str] | None = None) -> int:
    p = argparse.ArgumentParser()
    p.add_argument("path", nargs="?", type=Path)
    p.add_argument("--self-test", action="store_true")
    args = p.parse_args(argv)

    if args.self_test:
        return _self_test()

    if not args.path:
        p.error("path is required unless --self-test")

    rows = parse(args.path)
    json.dump([asdict(r) for r in rows], sys.stdout, indent=2)
    sys.stdout.write("\n")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
