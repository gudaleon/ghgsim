"""Apply Coastal Plain ditch drainage as HOLOS.N2O.fr_topo_us_drainage_v3.

Primary rule:
- Outside the USGS Coastal Plain, keep the v2 result, which subtracts
  disclosed 2022 census tile acres only.
- Inside the Coastal Plain, subtract the larger of the disclosed 2022 tile
  acres and the disclosed 2022 ditch acres. If only one of those items is
  disclosed, subtract that one. The larger value is used, not the sum,
  because the census does not say whether the same acre is both tiled and
  ditched. The larger value is the lower bound of the union.

Coastal Plain: county area share at least 0.5 in USGS province COASTAL PLAIN,
data/us_county_coastal_plain_AN_v1.csv.

Sensitivity columns:
- national_max: the same max(tile, ditch) rule in every county
- coastal_ditch_only: Coastal Plain counties subtract disclosed ditch acres
  and ignore tile

The formula is otherwise the v2 formula: max(0, wet acres - drained acres)
/ known cropland acres. Withheld cells are not imputed.
Refuses to overwrite the output.
"""

from __future__ import annotations

import csv
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
V2 = ROOT / "data" / "us_county_frtopo_drainage_AN_v4.csv"
DRAIN = ROOT / "data" / "us_county_nass_drainage_AN_v1.csv"
COAST = ROOT / "data" / "us_county_coastal_plain_AN_v1.csv"
OUT = ROOT / "data" / "us_county_frtopo_drainage_AN_v5.csv"
CELL_ACRES = 30.0 * 30.0 / 4046.8564224


def disclosed(row: dict[str, str], acres_key: str, status_key: str) -> float | None:
    if row.get(status_key) == "disclosed" and row.get(acres_key) not in ("", None):
        return float(row[acres_key])
    return None


def larger(tile: float | None, ditch: float | None) -> float | None:
    values = [value for value in (tile, ditch) if value is not None]
    if not values:
        return None
    return max(values)


def apply(fr: float, known_cells: int, drained: float | None) -> str:
    if drained is None or known_cells <= 0:
        return f"{fr:.6f}"
    known_acres = known_cells * CELL_ACRES
    wet = fr * known_acres
    return f"{max(0.0, wet - drained) / known_acres:.6f}"


def main() -> None:
    if OUT.exists():
        raise SystemExit(f"refusing to overwrite {OUT}")
    drain = {row["fips"]: row for row in csv.DictReader(DRAIN.open(encoding="utf-8"))}
    coast = {row["fips"]: row for row in csv.DictReader(COAST.open(encoding="utf-8"))}
    with V2.open(encoding="utf-8") as src, OUT.open("w", newline="", encoding="utf-8") as dst:
        reader = csv.DictReader(src)
        fields = [
            "fips",
            "state",
            "county",
            "method",
            "fr_topo_status",
            "fr_topo_us_v1",
            "fr_topo_us_v2",
            "fr_topo_us",
            "coastal_plain",
            "coastal_plain_area_share",
            "tile_acres_2022",
            "tile_status_2022",
            "ditch_acres_2022",
            "ditch_status_2022",
            "drained_acres_primary",
            "correction_status",
            "fr_topo_sens_national_max",
            "fr_topo_sens_coastal_ditch_only",
            "dominant_known_cells",
            "reason",
        ]
        writer = csv.DictWriter(dst, fieldnames=fields)
        writer.writeheader()
        for row in reader:
            drow = drain.get(row["fips"], {})
            crow = coast.get(row["fips"], {})
            out = {key: "" for key in fields}
            out.update(
                {
                    "fips": row["fips"],
                    "state": row["state"],
                    "county": row["county"],
                    "method": "HOLOS.N2O.fr_topo_us_drainage_v3",
                    "fr_topo_status": row["fr_topo_status"],
                    "fr_topo_us_v1": row["fr_topo_us_v1"],
                    "fr_topo_us_v2": row["fr_topo_us"],
                    "coastal_plain": crow.get("coastal_plain", ""),
                    "coastal_plain_area_share": crow.get("coastal_plain_area_share", ""),
                    "tile_acres_2022": drow.get("tile_acres_2022", ""),
                    "tile_status_2022": drow.get("tile_status_2022", "absent"),
                    "ditch_acres_2022": drow.get("ditch_acres_2022", ""),
                    "ditch_status_2022": drow.get("ditch_status_2022", "absent"),
                    "dominant_known_cells": row["dominant_known_cells"],
                }
            )
            if row["fr_topo_status"] != "computed" or row["fr_topo_us_v1"] == "":
                out["reason"] = "FR_Topo_US was not computed for this county."
                writer.writerow(out)
                continue
            fr1 = float(row["fr_topo_us_v1"])
            known = int(float(row["dominant_known_cells"] or 0))
            tile = disclosed(drow, "tile_acres_2022", "tile_status_2022")
            ditch = disclosed(drow, "ditch_acres_2022", "ditch_status_2022")
            coastal = crow.get("coastal_plain") == "yes"
            if coastal:
                drained = larger(tile, ditch)
            else:
                drained = tile
            out["fr_topo_us"] = apply(fr1, known, drained)
            out["drained_acres_primary"] = "" if drained is None else f"{drained:.0f}"
            out["correction_status"] = "corrected" if drained is not None else "unchanged_no_disclosed_acres"
            out["fr_topo_sens_national_max"] = apply(fr1, known, larger(tile, ditch))
            if coastal:
                out["fr_topo_sens_coastal_ditch_only"] = apply(fr1, known, ditch)
            else:
                out["fr_topo_sens_coastal_ditch_only"] = row["fr_topo_us"]
            out["reason"] = (
                "HOLOS.N2O.fr_topo_us_drainage_v3 subtracts max(tile, ditch) on the "
                "USGS Coastal Plain and keeps the v2 tile correction elsewhere."
            )
            writer.writerow(out)
    print(f"wrote {OUT}")


if __name__ == "__main__":
    main()
