"""Write the US dry-county FR_Topo gap. No FR_Topo value is filled.

Dry means May-October P/PE < 1 under Hargreaves, from
data/county_p_pe_may_oct_AN_v2.csv, the rule in docs/COUNTY_P_PE_AN_v2.md.

Rochette et al. 2008 (doi:10.4141/cjss07025) defines Ftopo = Pwet x Pcult
from Canadian landform classes. Liang et al. 2020
(doi:10.1007/s10705-020-10058-w) uses that factor. Neither paper publishes
a US county FR_Topo. No US county value is computed from a DEM here.

Refuses to overwrite the output.
"""

from __future__ import annotations

import csv
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
PPE = ROOT / "data" / "county_p_pe_may_oct_AN_v2.csv"
OUT = ROOT / "data" / "us_dry_county_frtopo_gap_AN_v1.csv"


def main() -> None:
    if OUT.exists():
        raise SystemExit(f"refusing to overwrite {OUT}")
    rows = list(csv.DictReader(PPE.open(encoding="utf-8")))
    with OUT.open("w", newline="", encoding="utf-8") as handle:
        writer = csv.writer(handle)
        writer.writerow(
            [
                "fips",
                "state",
                "county",
                "p_over_pe_hargreaves",
                "dry_hargreaves",
                "fr_topo",
                "status",
                "reason",
            ]
        )
        for row in rows:
            dry = float(row["p_over_pe_hargreaves"]) < 1.0
            writer.writerow(
                [
                    row["fips"],
                    row["state"],
                    row["county"],
                    row["p_over_pe_hargreaves"],
                    "yes" if dry else "no",
                    "",
                    "gap" if dry else "not_required_wet",
                    (
                        "No published US county FR_Topo in Rochette et al. 2008 or Liang et al. 2020"
                        if dry
                        else "Wet under Hargreaves; Holos dry FR_Topo equation is not the wet path"
                    ),
                ]
            )
    print(f"wrote {OUT} counties {len(rows)}")


if __name__ == "__main__":
    main()
