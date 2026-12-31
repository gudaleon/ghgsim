"""Diagnose arid-state soil N2O against EPA cropland and grassland splits.

Consistency check, not validation. Does not change emission factors.

EPA state workbook: AllStateGHGData90-22_v082924.xlsx, sheet
Data by UNFCCC-IPCC Sectors, column Y2022. Soil leaves are cropland and
grassland, direct and indirect. The workbook has no synthetic, PRP, residue,
or SOM split.

National component split: EPA 2025 Inventory Annex 3 Tables A-180 and A-181.
Those tables publish components through 2020. The note on each table says
2021 to 2023 are mostly estimated with a data splicing method. 2022
component cells are therefore not read from those tables.

ghgsim sources come from data/us_county_2006_vs_2019_AN_v2.csv.gz,
variant D_allocated, IPCC 2019 columns, before the Liang FR_Topo adjustment.
Refuses to overwrite outputs.
"""

from __future__ import annotations

import csv
import gzip
from collections import defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
COUNTY = ROOT / "data" / "us_county_2006_vs_2019_AN_v2.csv.gz"
BREAKDOWN = ROOT / "data" / "us_state_soil_n2o_breakdown_AN_v3.csv"
OUT = ROOT / "data" / "us_arid_soil_n2o_diagnosis_AN_v1.csv"
OUT_NAT = ROOT / "data" / "us_arid_soil_n2o_components_AN_v1.csv"
ARID = ("AZ", "NM", "MT", "WY", "CO", "ID", "WA", "OR", "UT")


def source_name(category: str) -> str:
    if category.startswith("crop_residue:"):
        return "crop_residue"
    if category.startswith("PRP_"):
        return "PRP"
    return category


def main() -> None:
    for path in (OUT, OUT_NAT):
        if path.exists():
            raise SystemExit(f"refusing to overwrite {path}")

    sources = defaultdict(float)
    national = defaultdict(float)
    with gzip.open(COUNTY, "rt", encoding="utf-8") as handle:
        for row in csv.DictReader(handle):
            if row["variant"] != "D_allocated" or not row["source"].startswith("soil_n2o"):
                continue
            amount = float(row["t_co2e_2019"]) / 1_000_000.0
            name = source_name(row["category"])
            piece = "direct" if row["source"] == "soil_n2o_direct" else "indirect"
            sources[(row["state"], piece, name)] += amount
            national[(piece, name)] += amount

    epa = {}
    with BREAKDOWN.open(encoding="utf-8") as handle:
        for row in csv.DictReader(handle):
            if row["variant"] == "D_allocated":
                epa[row["state"]] = row

    with OUT.open("w", newline="", encoding="utf-8") as handle:
        writer = csv.writer(handle)
        writer.writerow(
            [
                "state",
                "epa_cropland_direct_Tg",
                "epa_grassland_direct_Tg",
                "epa_cropland_indirect_Tg",
                "epa_grassland_indirect_Tg",
                "epa_soil_Tg",
                "ghgsim_direct_MMT",
                "ghgsim_indirect_MMT",
                "ghgsim_soil_MMT",
                "ghgsim_over_epa",
                "ghgsim_synthetic_N",
                "ghgsim_manure_N_applied",
                "ghgsim_PRP",
                "ghgsim_crop_residue",
                "ghgsim_F_SOM",
                "ghgsim_grass_residue",
                "note",
            ]
        )
        note = (
            "PRP is counted. F_SOM and grass or hay residue are not estimated. "
            "EPA workbook splits cropland and grassland only."
        )
        for state in ARID:
            row = epa[state]
            direct = sum(v for (st, piece, _), v in sources.items() if st == state and piece == "direct")
            indirect = sum(v for (st, piece, _), v in sources.items() if st == state and piece == "indirect")
            soil = direct + indirect
            epa_soil = float(row["epa_soil_Tg"])
            writer.writerow(
                [
                    state,
                    row["epa_cropland_direct_Tg"],
                    row["epa_grassland_direct_Tg"],
                    row["epa_cropland_indirect_Tg"],
                    row["epa_grassland_indirect_Tg"],
                    row["epa_soil_Tg"],
                    f"{direct:.6f}",
                    f"{indirect:.6f}",
                    f"{soil:.6f}",
                    f"{soil / epa_soil:.4f}",
                    f"{sources[(state, 'direct', 'synthetic_N')] + sources[(state, 'indirect', 'synthetic_N')]:.6f}",
                    f"{sources[(state, 'direct', 'manure_N_applied')] + sources[(state, 'indirect', 'manure_N_applied')]:.6f}",
                    f"{sources[(state, 'direct', 'PRP')] + sources[(state, 'indirect', 'PRP')]:.6f}",
                    f"{sources[(state, 'direct', 'crop_residue')] + sources[(state, 'indirect', 'crop_residue')]:.6f}",
                    "0",
                    "0",
                    note,
                ]
            )

    # National EPA 2020 components transcribed from the opened 2025 annex tables.
    # Units MMT CO2 Eq. A plus sign means the table says the value does not exceed 0.05.
    annex = [
        ("cropland", "total", "179.6", "Table A-180 year 2020"),
        ("cropland", "tier3_inorganic_N", "53.8", "Table A-180 year 2020"),
        ("cropland", "tier3_managed_manure", "7.6", "Table A-180 year 2020"),
        ("cropland", "tier3_crop_residue_N", "34.7", "Table A-180 year 2020"),
        ("cropland", "tier3_min_SOM_asymbiotic", "64.3", "Table A-180 year 2020"),
        ("cropland", "tier1_inorganic_N", "9.4", "Table A-180 year 2020"),
        ("cropland", "tier1_managed_manure", "6.7", "Table A-180 year 2020"),
        ("cropland", "tier1_other_organic", "0.1", "Table A-180 year 2020"),
        ("cropland", "tier1_crop_residue_N", "2.9", "Table A-180 year 2020"),
        ("grassland", "total", "78.5", "Table A-181 year 2020"),
        ("grassland", "tier3_inorganic_N", "below_0.05", "Table A-181 year 2020; table symbol +"),
        ("grassland", "tier3_managed_manure", "below_0.05", "Table A-181 year 2020; table symbol +"),
        ("grassland", "tier3_PRP", "7.4", "Table A-181 year 2020"),
        ("grassland", "tier3_grass_residue_N", "28.2", "Table A-181 year 2020"),
        ("grassland", "tier3_min_SOM_asymbiotic", "36.2", "Table A-181 year 2020"),
        ("grassland", "tier1_PRP", "6.3", "Table A-181 year 2020"),
        ("grassland", "tier1_treated_sewage_sludge", "0.4", "Table A-181 year 2020"),
    ]
    with OUT_NAT.open("w", newline="", encoding="utf-8") as handle:
        writer = csv.writer(handle)
        writer.writerow(["system", "component", "epa_2020_MMT", "epa_citation", "ghgsim_2019_direct_MMT", "ghgsim_2019_indirect_MMT"])
        missing = {"tier3_min_SOM_asymbiotic", "tier3_grass_residue_N"}
        for system, component, value, citation in annex:
            direct = "0" if component in missing else ""
            indirect = "0" if component in missing else ""
            writer.writerow([system, component, value, citation, direct, indirect])
        for name in ("synthetic_N", "manure_N_applied", "PRP", "crop_residue"):
            writer.writerow(
                [
                    "ghgsim_national",
                    name,
                    "",
                    "county D_allocated IPCC 2019, before FR_Topo",
                    f"{national[('direct', name)]:.6f}",
                    f"{national[('indirect', name)]:.6f}",
                ]
            )
    print(f"wrote {OUT} and {OUT_NAT}")


if __name__ == "__main__":
    main()
