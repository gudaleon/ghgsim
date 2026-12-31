"""Apply artificial drainage to the named option HOLOS.N2O.fr_topo_us_drainage_v2.

Primary rule, documented in docs/FR_TOPO_US_AN_v3.md:
known cropland acres = dominant_known_cells * 30 m * 30 m / 4046.8564224
wet acres = fr_topo_us_v1 * known cropland acres
drained acres = 2022 Census land drained by tile, when disclosed
fr_topo_us_v2 = max(0, wet acres - drained acres) / known cropland acres

Withheld or absent census tile acres leave the v1 fraction unchanged and
are flagged. They are not imputed from 2017 or from a state total.

Sensitivity columns, not the primary value:
- 2017 tile acres
- 2022 ditch acres
- 2022 tile plus ditch acres, which can overlap and is capped the same way
- AgTile-US share of CDL cultivated cells, subtracted from the v1 fraction

Refuses to overwrite the output.
"""

from __future__ import annotations

import csv
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
FRTOPO = ROOT / "data" / "us_county_frtopo_drainage_AN_v2.csv"
DRAIN = ROOT / "data" / "us_county_nass_drainage_AN_v1.csv"
AGTILE = ROOT / "data" / "us_county_agtile_cropland_AN_v1.csv"
OUT = ROOT / "data" / "us_county_frtopo_drainage_AN_v3.csv"
CELL_ACRES = 30.0 * 30.0 / 4046.8564224


def corrected(fr: float, known_cells: int, drained_acres: float | None) -> tuple[str, str]:
    if known_cells <= 0:
        return "", "no_known_cells"
    if drained_acres is None:
        return f"{fr:.6f}", "unchanged_no_disclosed_acres"
    known_acres = known_cells * CELL_ACRES
    wet_acres = fr * known_acres
    new_fr = max(0.0, wet_acres - drained_acres) / known_acres
    return f"{new_fr:.6f}", "corrected"


def main() -> None:
    if OUT.exists():
        raise SystemExit(f"refusing to overwrite {OUT}")
    drain = {}
    with DRAIN.open(encoding="utf-8") as handle:
        for row in csv.DictReader(handle):
            drain[row["fips"]] = row
    agtile = {}
    if AGTILE.exists():
        with AGTILE.open(encoding="utf-8") as handle:
            for row in csv.DictReader(handle):
                agtile[row["fips"]] = row

    with FRTOPO.open(encoding="utf-8") as src, OUT.open("w", newline="", encoding="utf-8") as dst:
        reader = csv.DictReader(src)
        fields = [
            "fips",
            "state",
            "county",
            "p_over_pe_hargreaves",
            "method",
            "fr_topo_us_v1",
            "fr_topo_us",
            "fr_topo_status",
            "correction_status",
            "dominant_known_cells",
            "known_cropland_acres",
            "wet_acres_v1",
            "tile_acres_2022",
            "tile_status_2022",
            "fr_topo_sens_tile_2017",
            "fr_topo_sens_ditch_2022",
            "fr_topo_sens_tile_plus_ditch_2022",
            "agtile_crop_fraction",
            "fr_topo_sens_agtile",
            "reason",
        ]
        writer = csv.DictWriter(dst, fieldnames=fields)
        writer.writeheader()
        for row in reader:
            out = {key: "" for key in fields}
            out["fips"] = row["fips"]
            out["state"] = row["state"]
            out["county"] = row["county"]
            out["p_over_pe_hargreaves"] = row["p_over_pe_hargreaves"]
            out["method"] = "HOLOS.N2O.fr_topo_us_drainage_v2"
            out["fr_topo_us_v1"] = row["fr_topo_us"]
            out["dominant_known_cells"] = row["dominant_known_cells"]
            drow = drain.get(row["fips"], {})
            out["tile_acres_2022"] = drow.get("tile_acres_2022", "")
            out["tile_status_2022"] = drow.get("tile_status_2022", "absent")
            arow = agtile.get(row["fips"], {})
            out["agtile_crop_fraction"] = arow.get("agtile_crop_fraction", "")
            if row["fr_topo_status"] != "computed" or row["fr_topo_us"] == "":
                out["fr_topo_status"] = row["fr_topo_status"]
                out["correction_status"] = "not_computed"
                out["reason"] = row["reason"]
                writer.writerow(out)
                continue
            fr = float(row["fr_topo_us"])
            known = int(float(row["dominant_known_cells"] or 0))
            out["known_cropland_acres"] = f"{known * CELL_ACRES:.3f}" if known else ""
            out["wet_acres_v1"] = f"{fr * known * CELL_ACRES:.3f}" if known else ""
            tile = None
            if drow.get("tile_status_2022") == "disclosed" and drow.get("tile_acres_2022") != "":
                tile = float(drow["tile_acres_2022"])
            value, status = corrected(fr, known, tile)
            out["fr_topo_us"] = value
            out["fr_topo_status"] = "computed"
            out["correction_status"] = status
            tile_2017 = None
            if drow.get("tile_status_2017") == "disclosed" and drow.get("tile_acres_2017") != "":
                tile_2017 = float(drow["tile_acres_2017"])
            out["fr_topo_sens_tile_2017"] = corrected(fr, known, tile_2017)[0]
            ditch = None
            if drow.get("ditch_status_2022") == "disclosed" and drow.get("ditch_acres_2022") != "":
                ditch = float(drow["ditch_acres_2022"])
            out["fr_topo_sens_ditch_2022"] = corrected(fr, known, ditch)[0]
            both = None
            if tile is not None and ditch is not None:
                both = tile + ditch
            out["fr_topo_sens_tile_plus_ditch_2022"] = corrected(fr, known, both)[0]
            if arow.get("status") == "computed" and arow.get("agtile_crop_fraction") != "":
                ag_acres = float(arow["agtile_crop_fraction"]) * known * CELL_ACRES
                out["fr_topo_sens_agtile"] = corrected(fr, known, ag_acres)[0]
            out["reason"] = (
                "HOLOS.N2O.fr_topo_us_drainage_v2 subtracts disclosed 2022 census "
                "tile-drained acres from the v1 poorly drained cropland acres, capped at zero."
            )
            writer.writerow(out)
    print(f"wrote {OUT}")


if __name__ == "__main__":
    main()
