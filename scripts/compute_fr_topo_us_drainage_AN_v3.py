"""Write FR_Topo_US drainage v2 with the corrected AgTile sensitivity.

Primary column is the same 2022 census tile correction as
scripts/compute_fr_topo_us_drainage_AN_v2.py. The AgTile sensitivity reads
data/us_county_agtile_cropland_AN_v2.csv. The AN_v3 county file is retained.
Refuses to overwrite the output.
"""

from __future__ import annotations

import csv
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SRC = ROOT / "data" / "us_county_frtopo_drainage_AN_v3.csv"
AGTILE = ROOT / "data" / "us_county_agtile_cropland_AN_v2.csv"
OUT = ROOT / "data" / "us_county_frtopo_drainage_AN_v4.csv"
CELL_ACRES = 30.0 * 30.0 / 4046.8564224


def main() -> None:
    if OUT.exists():
        raise SystemExit(f"refusing to overwrite {OUT}")
    agtile = {}
    with AGTILE.open(encoding="utf-8") as handle:
        for row in csv.DictReader(handle):
            agtile[row["fips"]] = row
    with SRC.open(encoding="utf-8") as src, OUT.open("w", newline="", encoding="utf-8") as dst:
        reader = csv.DictReader(src)
        fields = list(reader.fieldnames or [])
        writer = csv.DictWriter(dst, fieldnames=fields)
        writer.writeheader()
        for row in reader:
            arow = agtile.get(row["fips"], {})
            row["agtile_crop_fraction"] = arow.get("agtile_crop_fraction", "")
            row["fr_topo_sens_agtile"] = ""
            if (
                row["fr_topo_status"] == "computed"
                and row["fr_topo_us_v1"] != ""
                and arow.get("status") == "computed"
                and arow.get("agtile_crop_fraction") != ""
            ):
                fr = float(row["fr_topo_us_v1"])
                known = int(float(row["dominant_known_cells"] or 0))
                if known > 0:
                    known_acres = known * CELL_ACRES
                    wet = fr * known_acres
                    drained = float(arow["agtile_crop_fraction"]) * known_acres
                    row["fr_topo_sens_agtile"] = f"{max(0.0, wet - drained) / known_acres:.6f}"
            writer.writerow(row)
    print(f"wrote {OUT}")


if __name__ == "__main__":
    main()
