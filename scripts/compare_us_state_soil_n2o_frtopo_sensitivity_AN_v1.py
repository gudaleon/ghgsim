"""National soil N2O ratios for FR_Topo drainage sensitivity columns.

Uses the same Liang dry-region rule as the v4 soil check. Each sensitivity
column replaces the primary FR_Topo only where that sensitivity was computed.
Refuses to overwrite the output.
"""

from __future__ import annotations

import csv
import gzip
import importlib.util
import math
from collections import defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
COUNTY = ROOT / "data" / "us_county_2006_vs_2019_AN_v2.csv.gz"
FRTOPO = ROOT / "data" / "us_county_frtopo_drainage_AN_v4.csv"
PPE = ROOT / "data" / "county_p_pe_may_oct_AN_v2.csv"
OUT = ROOT / "data" / "us_soil_n2o_frtopo_sensitivity_AN_v2.csv"
COLUMNS = (
    "fr_topo_us",
    "fr_topo_sens_tile_2017",
    "fr_topo_sens_ditch_2022",
    "fr_topo_sens_tile_plus_ditch_2022",
    "fr_topo_sens_agtile",
)
STATES = (
    "AL AK AZ AR CA CO CT DE DC FL GA HI ID IL IN IA KS KY LA ME MD MA MI MN "
    "MS MO MT NE NV NH NJ NM NY NC ND OH OK OR PA RI SC SD TN TX UT VT VA WA "
    "WV WI WY"
).split()


def ef_ct(moisture_mm: float) -> float:
    return math.exp(0.00558 * moisture_mm - 7.7)


def old_ef1(category: str, zone: str) -> float | None:
    wet = not zone.endswith("_dry")
    if category == "synthetic_N":
        return 0.016 if wet else 0.005
    if category == "manure_N_applied" or (
        category.startswith("crop_residue:") and category != "crop_residue:rice"
    ):
        return 0.006 if wet else 0.005
    return None


def main() -> None:
    if OUT.exists():
        raise SystemExit(f"refusing to overwrite {OUT}")
    climate = {}
    with PPE.open(encoding="utf-8") as handle:
        for row in csv.DictReader(handle):
            climate[row["fips"]] = (
                float(row["growing_season_precip_mm"]),
                float(row["growing_season_pe_mm"]),
                float(row["p_over_pe_hargreaves"]),
            )
    fr_rows = list(csv.DictReader(FRTOPO.open(encoding="utf-8")))
    county_rows = []
    with gzip.open(COUNTY, "rt", encoding="utf-8") as handle:
        for row in csv.DictReader(handle):
            if row["variant"] == "D_allocated" and row["source"].startswith("soil_n2o"):
                county_rows.append(row)

    spec = importlib.util.spec_from_file_location(
        "compare_us_state_epa_AN_v2",
        ROOT / "scripts" / "compare_us_state_epa_AN_v2.py",
    )
    module = importlib.util.module_from_spec(spec)
    assert spec.loader is not None
    spec.loader.exec_module(module)
    epa = module.load_epa(Path("/tmp/acct/AllStateGHGData90-22_v082924.xlsx"))
    # DC has an EPA soil row and no county Tier 1 result, matching the v4 soil check.
    epa_soil = sum(
        epa[(state, "soil_N2O")]
        for state in STATES
        if state != "DC" and (state, "soil_N2O") in epa
    )

    with OUT.open("w", newline="", encoding="utf-8") as handle:
        writer = csv.writer(handle)
        writer.writerow(["column", "soil_MMT", "epa_2022_Tg", "soil_over_epa", "counties_with_value"])
        for column in COLUMNS:
            fr = {}
            for row in fr_rows:
                if row["fr_topo_status"] == "computed" and row[column] != "":
                    fr[row["fips"]] = float(row[column])
                elif row["fr_topo_status"] == "computed" and row["fr_topo_us"] != "":
                    # Sensitivity missing: keep the primary v2 value.
                    fr[row["fips"]] = float(row["fr_topo_us"])
            total = 0.0
            for row in county_rows:
                amount = float(row["t_co2e_2019"]) / 1_000_000.0
                if row["source"] == "soil_n2o_direct":
                    ef_old = old_ef1(row["category"], row["zone_primary"])
                    clim = climate.get(row["fips"])
                    if ef_old and row["fips"] in fr and clim is not None and clim[2] < 1.0 and clim[1] > 0.0:
                        ef_new = ef_ct(clim[1]) * fr[row["fips"]] + ef_ct(clim[0]) * (1.0 - fr[row["fips"]])
                        amount = amount * (ef_new / ef_old)
                total += amount
            writer.writerow([column, f"{total:.6f}", f"{epa_soil:.6f}", f"{total / epa_soil:.4f}", len(fr)])
    print(f"wrote {OUT}")


if __name__ == "__main__":
    main()
