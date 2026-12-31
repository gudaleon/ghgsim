"""Diagnose whether manure, synthetic N, residue, or FR_Topo drives NC, DE, and MD.

ghgsim nitrogen inputs are recovered from IPCC 2019 direct soil N2O in
data/us_county_2006_vs_2019_AN_v2.csv.gz, variant D_allocated, before the
Liang adjustment. kg_2019 is kg N2O. N2O-N = kg N2O * 28/44. The EF is the
IPCC 2019 EF1 already used in that county run.

EPA state N inputs were not in AllStateGHGData90-22_v082924.xlsx. National
EPA N inputs are Table A-176 of the 2025 Inventory annex, year 2020. Those
national values are written beside the national ghgsim inputs. They are not
a state comparison.

Poultry is reported as the broiler, layer, pullet, and turkey share of manure
management N2O, because the county soil file stores applied manure N as one
category. That share is not the share of manure N applied to soils.
Refuses to overwrite the output.
"""

from __future__ import annotations

import csv
import gzip
from collections import defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
COUNTY = ROOT / "data" / "us_county_2006_vs_2019_AN_v2.csv.gz"
SOIL = ROOT / "data" / "us_state_soil_n2o_frtopo_AN_v5.csv"
BREAKDOWN = ROOT / "data" / "us_state_soil_n2o_breakdown_AN_v4.csv"
OUT = ROOT / "data" / "us_nc_de_md_soil_driver_AN_v1.csv"
OUT_NAT = ROOT / "data" / "us_national_soil_n_inputs_AN_v1.csv"
FOCUS = ("NC", "DE", "MD")
N2O_TO_N = 28.0 / 44.0
POULTRY = {"broilers", "layers", "pullets", "turkeys"}


def ef1(category: str, zone: str) -> float | None:
    wet = not zone.endswith("_dry")
    if category == "synthetic_N":
        return 0.016 if wet else 0.005
    if category == "manure_N_applied" or (
        category.startswith("crop_residue:") and category != "crop_residue:rice"
    ):
        return 0.006 if wet else 0.005
    if category == "crop_residue:rice":
        return 0.004
    return None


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

    n_input = defaultdict(float)
    soil_direct = defaultdict(float)
    manure_mgmt = defaultdict(float)
    poultry_mgmt = defaultdict(float)
    with gzip.open(COUNTY, "rt", encoding="utf-8") as handle:
        for row in csv.DictReader(handle):
            if row["variant"] != "D_allocated":
                continue
            state = row["state"]
            kg = float(row["kg_2019"])
            if row["source"] == "soil_n2o_direct":
                name = source_name(row["category"])
                soil_direct[(state, name)] += float(row["t_co2e_2019"]) / 1_000_000.0
                ef = ef1(row["category"], row["zone_primary"])
                if ef:
                    n_input[(state, name)] += (kg * N2O_TO_N) / ef
                elif name == "PRP":
                    # PRP uses EF3PRP, recovered separately below if needed.
                    pass
            if row["source"] == "manure_n2o_direct":
                manure_mgmt[state] += float(row["t_co2e_2019"]) / 1_000_000.0
                if row["category"] in POULTRY:
                    poultry_mgmt[state] += float(row["t_co2e_2019"]) / 1_000_000.0

    # Recover PRP N with the EF3PRP used for each climate zone.
    with gzip.open(COUNTY, "rt", encoding="utf-8") as handle:
        for row in csv.DictReader(handle):
            if row["variant"] != "D_allocated" or row["source"] != "soil_n2o_direct":
                continue
            if not row["category"].startswith("PRP_"):
                continue
            wet = not row["zone_primary"].endswith("_dry")
            if row["category"] == "PRP_N_sheep_other":
                ef = 0.003
            else:
                ef = 0.006 if wet else 0.002
            n_input[(row["state"], "PRP")] += (float(row["kg_2019"]) * N2O_TO_N) / ef

    ratios = {}
    with SOIL.open(encoding="utf-8") as handle:
        for row in csv.DictReader(handle):
            if row["variant"] == "D_allocated":
                ratios[row["state"]] = row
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
                "before_over_epa",
                "v1_over_epa",
                "v2_over_epa",
                "v3_over_epa",
                "epa_cropland_direct_Tg",
                "epa_grassland_direct_Tg",
                "ghgsim_synthetic_N_kt",
                "ghgsim_manure_N_applied_kt",
                "ghgsim_crop_residue_N_kt",
                "ghgsim_PRP_N_kt",
                "soil_direct_synthetic_MMT",
                "soil_direct_manure_MMT",
                "soil_direct_residue_MMT",
                "soil_direct_PRP_MMT",
                "manure_management_N2O_MMT",
                "poultry_share_of_manure_management_N2O",
                "epa_state_N_inputs",
                "note",
            ]
        )
        note = (
            "EPA state workbook has no N-input split. Before FR_Topo, the soil ratio "
            "is already near or below 1. The overshoot appears after the Liang dry EF."
        )
        for state in FOCUS:
            poultry_share = ""
            if manure_mgmt[state]:
                poultry_share = f"{poultry_mgmt[state] / manure_mgmt[state]:.4f}"
            writer.writerow(
                [
                    state,
                    ratios[state]["before_over_epa"],
                    ratios[state]["v1_over_epa"],
                    ratios[state]["v2_over_epa"],
                    ratios[state]["v3_over_epa"],
                    epa[state]["epa_cropland_direct_Tg"],
                    epa[state]["epa_grassland_direct_Tg"],
                    f"{n_input[(state, 'synthetic_N')] / 1_000_000.0:.3f}",
                    f"{n_input[(state, 'manure_N_applied')] / 1_000_000.0:.3f}",
                    f"{n_input[(state, 'crop_residue')] / 1_000_000.0:.3f}",
                    f"{n_input[(state, 'PRP')] / 1_000_000.0:.3f}",
                    f"{soil_direct[(state, 'synthetic_N')]:.6f}",
                    f"{soil_direct[(state, 'manure_N_applied')]:.6f}",
                    f"{soil_direct[(state, 'crop_residue')]:.6f}",
                    f"{soil_direct[(state, 'PRP')]:.6f}",
                    f"{manure_mgmt[state]:.6f}",
                    poultry_share,
                    "not_in_opened_state_workbook_or_annex_state_tables",
                    note,
                ]
            )

    # National ghgsim N, kt, and EPA 2020 Table A-176, kt N.
    states = sorted({state for state, _ in n_input})
    national = defaultdict(float)
    for state in states:
        for name in ("synthetic_N", "manure_N_applied", "crop_residue", "PRP"):
            national[name] += n_input[(state, name)]
    epa_2020 = {
        "synthetic_N_cropland": "11209",
        "synthetic_N_grassland": "6",
        "managed_manure_cropland": "2997",
        "PRP": "4003",
        "crop_residue": "6531",
        "grass_residue": "11149",
        "min_SOM_asymbiotic_cropland": "11179",
        "min_SOM_asymbiotic_grassland": "14605",
    }
    with OUT_NAT.open("w", newline="", encoding="utf-8") as handle:
        writer = csv.writer(handle)
        writer.writerow(["item", "ghgsim_kt_N", "epa_2020_kt_N", "epa_citation"])
        writer.writerow(["synthetic_N", f"{national['synthetic_N']/1_000_000.0:.3f}", "11215", "Table A-176 year 2020; cropland 11209 plus grassland 6"])
        writer.writerow(["manure_N_applied", f"{national['manure_N_applied']/1_000_000.0:.3f}", "2997", "Table A-176 year 2020; managed manure cropland; grassland does not exceed 0.5"])
        writer.writerow(["crop_residue", f"{national['crop_residue']/1_000_000.0:.3f}", "6531", "Table A-176 year 2020"])
        writer.writerow(["PRP", f"{national['PRP']/1_000_000.0:.3f}", "4003", "Table A-176 year 2020"])
        writer.writerow(["grass_residue", "0", "11149", "Table A-176 year 2020; not estimated by ghgsim"])
        writer.writerow(["min_SOM_asymbiotic", "0", "25784", "Table A-176 year 2020; cropland 11179 plus grassland 14605; not estimated by ghgsim"])
        for key, value in epa_2020.items():
            writer.writerow([f"epa_component:{key}", "", value, "Table A-176 year 2020"])
    print(f"wrote {OUT} and {OUT_NAT}")


if __name__ == "__main__":
    main()
