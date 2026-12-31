"""Rerun the 50-state EPA consistency check after the latest-guidance defaults.

The headline county Tier 1 file already uses IPCC 2019 factors and does not
read the Holos parameter files. This rerun therefore reads the same county
results as AN_v2 and writes new output files. It does not overwrite AN_v2.

Refuses to overwrite outputs.
"""

from __future__ import annotations

import argparse
import importlib.util
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "data" / "us_state_epa_consistency_AN_v3.csv"
OUT_SOIL = ROOT / "data" / "us_state_soil_n2o_breakdown_AN_v3.csv"
OUT_NAT = ROOT / "data" / "us_state_epa_consistency_national_AN_v3.csv"
OUT_BA = ROOT / "data" / "us_state_epa_consistency_before_after_AN_v3.csv"


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--epa", default="/tmp/acct/AllStateGHGData90-22_v082924.xlsx")
    args = parser.parse_args()
    for path in (OUT, OUT_SOIL, OUT_NAT, OUT_BA):
        if path.exists():
            raise SystemExit(f"refusing to overwrite {path}")

    spec = importlib.util.spec_from_file_location(
        "compare_us_state_epa_AN_v2",
        ROOT / "scripts" / "compare_us_state_epa_AN_v2.py",
    )
    module = importlib.util.module_from_spec(spec)
    assert spec.loader is not None
    spec.loader.exec_module(module)
    module.OUT = OUT
    module.OUT_SOIL = OUT_SOIL
    module.OUT_NAT = OUT_NAT
    import sys

    sys.argv = ["compare_us_state_epa_AN_v3.py", "--epa", args.epa]
    module.main()

    import csv

    before = list(csv.DictReader((ROOT / "data" / "us_state_epa_consistency_national_AN_v2.csv").open()))
    after = list(csv.DictReader(OUT_NAT.open()))
    before_map = {(row["variant"], row["category"]): row for row in before}
    with OUT_BA.open("w", newline="", encoding="utf-8") as handle:
        writer = csv.writer(handle)
        writer.writerow(
            [
                "variant",
                "category",
                "before_ghgsim_2019_MMT",
                "after_ghgsim_2019_MMT",
                "before_2019_over_epa",
                "after_2019_over_epa",
                "note",
            ]
        )
        note = (
            "County Tier 1 results already use IPCC 2019 factors and do not read "
            "holos_params_us_AN_v5.csv or holos_params_canada_AN_v12.csv."
        )
        for row in after:
            prev = before_map[(row["variant"], row["category"])]
            writer.writerow(
                [
                    row["variant"],
                    row["category"],
                    prev["ghgsim_2019_MMT_CO2e"],
                    row["ghgsim_2019_MMT_CO2e"],
                    prev["ghgsim_2019_over_epa"],
                    row["ghgsim_2019_over_epa"],
                    note,
                ]
            )
    print(f"wrote {OUT_NAT} and {OUT_BA}")


if __name__ == "__main__":
    main()
